from flask import Blueprint, render_template, request, redirect, url_for, flash, g, abort
from database import get_db
from helpers import login_required, notify
from models.matching import find_partners

bp = Blueprint("partners", __name__)

@bp.route("/partners")
@login_required
def index():
    db, a = get_db(), request.args
    res = find_partners(db, g.user["id"], course_id=a.get("course_id", type=int), semester=a.get("semester", type=int),
                        program=a.get("program") or None, angkatan=a.get("angkatan", type=int),
                        only_schedule=bool(a.get("schedule")))
    courses = db.execute("SELECT id,name,semester FROM courses ORDER BY semester,id").fetchall()
    has_int = db.execute("SELECT 1 FROM study_interests WHERE user_id=?", (g.user["id"],)).fetchone()
    return render_template("partners.html", partners=res, courses=courses, a=a, has_int=bool(has_int))

@bp.route("/partners/connect/<int:uid>", methods=["POST"])
@login_required
def connect(uid):
    db = get_db()
    if uid == g.user["id"] or not db.execute("SELECT 1 FROM users WHERE id=?", (uid,)).fetchone(): abort(404)
    notify(db, uid, f"{g.user['name']} mengajakmu belajar bersama. Lihat profilnya & balas dengan Connect!",
           url_for("profile.view", uid=g.user["id"]))
    db.commit()
    flash("Undangan belajar terkirim sebagai notifikasi.", "success")
    return redirect(request.referrer or url_for("partners.index"))
