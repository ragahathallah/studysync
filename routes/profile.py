from flask import Blueprint, render_template, request, redirect, url_for, flash, g, abort
from werkzeug.security import generate_password_hash
from database import get_db
from config import PROGRAMS, STUDY_STYLES, STUDY_GOALS
from helpers import login_required, valid_angkatan
from models.matching import pack, compute_match, _slots

bp = Blueprint("profile", __name__)

@bp.route("/profile")
@login_required
def me():
    return redirect(url_for("profile.view", uid=g.user["id"]))

@bp.route("/profile/<int:uid>")
@login_required
def view(uid):
    db = get_db()
    u = db.execute("""SELECT u.id,u.name,u.email,p.* FROM users u JOIN student_profiles p ON p.user_id=u.id
                      WHERE u.id=?""", (uid,)).fetchone()
    if not u: abort(404)
    interests = db.execute("""SELECT c.* FROM study_interests si JOIN courses c ON c.id=si.course_id
                              WHERE si.user_id=? ORDER BY c.semester,c.name""", (uid,)).fetchall()
    slots = sorted(_slots(db, uid).get(uid, []), key=lambda s: (s["day"], s["start"]))
    m = compute_match(pack(db, g.user["id"]), pack(db, uid)) if uid != g.user["id"] else None
    return render_template("profile.html", u=u, interests=interests, slots=slots, m=m, own=uid == g.user["id"])

@bp.route("/profile/edit", methods=["GET", "POST"])
@login_required
def edit():
    db, uid = get_db(), g.user["id"]
    p = db.execute("SELECT * FROM student_profiles WHERE user_id=?", (uid,)).fetchone()
    if request.method == "POST":
        f = request.form
        name, email, ang = f.get("name", "").strip(), f.get("email", "").strip().lower(), valid_angkatan(f.get("angkatan"))
        errs = []
        if len(name) < 2: errs.append("Nama minimal 2 karakter.")
        if "@" not in email: errs.append("Email tidak valid.")
        if f.get("program") not in PROGRAMS: errs.append("Program studi tidak valid.")
        if ang is None: errs.append("Angkatan tidak valid.")
        if f.get("study_style") not in STUDY_STYLES + [""]: errs.append("Preferensi belajar tidak valid.")
        if f.get("study_goal") not in STUDY_GOALS + [""]: errs.append("Target belajar tidak valid.")
        if len(f.get("bio", "")) > 300: errs.append("Bio maksimal 300 karakter.")
        if f.get("new_password") and len(f["new_password"]) < 6: errs.append("Password baru minimal 6 karakter.")
        if db.execute("SELECT 1 FROM users WHERE email=? AND id!=?", (email, uid)).fetchone(): errs.append("Email sudah dipakai.")
        if errs:
            for e in errs: flash(e, "danger")
            return render_template("profile_edit.html", p=f)
        db.execute("UPDATE users SET name=?,email=? WHERE id=?", (name, email, uid))
        if f.get("new_password"):
            db.execute("UPDATE users SET password_hash=? WHERE id=?", (generate_password_hash(f["new_password"]), uid))
        db.execute("""UPDATE student_profiles SET program=?,angkatan=?,bio=?,study_style=?,study_goal=?,looking=?
                      WHERE user_id=?""", (f["program"], ang, f.get("bio", "").strip(), f.get("study_style", ""),
                      f.get("study_goal", ""), 1 if f.get("looking") else 0, uid))
        db.commit(); flash("Profil diperbarui.", "success")
        return redirect(url_for("profile.me"))
    return render_template("profile_edit.html", p={**dict(p), "name": g.user["name"], "email": g.user["email"]})
