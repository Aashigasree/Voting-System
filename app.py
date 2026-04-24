# ============================================================
#  app.py  —  Student Online Voting System (Flask + MySQL)
#  College Mini Project | Simple & Beginner-Friendly
# ============================================================

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash
)
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

# ── App setup ────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = 'voting_secret_key_change_in_production'

# ── Admin credentials (hardcoded for simplicity) ─────────────
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'

# ── MySQL connection helper ───────────────────────────────────
def get_db():
    """Returns a new MySQL connection. Call this inside each route."""
    return mysql.connector.connect(
        host     = 'localhost',
        user     = 'root',          # ← change to your MySQL username
        password = 'root123',  # ← change to your MySQL password
        database = 'voting_db'
    )


# ============================================================
#  HOME  →  redirect to login
# ============================================================
@app.route('/')
def home():
    return redirect(url_for('login'))


# ============================================================
#  REGISTER
# ============================================================
@app.route('/register', methods=['GET', 'POST'])
def register():
    # Already logged in? Go to voting page
    if 'student_id' in session:
        return redirect(url_for('vote'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm_password', '')

        # ── Basic validation ──
        if not username or not password:
            flash('Username and password are required.', 'error')
            return render_template('register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
            return render_template('register.html')

        if password != confirm:
            flash('Passwords do not match.', 'error')
            return render_template('register.html')

        db  = get_db()
        cur = db.cursor()

        # Check if username already exists
        cur.execute("SELECT id FROM students WHERE username = %s", (username,))
        if cur.fetchone():
            flash('Username already taken. Please choose another.', 'error')
            cur.close(); db.close()
            return render_template('register.html')

        # Hash the password (never store plain text!)
        hashed_pw = generate_password_hash(password)

        # Insert new student
        cur.execute(
            "INSERT INTO students (username, password, has_voted) VALUES (%s, %s, FALSE)",
            (username, hashed_pw)
        )
        db.commit()
        cur.close(); db.close()

        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


# ============================================================
#  LOGIN
# ============================================================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'student_id' in session:
        return redirect(url_for('vote'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            flash('Please enter username and password.', 'error')
            return render_template('login.html')

        db  = get_db()
        cur = db.cursor(dictionary=True)
        cur.execute("SELECT * FROM students WHERE username = %s", (username,))
        student = cur.fetchone()
        cur.close(); db.close()

        # Verify password against stored hash
        if student and check_password_hash(student['password'], password):
            session['student_id'] = student['id']
            session['username']   = student['username']
            return redirect(url_for('vote'))
        else:
            flash('Invalid username or password.', 'error')

    return render_template('login.html')


# ============================================================
#  LOGOUT
# ============================================================
@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))


# ============================================================
#  VOTE
# ============================================================
@app.route('/vote', methods=['GET', 'POST'])
def vote():
    # Must be logged in
    if 'student_id' not in session:
        flash('Please log in to vote.', 'error')
        return redirect(url_for('login'))

    student_id = session['student_id']

    db  = get_db()
    cur = db.cursor(dictionary=True)

    # Get current student record
    cur.execute("SELECT * FROM students WHERE id = %s", (student_id,))
    student = cur.fetchone()

    if request.method == 'POST':
        # Block if already voted
        if student['has_voted']:
            flash('You have already voted!', 'error')
            cur.close(); db.close()
            return render_template('vote.html', student=student, already_voted=True)

        party = request.form.get('party', '').strip()

        # Validate party choice
        if party not in ['A', 'B', 'C']:
            flash('Invalid party selection. Please choose A, B, or C.', 'error')
            cur.close(); db.close()
            return render_template('vote.html', student=student, already_voted=False)

        # Record the vote
        cur.execute(
            "INSERT INTO votes (student_id, party_name) VALUES (%s, %s)",
            (student_id, party)
        )
        # Update has_voted flag
        cur.execute(
            "UPDATE students SET has_voted = TRUE WHERE id = %s",
            (student_id,)
        )
        db.commit()
        cur.close(); db.close()

        flash(f'Vote submitted successfully! You voted for Party {party}.', 'success')
        return redirect(url_for('vote_done', party=party))

    cur.close(); db.close()
    already_voted = student['has_voted']
    return render_template('vote.html', student=student, already_voted=already_voted)


# ============================================================
#  VOTE DONE  —  confirmation page
# ============================================================
@app.route('/vote_done')
def vote_done():
    if 'student_id' not in session:
        return redirect(url_for('login'))
    party = request.args.get('party', '?')
    return render_template('vote_done.html', party=party, username=session.get('username'))


# ============================================================
#  ADMIN LOGIN
# ============================================================
@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if session.get('is_admin'):
        return redirect(url_for('admin'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['is_admin'] = True
            return redirect(url_for('admin'))
        else:
            flash('Invalid admin credentials.', 'error')

    return render_template('admin_login.html')


# ============================================================
#  ADMIN DASHBOARD
# ============================================================
@app.route('/admin')
def admin():
    if not session.get('is_admin'):
        flash('Admin access only.', 'error')
        return redirect(url_for('admin_login'))

    db  = get_db()
    cur = db.cursor(dictionary=True)

    # All students with their vote details
    cur.execute("""
        SELECT
            s.id,
            s.username,
            s.has_voted,
            v.party_name
        FROM students s
        LEFT JOIN votes v ON s.id = v.student_id
        ORDER BY s.username
    """)
    students = cur.fetchall()

    # Vote counts per party
    cur.execute("""
        SELECT party_name, COUNT(*) AS total
        FROM votes
        GROUP BY party_name
    """)
    rows = cur.fetchall()

    # Build dict with default 0 for each party
    vote_counts = {'A': 0, 'B': 0, 'C': 0}
    for row in rows:
        vote_counts[row['party_name']] = row['total']

    total_votes   = sum(vote_counts.values())
    total_students = len(students)

    cur.close(); db.close()

    return render_template(
        'admin.html',
        students      = students,
        vote_counts   = vote_counts,
        total_votes   = total_votes,
        total_students = total_students
    )


# ============================================================
#  ADMIN LOGOUT
# ============================================================
@app.route('/admin_logout')
def admin_logout():
    session.pop('is_admin', None)
    return redirect(url_for('admin_login'))


# ============================================================
#  RUN
# ============================================================
if __name__ == '__main__':
    app.run(debug=True)
