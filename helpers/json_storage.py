"""
json_storage.py – Modul untuk membaca dan menulis data JSON secara aman.
Menggunakan threading.Lock() agar data tidak rusak saat diakses bersamaan.
"""

import json
import os
import shutil
import tempfile
import threading
import uuid
from datetime import datetime

# Lock global untuk mencegah akses bersamaan (thread-safe)
_lock = threading.Lock()

# Path ke folder data bawaan (seed) dan folder data aktif
BASE_DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
IS_VERCEL = bool(os.environ.get('VERCEL'))
DATA_DIR = os.path.join(tempfile.gettempdir(), 'taskflow_data') if IS_VERCEL else BASE_DATA_DIR


def _ensure_seeded(filename):
    """Pada environment serverless read-only (Vercel), salin data seed ke /tmp saat pertama kali diakses."""
    if not IS_VERCEL:
        return
    target = os.path.join(DATA_DIR, filename)
    if not os.path.exists(target):
        os.makedirs(DATA_DIR, exist_ok=True)
        seed_path = os.path.join(BASE_DATA_DIR, filename)
        if os.path.exists(seed_path):
            shutil.copy2(seed_path, target)


def _get_path(filename):
    """Mengembalikan path lengkap ke file JSON."""
    _ensure_seeded(filename)
    return os.path.join(DATA_DIR, filename)


def read_json(filename):
    """
    Membaca data dari file JSON.
    Mengembalikan list kosong jika file tidak ada atau terjadi error.
    """
    path = _get_path(filename)
    with _lock:
        if not os.path.exists(path):
            return []
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if not content:
                    return []
                data = json.loads(content)
                return data if isinstance(data, list) else []
        except (json.JSONDecodeError, IOError, ValueError):
            return []


def write_json(filename, data):
    """
    Menulis data ke file JSON secara aman (atomic write).
    Menggunakan file sementara agar data tidak rusak saat terjadi error.
    """
    path = _get_path(filename)
    temp_path = path + '.tmp'
    with _lock:
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            # Tulis ke file sementara dulu
            with open(temp_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            # Ganti file asli dengan file sementara
            if os.path.exists(path):
                os.remove(path)
            os.rename(temp_path, path)
        except IOError as e:
            # Hapus file sementara jika terjadi error
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise e


def generate_id():
    """Menghasilkan ID unik berbasis UUID (8 karakter)."""
    return str(uuid.uuid4()).replace('-', '')[:12]


def get_timestamp():
    """Mengembalikan timestamp saat ini dalam format ISO 8601."""
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def get_date():
    """Mengembalikan tanggal hari ini dalam format YYYY-MM-DD."""
    return datetime.now().strftime('%Y-%m-%d')
