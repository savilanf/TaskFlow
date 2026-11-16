/**
 * main.js – JavaScript utama untuk TaskFlow
 * Menangani: sidebar toggle, toast notifications, modal, status update (AJAX), kategori CRUD (AJAX)
 */

// ============================================================
// SIDEBAR TOGGLE (Mobile)
// ============================================================
const sidebar = document.getElementById('sidebar');
const sidebarOverlay = document.getElementById('sidebarOverlay');
const navbarToggle = document.getElementById('navbarToggle');

function openSidebar() {
    sidebar?.classList.add('open');
    sidebarOverlay?.classList.add('active');
    document.body.style.overflow = 'hidden';
}

function closeSidebar() {
    sidebar?.classList.remove('open');
    sidebarOverlay?.classList.remove('active');
    document.body.style.overflow = '';
}

navbarToggle?.addEventListener('click', openSidebar);
sidebarOverlay?.addEventListener('click', closeSidebar);

// ============================================================
// TOAST NOTIFICATIONS
// ============================================================
const toastContainer = document.getElementById('toastContainer');

/**
 * Tampilkan toast notification
 * @param {string} message - Pesan yang ditampilkan
 * @param {string} type - 'success' | 'error' | 'warning' | 'info'
 * @param {number} duration - Durasi tampil dalam ms (default: 3500)
 */
function showToast(message, type = 'success', duration = 3500) {
    if (!toastContainer) return;

    const icons = {
        success: 'bi-check-circle-fill',
        error:   'bi-x-circle-fill',
        warning: 'bi-exclamation-triangle-fill',
        info:    'bi-info-circle-fill'
    };

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `
        <i class="bi ${icons[type] || icons.info}"></i>
        <span>${message}</span>
    `;

    toastContainer.appendChild(toast);

    setTimeout(() => {
        toast.style.animation = 'toastOut 0.3s ease forwards';
        setTimeout(() => toast.remove(), 300);
    }, duration);
}

// ============================================================
// FLASH MESSAGE AUTO-DISMISS
// ============================================================
document.querySelectorAll('.flash-alert').forEach(alert => {
    setTimeout(() => {
        alert.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
        alert.style.opacity = '0';
        alert.style.transform = 'translateY(-5px)';
        setTimeout(() => alert.remove(), 500);
    }, 5000);
});

// ============================================================
// MODAL SYSTEM
// ============================================================

/**
 * Buka modal berdasarkan ID
 * @param {string} modalId
 */
function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('active');
        document.body.style.overflow = 'hidden';

        // Fokus ke input pertama
        setTimeout(() => {
            const firstInput = modal.querySelector('input:not([type="hidden"]), textarea, select');
            firstInput?.focus();
        }, 100);
    }
}

/**
 * Tutup modal berdasarkan ID
 * @param {string} modalId
 */
function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('active');
        document.body.style.overflow = '';
        // Reset form di dalam modal
        const form = modal.querySelector('form');
        if (form) form.reset();
        // Hapus hidden field tambahan
        modal.querySelectorAll('input[name="edit_id"]').forEach(el => el.remove());
    }
}

// Tutup modal ketika klik di luar box
document.querySelectorAll('.modal-overlay').forEach(overlay => {
    overlay.addEventListener('click', function(e) {
        if (e.target === this) {
            this.classList.remove('active');
            document.body.style.overflow = '';
        }
    });
});

// Tombol close modal
document.querySelectorAll('.modal-close').forEach(btn => {
    btn.addEventListener('click', function() {
        const modal = this.closest('.modal-overlay');
        if (modal) {
            modal.classList.remove('active');
            document.body.style.overflow = '';
        }
    });
});

