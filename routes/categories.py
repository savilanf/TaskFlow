"""
categories.py – Route CRUD untuk manajemen kategori.
Mendukung operasi AJAX (mengembalikan JSON response).
"""

from flask import Blueprint, render_template, request, session, jsonify, flash, redirect, url_for
from helpers.auth_helper import login_required
from helpers.json_storage import read_json, write_json, generate_id, get_timestamp

categories_bp = Blueprint('categories', __name__)


@categories_bp.route('/categories')
@login_required
def categories():
    """Halaman daftar kategori dengan jumlah tugas per kategori."""
    user_id = session['user_id']

    all_categories = read_json('categories.json')
    all_tasks = read_json('tasks.json')

    # Filter kategori milik pengguna
    user_categories = [c for c in all_categories if c['user_id'] == user_id]

    # Hitung jumlah tugas per kategori
    for cat in user_categories:
        cat['jumlah_tugas'] = sum(
            1 for t in all_tasks
            if t.get('category_id') == cat['id'] and t.get('user_id') == user_id
        )
        # Hitung per status
        cat['tugas_belum'] = sum(
            1 for t in all_tasks
            if t.get('category_id') == cat['id'] and t.get('user_id') == user_id
            and t.get('status') == 'belum'
        )
        cat['tugas_proses'] = sum(
            1 for t in all_tasks
            if t.get('category_id') == cat['id'] and t.get('user_id') == user_id
            and t.get('status') == 'proses'
        )
        cat['tugas_selesai'] = sum(
            1 for t in all_tasks
            if t.get('category_id') == cat['id'] and t.get('user_id') == user_id
            and t.get('status') == 'selesai'
        )

    return render_template('categories/index.html', categories=user_categories)


@categories_bp.route('/categories/add', methods=['POST'])
@login_required
def add_category():
    """Tambah kategori baru (AJAX)."""
    user_id = session['user_id']
    data = request.get_json() or {}

    nama = data.get('nama_kategori', '').strip()
    deskripsi = data.get('deskripsi', '').strip()

    if not nama:
        return jsonify({'success': False, 'message': 'Nama kategori tidak boleh kosong.'}), 400

    # Cek duplikat nama kategori untuk user ini
    all_categories = read_json('categories.json')
    user_categories = [c for c in all_categories if c['user_id'] == user_id]
    if any(c['nama_kategori'].lower() == nama.lower() for c in user_categories):
        return jsonify({'success': False, 'message': 'Kategori dengan nama ini sudah ada.'}), 409

    new_category = {
        "id": generate_id(),
        "user_id": user_id,
        "nama_kategori": nama,
        "deskripsi": deskripsi,
        "created_at": get_timestamp()
    }

    all_categories.append(new_category)
    write_json('categories.json', all_categories)

    return jsonify({
        'success': True,
        'message': f'Kategori "{nama}" berhasil ditambahkan.',
        'category': new_category
    })


@categories_bp.route('/categories/<cat_id>/edit', methods=['POST'])
@login_required
def edit_category(cat_id):
    """Edit kategori (AJAX)."""
    user_id = session['user_id']
    data = request.get_json() or {}

    nama = data.get('nama_kategori', '').strip()
    deskripsi = data.get('deskripsi', '').strip()

    if not nama:
        return jsonify({'success': False, 'message': 'Nama kategori tidak boleh kosong.'}), 400

    all_categories = read_json('categories.json')
    cat_index = next(
        (i for i, c in enumerate(all_categories)
         if c['id'] == cat_id and c['user_id'] == user_id), None
    )

    if cat_index is None:
        return jsonify({'success': False, 'message': 'Kategori tidak ditemukan.'}), 404

    # Cek duplikat nama (selain kategori ini sendiri)
    user_categories = [c for c in all_categories
                       if c['user_id'] == user_id and c['id'] != cat_id]
    if any(c['nama_kategori'].lower() == nama.lower() for c in user_categories):
        return jsonify({'success': False, 'message': 'Kategori dengan nama ini sudah ada.'}), 409

    all_categories[cat_index].update({
        "nama_kategori": nama,
        "deskripsi": deskripsi,
        "updated_at": get_timestamp()
    })

    write_json('categories.json', all_categories)

    return jsonify({
        'success': True,
        'message': f'Kategori berhasil diperbarui.',
        'category': all_categories[cat_index]
    })


@categories_bp.route('/categories/<cat_id>/delete', methods=['POST'])
@login_required
def delete_category(cat_id):
    """Hapus kategori (AJAX). Tolak jika masih ada tugas yang menggunakannya."""
    user_id = session['user_id']

    all_categories = read_json('categories.json')
    category = next(
        (c for c in all_categories if c['id'] == cat_id and c['user_id'] == user_id), None
    )

    if not category:
        return jsonify({'success': False, 'message': 'Kategori tidak ditemukan.'}), 404

    # Cek apakah kategori masih digunakan oleh tugas
    all_tasks = read_json('tasks.json')
    tugas_terkait = [t for t in all_tasks
                     if t.get('category_id') == cat_id and t.get('user_id') == user_id]

    if tugas_terkait:
        return jsonify({
            'success': False,
            'message': f'Kategori tidak dapat dihapus karena masih digunakan oleh {len(tugas_terkait)} tugas.'
        }), 409

    # Hapus kategori
    all_categories = [c for c in all_categories if c['id'] != cat_id]
    write_json('categories.json', all_categories)

    return jsonify({
        'success': True,
        'message': f'Kategori "{category["nama_kategori"]}" berhasil dihapus.'
    })
