"""Mata kuliah pada roadmap Prodiska Fasilkom UI."""

# Urutan semester mengikuti roadmap. SKS mengikuti laman resmi Prodiska.
IK_COURSES = {
    1: [("MPK Agama",2),("Kalkulus 1",3),("MPK Bahasa Inggris",2),("Matematika Diskret 1",3),
        ("Dasar-Dasar Pemrograman 1",4),("Pengantar Sistem Digital", 4)],
    2: [("MPKT",5),("Dasar-Dasar Pemrograman 2",4),("Matematika Diskret 2",3),
        ("Kalkulus 2", 3),("Pengantar Organisasi Komputer", 3)],
    3: [("Sistem Operasi", 3),("Statistika & Probabilitas",3),("Pemrograman Berbasis Platform",4),
        ("Struktur Data & Algoritma",4),("Aljabar Linier",3)],
    4: [("Pengantar Keamanan Perangkat Lunak", 3),("Pemrograman Lanjut", 4),("Teori Bahasa & Automata", 4),
        ("Sistem Interaksi",3),("Basis Data",3)],
    5: [("Jaringan Komputer", 4),("Analisis Numerik", 3),("Rekayasa Perangkat Lunak", 3),
        ("Desain dan Analisis Algoritma", 4),("Kecerdasan Artifisial & Sains Data Dasar",4)],
    6: [("Proyek Perangkat Lunak", 6),("Metodologi Penelitian & Penulisan Ilmiah", 3)],
    7: [("Kerja Praktik", 6), ("Komputer dan Masyarakat", 3)],
    8: [("Tugas Akhir Proyek Kelompok", None), ("Tugas Akhir Individu", None)],
}

# Mata kuliah yang sama memakai ID katalog lama meski posisi semesternya berbeda.
SHARED_SEMESTERS = {
    "Metodologi Penelitian & Penulisan Ilmiah": 3,
    "Statistika & Probabilitas": 4
}