// ============================================================
// STATUS UPDATE (AJAX) – Halaman Daftar Tugas
// ============================================================
document.querySelectorAll('.status-btn').forEach(btn => {
    btn.addEventListener('click', async function() {
        const taskId = this.dataset.taskId;
        const newStatus = this.dataset.status;
        const row = this.closest('tr') || this.closest('.task-card');

        // Nonaktifkan tombol sementara
        const allBtns = document.querySelectorAll(`[data-task-id="${taskId}"]`);
        allBtns.forEach(b => b.disabled = true);

        try {
            const response = await fetch(`/tasks/${taskId}/status`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ status: newStatus })
            });

            const data = await response.json();

            if (data.success) {
                showToast(data.message, 'success');

                // Update tampilan badge status di baris ini
                const statusBadge = row?.querySelector('.current-status-badge');
                if (statusBadge) {
                    statusBadge.className = `badge-status badge-${newStatus}`;
                    const labels = { belum: 'Belum Dikerjakan', proses: 'Sedang Dikerjakan', selesai: 'Selesai' };
                    const icons  = { belum: 'bi-clock', proses: 'bi-arrow-repeat', selesai: 'bi-check-circle' };
                    statusBadge.innerHTML = `<i class="bi ${icons[newStatus]}"></i> ${labels[newStatus]}`;
                }

                // Update tombol aktif
                allBtns.forEach(b => {
                    b.classList.toggle('active', b.dataset.status === newStatus);
                });
            } else {
                showToast(data.message, 'error');
            }
        } catch (err) {
            showToast('Gagal memperbarui status. Coba lagi.', 'error');
        } finally {
            allBtns.forEach(b => b.disabled = false);
        }
    });
});

// ============================================================
// KATEGORI – TAMBAH (AJAX)
// ============================================================
const formTambahKategori = document.getElementById('formTambahKategori');

formTambahKategori?.addEventListener('submit', async function(e) {
    e.preventDefault();
    const btn = this.querySelector('[type="submit"]');
    const nama = this.querySelector('[name="nama_kategori"]').value.trim();
    const deskripsi = this.querySelector('[name="deskripsi"]').value.trim();

    if (!nama) {
        showToast('Nama kategori tidak boleh kosong.', 'warning');
        return;
    }

    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Menyimpan...';

    try {
        const res = await fetch('/categories/add', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ nama_kategori: nama, deskripsi })
        });

        const data = await res.json();

        if (data.success) {
            showToast(data.message, 'success');
            closeModal('modalTambahKategori');
            setTimeout(() => location.reload(), 800);
        } else {
            showToast(data.message, 'error');
        }
    } catch (err) {
        showToast('Gagal menambahkan kategori.', 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="bi bi-plus-circle"></i> Tambah Kategori';
    }
});

// ============================================================
// KATEGORI – EDIT (AJAX)
// ============================================================
const formEditKategori = document.getElementById('formEditKategori');

// Tombol edit kategori – isi modal
document.querySelectorAll('.btn-edit-kategori').forEach(btn => {
    btn.addEventListener('click', function() {
        const id = this.dataset.id;
        const nama = this.dataset.nama;
        const deskripsi = this.dataset.deskripsi;

        const modal = document.getElementById('modalEditKategori');
        if (modal) {
            modal.querySelector('[name="nama_kategori"]').value = nama;
            modal.querySelector('[name="deskripsi"]').value = deskripsi;
            modal.querySelector('[name="cat_id"]').value = id;
            openModal('modalEditKategori');
        }
    });
});

formEditKategori?.addEventListener('submit', async function(e) {
    e.preventDefault();
    const btn = this.querySelector('[type="submit"]');
    const catId = this.querySelector('[name="cat_id"]').value;
    const nama = this.querySelector('[name="nama_kategori"]').value.trim();
    const deskripsi = this.querySelector('[name="deskripsi"]').value.trim();

    if (!nama) {
        showToast('Nama kategori tidak boleh kosong.', 'warning');
        return;
    }

    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Menyimpan...';

    try {
        const res = await fetch(`/categories/${catId}/edit`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ nama_kategori: nama, deskripsi })
        });

        const data = await res.json();

        if (data.success) {
            showToast(data.message, 'success');
            closeModal('modalEditKategori');
            setTimeout(() => location.reload(), 800);
        } else {
            showToast(data.message, 'error');
        }
    } catch (err) {
        showToast('Gagal memperbarui kategori.', 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="bi bi-check-circle"></i> Simpan Perubahan';
    }
});

