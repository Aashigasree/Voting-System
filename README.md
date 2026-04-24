# 🗳 Student Online Voting System
### Flask + MySQL — College Mini Project

---

## 📁 Project Structure

```
flask_voting/
├── app.py                  ← Main Flask application (all routes)
├── requirements.txt        ← Python packages needed
├── schema.sql              ← MySQL table creation script
├── README.md
│
├── static/
│   └── css/
│       └── style.css       ← All styles (no frameworks)
│
└── templates/
    ├── base.html           ← Shared layout + header + nav
    ├── register.html       ← Student registration page
    ├── login.html          ← Student login page
    ├── vote.html           ← Voting page (party selection)
    ├── vote_done.html      ← Vote confirmation page
    ├── admin_login.html    ← Admin login page
    └── admin.html          ← Admin dashboard
```

---

## 🗄 Database Tables

### `students`
| Column    | Type         | Description                        |
|-----------|--------------|------------------------------------|
| id        | INT (PK)     | Auto-increment unique ID           |
| username  | VARCHAR(150) | Unique student username            |
| password  | VARCHAR(255) | Hashed password (Werkzeug PBKDF2)  |
| has_voted | TINYINT(1)   | 0 = not voted, 1 = voted           |

### `votes`
| Column     | Type        | Description                         |
|------------|-------------|-------------------------------------|
| id         | INT (PK)    | Auto-increment unique ID            |
| student_id | INT (FK)    | Links to students.id (UNIQUE)       |
| party_name | VARCHAR(10) | 'A', 'B', or 'C'                    |

---

## ⚙️ Setup Instructions (Step by Step)

### Step 1 — Install Python packages

```bash
# Create and activate a virtual environment (recommended)
python -m venv venv

# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

### Step 2 — Set up MySQL database

Open MySQL (terminal, Workbench, or XAMPP shell) and run:

```bash
mysql -u root -p
```

Then paste and run the contents of `schema.sql`, OR run it directly:

```bash
mysql -u root -p < schema.sql
```

This creates the `voting_db` database and both tables.

---

### Step 3 — Configure database connection in app.py

Open `app.py` and update the `get_db()` function with your MySQL credentials:

```python
def get_db():
    return mysql.connector.connect(
        host     = 'localhost',
        user     = 'root',          # ← your MySQL username
        password = 'yourpassword',  # ← your MySQL password
        database = 'voting_db'
    )
```

---

### Step 4 — (Optional) Change admin credentials

In `app.py`, near the top:

```python
ADMIN_USERNAME = 'admin'    # ← change this
ADMIN_PASSWORD = 'admin123' # ← change this
```

---

### Step 5 — Run the Flask app

```bash
python app.py
```

Visit: **http://127.0.0.1:5000/**

---

## 🌐 URL Reference

| URL             | Who          | Description                        |
|-----------------|--------------|------------------------------------|
| `/`             | Anyone       | Redirects to login                 |
| `/register`     | Not logged in| Student registration form          |
| `/login`        | Not logged in| Student login form                 |
| `/logout`       | Students     | Clears session, goes to login      |
| `/vote`         | Students     | Cast a vote (one time only)        |
| `/vote_done`    | Students     | Confirmation page after voting     |
| `/admin_login`  | Anyone       | Admin login form                   |
| `/admin`        | Admin only   | Dashboard: results + student list  |
| `/admin_logout` | Admin        | Clears admin session               |

---

## 🔐 Security Features

| Feature                  | How It Works                                      |
|--------------------------|---------------------------------------------------|
| Password hashing         | `werkzeug.security.generate_password_hash` (PBKDF2-SHA256) |
| One vote per student     | `has_voted` column + UNIQUE on `votes.student_id` |
| Session protection       | `if 'student_id' not in session: redirect(login)` |
| Admin page protection    | `if not session.get('is_admin'): redirect(admin_login)` |
| CSRF (basic)             | Flask session + form submit (add Flask-WTF for full CSRF) |
| SQL injection prevention | Parameterized queries (`%s` placeholders)         |
| Input validation         | Server-side checks on all form fields             |

---

## 🖥 How to Use

### As a Student:
1. Go to `http://127.0.0.1:5000/register` → create account
2. Login at `/login`
3. Select Party A, B, or C on the voting page → click **Submit Vote**
4. See your confirmation page
5. Trying to vote again shows "You have already voted!"

### As Admin:
1. Go to `http://127.0.0.1:5000/admin_login`
2. Username: `admin` | Password: `admin123`
3. View live vote counts for each party with percentage bars
4. See which students voted and for which party

---

## 🐛 Common Issues

| Problem                        | Fix                                                  |
|--------------------------------|------------------------------------------------------|
| `ModuleNotFoundError: mysql`   | Run `pip install mysql-connector-python`             |
| `Access denied` MySQL error    | Check username/password in `get_db()` in `app.py`   |
| `Unknown database voting_db`   | Run `schema.sql` first in MySQL                      |
| Port 5000 already in use       | Run `python app.py` — Flask will suggest another port |
| Template not found error       | Make sure you're running `app.py` from the project root folder |
