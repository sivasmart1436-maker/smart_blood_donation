from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
import os
from functools import wraps

app = Flask(__name__)
app.secret_key = 'smart_blood_donation_secret_key_2026'

DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blood_donation.db')

# ─── Database Helpers ───────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS donors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            blood_group TEXT NOT NULL,
            age INTEGER NOT NULL,
            city TEXT NOT NULL,
            address TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS blood_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT NOT NULL,
            blood_group TEXT NOT NULL,
            units INTEGER NOT NULL DEFAULT 1,
            hospital TEXT NOT NULL,
            city TEXT NOT NULL,
            urgency TEXT NOT NULL DEFAULT 'Normal',
            contact_phone TEXT NOT NULL,
            contact_email TEXT,
            message TEXT,
            status TEXT NOT NULL DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# ─── Auth Decorator ─────────────────────────────────────────────────

ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            flash('Please log in to access the admin panel.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ─── Routes ─────────────────────────────────────────────────────────

@app.route('/')
def index():
    conn = get_db()
    donor_count = conn.execute('SELECT COUNT(*) FROM donors').fetchone()[0]
    request_count = conn.execute('SELECT COUNT(*) FROM blood_requests').fetchone()[0]
    cities = conn.execute('SELECT DISTINCT city FROM donors').fetchall()
    conn.close()
    return render_template('index.html',
                           donor_count=donor_count,
                           request_count=request_count,
                           city_count=len(cities))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        blood_group = request.form.get('blood_group', '').strip()
        age = request.form.get('age', '').strip()
        city = request.form.get('city', '').strip()
        address = request.form.get('address', '').strip()

        if not all([name, email, phone, blood_group, age, city]):
            flash('Please fill in all required fields.', 'error')
            return redirect(url_for('register'))

        try:
            age = int(age)
            if age < 18 or age > 65:
                flash('Donors must be between 18 and 65 years old.', 'error')
                return redirect(url_for('register'))
        except ValueError:
            flash('Please enter a valid age.', 'error')
            return redirect(url_for('register'))

        conn = get_db()
        conn.execute(
            'INSERT INTO donors (name, email, phone, blood_group, age, city, address) VALUES (?, ?, ?, ?, ?, ?, ?)',
            (name, email, phone, blood_group, age, city, address)
        )
        conn.commit()
        conn.close()
        flash('Thank you for registering as a donor! Your generosity saves lives. ❤️', 'success')
        return redirect(url_for('register'))

    return render_template('register.html')


@app.route('/request-blood', methods=['GET', 'POST'])
def request_blood():
    if request.method == 'POST':
        patient_name = request.form.get('patient_name', '').strip()
        blood_group = request.form.get('blood_group', '').strip()
        units = request.form.get('units', '1').strip()
        hospital = request.form.get('hospital', '').strip()
        city = request.form.get('city', '').strip()
        urgency = request.form.get('urgency', 'Normal').strip()
        contact_phone = request.form.get('contact_phone', '').strip()
        contact_email = request.form.get('contact_email', '').strip()
        message = request.form.get('message', '').strip()

        if not all([patient_name, blood_group, hospital, city, contact_phone]):
            flash('Please fill in all required fields.', 'error')
            return redirect(url_for('request_blood'))

        conn = get_db()
        conn.execute(
            '''INSERT INTO blood_requests
               (patient_name, blood_group, units, hospital, city, urgency, contact_phone, contact_email, message)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (patient_name, blood_group, int(units), hospital, city, urgency, contact_phone, contact_email, message)
        )
        conn.commit()
        conn.close()
        flash('Blood request submitted successfully! We will connect you with a donor soon.', 'success')
        return redirect(url_for('request_blood'))

    return render_template('request_blood.html')


@app.route('/search', methods=['GET', 'POST'])
def search():
    donors = []
    searched = False
    blood_group = ''
    city = ''

    if request.method == 'POST':
        blood_group = request.form.get('blood_group', '').strip()
        city = request.form.get('city', '').strip()
        searched = True

        conn = get_db()
        query = 'SELECT * FROM donors WHERE 1=1'
        params = []
        if blood_group:
            query += ' AND blood_group = ?'
            params.append(blood_group)
        if city:
            query += ' AND LOWER(city) LIKE LOWER(?)'
            params.append(f'%{city}%')
        query += ' ORDER BY created_at DESC'
        donors = conn.execute(query, params).fetchall()
        conn.close()

    return render_template('search.html', donors=donors, searched=searched,
                           blood_group=blood_group, city=city)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if session.get('logged_in'):
        return redirect(url_for('admin'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['logged_in'] = True
            flash('Welcome back, Admin!', 'success')
            return redirect(url_for('admin'))
        else:
            flash('Invalid credentials. Please try again.', 'error')
            return redirect(url_for('login'))

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


@app.route('/admin')
@login_required
def admin():
    conn = get_db()
    donors = conn.execute('SELECT * FROM donors ORDER BY created_at DESC').fetchall()
    requests_list = conn.execute('SELECT * FROM blood_requests ORDER BY created_at DESC').fetchall()
    donor_count = len(donors)
    request_count = len(requests_list)
    pending_count = conn.execute("SELECT COUNT(*) FROM blood_requests WHERE status = 'Pending'").fetchone()[0]
    bg_stats = conn.execute(
        'SELECT blood_group, COUNT(*) as count FROM donors GROUP BY blood_group ORDER BY count DESC'
    ).fetchall()
    conn.close()

    return render_template('admin.html',
                           donors=donors,
                           requests=requests_list,
                           donor_count=donor_count,
                           request_count=request_count,
                           pending_count=pending_count,
                           bg_stats=bg_stats)


@app.route('/admin/update-request/<int:request_id>', methods=['POST'])
@login_required
def update_request(request_id):
    new_status = request.form.get('status', 'Pending')
    conn = get_db()
    conn.execute('UPDATE blood_requests SET status = ? WHERE id = ?', (new_status, request_id))
    conn.commit()
    conn.close()
    flash(f'Request #{request_id} status updated to {new_status}.', 'success')
    return redirect(url_for('admin'))


@app.route('/admin/delete-donor/<int:donor_id>', methods=['POST'])
@login_required
def delete_donor(donor_id):
    conn = get_db()
    conn.execute('DELETE FROM donors WHERE id = ?', (donor_id,))
    conn.commit()
    conn.close()
    flash('Donor record deleted.', 'info')
    return redirect(url_for('admin'))


if __name__ == '__main__':
    app.run(debug=True)
