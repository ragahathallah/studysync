from flask import Blueprint, render_template, redirect, url_for, g, request
from database import get_db
from helpers import login_required
from models.matching import find_partners
from models.group import list_groups, upcoming_sessions

bp = Blueprint("dashboard", __name__)

@bp.route("/")
def landing():
    if g.user: return redirect(url_for("dashboard.index"))
    return render_template("landing.html")

@bp.route("/dashboard")
@login_required
def index():
    db, uid = get_db(), g.user["id"]
    interests = db.execute("""SELECT c.* FROM study_interests si JOIN courses c ON c.id=si.course_id
                              WHERE si.user_id=? ORDER BY c.semester, c.name""", (uid,)).fetchall()
    profile = db.execute("SELECT * FROM student_profiles WHERE user_id=?", (uid,)).fetchone()
    partners = find_partners(db, uid)[:3]
    groups = list_groups(db, """WHERE g.course_id IN (SELECT course_id FROM study_interests WHERE user_id=?)
        AND g.id NOT IN (SELECT group_id FROM group_members WHERE user_id=?)""", (uid, uid))
    groups = [x for x in groups if x["status"] == "Open"][:3]
    notes = db.execute("SELECT * FROM notifications WHERE user_id=? ORDER BY id DESC LIMIT 5", (uid,)).fetchall()
    return render_template("dashboard.html", interests=interests, profile=profile, partners=partners,
                           groups=groups, sessions=upcoming_sessions(db, uid=uid)[:4], notes=notes)

@bp.route("/notifications/read", methods=["POST"])
@login_required
def read_notes():
    db = get_db()
    db.execute("UPDATE notifications SET is_read=1 WHERE user_id=?", (g.user["id"],)); db.commit()
    return redirect(url_for("dashboard.index"))
