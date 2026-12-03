"""Tes cepat end-to-end: python test_app.py"""
import os, tempfile
if os.path.exists("instance/studysync.db"): os.remove("instance/studysync.db")
import app as appmod
a = appmod.app; a.config["TESTING"] = True
c = a.test_client()
def ok(r, code=200, text=None):
    assert r.status_code == code, (r.request.path, r.status_code, r.data[:300])
    if text: assert text in r.get_data(as_text=True), (r.request.path, text)
    return r
ok(c.get("/"), text="Find Your Study Partner")
ok(c.get("/dashboard"), 302)
ok(c.post("/login", data={"email": "alya@demo.local", "password": "salah"}), text="salah")
ok(c.post("/login", data={"email": "alya@demo.local", "password": "password123"}), 302)
for p in ["/dashboard", "/partners", "/courses", "/courses?semester=3", "/courses?q=kalkulus", "/courses/2", "/groups",
          "/groups/new", "/groups/1", "/schedule", "/locations", "/profile/2", "/profile/3", "/profile/edit"]:
    ok(c.get(p))
r = ok(c.get("/partners"), text="Match"); assert "Kalkulus 1" in r.get_data(as_text=True)
# matching: Bima (Kalkulus+jadwal Rabu) harus lebih tinggi dari Eka
from models.matching import find_partners
from database import get_db
with a.app_context():
    res = find_partners(get_db(), 2)
    print([(p["name"], p["m"]["score"]) for p in res])
    assert [p["m"]["score"] for p in res]==sorted([p["m"]["score"] for p in res],reverse=True)
    assert res[0]["m"]["score"]>res[-1]["m"]["score"]
    assert "Gita Anjani" not in [p["name"] for p in res]  # not looking
# jadwal: tabrakan ditolak
ok(c.post("/schedule", data={"day": 2, "start": "14:00", "end": "15:00"}, follow_redirects=True), text="bertabrakan")
ok(c.post("/schedule", data={"day": 5, "start": "10:00", "end": "12:00"}, follow_redirects=True), text="ditambahkan")
# grup: Alya request join DDP1 group (owner Dimas) -> pending, tidak bisa dobel
ok(c.post("/groups/2/join", follow_redirects=True), text="terkirim")
ok(c.post("/groups/2/join", follow_redirects=True), text="menunggu")
ok(c.post("/groups/3/join", follow_redirects=True), text="penuh")
ok(c.post("/groups/1/leave"), 302)
ok(c.post("/groups/3/sessions", data={"date": "2030-01-01", "start": "10:00", "end": "11:00", "location_id": 1}), 403)
ok(c.post("/locations/new", data={"name": "x"}), 403)
# Dimas terima
d = a.test_client(); d.post("/login", data={"email": "dimas@demo.local", "password": "password123"})
ok(d.get("/groups/2"), text="Terima")
ok(d.post("/groups/2/request/1/accept", follow_redirects=True), text="diterima")
ok(d.post("/groups/2/sessions", data={"date": "2030-01-01", "start": "10:00", "end": "11:00", "location_id": 1}, follow_redirects=True), text="dibuat")
ok(d.get("/dashboard"), text="Upcoming")
ok(c.get("/groups/2"), text="Leave Group")
# register baru + grup + admin
n = a.test_client()
ok(n.post("/register", data={"name": "Tes User", "email": "t@t.com", "password": "abcdef", "program": "Ilmu Komputer", "angkatan": 2025}), 302)
ok(n.post("/courses/2/toggle", follow_redirects=True), text="ditambahkan")
ok(n.post("/groups/new", data={"name": "Grup Tes", "course_id": 2, "max_members": 3, "goal": "Persiapan ujian"}, follow_redirects=True), text="Grup Tes")
ad = a.test_client(); ad.post("/login", data={"email": "admin@studysync.local", "password": "password123"})
ok(ad.get("/locations/new")); ok(ad.get("/locations/1/edit"))
ok(ad.post("/locations/1/edit", data={"name": "Ruang X", "is_sample": "1"}, follow_redirects=True), text="Ruang X")
ok(c.get("/profile/9999"), 404)
print("SEMUA TES LULUS")
