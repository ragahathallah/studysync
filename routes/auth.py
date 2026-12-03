from flask import Blueprint, render_template, request, redirect, url_for, flash, session, g
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db
from config import PROGRAMS
from helpers import valid_angkatan

bp = Blueprint("auth", __name__)

@bp.route("/register", methods=["GET", "POST"])
def register():
    if g.user: return redirect(url_for("dashboard.index"))
    if request.method == "POST":
        f = request.form
        name, email, pw = f.get("name", "").strip(), f.get("email", "").strip().lower(), f.get("password", "")
        program, ang = f.get("program"), valid_angkatan(f.get("angkatan"))
        db, errs = get_db(), []
        if len(name) < 2: errs.append("Nama minimal 2 karakter.")
        if "@" not in email or "." not in email: errs.append("Email tidak valid.")
        if len(pw) < 6: errs.append("Password minimal 6 karakter.")
        if program not in PROGRAMS: errs.append("Pilih program studi.")
        if ang is None: errs.append("Angkatan tidak valid.")
        if not errs and db.execute("SELECT 1 FROM users WHERE email=?", (email,)).fetchone():
            errs.append("Email sudah terdaftar.")
        if errs:
            for e in errs: flash(e, "danger")
            return render_template("auth/register.html", f=f)
        uid = db.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",
                         (name, email, generate_password_hash(pw))).lastrowid
        db.execute("INSERT INTO student_profiles(user_id,program,angkatan) VALUES(?,?,?)", (uid, program, ang))
        db.commit()
        session.clear(); session["user_id"] = uid
        flash("Akun berhasil dibuat! Lengkapi profilmu dulu ya.", "success")
        return redirect(url_for("profile.edit"))
    return render_template("auth/register.html", f={})

@bp.route("/login", methods=["GET", "POST"])
def login():
    if g.user: return redirect(url_for("dashboard.index"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        u = get_db().execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if u and check_password_hash(u["password_hash"], request.form.get("password", "")):
            session.clear(); session["user_id"] = u["id"]
            flash(f"Selamat datang kembali, {u['name']}!", "success")
            return redirect(url_for("dashboard.index"))
        flash("Email atau password salah.", "danger")
    return render_template("auth/login.html")

@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Kamu sudah logout.", "info")
    return redirect(url_for("dashboard.landing"))
