# TaskFlow – Task Management System

TaskFlow adalah aplikasi web manajemen tugas perkuliahan berbasis mahasiswa yang dirancang untuk membantu mencatat, mengelola, dan memantau tugas-tugas akademik secara terstruktur, modern, dan efisien dengan tema *Dark Lavender Glassmorphism*.

---

## 🚀 Fitur Utama
1. **Autentikasi Pengguna**: Registrasi akun baru, login, logout, dan manajemen sesi yang aman.
2. **Dashboard Interaktif**: Menampilkan statistik total tugas, status pengerjaan (belum, proses, selesai), progress bar persentase, serta daftar deadline terdekat.
3. **Manajemen Tugas (CRUD)**: Menambah, melihat daftar, melihat detail, mengedit, menghapus, serta mengubah status dan tingkat prioritas tugas.
4. **Manajemen Kategori Mata Kuliah (CRUD)**: Mengelompokkan tugas berdasarkan mata kuliah dengan validasi pencegahan hapus jika kategori masih digunakan.
5. **Pencarian & Filter Lanjutan**: Mencari tugas, memfilter berdasarkan kategori/status/prioritas, serta mengurutkan berdasarkan deadline.
6. **Profil Pengguna**: Melihat ringkasan statistik pribadi, memperbarui nama/email, serta mengganti password.

---

## 🛠️ Teknologi yang Digunakan
* **Frontend**: HTML5, CSS3, JavaScript (Vanilla), Bootstrap 5, Bootstrap Icons, Google Fonts (Inter).
* **Backend**: Python Flask (Modular Blueprint Architecture).
* **Penyimpanan Data**: File JSON (`users.json`, `categories.json`, `tasks.json`) dengan pengamanan *thread-safe locking* (`threading.Lock()`) tanpa database eksternal.

---

## 📂 Struktur Direktori Proyek
```text
taskflow/
├── app.py                  # Entry point Flask & Inisialisasi Seed Data
├── routes/
│   ├── __init__.py
│   ├── auth.py             # Route Login, Register, Logout
│   ├── dashboard.py        # Route Dashboard Statistik
│   ├── tasks.py            # Route CRUD Tugas & Update Status AJAX
│   ├── categories.py       # Route CRUD Kategori AJAX
│   └── profile.py          # Route Profil & Ganti Password
├── helpers/
│   ├── __init__.py
│   ├── json_storage.py     # Modul baca/tulis JSON aman (atomic & thread-safe)
│   └── auth_helper.py      # Decorator keamanan @login_required
├── data/
│   ├── users.json          # Penyimpanan data pengguna
│   ├── categories.json     # Penyimpanan data kategori mata kuliah
│   └── tasks.json          # Penyimpanan data tugas
├── templates/
│   ├── base.html           # Layout utama (Sidebar, Navbar, Flash Messages, Toast)
│   ├── auth/               # Halaman Login & Register
│   ├── dashboard.html      # Halaman Dashboard Utama
│   ├── tasks/              # Halaman Daftar Tugas, Detail, dan Form Tambah/Edit
│   ├── categories/         # Halaman Kelola Kategori
│   └── profile.html        # Halaman Profil Pengguna
├── static/
│   ├── css/style.css       # Kustomisasi Desain Modern & Clean
│   └── js/main.js          # Interaktivitas Frontend (AJAX, Toast, Modals)
├── requirements.txt        # Daftar dependensi Python
└── README.md               # Dokumentasi Proyek
```

---

## ⚙️ Cara Menjalankan Aplikasi

1. **Buka Terminal / VS Code**
   Pastikan Anda berada di direktori utama proyek `TaskFlow/`.

2. **Instal Dependensi**
   Jalankan perintah berikut di terminal untuk menginstal library Python yang dibutuhkan:
   ```bash
   pip install -r requirements.txt
   ```

3. **Jalankan Aplikasi**
   Jalankan file utama Flask (`app.py`) melalui terminal:
   ```bash
   python app.py
   ```

4. **Akses di Browser**
   Buka web browser Anda (Chrome, Edge, dll.) dan kunjungi:
   * **URL Lokal:** `http://localhost:5000`
   * **Akun Demo:** `admin@taskflow.com` / Password: `admin123`