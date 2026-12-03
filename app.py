"""
app.py – Entry point aplikasi TaskFlow.
Menginisialisasi Flask, mendaftarkan blueprint, dan memuat data awal.
"""

import os
from flask import Flask, redirect, url_for

# Inisialisasi aplikasi Flask
app = Flask(__name__)

# Secret key untuk session (di production, gunakan environment variable)
app.secret_key = os.environ.get('SECRET_KEY', 'taskflow-secret-key-2024-ganti-di-production')

# Konfigurasi session
app.config['SESSION_TYPE'] = 'filesystem'
app.config['PERMANENT_SESSION_LIFETIME'] = 86400  # 1 hari


# ==========================================================
# Daftarkan Blueprint (Modular Routes)
# ==========================================================
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.tasks import tasks_bp
from routes.categories import categories_bp
from routes.profile import profile_bp
from routes.team import team_bp

app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(tasks_bp)
app.register_blueprint(categories_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(team_bp)


# ==========================================================
# Route default: redirect ke dashboard
# ==========================================================
@app.route('/')
def index():
    return redirect(url_for('dashboard.dashboard'))


# ==========================================================
# Inisialisasi Data Awal (Seed Data)
# ==========================================================
def init_seed_data():
    """
    Membuat data awal untuk demonstrasi jika file JSON masih kosong.
    Data ini mencakup 1 akun demo, 3 kategori, dan 5 tugas contoh.
    """
    from helpers.json_storage import read_json, write_json, generate_id
    from werkzeug.security import generate_password_hash
    from datetime import datetime, timedelta

    # --- Seed Users ---
    users = read_json('users.json')
    if not users:
        users = [
            {
                "id": "user001",
                "nama": "Admin TaskFlow",
                "email": "admin@taskflow.com",
                "password": generate_password_hash("admin123"),
                "role": "admin",
                "created_at": "2026-11-01 08:00:00"
            },
            {
                "id": "user002",
                "nama": "Budi Santoso",
                "email": "budi@email.com",
                "password": generate_password_hash("budi123"),
                "role": "mahasiswa",
                "created_at": "2026-11-02 09:00:00"
            }
        ]
        write_json('users.json', users)
        print("[TaskFlow] Data pengguna awal berhasil dibuat.")

    # --- Seed Categories ---
    categories = read_json('categories.json')
    if not categories:
        categories = [
            {
                "id": "cat001",
                "user_id": "user001",
                "nama_kategori": "Pemrograman Web",
                "deskripsi": "Mata kuliah pemrograman web menggunakan HTML, CSS, JavaScript, dan framework modern",
                "created_at": "2026-11-01 08:00:00"
            },
            {
                "id": "cat002",
                "user_id": "user001",
                "nama_kategori": "Basis Data",
                "deskripsi": "Mata kuliah pengelolaan dan perancangan database relasional",
                "created_at": "2026-11-01 08:00:00"
            },
            {
                "id": "cat003",
                "user_id": "user001",
                "nama_kategori": "Algoritma & Struktur Data",
                "deskripsi": "Mata kuliah dasar-dasar algoritma dan struktur data dalam pemrograman",
                "created_at": "2026-11-01 08:00:00"
            },
            {
                "id": "cat004",
                "user_id": "user001",
                "nama_kategori": "Jaringan Komputer",
                "deskripsi": "Mata kuliah konsep jaringan komputer dan protokol komunikasi",
                "created_at": "2026-11-01 08:00:00"
            }
        ]
        write_json('categories.json', categories)
        print("[TaskFlow] Data kategori awal berhasil dibuat.")

    # --- Seed Tasks ---
    tasks = read_json('tasks.json')
    if not tasks:
        today = datetime.now()
        tasks = [
            {
                "id": "task001",
                "user_id": "user001",
                "category_id": "cat001",
                "judul": "Membuat Aplikasi Web Flask",
                "deskripsi": "Membuat aplikasi web task management menggunakan Python Flask dengan fitur CRUD lengkap, autentikasi pengguna, dan penyimpanan data JSON.",
                "deadline": (today + timedelta(days=4)).strftime('%Y-%m-%d'),
                "status": "proses",
                "prioritas": "tinggi",
                "created_at": "2026-11-10 10:00:00"
            },
            {
                "id": "task002",
                "user_id": "user001",
                "category_id": "cat002",
                "judul": "Laporan Praktikum Basis Data",
                "deskripsi": "Membuat laporan hasil praktikum perancangan ERD dan implementasi database menggunakan MySQL. Mencakup normalisasi tabel hingga 3NF.",
                "deadline": (today + timedelta(days=9)).strftime('%Y-%m-%d'),
                "status": "belum",
                "prioritas": "sedang",
                "created_at": "2026-11-11 09:00:00"
            },
            {
                "id": "task003",
                "user_id": "user001",
                "category_id": "cat003",
                "judul": "Implementasi Algoritma Sorting",
                "deskripsi": "Mengimplementasikan dan membandingkan performa algoritma Bubble Sort, Quick Sort, dan Merge Sort dalam Python. Analisis kompleksitas waktu dan ruang.",
                "deadline": (today + timedelta(days=14)).strftime('%Y-%m-%d'),
                "status": "belum",
                "prioritas": "rendah",
                "created_at": "2026-11-12 11:00:00"
            },
            {
                "id": "task004",
                "user_id": "user001",
                "category_id": "cat001",
                "judul": "Desain UI/UX Dashboard",
                "deskripsi": "Membuat desain mockup dashboard aplikasi menggunakan Figma. Mencakup wireframe, prototype, dan panduan gaya visual.",
                "deadline": (today - timedelta(days=5)).strftime('%Y-%m-%d'),
                "status": "selesai",
                "prioritas": "tinggi",
                "created_at": "2026-11-05 08:00:00"
            },
            {
                "id": "task005",
                "user_id": "user001",
                "category_id": "cat004",
                "judul": "Konfigurasi Jaringan LAN",
                "deskripsi": "Melakukan konfigurasi jaringan LAN di laboratorium komputer menggunakan Cisco Packet Tracer. Mencakup pengaturan IP, routing, dan firewall.",
                "deadline": (today - timedelta(days=1)).strftime('%Y-%m-%d'),
                "status": "selesai",
                "prioritas": "sedang",
                "created_at": "2026-11-08 14:00:00"
            },
            {
                "id": "task006",
                "user_id": "user001",
                "category_id": "cat002",
                "judul": "Query Optimisasi Database",
                "deskripsi": "Mengoptimasi query SQL yang lambat menggunakan indexing, explain plan, dan teknik optimisasi lainnya.",
                "deadline": (today + timedelta(days=2)).strftime('%Y-%m-%d'),
                "status": "proses",
                "prioritas": "tinggi",
                "created_at": "2026-11-14 10:00:00"
            }
        ]
        write_json('tasks.json', tasks)
        print("[TaskFlow] Data tugas awal berhasil dibuat.")


# ==========================================================
# Jalankan Aplikasi
# ==========================================================
if __name__ == '__main__':
    # Inisialisasi data awal sebelum server berjalan
    init_seed_data()

    print("=" * 50)
    print("  TaskFlow – Task Management System")
    print("  Server berjalan di: http://localhost:5000")
    print("  Akun demo: admin@taskflow.com / admin123")
    print("=" * 50)

    app.run(debug=True, host='0.0.0.0', port=5000)