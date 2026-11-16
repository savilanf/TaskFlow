"""
auth_helper.py – Decorator dan helper untuk autentikasi pengguna.
"""

from functools import wraps
from flask import session, redirect, url_for, flash


def login_required(f):
    """
    Decorator untuk melindungi route yang membutuhkan autentikasi.
    Jika pengguna belum login, akan diarahkan ke halaman login.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Silakan login terlebih dahulu.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def get_current_user():
    """Mengembalikan data pengguna yang sedang login dari session."""
    from helpers.json_storage import read_json
    if 'user_id' not in session:
        return None
    users = read_json('users.json')
    for user in users:
        if user['id'] == session['user_id']:
            return user
    return None
