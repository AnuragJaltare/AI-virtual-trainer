from flask import Flask, render_template, session, redirect, url_for, request, jsonify
from auth import auth_bp, init_db
import sqlite3

app = Flask(__name__)
app.secret_key = "your_secret_key_here"

# Register auth blueprint and initialize DB
app.register_blueprint(auth_bp)
init_db()

# 🏠 Home page
@app.route('/')
def home():
    user = session.get('user')
    return render_template('index.html', user=user)

# 📊 Dashboard with training history
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('auth.login'))

    username = session['user']
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE username = ?", (username,))
    user_id = c.fetchone()

    history = {}
    if user_id:
        c.execute("""
            SELECT exercise, reps, timestamp 
            FROM training_sessions 
            WHERE user_id = ? 
            ORDER BY timestamp DESC
        """, (user_id[0],))

        sessions = c.fetchall()
        for ex, reps, timestamp in sessions:
            date = timestamp.split(" ")[0]
            time = timestamp.split(" ")[1][:5]
            if date not in history:
                history[date] = []
            history[date].append({'exercise': ex, 'reps': reps, 'time': time})

    conn.close()
    return render_template('dashboard.html', user=username, history=history)


# 🧱 Exercise selection tiles
@app.route('/trainer')
def trainer_home():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    return render_template('exercise_selection.html')

# 🤖 Trainer by exercise name
@app.route('/trainer/<exercise>')
def trainer_page(exercise):
    if 'user' not in session:
        return redirect(url_for('auth.login'))
    return render_template('trainer.html', exercise=exercise)

# 💾 Save training session data
@app.route('/save_session', methods=['POST'])
def save_session():
    if 'user' not in session:
        return jsonify({'status': 'unauthorized'}), 403

    data = request.get_json()
    exercise = data.get('exercise')
    reps = data.get('reps')
    username = session['user']

    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE username = ?", (username,))
    user_id = c.fetchone()

    if user_id:
        c.execute(
            "INSERT INTO training_sessions (user_id, exercise, reps) VALUES (?, ?, ?)",
            (user_id[0], exercise, reps)
        )
        conn.commit()
        conn.close()
        return jsonify({'status': 'ok'})
    else:
        conn.close()
        return jsonify({'status': 'error'})


# 🚀 Run the Flask app
if __name__ == '__main__':
    app.run(debug=True)
