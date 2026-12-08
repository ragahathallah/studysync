from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash, g, abort
from database import course_options, get_db
from config import STUDY_GOALS
from helpers import login_required, notify, valid_time
from models.group import get_group, list_groups, upcoming_sessions
from models.matching import to_min

bp = Blueprint("groups", __name__)

@bp.route("/groups")
@login_required
def index():
    db, a = get_db(), request.args
    where, args = [], []
    if a.get("course_id", type=int): where.append("g.course_id=?"); args.append(a.get("course_id", type=int))
    if a.get("q"): where.append("g.name LIKE ?"); args.append(f"%{a['q']}%")
    groups = list_groups(db, ("WHERE " + " AND ".join(where)) if where else "", args)
    if a.get("open"): groups = [x for x in groups if x["status"] == "Open"]
    mine = {r[0] for r in db.execute("SELECT group_id FROM group_members WHERE user_id=?", (g.user["id"],))}
    courses = db.execute("SELECT id,name FROM courses ORDER BY semester,id").fetchall()
    return render_template("groups.html", groups=groups, mine=mine, courses=courses, a=a)

@bp.route("/groups/new", methods=["GET", "POST"])
@login_required
def new():
    db = get_db()
    courses = course_options(db)
    locs = db.execute("SELECT id,name FROM study_locations WHERE is_archived = 0 ORDER BY id").fetchall()
    if request.method == "POST":
        f = request.form
        name, cid, mx = f.get("name", "").strip(), f.get("course_id", type=int), f.get("max_members", type=int)
        loc = f.get("location_id", type=int)
        errs = []
        if len(name) < 3: errs.append("Nama kelompok minimal 3 karakter.")
        if not db.execute("SELECT 1 FROM courses WHERE id=?", (cid,)).fetchone(): errs.append("Pilih mata kuliah.")
        if mx is None or not 2 <= mx <= 20: errs.append("Maksimal anggota harus 2–20.")
        if f.get("goal") not in STUDY_GOALS: errs.append("Pilih target belajar.")
        if loc and not db.execute("SELECT 1 FROM study_locations WHERE id=? AND is_archived=0", (loc,)).fetchone(): errs.append("Lokasi tidak valid.")
        if errs:
            for e in errs: flash(e, "danger")
            return render_template("group_form.html", courses=courses, locs=locs, f=f)
        gid = db.execute("""INSERT INTO study_groups(name,course_id,description,goal,max_members,owner_id,schedule_text,location_id)
            VALUES(?,?,?,?,?,?,?,?)""", (name, cid, f.get("description", "").strip(), f["goal"], mx, g.user["id"],
            f.get("schedule_text", "").strip(), loc or None)).lastrowid
        db.execute("INSERT INTO group_members(group_id,user_id) VALUES(?,?)", (gid, g.user["id"])); db.commit()
        flash("Kelompok berhasil dibuat!", "success")
        return redirect(url_for("groups.detail", gid=gid))
    return render_template("group_form.html", courses=courses, locs=locs, f=request.args)

@bp.route("/groups/<int:gid>")
@login_required
def detail(gid):
    db, uid = get_db(), g.user["id"]
    grp = get_group(db, gid)
    if not grp: abort(404)
    members = db.execute("""SELECT u.id,u.name,p.program,p.angkatan FROM group_members m JOIN users u ON u.id=m.user_id
        JOIN student_profiles p ON p.user_id=u.id WHERE m.group_id=? ORDER BY m.id""", (gid,)).fetchall()
    is_member = any(m["id"] == uid for m in members)
    my_req = db.execute("SELECT status FROM join_requests WHERE group_id=? AND user_id=?", (gid, uid)).fetchone()
    reqs = db.execute("""SELECT r.id,u.id uid,u.name,p.program,p.angkatan FROM join_requests r JOIN users u ON u.id=r.user_id
        JOIN student_profiles p ON p.user_id=u.id WHERE r.group_id=? AND r.status='pending'""", (gid,)).fetchall() if grp["owner_id"] == uid else []
    locs = db.execute("SELECT id,name FROM study_locations WHERE is_archived = 0 ORDER BY id").fetchall()
    return render_template("group_detail.html", grp=grp, members=members, is_member=is_member, is_owner=grp["owner_id"] == uid,
        my_req=my_req["status"] if my_req else None, reqs=reqs, locs=locs, today=date.today().isoformat(),
        sessions=upcoming_sessions(db, gid=gid) if is_member else [])

