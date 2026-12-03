from flask import Blueprint, render_template, request, redirect, url_for, flash, g, abort
from database import get_db
from helpers import login_required, valid_time
from models.matching import to_min, slots_collide, _slots
from models.group import upcoming_sessions

bp = Blueprint("schedule", __name__)
G_START, G_END, PX = 6, 22, 44   # rentang grid 06:00-22:00, 44px per jam

def _validate(db, day, st, en, ignore=None):
    if day not in range(7): return "Hari tidak valid."
    if not (valid_time(st) and valid_time(en)): return "Format jam tidak valid."
    if to_min(st) < G_START * 60 or to_min(en) > G_END * 60: return "Jam harus antara 06:00 dan 22:00."
    if to_min(en) - to_min(st) < 30: return "Durasi minimal 30 menit & jam selesai harus setelah jam mulai."
    if slots_collide(_slots(db, g.user["id"]).get(g.user["id"], []), day, st, en, ignore):
        return "Jadwal bertabrakan dengan jadwal kosong lain di hari yang sama."

@bp.route("/schedule", methods=["GET", "POST"])
@login_required
def index():
    db, uid = get_db(), g.user["id"]
    if request.method == "POST":
        day, st, en = request.form.get("day", type=int), request.form.get("start", ""), request.form.get("end", "")
        err = _validate(db, day, st, en)
        if err: flash(err, "danger")
        else:
            db.execute("INSERT INTO availability(user_id,day,start_time,end_time) VALUES(?,?,?,?)", (uid, day, st, en))
            db.commit(); flash("Jadwal kosong ditambahkan.", "success")
        return redirect(url_for("schedule.index"))
    slots = _slots(db, uid).get(uid, [])
    for s in slots:
        s["top"] = (to_min(s["start"]) - G_START * 60) / 60 * PX
        s["height"] = (to_min(s["end"]) - to_min(s["start"])) / 60 * PX
    edit = None
    if request.args.get("edit", type=int):
        edit = next((s for s in slots if s["id"] == request.args.get("edit", type=int)), None)
    return render_template("schedule.html", slots=slots, edit=edit, hours=range(G_START, G_END), px=PX,
                           grid_h=(G_END - G_START) * PX, sessions=upcoming_sessions(db, uid=uid))

@bp.route("/schedule/<int:sid>/update", methods=["POST"])
@login_required
def update(sid):
    db = get_db()
    row = db.execute("SELECT * FROM availability WHERE id=? AND user_id=?", (sid, g.user["id"])).fetchone()
    if not row: abort(404)
    day, st, en = request.form.get("day", type=int), request.form.get("start", ""), request.form.get("end", "")
    err = _validate(db, day, st, en, ignore=sid)
    if err: flash(err, "danger"); return redirect(url_for("schedule.index", edit=sid))
    db.execute("UPDATE availability SET day=?,start_time=?,end_time=? WHERE id=?", (day, st, en, sid)); db.commit()
    flash("Jadwal diperbarui.", "success")
    return redirect(url_for("schedule.index"))

@bp.route("/schedule/<int:sid>/delete", methods=["POST"])
@login_required
def delete(sid):
    db = get_db()
    db.execute("DELETE FROM availability WHERE id=? AND user_id=?", (sid, g.user["id"])); db.commit()
    flash("Jadwal dihapus.", "info")
    return redirect(url_for("schedule.index"))
