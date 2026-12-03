"""Query kelompok belajar & sesi."""
from datetime import date

GROUP_SQL = """SELECT g.*, c.name course_name, c.semester, l.name loc_name, u.name owner_name,
  (SELECT COUNT(*) FROM group_members WHERE group_id=g.id) n
  FROM study_groups g JOIN courses c ON c.id=g.course_id JOIN users u ON u.id=g.owner_id
  LEFT JOIN study_locations l ON l.id=g.location_id """

def decorate(rows):
    out = []
    for r in rows:
        d = dict(r); d["status"] = "Full" if d["n"] >= d["max_members"] else "Open"; out.append(d)
    return out

def get_group(db, gid):
    r = db.execute(GROUP_SQL + "WHERE g.id=?", (gid,)).fetchone()
    return decorate([r])[0] if r else None

def list_groups(db, where="", args=()):
    return decorate(db.execute(GROUP_SQL + where + " ORDER BY g.created_at DESC, g.id DESC", args).fetchall())

def upcoming_sessions(db, uid=None, gid=None):
    sql = """SELECT s.*, g.name group_name, c.name course_name, l.name loc_name
             FROM study_sessions s JOIN study_groups g ON g.id=s.group_id
             JOIN courses c ON c.id=g.course_id JOIN study_locations l ON l.id=s.location_id
             WHERE s.date>=? """
    args = [date.today().isoformat()]
    if gid: sql += "AND s.group_id=? "; args.append(gid)
    if uid: sql += "AND s.group_id IN (SELECT group_id FROM group_members WHERE user_id=?) "; args.append(uid)
    return db.execute(sql + "ORDER BY s.date, s.start_time", args).fetchall()
