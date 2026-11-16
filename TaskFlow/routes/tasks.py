"""
tasks.py – Route CRUD untuk manajemen tugas.
Mencakup: list, tambah, detail, edit, hapus, dan update status.
"""

from flask import (Blueprint, render_template, request, redirect,
                   url_for, session, flash, jsonify)
from helpers.auth_helper import login_required
from helpers.json_storage import read_json, write_json, generate_id, get_timestamp
from datetime import datetime

tasks_bp = Blueprint('tasks', __name__)


def get_user_categories(user_id):
    """Helper: ambil kategori milik pengguna."""
    all_categories = read_json('categories.json')
    return [c for c in all_categories if c['user_id'] == user_id]


def enrich_task(task, cat_map):
    """Tambahkan nama kategori ke data tugas."""
    task = dict(task)
    task['nama_kategori'] = cat_map.get(task.get('category_id', ''), 'Tidak ada')
    # Hitung sisa hari deadline
    try:
        deadline = datetime.strptime(task['deadline'], '%Y-%m-%d').date()
        today = datetime.now().date()
        task['days_left'] = (deadline - today).days
    except (ValueError, KeyError):
        task['days_left'] = None
    return task


@tasks_bp.route('/tasks')
@login_required
def tasks():
    """Daftar semua tugas dengan fitur filter dan pencarian."""
    user_id = session['user_id']

    # Ambil data
    all_tasks = read_json('tasks.json')
    user_tasks = [t for t in all_tasks if t['user_id'] == user_id]
    categories = get_user_categories(user_id)
    cat_map = {c['id']: c['nama_kategori'] for c in read_json('categories.json')}

    # ---- Parameter Filter ----
    search = request.args.get('search', '').strip()
    filter_category = request.args.get('category', '')
    filter_status = request.args.get('status', '')
    filter_prioritas = request.args.get('prioritas', '')
    sort_by = request.args.get('sort', 'created_at')

    # ---- Terapkan Filter ----
    if search:
        user_tasks = [t for t in user_tasks
                      if search.lower() in t.get('judul', '').lower()
                      or search.lower() in t.get('deskripsi', '').lower()]

    if filter_category:
        user_tasks = [t for t in user_tasks if t.get('category_id') == filter_category]

    if filter_status:
        user_tasks = [t for t in user_tasks if t.get('status') == filter_status]

    if filter_prioritas:
        user_tasks = [t for t in user_tasks if t.get('prioritas') == filter_prioritas]

    # ---- Urutkan ----
    if sort_by == 'deadline':
        user_tasks = sorted(user_tasks, key=lambda t: t.get('deadline', ''))
    elif sort_by == 'prioritas':
        priority_order = {'tinggi': 0, 'sedang': 1, 'rendah': 2}
        user_tasks = sorted(user_tasks,
                            key=lambda t: priority_order.get(t.get('prioritas', ''), 99))
    elif sort_by == 'judul':
        user_tasks = sorted(user_tasks, key=lambda t: t.get('judul', '').lower())
    else:  # default: created_at terbaru dulu
        user_tasks = sorted(user_tasks, key=lambda t: t.get('created_at', ''), reverse=True)

    # Tambahkan nama kategori & sisa hari ke setiap tugas
    user_tasks = [enrich_task(t, cat_map) for t in user_tasks]

    return render_template('tasks/index.html',
        tasks=user_tasks,
        categories=categories,
        search=search,
        filter_category=filter_category,
        filter_status=filter_status,
        filter_prioritas=filter_prioritas,
        sort_by=sort_by,
        total=len(user_tasks)
    )


@tasks_bp.route('/tasks/add', methods=['GET', 'POST'])
@login_required
def add_task():
    """Tambah tugas baru."""
    user_id = session['user_id']
    categories = get_user_categories(user_id)

    if request.method == 'POST':
        judul = request.form.get('judul', '').strip()
        deskripsi = request.form.get('deskripsi', '').strip()
        category_id = request.form.get('category_id', '').strip()
        deadline = request.form.get('deadline', '').strip()
        status = request.form.get('status', 'belum').strip()
        prioritas = request.form.get('prioritas', 'sedang').strip()

        # Validasi
        errors = []
        if not judul:
            errors.append('Judul tugas tidak boleh kosong.')
        if not deadline:
            errors.append('Deadline tugas harus diisi.')
        if status not in ['belum', 'proses', 'selesai']:
            errors.append('Status tugas tidak valid.')
        if prioritas not in ['rendah', 'sedang', 'tinggi']:
            errors.append('Prioritas tugas tidak valid.')

        if errors:
            for err in errors:
                flash(err, 'danger')
            return render_template('tasks/form.html',
                categories=categories, mode='add',
                form_data=request.form)

        # Simpan tugas baru
        new_task = {
            "id": generate_id(),
            "user_id": user_id,
            "category_id": category_id if category_id else None,
            "judul": judul,
            "deskripsi": deskripsi,
            "deadline": deadline,
            "status": status,
            "prioritas": prioritas,
            "created_at": get_timestamp()
        }

        all_tasks = read_json('tasks.json')
        all_tasks.append(new_task)
        write_json('tasks.json', all_tasks)

        flash(f'Tugas "{judul}" berhasil ditambahkan! ✅', 'success')
        return redirect(url_for('tasks.tasks'))

    return render_template('tasks/form.html',
        categories=categories, mode='add', form_data={})


