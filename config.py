"""Konfigurasi & konstanta StudySync."""
import os

SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-ganti-di-produksi")
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

PROGRAMS = ["Sistem Informasi", "Ilmu Komputer", "Kecerdasan Artifisial"]
STUDY_STYLES = ["Diskusi aktif", "Tenang & fokus", "Latihan soal", "Santai"]
STUDY_GOALS = ["Memahami konsep", "Persiapan ujian", "Mengerjakan tugas", "Mengulang materi"]
DAYS = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

# Bobot algoritma matching (total = 1.0)
W_COURSE, W_SCHEDULE, W_PREF, W_GOAL = 0.40, 0.30, 0.20, 0.10
SCHEDULE_FULL_MINUTES = 180   # irisan jadwal >= 3 jam dianggap skor jadwal penuh
MIN_OVERLAP_MINUTES = 30      # irisan < 30 menit diabaikan
