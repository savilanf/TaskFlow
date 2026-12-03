"""
routes/team.py – Halaman profil seluruh anggota tim (khusus tugas).
"""

from flask import Blueprint, render_template, url_for

team_bp = Blueprint('team', __name__)


@team_bp.route('/team')
def team():
    members = [
        {
            "nama": "Savila Nur Fadilla",
            "nim": "103112400031",
            "foto": url_for('static', filename='images/team/savila.jpeg'),
        },
        {
            "nama": "Dwi Okta Suryaningrum",
            "nim": "103112400066",
            "foto": url_for('static', filename='images/team/dwi.jpeg'),
        },
        {
            "nama": "Rizkina Azizah",
            "nim": "103112400082",
            "foto": url_for('static', filename='images/team/rizkina.jpeg'),
        },
        {
            "nama": "Sheila Stephanie Anindya",
            "nim": "103112400086",
            "foto": url_for('static', filename='images/team/sheila.jpeg'),
        },
    ]
    return render_template('team.html', members=members)