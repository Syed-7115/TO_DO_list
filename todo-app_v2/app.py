from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# =========================
# DB CONNECTION
# =========================
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn


# =========================
# INIT DATABASE
# =========================
def init_db():
    with get_db_connection() as conn:
        conn.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            deadline TEXT,
            priority TEXT DEFAULT 'Medium',
            completed INTEGER DEFAULT 0
        )
        ''')
        conn.commit()

init_db()


# =========================
# HOME PAGE + SEARCH + STATS
# =========================
@app.route('/')
def index():
    search = request.args.get('search', '').strip()

    with get_db_connection() as conn:

        if search:
            tasks = conn.execute(
                "SELECT * FROM tasks WHERE title LIKE ?",
                ('%' + search + '%',)
            ).fetchall()
        else:
            tasks = conn.execute("SELECT * FROM tasks").fetchall()

        total_tasks = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]

        completed_tasks = conn.execute(
            "SELECT COUNT(*) FROM tasks WHERE completed = 1"
        ).fetchone()[0]

        pending_tasks = total_tasks - completed_tasks

    return render_template(
        'index.html',
        tasks=tasks,
        search=search,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks
    )


# =========================
# ADD TASK
# =========================
@app.route('/add', methods=['POST'])
def add_task():
    title = request.form['title'].strip()
    deadline = request.form.get('deadline', '')
    priority = request.form.get('priority', 'Medium')

    if not title:
        return redirect('/')

    with get_db_connection() as conn:
        conn.execute(
            "INSERT INTO tasks (title, deadline, priority) VALUES (?, ?, ?)",
            (title, deadline, priority)
        )
        conn.commit()

    return redirect('/')


# =========================
# EDIT TASK PAGE
# =========================
@app.route('/edit/<int:id>')
def edit_task(id):
    with get_db_connection() as conn:
        task = conn.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (id,)
        ).fetchone()

    return render_template('edit.html', task=task)


# =========================
# UPDATE TASK
# =========================
@app.route('/update/<int:id>', methods=['POST'])
def update_task(id):
    title = request.form['title'].strip()
    deadline = request.form.get('deadline', '')
    priority = request.form.get('priority', 'Medium')

    with get_db_connection() as conn:
        conn.execute(
            """
            UPDATE tasks
            SET title = ?, deadline = ?, priority = ?
            WHERE id = ?
            """,
            (title, deadline, priority, id)
        )
        conn.commit()

    return redirect('/')


# =========================
# TOGGLE COMPLETE / UNCOMPLETE
# =========================
@app.route('/toggle/<int:id>')
def toggle_task(id):
    with get_db_connection() as conn:

        current = conn.execute(
            "SELECT completed FROM tasks WHERE id = ?",
            (id,)
        ).fetchone()[0]

        new_status = 0 if current == 1 else 1

        conn.execute(
            "UPDATE tasks SET completed = ? WHERE id = ?",
            (new_status, id)
        )
        conn.commit()

    return redirect('/')


# =========================
# DELETE TASK
# =========================
@app.route('/delete/<int:id>')
def delete_task(id):
    with get_db_connection() as conn:
        conn.execute(
            "DELETE FROM tasks WHERE id = ?",
            (id,)
        )
        conn.commit()

    return redirect('/')


# =========================
# RUN APP
# =========================
if __name__ == '__main__':
    app.run(debug=True)