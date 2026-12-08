from math import isfinite
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from database import get_db
from helpers import login_required, admin_required

bp = Blueprint("locations", __name__)

@bp.route("/locations")
@login_required
def index():
    locs = get_db().execute("SELECT * FROM study_locations WHERE is_archived = 0 ORDER BY id").fetchall()
    buildings = {}
    for location in locs:
        if not location["is_sample"]:
            building = (location["building"] or "").strip() or "Gedung belum diketahui"
            buildings.setdefault(building, []).append(location)
    return render_template("locations.html", locs=locs, buildings=buildings)

def _form():
    f = request.form
    def coordinate(key, lower, upper):
        value = f.get(key, type=float)
        return min(max(value, lower), upper) if value is not None and isfinite(value) else None
    cap = f.get("capacity", "").strip()
    return (f.get("name", "").strip(), f.get("building", "").strip(), f.get("floor", "").strip(),
            f.get("description", "").strip(), f.get("place_type", "").strip(), f.get("facilities", "").strip(),
            int(cap) if cap.isdigit() else None, f.get("operational_info", "").strip(),
            coordinate("map_x", 3, 97), coordinate("map_y", 5, 95), 1 if f.get("is_sample") else 0)

@bp.route("/locations/new", methods=["GET", "POST"])
@admin_required
def new():
    if request.method == "POST":
        v = _form()
        if not v[0]: flash("Nama lokasi wajib diisi.", "danger"); return render_template("location_form.html", l=request.form)
        db = get_db()
        db.execute("""INSERT INTO study_locations(name,building,floor,description,place_type,facilities,capacity,
                      operational_info,map_x,map_y,is_sample) VALUES(?,?,?,?,?,?,?,?,?,?,?)""", v); db.commit()
        flash("Lokasi ditambahkan.", "success"); return redirect(url_for("locations.index"))
    return render_template("location_form.html", l={})

@bp.route("/locations/<int:lid>/edit", methods=["GET", "POST"])
@admin_required
def edit(lid):
    db = get_db()
    l = db.execute("SELECT * FROM study_locations WHERE id=?", (lid,)).fetchone()
    if not l: abort(404)
    if request.method == "POST":
        v = _form()
        if not v[0]: flash("Nama lokasi wajib diisi.", "danger"); return render_template("location_form.html", l=request.form)
        db.execute("""UPDATE study_locations SET name=?,building=?,floor=?,description=?,place_type=?,facilities=?,
                      capacity=?,operational_info=?,map_x=?,map_y=?,is_sample=? WHERE id=?""", v + (lid,)); db.commit()
        flash("Lokasi diperbarui.", "success"); return redirect(url_for("locations.index"))
    return render_template("location_form.html", l=dict(l), edit=True)

@bp.route("/locations/<int:lid>/delete", methods=["POST"])
@admin_required
def delete(lid):
    db = get_db()
    used = db.execute("SELECT 1 FROM study_sessions WHERE location_id=? UNION SELECT 1 FROM study_groups WHERE location_id=?", (lid, lid)).fetchone()
    if used: flash("Lokasi sedang dipakai grup/sesi, tidak bisa dihapus.", "danger")
    else: db.execute("DELETE FROM study_locations WHERE id=?", (lid,)); db.commit(); flash("Lokasi dihapus.", "info")
    return redirect(url_for("locations.index"))