@tasks_bp.route('/tasks/<task_id>')
@login_required
def task_detail(task_id):
    """Halaman detail tugas."""
    user_id = session['user_id']
    all_tasks = read_json('tasks.json')

    task = next((t for t in all_tasks if t['id'] == task_id and t['user_id'] == user_id), None)
    if not task:
        flash('Tugas tidak ditemukan.', 'warning')
        return redirect(url_for('tasks.tasks'))

    all_categories = read_json('categories.json')
    cat_map = {c['id']: c['nama_kategori'] for c in all_categories}
    task = enrich_task(task, cat_map)

    return render_template('tasks/detail.html', task=task)


@tasks_bp.route('/tasks/<task_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_task(task_id):
    """Edit tugas yang ada."""
    user_id = session['user_id']
    all_tasks = read_json('tasks.json')
    categories = get_user_categories(user_id)

    task_index = next((i for i, t in enumerate(all_tasks)
                       if t['id'] == task_id and t['user_id'] == user_id), None)
    if task_index is None:
        flash('Tugas tidak ditemukan.', 'warning')
        return redirect(url_for('tasks.tasks'))

    if request.method == 'POST':
        judul = request.form.get('judul', '').strip()
        deskripsi = request.form.get('deskripsi', '').strip()
        category_id = request.form.get('category_id', '').strip()
        deadline = request.form.get('deadline', '').strip()
        status = request.form.get('status', 'belum').strip()
        prioritas = request.form.get('prioritas', 'sedang').strip()

        # Validasi
        errors = []
        if not judul:
            errors.append('Judul tugas tidak boleh kosong.')
        if not deadline:
            errors.append('Deadline tugas harus diisi.')
        if status not in ['belum', 'proses', 'selesai']:
            errors.append('Status tugas tidak valid.')
        if prioritas not in ['rendah', 'sedang', 'tinggi']:
            errors.append('Prioritas tugas tidak valid.')

        if errors:
            for err in errors:
                flash(err, 'danger')
            return render_template('tasks/form.html',
                categories=categories, mode='edit',
                form_data=request.form, task_id=task_id)

        # Update data tugas
        all_tasks[task_index].update({
            "judul": judul,
            "deskripsi": deskripsi,
            "category_id": category_id if category_id else None,
            "deadline": deadline,
            "status": status,
            "prioritas": prioritas,
            "updated_at": get_timestamp()
        })

        write_json('tasks.json', all_tasks)
        flash(f'Tugas "{judul}" berhasil diperbarui! ✅', 'success')
        return redirect(url_for('tasks.task_detail', task_id=task_id))

    # Tampilkan form edit dengan data tugas saat ini
    task = all_tasks[task_index]
    return render_template('tasks/form.html',
        categories=categories, mode='edit',
        form_data=task, task_id=task_id)


@tasks_bp.route('/tasks/<task_id>/delete', methods=['POST'])
@login_required
def delete_task(task_id):
    """Hapus tugas."""
    user_id = session['user_id']
    all_tasks = read_json('tasks.json')

    task = next((t for t in all_tasks if t['id'] == task_id and t['user_id'] == user_id), None)
    if not task:
        flash('Tugas tidak ditemukan.', 'warning')
        return redirect(url_for('tasks.tasks'))

    all_tasks = [t for t in all_tasks if t['id'] != task_id]
    write_json('tasks.json', all_tasks)

    flash(f'Tugas "{task["judul"]}" berhasil dihapus.', 'success')
    return redirect(url_for('tasks.tasks'))


@tasks_bp.route('/tasks/<task_id>/status', methods=['POST'])
@login_required
def update_status(task_id):
    """Update status tugas via AJAX."""
    user_id = session['user_id']
    data = request.get_json()
    new_status = data.get('status', '') if data else ''

    if new_status not in ['belum', 'proses', 'selesai']:
        return jsonify({'success': False, 'message': 'Status tidak valid'}), 400

    all_tasks = read_json('tasks.json')
    task_index = next((i for i, t in enumerate(all_tasks)
                       if t['id'] == task_id and t['user_id'] == user_id), None)

    if task_index is None:
        return jsonify({'success': False, 'message': 'Tugas tidak ditemukan'}), 404

    all_tasks[task_index]['status'] = new_status
    all_tasks[task_index]['updated_at'] = get_timestamp()
    write_json('tasks.json', all_tasks)

    status_label = {'belum': 'Belum Dikerjakan', 'proses': 'Sedang Dikerjakan', 'selesai': 'Selesai'}
    return jsonify({
        'success': True,
        'message': f'Status diperbarui menjadi {status_label[new_status]}',
        'status': new_status
    })
