"""Mata kuliah pada roadmap Prodiska Fasilkom UI."""

# Urutan semester mengikuti roadmap. SKS mengikuti laman resmi Prodiska.
AI_COURSES = {
    1: [("Dasar-Dasar Pemrograman 1", 4), ("Logika dan Struktur Diskret", 4),
        ("Kalkulus Univariat", 4), ("Struktur Linear", 4),
        ("MPK Bahasa Inggris", 2), ("MPK Agama", 2)],
    2: [("Dasar-Dasar Pemrograman 2", 4), ("Desain Produk Kecerdasan Artifisial", 3),
        ("Struktur Data & Algoritma", 4), ("Probabilitas dan Statistika", 3),
        ("MPK Terintegrasi", 6)],
    3: [("Basis Data", 4), ("Pengantar Arsitektur Komputer dan Sistem Operasi", 4),
        ("Representasi Pengetahuan dan Penalaran", 3), ("Kalkulus Multivariat", 3),
        ("Sains Data dan Pemelajaran Mesin", 4)],
    4: [("Rekayasa Data", 4), ("Rekayasa dan Operasi Sistem Kecerdasan Artifisial", 4),
        ("Pencarian dan Optimisasi", 4), ("Pemelajaran Dalam", 4), ("Penglihatan Komputer", 4)],
    5: [("Etika Kecerdasan Artifisial", 3), ("Jaringan Sistem Komputer", 4),
        ("Kecerdasan Artifisial Generatif", 4), ("Metodologi Penelitian & Penulisan Ilmiah", 3),
        ("Pengolahan Bahasa Manusia", 4)],
    6: [("Proyek Pengembangan Produk Kecerdasan Artifisial", 6)],
    7: [("Kerja Praktik", 6), ("Komputer dan Masyarakat", None)],
    8: [("Tugas Akhir Proyek Kelompok", None), ("Tugas Akhir Individu", None)],
}

# Mata kuliah yang sama memakai ID katalog lama meski posisi semesternya berbeda.
SHARED_SEMESTERS = {
    "Struktur Data & Algoritma": 3,
    "Metodologi Penelitian & Penulisan Ilmiah": 3,
}
