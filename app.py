from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ---------------- DB INIT ----------------
def init_db():
    conn = sqlite3.connect("tasks.db")
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            task TEXT NOT NULL,
            done INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------------- HOME ----------------
@app.route("/")
def home():
    if "user_id" not in session:
        return redirect(url_for("login"))

    filter_type = request.args.get("filter", "all")
    user_id = session["user_id"]

    conn = sqlite3.connect("tasks.db")
    c = conn.cursor()
    c.execute("SELECT * FROM tasks WHERE user_id=?", (user_id,))
    all_tasks = c.fetchall()
    conn.close()

    if filter_type == "active":
        tasks = [t for t in all_tasks if t[3] == 0]
    elif filter_type == "done":
        tasks = [t for t in all_tasks if t[3] == 1]
    else:
        tasks = all_tasks

    return render_template("index.html", tasks=tasks, filter_type=filter_type)

# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        conn = sqlite3.connect("tasks.db")
        c = conn.cursor()

        try:
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                      (username, password))
            conn.commit()
        except Exception as e:
            print("REGISTER ERROR:", e)

        conn.close()
        return redirect(url_for("login"))

    return render_template("register.html")

# ---------------- LOGIN (FIXED + DEBUG) ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username").strip()
        password = request.form.get("password").strip()

        conn = sqlite3.connect("tasks.db")
        c = conn.cursor()

        # 🔍 DEBUG 1: tüm users
        c.execute("SELECT * FROM users")
        all_users = c.fetchall()
        print("ALL USERS:", all_users)

        # 🔍 DEBUG 2: login denemesi
        c.execute("SELECT * FROM users WHERE username=? AND password=?",
                  (username, password))
        user = c.fetchone()

        conn.close()

        print("LOGIN RESULT:", user)

        if user is not None:
            session["user_id"] = user[0]
            return redirect(url_for("home"))

        return "Login failed ❌ (user bulunamadı)"

    return render_template("login.html")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------- ADD TASK ----------------
@app.route("/add", methods=["POST"])
def add():
    if "user_id" not in session:
        return redirect(url_for("login"))

    task_text = request.form.get("task")
    user_id = session["user_id"]

    if task_text:
        conn = sqlite3.connect("tasks.db")
        c = conn.cursor()
        c.execute("INSERT INTO tasks (user_id, task, done) VALUES (?, ?, ?)",
                  (user_id, task_text, 0))
        conn.commit()
        conn.close()

    return redirect(url_for("home"))

# ---------------- TOGGLE ----------------
@app.route("/toggle/<int:id>")
def toggle(id):
    conn = sqlite3.connect("tasks.db")
    c = conn.cursor()

    c.execute("SELECT done FROM tasks WHERE id=?", (id,))
    current = c.fetchone()[0]

    new_value = 0 if current == 1 else 1

    c.execute("UPDATE tasks SET done=? WHERE id=?", (new_value, id))
    conn.commit()
    conn.close()

    return redirect(url_for("home"))

# ---------------- EDIT ----------------
@app.route("/edit/<int:id>", methods=["POST"])
def edit(id):
    new_text = request.form.get("task")

    if new_text:
        conn = sqlite3.connect("tasks.db")
        c = conn.cursor()
        c.execute("UPDATE tasks SET task=? WHERE id=?", (new_text, id))
        conn.commit()
        conn.close()

    return redirect(url_for("home"))

# ---------------- DELETE ----------------
@app.route("/delete/<int:id>")
def delete(id):
    conn = sqlite3.connect("tasks.db")
    c = conn.cursor()
    c.execute("DELETE FROM tasks WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect(url_for("home"))

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)