// ============================================================
// KATEGORI – HAPUS (AJAX)
// ============================================================
document.querySelectorAll('.btn-hapus-kategori').forEach(btn => {
    btn.addEventListener('click', function() {
        const id = this.dataset.id;
        const nama = this.dataset.nama;

        // Isi modal konfirmasi hapus
        const modal = document.getElementById('modalHapusKategori');
        if (modal) {
            modal.querySelector('#hapusKategoriNama').textContent = nama;
            modal.querySelector('#konfirmasiHapusKategori').dataset.id = id;
            openModal('modalHapusKategori');
        }
    });
});

document.getElementById('konfirmasiHapusKategori')?.addEventListener('click', async function() {
    const catId = this.dataset.id;
    this.disabled = true;
    this.innerHTML = '<span class="spinner"></span> Menghapus...';

    try {
        const res = await fetch(`/categories/${catId}/delete`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });

        const data = await res.json();

        if (data.success) {
            showToast(data.message, 'success');
            closeModal('modalHapusKategori');
            setTimeout(() => location.reload(), 800);
        } else {
            showToast(data.message, 'error');
            closeModal('modalHapusKategori');
        }
    } catch (err) {
        showToast('Gagal menghapus kategori.', 'error');
    } finally {
        this.disabled = false;
        this.innerHTML = '<i class="bi bi-trash"></i> Hapus';
    }
});

// ============================================================
// DELETE TASK CONFIRMATION
// ============================================================
document.querySelectorAll('.btn-hapus-tugas').forEach(btn => {
    btn.addEventListener('click', function(e) {
        e.preventDefault();
        const form = this.closest('form') || document.getElementById(this.dataset.form);
        const judul = this.dataset.judul || 'tugas ini';

        if (confirm(`Apakah Anda yakin ingin menghapus tugas "${judul}"?\n\nTindakan ini tidak dapat dibatalkan.`)) {
            if (form) {
                form.submit();
            } else {
                // Buat dan submit form
                const deleteForm = document.createElement('form');
                deleteForm.method = 'POST';
                deleteForm.action = `/tasks/${this.dataset.id}/delete`;
                document.body.appendChild(deleteForm);
                deleteForm.submit();
            }
        }
    });
});

// ============================================================
// PROGRESS BAR ANIMASI (Dashboard)
// ============================================================
window.addEventListener('load', () => {
    document.querySelectorAll('.progress-bar-fill[data-width]').forEach(bar => {
        setTimeout(() => {
            bar.style.width = bar.dataset.width + '%';
        }, 300);
    });
});

// ============================================================
// FILTER FORM – Auto submit saat pilih filter
// ============================================================
document.querySelectorAll('.filter-select').forEach(select => {
    select.addEventListener('change', function() {
        this.closest('form')?.submit();
    });
});

// ============================================================
// DEADLINE COLOR CODING
// ============================================================
document.querySelectorAll('[data-days-left]').forEach(el => {
    const days = parseInt(el.dataset.daysLeft);
    if (isNaN(days)) return;

    if (days < 0) {
        el.classList.add('deadline-overdue');
        el.title = 'Sudah melewati deadline!';
    } else if (days === 0) {
        el.classList.add('deadline-urgent');
        el.textContent = 'Hari ini! ' + el.textContent;
    } else if (days <= 2) {
        el.classList.add('deadline-urgent');
    } else if (days <= 7) {
        el.classList.add('deadline-upcoming');
    } else {
        el.classList.add('deadline-ok');
    }
});

// ============================================================
// KEYBOARD SHORTCUT
// ============================================================
document.addEventListener('keydown', (e) => {
    // ESC menutup modal yang aktif
    if (e.key === 'Escape') {
        const activeModal = document.querySelector('.modal-overlay.active');
        if (activeModal) {
            activeModal.classList.remove('active');
            document.body.style.overflow = '';
        }
        closeSidebar();
    }
});