@bp.route("/groups/<int:gid>/join", methods=["POST"])
@login_required
def join(gid):
    db, uid = get_db(), g.user["id"]
    grp = get_group(db, gid)
    if not grp: abort(404)
    if db.execute("SELECT 1 FROM group_members WHERE group_id=? AND user_id=?", (gid, uid)).fetchone():
        flash("Kamu sudah menjadi anggota kelompok ini.", "info")
    elif grp["status"] == "Full":
        flash("Kelompok sudah penuh.", "danger")
    else:
        ex = db.execute("SELECT status FROM join_requests WHERE group_id=? AND user_id=?", (gid, uid)).fetchone()
        if ex and ex["status"] == "pending":
            flash("Permintaanmu masih menunggu persetujuan.", "info")
        else:
            if ex: db.execute("UPDATE join_requests SET status='pending' WHERE group_id=? AND user_id=?", (gid, uid))
            else: db.execute("INSERT INTO join_requests(group_id,user_id) VALUES(?,?)", (gid, uid))
            notify(db, grp["owner_id"], f"{g.user['name']} ingin bergabung ke {grp['name']}.", url_for("groups.detail", gid=gid))
            db.commit(); flash("Permintaan bergabung terkirim ke pemilik kelompok.", "success")
    return redirect(url_for("groups.detail", gid=gid))

@bp.route("/groups/<int:gid>/request/<int:rid>/<action>", methods=["POST"])
@login_required
def handle(gid, rid, action):
    db = get_db()
    grp = get_group(db, gid)
    if not grp: abort(404)
    if grp["owner_id"] != g.user["id"]: abort(403)
    r = db.execute("SELECT * FROM join_requests WHERE id=? AND group_id=? AND status='pending'", (rid, gid)).fetchone()
    if not r or action not in ("accept", "reject"): abort(404)
    if action == "accept":
        if grp["status"] == "Full": flash("Kelompok sudah penuh.", "danger"); return redirect(url_for("groups.detail", gid=gid))
        db.execute("INSERT OR IGNORE INTO group_members(group_id,user_id) VALUES(?,?)", (gid, r["user_id"]))
        db.execute("UPDATE join_requests SET status='accepted' WHERE id=?", (rid,))
        notify(db, r["user_id"], f"Permintaanmu bergabung ke {grp['name']} diterima!", url_for("groups.detail", gid=gid))
        flash("Anggota diterima.", "success")
    else:
        db.execute("UPDATE join_requests SET status='rejected' WHERE id=?", (rid,))
        notify(db, r["user_id"], f"Permintaanmu bergabung ke {grp['name']} ditolak.", url_for("groups.detail", gid=gid))
        flash("Permintaan ditolak.", "info")
    db.commit()
    return redirect(url_for("groups.detail", gid=gid))

@bp.route("/groups/<int:gid>/leave", methods=["POST"])
@login_required
def leave(gid):
    db, uid = get_db(), g.user["id"]
    grp = get_group(db, gid)
    if not grp: abort(404)
    if grp["owner_id"] == uid: flash("Pemilik tidak bisa keluar dari kelompoknya.", "danger")
    else:
        db.execute("DELETE FROM group_members WHERE group_id=? AND user_id=?", (gid, uid))
        db.execute("DELETE FROM join_requests WHERE group_id=? AND user_id=?", (gid, uid)); db.commit()
        flash("Kamu keluar dari kelompok.", "info")
    return redirect(url_for("groups.index"))

@bp.route("/groups/<int:gid>/sessions", methods=["POST"])
@login_required
def add_session(gid):
    db, uid, f = get_db(), g.user["id"], request.form
    grp = get_group(db, gid)
    if not grp: abort(404)
    if not db.execute("SELECT 1 FROM group_members WHERE group_id=? AND user_id=?", (gid, uid)).fetchone(): abort(403)
    d, st, en, loc = f.get("date", ""), f.get("start", ""), f.get("end", ""), f.get("location_id", type=int)
    err = None
    if not (valid_time(st) and valid_time(en)) or to_min(en) <= to_min(st): err = "Jam selesai harus setelah jam mulai."
    elif d < date.today().isoformat() or len(d) != 10: err = "Tanggal tidak boleh di masa lalu."
    elif not db.execute("SELECT 1 FROM study_locations WHERE id=? AND is_archived=0", (loc,)).fetchone(): err = "Pilih lokasi pertemuan."
    if err: flash(err, "danger")
    else:
        db.execute("INSERT INTO study_sessions(group_id,date,start_time,end_time,location_id,description,created_by) VALUES(?,?,?,?,?,?,?)",
                   (gid, d, st, en, loc, f.get("description", "").strip()[:200], uid))
        for m in db.execute("SELECT user_id FROM group_members WHERE group_id=? AND user_id!=?", (gid, uid)):
            notify(db, m[0], f"Sesi belajar baru di {grp['name']} pada {d}.", url_for("groups.detail", gid=gid))
        db.commit(); flash("Sesi belajar dibuat.", "success")
    return redirect(url_for("groups.detail", gid=gid))

@bp.route("/groups/<int:gid>/sessions/<int:sid>/delete", methods=["POST"])
@login_required
def del_session(gid, sid):
    db = get_db()
    s = db.execute("SELECT s.created_by, g.owner_id FROM study_sessions s JOIN study_groups g ON g.id=s.group_id WHERE s.id=? AND s.group_id=?", (sid, gid)).fetchone()
    if not s: abort(404)
    if g.user["id"] not in (s["created_by"], s["owner_id"]): abort(403)
    db.execute("DELETE FROM study_sessions WHERE id=?", (sid,)); db.commit(); flash("Sesi dihapus.", "info")
    return redirect(url_for("groups.detail", gid=gid))
