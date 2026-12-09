"""Koneksi SQLite, skema, dan data awal (seed)."""
import sqlite3
from datetime import date, timedelta
from flask import g, current_app
from werkzeug.security import generate_password_hash
from curriculum_ai import AI_COURSES, SHARED_SEMESTERS as AI_SHARED_SEMESTERS
from curriculum_ik import IK_COURSES, SHARED_SEMESTERS as IK_SHARED_SEMESTERS

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
  id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL, is_admin INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS student_profiles(
  user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  program TEXT NOT NULL, angkatan INTEGER NOT NULL, bio TEXT DEFAULT '',
  study_style TEXT DEFAULT '', study_goal TEXT DEFAULT '', looking INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS courses(
  id INTEGER PRIMARY KEY AUTOINCREMENT, semester INTEGER NOT NULL, name TEXT NOT NULL,
  sks INTEGER NOT NULL, category TEXT NOT NULL DEFAULT 'wajib', UNIQUE(semester, name));
CREATE TABLE IF NOT EXISTS ai_curriculum(
  course_id INTEGER PRIMARY KEY REFERENCES courses(id) ON DELETE CASCADE,
  semester INTEGER NOT NULL CHECK(semester BETWEEN 1 AND 8), sks INTEGER,
  in_existing_catalog INTEGER NOT NULL CHECK(in_existing_catalog IN (0,1)),
  position INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS ik_curriculum(
  course_id INTEGER PRIMARY KEY REFERENCES courses(id) ON DELETE CASCADE,
  semester INTEGER NOT NULL CHECK(semester BETWEEN 1 AND 8), sks INTEGER,
  in_existing_catalog INTEGER NOT NULL CHECK(in_existing_catalog IN (0,1)),
  position INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS study_interests(
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(user_id, course_id));
CREATE TABLE IF NOT EXISTS availability(
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  day INTEGER NOT NULL CHECK(day BETWEEN 0 AND 6), start_time TEXT NOT NULL, end_time TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS study_locations(
  id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, building TEXT DEFAULT '', floor TEXT DEFAULT '',
  description TEXT DEFAULT '', place_type TEXT DEFAULT '', facilities TEXT DEFAULT '', capacity INTEGER,
  operational_info TEXT DEFAULT '', map_x REAL DEFAULT 50, map_y REAL DEFAULT 50, is_sample INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS study_groups(
  id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, course_id INTEGER NOT NULL REFERENCES courses(id),
  description TEXT DEFAULT '', goal TEXT DEFAULT '', max_members INTEGER NOT NULL DEFAULT 5,
  owner_id INTEGER NOT NULL REFERENCES users(id), schedule_text TEXT DEFAULT '',
  location_id INTEGER REFERENCES study_locations(id), created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS group_members(
  id INTEGER PRIMARY KEY AUTOINCREMENT, group_id INTEGER NOT NULL REFERENCES study_groups(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  joined_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(group_id, user_id));
CREATE TABLE IF NOT EXISTS join_requests(
  id INTEGER PRIMARY KEY AUTOINCREMENT, group_id INTEGER NOT NULL REFERENCES study_groups(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  status TEXT NOT NULL DEFAULT 'pending', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(group_id, user_id));
CREATE TABLE IF NOT EXISTS study_sessions(
  id INTEGER PRIMARY KEY AUTOINCREMENT, group_id INTEGER NOT NULL REFERENCES study_groups(id) ON DELETE CASCADE,
  date TEXT NOT NULL, start_time TEXT NOT NULL, end_time TEXT NOT NULL,
  location_id INTEGER NOT NULL REFERENCES study_locations(id), description TEXT DEFAULT '',
  created_by INTEGER NOT NULL REFERENCES users(id));
CREATE TABLE IF NOT EXISTS notifications(
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  message TEXT NOT NULL, link TEXT DEFAULT '', is_read INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
"""

# Katalog sesuai daftar dari brief (tidak ada tambahan). Semester 6 = grup "6-8".
COURSES = {
 1: [("MPK Agama",2),("Kalkulus 1",3),("MPK Bahasa Inggris",2),("Matematika Diskret 1",3),
     ("Dasar-Dasar Pemrograman 1",4),("Manajemen Bisnis",3),("Komunikasi Bisnis dan Teknis",3)],
 2: [("MPKT",5),("Dasar-Dasar Pemrograman 2",4),("Matematika Diskret 2",3),
     ("Prinsip-Prinsip Sistem Informasi",3),("Dasar-Dasar Arsitektur Komputer",3)],
 3: [("Pemrograman Berbasis Platform",4),("Struktur Data & Algoritma",4),
     ("Metodologi Penelitian & Penulisan Ilmiah",3),("Sistem Operasi untuk Sistem Informasi",3),("Aljabar Linier",3)],
 4: [("Statistika & Probabilitas",3),("Sistem Interaksi",3),("Basis Data",3),
     ("Sistem Informasi Perusahaan dan Akuntansi",4),("Manajemen Proyek Teknologi Informasi",4),
     ("Arsitektur dan Pemrograman Aplikasi Perusahaan",3)],
 5: [("Kecerdasan Artifisial & Sains Data Dasar",4),("Jaringan Komunikasi Data",3),("Statistika Terapan",3),
     ("Analisis dan Perancangan Sistem Informasi",3),("Manajemen Sistem Informasi",3)],
 6: [("Proyek Pengembangan Sistem Informasi",6),("Komputer & Masyarakat",3),
     ("Pilihan Bidang Minat",24),("Pilihan Bebas",20)],
}
PILIHAN = {"Pilihan Bidang Minat", "Pilihan Bebas"}

STUDY_LOCATIONS = (
    ("Perpustakaan Fasilkom UI", "Gedung B", "1", "Perpustakaan",
     "Ruang baca utama di perpustakaan Fasilkom UI, Kampus Depok.",
     "Ruang baca dan koleksi buku", "Senin sampai Jumat, 08.00–17.00"),
    ("Perpustakaan Fasilkom UI (Mezzanine)", "Gedung B", "Mezzanine", "Area baca",
     "Area baca di mezzanine perpustakaan Fasilkom UI, Kampus Depok.",
     "Ruang baca tambahan dan ruang tenang", "Senin sampai Jumat, 08.00–17.00"),
    ("Meja Wibu", "Gedung Lama", "", "Area meja",
     "Area meja di kompleks Gedung Lama Fasilkom UI, Kampus Depok.", "", ""),
)

STUDENT_LOUNGES = (
    ("Student Lounge Lantai 1", "Fasilkom UI Gedung Baru", "1", "Student Lounge",
     "Area belajar dan kolaborasi mahasiswa di lantai 1 Gedung Baru.", "", ""),
    ("Student Lounge Lantai 5", "Fasilkom UI Gedung Baru", "5", "Student Lounge",
     "Area belajar dan kolaborasi mahasiswa di lantai 5 Gedung Baru.", "", ""),
)

# Bio akun demo (unik per akun). Kunci = email.
OLD_DEFAULT_BIO = "(Data contoh) Mahasiswa demo StudySync."
DEMO_BIOS = {
 "admin@studysync.local": "Pengelola StudySync, jadi sering ngurusin data lokasi belajar. Kalau lagi senggang biasanya ikut latihan Kalkulus sambil ngoding kecil-kecilan.",
 "alya@demo.local": "Maba SI yang masih adaptasi sama ritme kuliah. Paling nyaman belajar kalau bisa saling jelasin ke teman, apalagi pas mau UTS.",
 "bima@demo.local": "Suka ngerjain latihan soal sampai ketemu polanya, terutama Kalkulus sama Diskret. Kalau ada yang mau tukar soal, kabarin aja.",
 "citra@demo.local": "Lebih produktif di tempat yang tenang, headset on, ngoding sampai tugas kelar. Lagi suka banget sama SDA walau sering bikin pusing.",
 "dimas@demo.local": "Senang ngulik kenapa sebuah kode bisa jalan, bukan cuma hafal caranya. Boleh banget diajak diskusi DDP atau SDA sambil ngopi.",
 "eka@demo.local": "Belajarnya santai aja, yang penting materinya keulang pelan-pelan. Masih suka bingung sama Aljabar Linier, jadi cari teman yang sabar.",
 "farhan@demo.local": "Udah beberapa kali kena asam garam SDA, jadi bisa bagi tips yang pernah kepake. Lagi nyiapin diri buat Basis Data juga.",
 "gita@demo.local": "Lagi fokus beresin tugas Basis Data sendiri dulu, jadi belum cari partner. Nanti kalau udah longgar aku kabarin lewat sini ya.",
}

# Deskripsi dan lokasi grup demo. Kunci = nama grup.
OLD_DEFAULT_GROUP_DESC = "(Data contoh) Grup belajar demo."
DEMO_GROUP_DESCRIPTIONS = {
 "Kalkulus 1 Squad": "Bahas latihan soal limit, turunan, sampai integral bareng buat persiapan kuis dan ujian. Santai aja, yang penting sama-sama paham alur ngerjainnya.",
 "DDP 1 Latihan Soal": "Tempat diskusi logika Python, bedah soal lab, sama ngulik bareng biar makin kebayang alur kodenya dari nol. Bebas tanya kalau masih bingung dasar-dasarnya.",
 "SDA Grind": "Ngulik bareng konsep struktur data dan algoritma dari dasar sampai latihan soal coding. Cocok buat yang mau diskusi efisiensi solusi dan tukar pikiran.",
}
DEMO_GROUP_LOCATIONS = {
 "Kalkulus 1 Squad": "Perpustakaan Fasilkom UI",
 "DDP 1 Latihan Soal": "Student Lounge Lantai 1",
 "SDA Grind": "Student Lounge Lantai 5",
}

def refresh_demo_bios(db):
    """Ganti bio default lama pada akun demo. Bio yang sudah diedit user tidak diubah."""
    for email, bio in DEMO_BIOS.items():
        db.execute("""UPDATE student_profiles SET bio=? WHERE bio=? AND
                      user_id=(SELECT id FROM users WHERE email=?)""", (bio, OLD_DEFAULT_BIO, email))

def _demo_group_location_map(db):
    rows = db.execute("SELECT id, name FROM study_locations WHERE is_archived = 0 ORDER BY id").fetchall()
    by_name = {r[1]: r[0] for r in rows}
    fallback = rows[0][0] if rows else None
    return {grp: by_name.get(loc, fallback) for grp, loc in DEMO_GROUP_LOCATIONS.items()}

def refresh_demo_groups(db):
    """Perbarui deskripsi & lokasi default pada grup demo tanpa menimpa editan user."""
    loc_map = _demo_group_location_map(db)
    default_loc = loc_map.get("Kalkulus 1 Squad")
    for name, desc in DEMO_GROUP_DESCRIPTIONS.items():
        db.execute("UPDATE study_groups SET description=? WHERE name=? AND description=?",
                   (desc, name, OLD_DEFAULT_GROUP_DESC))
        target_loc = loc_map.get(name)
        if target_loc is not None and target_loc != default_loc:
            db.execute("""UPDATE study_groups SET location_id=?
                          WHERE name=? AND (location_id IS NULL OR location_id=?)""",
                       (target_loc, name, default_loc))

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys=ON")
    return g.db

def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def course_options(db):
    return db.execute("""SELECT c.id, c.name, c.semester,
                         (COALESCE(ai.in_existing_catalog, 1) = 0 OR COALESCE(ik.in_existing_catalog, 1) = 0) AS ai_only
                         FROM courses c LEFT JOIN ai_curriculum ai ON ai.course_id = c.id
                         LEFT JOIN ik_curriculum ik ON ik.course_id = c.id
                         ORDER BY c.semester, c.id""").fetchall()

def init_db(app):
    with app.app_context():
        db = get_db()
        db.executescript(SCHEMA)
        db.execute("BEGIN IMMEDIATE")
        seed(db)
        db.commit()

def seed(db):
    if db.execute("SELECT COUNT(*) FROM courses").fetchone()[0] == 0:
        for sem, items in COURSES.items():
            for name, sks in items:
                db.execute("INSERT INTO courses(semester,name,sks,category) VALUES(?,?,?,?)",
                           (sem, name, sks, "pilihan" if name in PILIHAN else "wajib"))
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if version == 0:
        migrate_study_locations(db)
    if version < 4:
        revise_study_locations(db)
    if db.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        seed_demo(db)
    if version < 2:
        seed_ai_curriculum(db)
    if version < 3:
        seed_ik_curriculum(db)
    if version < 4:
        db.execute("PRAGMA user_version = 4")
    refresh_demo_bios(db)   # migrasi bio untuk database lama
    refresh_demo_groups(db) # migrasi deskripsi & lokasi grup untuk database lama

def seed_ai_curriculum(db):
    for semester, courses in AI_COURSES.items():
        for position, (name, sks) in enumerate(courses):
            existing_semester = AI_SHARED_SEMESTERS.get(name, semester)
            existing = db.execute("SELECT id FROM courses WHERE semester=? AND name=?",
                                  (existing_semester, name)).fetchone()
            if existing is None and existing_semester != semester:
                existing = db.execute("SELECT id FROM courses WHERE semester=? AND name=?",
                                      (semester, name)).fetchone()
            if existing is None:
                # The legacy table requires an integer. The AI curriculum stores unknown SKS as NULL.
                course_id = db.execute("INSERT INTO courses(semester,name,sks) VALUES(?,?,?)",
                                       (semester, name, sks or 0)).lastrowid
            else:
                course_id = existing[0]
            db.execute("""INSERT INTO ai_curriculum(course_id,semester,sks,in_existing_catalog,position)
                          VALUES(?,?,?,?,?)""", (course_id, semester, sks, int(existing is not None), position))

def seed_ik_curriculum(db):
    for semester, courses in IK_COURSES.items():
        for position, (name, sks) in enumerate(courses):
            existing_semester = IK_SHARED_SEMESTERS.get(name, semester)
            existing = db.execute("SELECT id FROM courses WHERE semester=? AND name=?",
                                  (existing_semester, name)).fetchone()
            if existing is None and existing_semester != semester:
                existing = db.execute("SELECT id FROM courses WHERE semester=? AND name=?",
                                      (semester, name)).fetchone()
            if existing is None:
                course_id = db.execute("INSERT INTO courses(semester,name,sks) VALUES(?,?,?)",
                                       (semester, name, sks or 0)).lastrowid
            else:
                course_id = existing[0]
            db.execute("""INSERT OR REPLACE INTO ik_curriculum(course_id,semester,sks,in_existing_catalog,position)
                          VALUES(?,?,?,?,?)""", (course_id, semester, sks, int(existing is not None), position))

def insert_study_locations(db, locations):
    for location in locations:
        db.execute("""INSERT INTO study_locations(name, building, floor, place_type, description,
                      facilities, operational_info, map_x, map_y)
                      SELECT ?, ?, ?, ?, ?, ?, ?, NULL, NULL
                      WHERE NOT EXISTS (
                        SELECT 1 FROM study_locations WHERE is_sample = 0
                          AND TRIM(name) = ? COLLATE NOCASE AND TRIM(building) = ? COLLATE NOCASE
                          AND TRIM(floor) = ? COLLATE NOCASE)""", location + location[:3])

def migrate_study_locations(db):
    insert_study_locations(db, STUDY_LOCATIONS)
    # Keep demo locations that groups or sessions still reference.
    db.execute("""DELETE FROM study_locations WHERE is_sample = 1
                  AND name IN ('[CONTOH] Lokasi Belajar 1', '[CONTOH] Lokasi Belajar 2', '[CONTOH] Lokasi Belajar 3')
                  AND building = '(belum diisi)' AND floor = '-'
                  AND description = 'DATA CONTOH. Ganti dengan lokasi sebenarnya lewat tombol Edit (admin).'
                  AND NOT EXISTS (SELECT 1 FROM study_groups WHERE location_id = study_locations.id)
                  AND NOT EXISTS (SELECT 1 FROM study_sessions WHERE location_id = study_locations.id)""")

def revise_study_locations(db):
    db.execute("ALTER TABLE study_locations ADD COLUMN is_archived INTEGER NOT NULL DEFAULT 0")
    db.execute("""UPDATE study_locations SET building = 'Fasilkom UI Gedung Lama',
                      description = REPLACE(description, 'Fasilkom UI, Kampus Depok.', 'Fasilkom UI, Gedung B, Kampus Depok.')
                  WHERE name IN ('Perpustakaan Fasilkom UI', 'Perpustakaan Fasilkom UI (Mezzanine)')
                      AND building = 'Gedung B' AND is_sample = 0""")
    insert_study_locations(db, STUDENT_LOUNGES)
    db.execute("""UPDATE study_locations SET is_archived = 1
                  WHERE (is_sample = 1 AND name IN (
                      '[CONTOH] Lokasi Belajar 1', '[CONTOH] Lokasi Belajar 2', '[CONTOH] Lokasi Belajar 3'))
                     OR (name = 'Meja Wibu' AND building IN ('Gedung Lama', 'Fasilkom UI Gedung Lama'))""")
    db.execute("""DELETE FROM study_locations WHERE is_archived = 1
                  AND NOT EXISTS (SELECT 1 FROM study_groups WHERE location_id = study_locations.id)
                  AND NOT EXISTS (SELECT 1 FROM study_sessions WHERE location_id = study_locations.id)""")

def seed_demo(db):
    """Akun demo (password: password123). Semua data bersifat contoh."""
    pw = generate_password_hash("password123", method="pbkdf2:sha256")
    cid = lambda n: db.execute("SELECT id FROM courses WHERE name=?", (n,)).fetchone()[0]
    K, D1, MD, D2, SDA, BD, AL = [cid(n) for n in ["Kalkulus 1", "Dasar-Dasar Pemrograman 1", "Matematika Diskret 1",
        "Dasar-Dasar Pemrograman 2", "Struktur Data & Algoritma", "Basis Data", "Aljabar Linier"]]
    users = [  # nama, email, admin, prodi, angkatan, style, goal, looking, minat, jadwal[(hari,mulai,selesai)]
     ("Admin StudySync","admin@studysync.local",1,"Sistem Informasi",2024,"Diskusi aktif","Memahami konsep",1,[K,D1],[(2,"13:00","16:00")]),
     ("Alya Putri","alya@demo.local",0,"Sistem Informasi",2025,"Diskusi aktif","Persiapan ujian",1,[K,D1],[(2,"13:00","16:00"),(4,"10:00","12:00")]),
     ("Bima Pratama","bima@demo.local",0,"Ilmu Komputer",2025,"Latihan soal","Persiapan ujian",1,[K,MD],[(2,"14:00","17:00"),(0,"09:00","11:00")]),
     ("Citra Lestari","citra@demo.local",0,"Sistem Informasi",2024,"Tenang & fokus","Mengerjakan tugas",1,[D1,D2,SDA],[(4,"09:00","12:00")]),
     ("Dimas Arya","dimas@demo.local",0,"Ilmu Komputer",2024,"Diskusi aktif","Memahami konsep",1,[D1,SDA],[(2,"15:00","18:00"),(3,"13:00","15:00")]),
     ("Eka Wulandari","eka@demo.local",0,"Sistem Informasi",2025,"Santai","Mengulang materi",1,[K,AL],[(1,"10:00","12:00")]),
     ("Farhan Maulana","farhan@demo.local",0,"Ilmu Komputer",2023,"Latihan soal","Persiapan ujian",1,[SDA,BD],[(3,"13:00","16:00")]),
     ("Gita Anjani","gita@demo.local",0,"Sistem Informasi",2024,"Tenang & fokus","Mengerjakan tugas",0,[BD,SDA],[(3,"14:00","16:00")]),
    ]
    ids = []
    for n, e, adm, prodi, ang, st, goal, look, minat, jadwal in users:
        uid = db.execute("INSERT INTO users(name,email,password_hash,is_admin) VALUES(?,?,?,?)", (n, e, pw, adm)).lastrowid
        ids.append(uid)
        db.execute("INSERT INTO student_profiles VALUES(?,?,?,?,?,?,?)",
                   (uid, prodi, ang, DEMO_BIOS.get(e, ""), st, goal, look))
        for c in minat: db.execute("INSERT INTO study_interests(user_id,course_id) VALUES(?,?)", (uid, c))
        for d, s, en in jadwal: db.execute("INSERT INTO availability(user_id,day,start_time,end_time) VALUES(?,?,?,?)", (uid, d, s, en))
    loc_map = _demo_group_location_map(db)
    def grp(name, course, goal, mx, owner, members, sched):
        desc = DEMO_GROUP_DESCRIPTIONS.get(name, OLD_DEFAULT_GROUP_DESC)
        loc = loc_map.get(name)
        gid = db.execute("""INSERT INTO study_groups(name,course_id,description,goal,max_members,owner_id,schedule_text,location_id)
                            VALUES(?,?,?,?,?,?,?,?)""", (name, course, desc, goal, mx, owner, sched, loc)).lastrowid
        for m in members: db.execute("INSERT INTO group_members(group_id,user_id) VALUES(?,?)", (gid, m))
        return gid
    g1 = grp("Kalkulus 1 Squad", K, "Persiapan ujian", 5, ids[1], [ids[1], ids[2]], "Rabu 14:00-16:00")
    grp("DDP 1 Latihan Soal", D1, "Mengerjakan tugas", 4, ids[4], [ids[4]], "Jumat 09:00-11:00")
    grp("SDA Grind", SDA, "Memahami konsep", 2, ids[6], [ids[6], ids[7]], "Kamis 14:00-16:00")
    nxt = (date.today() + timedelta(days=3)).isoformat()
    g1_loc = loc_map.get("Kalkulus 1 Squad")
    if g1_loc is not None:
        db.execute("INSERT INTO study_sessions(group_id,date,start_time,end_time,location_id,description,created_by) VALUES(?,?,?,?,?,?,?)",
                   (g1, nxt, "14:00", "16:00", g1_loc, "(Data contoh) Latihan soal limit & turunan.", ids[1]))