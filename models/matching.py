"""Algoritma Smart Matching (scoring sederhana berbasis data DB).

Compatibility = Course*0.40 + Schedule*0.30 + Preference*0.20 + Goal*0.10
- Course   : mata kuliah sama / min(jumlah minat A, jumlah minat B)  (syarat wajib >= 1)
- Schedule : total menit irisan jadwal kosong (hari sama) / 180 menit, maks 1
- Pref     : 1 jika preferensi belajar sama, selain itu 0
- Goal     : 1 jika target belajar sama, selain itu 0
"""
from config import (DAYS, W_COURSE, W_SCHEDULE, W_PREF, W_GOAL,
                    SCHEDULE_FULL_MINUTES, MIN_OVERLAP_MINUTES)

def to_min(t):
    h, m = t.split(":")
    return int(h) * 60 + int(m)

def to_str(m):
    return f"{m // 60:02d}:{m % 60:02d}"

def overlaps(a_slots, b_slots):
    """Irisan jadwal kosong dua mahasiswa (hari sama & waktu beririsan)."""
    res = []
    for a in a_slots:
        for b in b_slots:
            if a["day"] != b["day"]:
                continue
            s = max(to_min(a["start"]), to_min(b["start"]))
            e = min(to_min(a["end"]), to_min(b["end"]))
            if e - s >= MIN_OVERLAP_MINUTES:
                res.append({"day": a["day"], "start": to_str(s), "end": to_str(e), "minutes": e - s})
    return sorted(res, key=lambda x: (x["day"], x["start"]))

def slots_collide(slots, day, start, end, ignore_id=None):
    """True jika (day,start,end) bertabrakan dengan salah satu slot milik user."""
    for s in slots:
        if s["id"] == ignore_id or s["day"] != day:
            continue
        if to_min(start) < to_min(s["end"]) and to_min(s["start"]) < to_min(end):
            return True
    return False

def _interests(db, uid=None):
    sql = "SELECT si.user_id uid,c.id,c.name,c.semester FROM study_interests si JOIN courses c ON c.id=si.course_id"
    rows = db.execute(sql + (" WHERE si.user_id=?" if uid else ""), (uid,) if uid else ()).fetchall()
    m = {}
    for r in rows:
        m.setdefault(r["uid"], {})[r["id"]] = {"id": r["id"], "name": r["name"], "semester": r["semester"]}
    return m

def _slots(db, uid=None):
    sql = "SELECT id,user_id uid,day,start_time start,end_time end FROM availability"
    rows = db.execute(sql + (" WHERE user_id=?" if uid else ""), (uid,) if uid else ()).fetchall()
    m = {}
    for r in rows:
        m.setdefault(r["uid"], []).append(dict(id=r["id"], day=r["day"], start=r["start"], end=r["end"]))
    return m

def pack(db, uid):
    p = db.execute("SELECT study_style, study_goal FROM student_profiles WHERE user_id=?", (uid,)).fetchone()
    return {"interests": _interests(db, uid).get(uid, {}), "slots": _slots(db, uid).get(uid, []),
            "style": p["study_style"] if p else "", "goal": p["study_goal"] if p else ""}

def compute_match(me, other):
    shared = [me["interests"][i] for i in me["interests"] if i in other["interests"]]
    if not shared:                      # syarat utama
        return None
    course = len(shared) / min(len(me["interests"]), len(other["interests"]))
    ov = overlaps(me["slots"], other["slots"])
    total = sum(o["minutes"] for o in ov)
    sched = min(total / SCHEDULE_FULL_MINUTES, 1.0)
    pref = 1.0 if me["style"] and me["style"] == other["style"] else 0.0
    goal = 1.0 if me["goal"] and me["goal"] == other["goal"] else 0.0
    score = course * W_COURSE + sched * W_SCHEDULE + pref * W_PREF + goal * W_GOAL
    reasons = ["Sama-sama ingin belajar " + ", ".join(c["name"] for c in shared)]
    if ov:
        days = sorted({o["day"] for o in ov})
        reasons.append(f"Memiliki waktu kosong yang sama pada hari {', '.join(DAYS[d] for d in days)} "
                       f"(total {total / 60:.1f} jam)")
    if pref: reasons.append(f"Preferensi belajar serupa ({me['style']})")
    if goal: reasons.append(f"Target belajar sama ({me['goal']})")
    return {"score": round(score * 100), "shared": shared, "overlaps": ov, "reasons": reasons,
            "breakdown": {"course": round(course*100), "schedule": round(sched*100),
                          "pref": round(pref*100), "goal": round(goal*100)}}

def find_partners(db, uid, course_id=None, semester=None, program=None, angkatan=None, only_schedule=False):
    me = pack(db, uid)
    if not me["interests"]:
        return []
    imap, smap = _interests(db), _slots(db)
    rows = db.execute("""SELECT u.id,u.name,p.program,p.angkatan,p.bio,p.study_style style,p.study_goal goal
                         FROM users u JOIN student_profiles p ON p.user_id=u.id
                         WHERE p.looking=1 AND u.id!=?""", (uid,)).fetchall()
    out = []
    for r in rows:
        other = {"interests": imap.get(r["id"], {}), "slots": smap.get(r["id"], []),
                 "style": r["style"], "goal": r["goal"]}
        m = compute_match(me, other)
        if not m:
            continue
        if course_id and course_id not in {c["id"] for c in m["shared"]}: continue
        if semester and semester not in {c["semester"] for c in m["shared"]}: continue
        if program and r["program"] != program: continue
        if angkatan and r["angkatan"] != angkatan: continue
        if only_schedule and not m["overlaps"]: continue
        d = dict(r); d["m"] = m
        out.append(d)
    return sorted(out, key=lambda x: -x["m"]["score"])
