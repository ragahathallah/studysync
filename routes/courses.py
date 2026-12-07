from flask import Blueprint, render_template, request, redirect, url_for, flash, g, abort
from database import get_db
from helpers import login_required

bp = Blueprint("courses", __name__)
SEL = """SELECT c.*, ai.semester ai_semester, ai.sks ai_sks, ai.in_existing_catalog,
 ik.semester ik_semester, ik.sks ik_sks, ik.in_existing_catalog ik_in_existing_catalog,
 (SELECT COUNT(*) FROM study_interests si JOIN student_profiles p ON p.user_id=si.user_id
   WHERE si.course_id=c.id AND p.looking=1) looking_n,
 EXISTS(SELECT 1 FROM study_interests WHERE course_id=c.id AND user_id=?) mine
 FROM courses c LEFT JOIN ai_curriculum ai ON ai.course_id=c.id
 LEFT JOIN ik_curriculum ik ON ik.course_id=c.id """

@bp.route("/courses")
@login_required
def index():
    db, q = get_db(), request.args.get("q", "").strip()
    sem = request.args.get("semester", 1, type=int)
    catalog = request.args.get("catalog", "si")
    if catalog not in ("si", "ai", "ik"):
        catalog = "si"
    catalog_table = {"ai": "ai", "ik": "ik"}.get(catalog)
    is_ai, is_ik = catalog == "ai", catalog == "ik"
    catalog_filter = (f"{catalog_table}.course_id IS NOT NULL" if catalog_table else
                      "COALESCE(ai.in_existing_catalog, 1) = 1 AND COALESCE(ik.in_existing_catalog, 1) = 1")
    semester_column = f"{catalog_table}.semester" if catalog_table else "c.semester"
    if q:
        rows = db.execute(SEL + f"WHERE {catalog_filter} AND c.name LIKE ? ORDER BY {semester_column}, c.name",
                          (g.user["id"], f"%{q}%")).fetchall()
    else:
        order_column = f"{catalog_table}.position" if catalog_table else "c.id"
        rows = db.execute(SEL + f"WHERE {catalog_filter} AND {semester_column}=? ORDER BY {order_column}",
                          (g.user["id"], sem)).fetchall()
    return render_template("courses.html", courses=rows, sem=sem, q=q, is_ai=is_ai, is_ik=is_ik, catalog=catalog)

@bp.route("/courses/<int:cid>")
@login_required
def detail(cid):
    db = get_db()
    c = db.execute(SEL + "WHERE c.id=?", (g.user["id"], cid)).fetchone()
    if not c: abort(404)
    catalog = request.args.get("catalog", "si")
    is_ai = c["ai_semester"] is not None and catalog == "ai"
    is_ik = c["ik_semester"] is not None and catalog == "ik"
    if catalog == "si":
        is_ai = c["ai_semester"] is not None and not c["in_existing_catalog"]
        is_ik = c["ik_semester"] is not None and not c["ik_in_existing_catalog"]
    students = db.execute("""SELECT u.id,u.name,p.program,p.angkatan,p.study_style style FROM study_interests si
        JOIN users u ON u.id=si.user_id JOIN student_profiles p ON p.user_id=u.id
        WHERE si.course_id=? AND p.looking=1 AND u.id!=? ORDER BY u.name""", (cid, g.user["id"])).fetchall()
    return render_template("course_detail.html", c=c, students=students, is_ai=is_ai, is_ik=is_ik, catalog=catalog)

@bp.route("/courses/<int:cid>/toggle", methods=["POST"])
@login_required
def toggle(cid):
    db = get_db()
    c = db.execute("SELECT name FROM courses WHERE id=?", (cid,)).fetchone()
    if not c: abort(404)
    ex = db.execute("SELECT id FROM study_interests WHERE user_id=? AND course_id=?", (g.user["id"], cid)).fetchone()
    if ex:
        db.execute("DELETE FROM study_interests WHERE id=?", (ex["id"],)); flash(f"{c['name']} dihapus dari minat belajar.", "info")
    else:
        db.execute("INSERT INTO study_interests(user_id,course_id) VALUES(?,?)", (g.user["id"], cid))
        flash(f"{c['name']} ditambahkan ke minat belajar.", "success")
    db.commit()
    return redirect(request.referrer or url_for("courses.index"))
