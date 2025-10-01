from flask import Blueprint, render_template, request, redirect, url_for, session, flash
import sqlite3
import hashlib

auth_bp = Blueprint('auth', __name__, template_folder='templates')

# 🔐 Hash password for security
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ✅ Initialize the database
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()

    # Users table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    ''')

    # Training session table
    c.execute('''
        CREATE TABLE IF NOT EXISTS training_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            exercise TEXT,
            reps INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')

    conn.commit()
    conn.close()

# 📝 Register route
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = hash_password(request.form['password'])

        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            flash('✅ Registration successful! Please log in.', 'success')
            return redirect(url_for('auth.login'))
        except sqlite3.IntegrityError:
            flash('❌ Username already exists. Try another.', 'error')
        finally:
            conn.close()

    return render_template('register.html')

 # 🔓 Login route
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = hash_password(request.form['password'])

        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = c.fetchone()

        if not user:
            flash("❌ User not found. Please register first.", "error")
        elif user[2] != password:
            flash("❌ Incorrect password. Try again.", "error")
        else:
            session['user'] = username
            flash("✅ Logged in successfully!", "success")
            return redirect(url_for('dashboard'))

        conn.close()

    return render_template('login.html')


# 🔒 Logout
@auth_bp.route('/logout')
def logout():
    session.pop('user', None)
    flash('👋 You have been logged out.', 'info')
    return redirect(url_for('auth.login'))
