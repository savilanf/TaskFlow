"""
dashboard.py – Route untuk halaman dashboard utama.
Menampilkan statistik tugas dan daftar tugas terbaru.
"""

from flask import Blueprint, render_template, session, redirect, url_for
from helpers.auth_helper import login_required
from helpers.json_storage import read_json
from datetime import datetime, timedelta

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/dashboard')
@login_required
def dashboard():
    """Halaman dashboard utama dengan statistik dan tugas terbaru."""
    user_id = session['user_id']

    # Ambil semua tugas milik pengguna
    all_tasks = read_json('tasks.json')
    user_tasks = [t for t in all_tasks if t['user_id'] == user_id]

    # Ambil semua kategori milik pengguna
    all_categories = read_json('categories.json')
    user_categories = [c for c in all_categories if c['user_id'] == user_id]

    # Buat mapping category_id -> nama kategori
    cat_map = {c['id']: c['nama_kategori'] for c in all_categories}

    # ---- Statistik ----
    total_tugas = len(user_tasks)
    belum = sum(1 for t in user_tasks if t['status'] == 'belum')
    proses = sum(1 for t in user_tasks if t['status'] == 'proses')
    selesai = sum(1 for t in user_tasks if t['status'] == 'selesai')

    # Persentase penyelesaian
    persen_selesai = round((selesai / total_tugas * 100) if total_tugas > 0 else 0)

    # ---- Tugas Terbaru (5 tugas terakhir berdasarkan created_at) ----
    tugas_terbaru = sorted(
        user_tasks,
        key=lambda t: t.get('created_at', ''),
        reverse=True
    )[:5]

    # Tambahkan nama kategori ke setiap tugas
    for t in tugas_terbaru:
        t['nama_kategori'] = cat_map.get(t.get('category_id', ''), 'Tidak ada')

    # ---- Deadline Terdekat (tugas yang belum selesai, deadline dalam 7 hari) ----
    today = datetime.now().date()
    batas = today + timedelta(days=7)

    tugas_deadline = []
    for t in user_tasks:
        if t['status'] == 'selesai':
            continue
        try:
            deadline_date = datetime.strptime(t['deadline'], '%Y-%m-%d').date()
            if deadline_date <= batas:
                days_left = (deadline_date - today).days
                t_copy = dict(t)
                t_copy['days_left'] = days_left
                t_copy['nama_kategori'] = cat_map.get(t.get('category_id', ''), 'Tidak ada')
                tugas_deadline.append(t_copy)
        except (ValueError, KeyError):
            continue

    tugas_deadline = sorted(tugas_deadline, key=lambda t: t['deadline'])[:5]

    # ---- Distribusi Status untuk Chart ----
    status_data = {
        'labels': ['Belum Dikerjakan', 'Sedang Dikerjakan', 'Selesai'],
        'values': [belum, proses, selesai]
    }

    # ---- Distribusi Prioritas ----
    prioritas_tinggi = sum(1 for t in user_tasks if t.get('prioritas') == 'tinggi')
    prioritas_sedang = sum(1 for t in user_tasks if t.get('prioritas') == 'sedang')
    prioritas_rendah = sum(1 for t in user_tasks if t.get('prioritas') == 'rendah')

    return render_template('dashboard.html',
        total_tugas=total_tugas,
        belum=belum,
        proses=proses,
        selesai=selesai,
        persen_selesai=persen_selesai,
        tugas_terbaru=tugas_terbaru,
        tugas_deadline=tugas_deadline,
        total_kategori=len(user_categories),
        status_data=status_data,
        prioritas_tinggi=prioritas_tinggi,
        prioritas_sedang=prioritas_sedang,
        prioritas_rendah=prioritas_rendah
    )
