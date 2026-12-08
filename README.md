# StudySync — Find Your Study Partner. Meet. Learn Together.
Aplikasi web (Python Flask + SQLite) untuk membantu mahasiswa Fasilkom UI menemukan teman/kelompok belajar **offline**:
siapa, kapan, dan di mana bertemu. Proyek kelompok DDP 1.

## Fitur
Auth (register/login/logout/edit akun, password hash + Flask session) · Profil · Katalog mata kuliah per semester + pencarian ·
Minat belajar & status Looking/Not Looking · Smart Matching · Jadwal kosong mingguan (kalender, cek tabrakan, edit/hapus) ·
Study Groups (join request, terima/tolak, Open/Full, leave) · Study Locations (cards + denah ilustratif, admin CRUD) ·
Study Session Planner · Notifikasi sederhana.

## Teknologi
Python 3, Flask, SQLite (`sqlite3`), Jinja2, HTML/CSS/JS (custom CSS, font Inter), Werkzeug password hashing.

## Instalasi & menjalankan
```
pip install -r requirements.txt
python app.py          # buka http://127.0.0.1:5000
python test_app.py     # tes otomatis (mereset database!)
```
Database `instance/studysync.db` dibuat & diisi otomatis saat pertama kali dijalankan. Hapus file itu untuk reset.

**Akun demo** (password `password123`): `alya@demo.local`, `bima@demo.local`, ... ; **admin**: `admin@studysync.local`.

## Struktur
```
app.py config.py database.py helpers.py
models/  matching.py (algoritma) group.py (query grup/sesi)
routes/  auth dashboard courses partners groups schedule locations profile
templates/ static/{css,js} instance/studysync.db
```

## Database
`users, student_profiles, courses, ai_curriculum, ik_curriculum, study_interests, availability, study_locations, study_groups, group_members,
join_requests, study_sessions, notifications`. Minat belajar (`study_interests`) sengaja dipisah dari mata kuliah yang diambil
(tabel `student_courses` tidak dibuat karena tidak dipakai fitur apa pun). Katalog Sistem Informasi mengelompokkan semester 6 sampai 8. Katalog Kecerdasan Artifisial dan Ilmu Komputer menampilkan delapan semester secara terpisah; keduanya memakai ID mata kuliah yang sama dengan katalog lain untuk entri yang dipakai bersama.

## Algoritma Matching (`models/matching.py`)
`Score = Course*0.40 + Schedule*0.30 + Preference*0.20 + Goal*0.10`
- **Course**: mata kuliah sama ÷ min(jumlah minat A, minat B). Jika 0 → tidak direkomendasikan.
- **Schedule**: total irisan jadwal kosong (hari sama, ≥30 menit) ÷ 180 menit, maks 1.
- **Preference / Goal**: 1 jika sama, 0 jika beda.
Hasil diurutkan skor tertinggi; alasan kecocokan dibuat dari data nyata. Bobot ada di `config.py`.

## Catatan & batasan
- Direktori berisi lokasi belajar Fasilkom UI. Lokasi demo yang masih dipakai grup atau sesi tampil dengan label "Data contoh" di Cards. Tab Denah mengelompokkan lokasi berdasarkan gedung dan menampilkan informasi lantai. Posisi ilustratif yang diatur admin tampil di panel tersendiri.
- Tidak ada ketersediaan ruangan real-time maupun booking ruangan.
- Avatar berupa inisial (tanpa upload foto). Katalog mata kuliah diedit lewat database. Belum ada proteksi CSRF (cukup untuk simulasi lokal).
