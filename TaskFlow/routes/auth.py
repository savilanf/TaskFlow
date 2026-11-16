"""
auth.py – Route untuk autentikasi: Login, Register, Logout.
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from helpers.json_storage import read_json, write_json, generate_id, get_timestamp

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Halaman login pengguna."""
    # Jika sudah login, langsung ke dashboard
    if 'user_id' in session:
        return redirect(url_for('dashboard.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()

        # Validasi input kosong
        if not email or not password:
            flash('Email dan password tidak boleh kosong.', 'danger')
            return render_template('auth/login.html')

        # Cari pengguna berdasarkan email
        users = read_json('users.json')
        user = next((u for u in users if u['email'].lower() == email), None)

        if user and check_password_hash(user['password'], password):
            # Login berhasil – simpan data ke session
            session['user_id'] = user['id']
            session['user_nama'] = user['nama']
            session['user_email'] = user['email']
            session['user_role'] = user['role']
            session.permanent = True
            flash(f'Selamat datang kembali, {user["nama"]}! 👋', 'success')
            return redirect(url_for('dashboard.dashboard'))
        else:
            flash('Email atau password salah. Silakan coba lagi.', 'danger')

    return render_template('auth/login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Halaman registrasi pengguna baru."""
    if 'user_id' in session:
        return redirect(url_for('dashboard.dashboard'))

    if request.method == 'POST':
        nama = request.form.get('nama', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()
        konfirmasi = request.form.get('konfirmasi_password', '').strip()

        # Validasi input
        errors = []
        if not nama:
            errors.append('Nama lengkap tidak boleh kosong.')
        if not email:
            errors.append('Email tidak boleh kosong.')
        if not password:
            errors.append('Password tidak boleh kosong.')
        elif len(password) < 6:
            errors.append('Password minimal 6 karakter.')
        if password != konfirmasi:
            errors.append('Konfirmasi password tidak cocok.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('auth/register.html',
                                   form_data={'nama': nama, 'email': email})

        # Cek email sudah digunakan atau belum
        users = read_json('users.json')
        if any(u['email'].lower() == email for u in users):
            flash('Email sudah terdaftar. Gunakan email lain atau login.', 'warning')
            return render_template('auth/register.html',
                                   form_data={'nama': nama, 'email': email})

        # Buat pengguna baru
        new_user = {
            "id": generate_id(),
            "nama": nama,
            "email": email,
            "password": generate_password_hash(password),
            "role": "mahasiswa",
            "created_at": get_timestamp()
        }
        users.append(new_user)
        write_json('users.json', users)

        flash('Registrasi berhasil! Silakan login dengan akun Anda.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html', form_data={})


@auth_bp.route('/logout')
def logout():
    """Logout dan hapus sesi pengguna."""
    nama = session.get('user_nama', 'Pengguna')
    session.clear()
    flash(f'Sampai jumpa, {nama}! Anda telah berhasil logout.', 'info')
    return redirect(url_for('auth.login'))
