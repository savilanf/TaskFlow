"""
profile.py – Route untuk halaman profil pengguna.
Mendukung update nama, email, dan ganti password.
"""

from flask import Blueprint, render_template, request, session, flash, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from helpers.auth_helper import login_required, get_current_user
from helpers.json_storage import read_json, write_json, get_timestamp

profile_bp = Blueprint('profile', __name__)


@profile_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """Halaman profil pengguna: lihat dan edit data diri."""
    user_id = session['user_id']
    user = get_current_user()

    if not user:
        flash('Sesi tidak valid. Silakan login ulang.', 'danger')
        return redirect(url_for('auth.logout'))

    # Ambil statistik tugas pengguna
    all_tasks = read_json('tasks.json')
    user_tasks = [t for t in all_tasks if t['user_id'] == user_id]
    all_categories = read_json('categories.json')
    user_categories = [c for c in all_categories if c['user_id'] == user_id]

    stats = {
        'total_tugas': len(user_tasks),
        'belum': sum(1 for t in user_tasks if t['status'] == 'belum'),
        'proses': sum(1 for t in user_tasks if t['status'] == 'proses'),
        'selesai': sum(1 for t in user_tasks if t['status'] == 'selesai'),
        'total_kategori': len(user_categories),
    }

    if request.method == 'POST':
        action = request.form.get('action', '')

        if action == 'update_profil':
            # Update nama dan email
            nama_baru = request.form.get('nama', '').strip()
            email_baru = request.form.get('email', '').strip().lower()

            if not nama_baru or not email_baru:
                flash('Nama dan email tidak boleh kosong.', 'danger')
                return render_template('profile.html', user=user, stats=stats)

            # Cek email duplikat (selain pengguna ini sendiri)
            all_users = read_json('users.json')
            email_exists = any(
                u['email'].lower() == email_baru and u['id'] != user_id
                for u in all_users
            )
            if email_exists:
                flash('Email sudah digunakan oleh pengguna lain.', 'warning')
                return render_template('profile.html', user=user, stats=stats)

            # Update data pengguna
            for i, u in enumerate(all_users):
                if u['id'] == user_id:
                    all_users[i]['nama'] = nama_baru
                    all_users[i]['email'] = email_baru
                    all_users[i]['updated_at'] = get_timestamp()
                    break

            write_json('users.json', all_users)

            # Update session
            session['user_nama'] = nama_baru
            session['user_email'] = email_baru

            flash('Profil berhasil diperbarui! ✅', 'success')
            return redirect(url_for('profile.profile'))

        elif action == 'ganti_password':
            # Ganti password
            password_lama = request.form.get('password_lama', '').strip()
            password_baru = request.form.get('password_baru', '').strip()
            konfirmasi = request.form.get('konfirmasi_password', '').strip()

            if not password_lama or not password_baru:
                flash('Semua kolom password harus diisi.', 'danger')
                return render_template('profile.html', user=user, stats=stats)

            if not check_password_hash(user['password'], password_lama):
                flash('Password lama tidak sesuai.', 'danger')
                return render_template('profile.html', user=user, stats=stats)

            if len(password_baru) < 6:
                flash('Password baru minimal 6 karakter.', 'danger')
                return render_template('profile.html', user=user, stats=stats)

            if password_baru != konfirmasi:
                flash('Konfirmasi password tidak cocok.', 'danger')
                return render_template('profile.html', user=user, stats=stats)

            all_users = read_json('users.json')
            for i, u in enumerate(all_users):
                if u['id'] == user_id:
                    all_users[i]['password'] = generate_password_hash(password_baru)
                    all_users[i]['updated_at'] = get_timestamp()
                    break

            write_json('users.json', all_users)
            flash('Password berhasil diubah! 🔒', 'success')
            return redirect(url_for('profile.profile'))

    return render_template('profile.html', user=user, stats=stats)
