"""Fungsi bantu: login_required, notifikasi, validasi, filter Jinja."""
from functools import wraps
from datetime import date, datetime
from flask import g, redirect, url_for, flash, abort, request

def login_required(view):
    @wraps(view)
    def wrapped(*a, **kw):
        if g.user is None:
            flash("Silakan login terlebih dahulu.", "info")
            return redirect(url_for("auth.login"))
        return view(*a, **kw)
    return wrapped

def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*a, **kw):
        if not g.user["is_admin"]:
            abort(403)
        return view(*a, **kw)
    return wrapped

def notify(db, user_id, message, link=""):
    db.execute("INSERT INTO notifications(user_id,message,link) VALUES(?,?,?)", (user_id, message, link))

def valid_angkatan(v):
    try:
        v = int(v)
    except (TypeError, ValueError):
        return None
    return v if 2000 <= v <= date.today().year + 1 else None

def valid_time(s):
    try:
        datetime.strptime(s or "", "%H:%M")
        return True
    except ValueError:
        return False

BULAN = ["Jan","Feb","Mar","Apr","Mei","Jun","Jul","Agu","Sep","Okt","Nov","Des"]
HARI = ["Sen","Sel","Rab","Kam","Jum","Sab","Min"]
COLORS = ["#4f46e5","#7c3aed","#2563eb","#0891b2","#db2777","#ea580c","#059669","#9333ea"]

def register_filters(app):
    app.jinja_env.filters["initial"] = lambda n: "".join(w[0] for w in (n or "?").split()[:2]).upper()
    app.jinja_env.filters["avatar_color"] = lambda i: COLORS[int(i) % len(COLORS)]
    app.jinja_env.filters["sem"] = lambda s: "6–8" if s == 6 else str(s)
    def datefmt(s):
        d = datetime.strptime(s, "%Y-%m-%d")
        return f"{HARI[d.weekday()]}, {d.day} {BULAN[d.month-1]} {d.year}"
    app.jinja_env.filters["datefmt"] = datefmt
