from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from contextlib import closing
import os

app = Flask(__name__)
# Use environment variable for secret key in production, or default for development
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev")

# For cloud deployment, use appropriate directory
# For App Engine, use /tmp directory which is writable
# For Render/Railway, use current directory (they have persistent storage)
# For local development, use current directory
if os.environ.get("GAE_ENV"):
    DB_PATH = "/tmp/app.db"  # App Engine writable directory
elif os.environ.get("RENDER") or os.environ.get("RAILWAY_ENVIRONMENT"):
    # Render and Railway provide persistent storage in the app directory
    DB_PATH = os.path.join(os.path.dirname(__file__), "app.db")
else:
    DB_PATH = os.path.join(os.path.dirname(__file__), "app.db")

# Stage 3: SQL Injection Protection
# SQLite uses SERIALIZABLE isolation level by default, which provides strong isolation
# All database operations use parameterized queries (?) to prevent SQL injection attacks

def init_db():
    """Initialize database with schema and indexes if it doesn't exist."""
    if os.path.exists(DB_PATH):
        return  # Database already exists
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Read and execute schema.sql
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    if os.path.exists(schema_path):
        with open(schema_path, 'r') as f:
            schema = f.read()
            # Execute each statement separately
            for statement in schema.split(';'):
                statement = statement.strip()
                if statement:
                    cursor.execute(statement)
        conn.commit()
        conn.close()
        print("Database initialized successfully")

def get_db():
    # Initialize database on first connection if it doesn't exist
    if not os.path.exists(DB_PATH):
        init_db()
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    # SQLite default isolation level is SERIALIZABLE
    # This ensures transactions are fully isolated and prevents dirty reads, non-repeatable reads, and phantom reads
    return conn

# ---------- Home = Report + Filters (Requirement 2) ----------
@app.get("/")
def report():
    age_min = request.args.get("age_min") or ""
    age_max = request.args.get("age_max") or ""
    gpa_min = request.args.get("gpa_min") or ""
    gpa_max = request.args.get("gpa_max") or ""
    major_id = request.args.get("major_id") or ""

    # Stage 3: SQL Injection Protection
    # Using parameterized queries with ? placeholders prevents SQL injection
    # User input is never directly concatenated into SQL strings
    # Indexes used: idx_students_major_id (JOIN), idx_students_age (filtering), idx_students_gpa (filtering), idx_majors_name (ORDER BY)
    query = """
    SELECT s.id, s.name, s.age, s.gpa, m.name AS major
    FROM students s
    LEFT JOIN majors m ON m.id = s.major_id
    WHERE 1=1
    """
    params = []

    if age_min:
        query += " AND s.age >= ?"
        params.append(int(age_min))
    if age_max:
        query += " AND s.age <= ?"
        params.append(int(age_max))
    if gpa_min:
        query += " AND s.gpa >= ?"
        params.append(float(gpa_min))
    if gpa_max:
        query += " AND s.gpa <= ?"
        params.append(float(gpa_max))
    if major_id:
        query += " AND s.major_id = ?"
        params.append(int(major_id))

    with closing(get_db()) as db:
        # Read-only operation, no transaction needed
        students = db.execute(query, params).fetchall()
        # Index idx_majors_name supports ORDER BY name
        majors = db.execute("SELECT id, name FROM majors ORDER BY name").fetchall()

    return render_template("index.html",
                           students=students,
                           majors=majors,
                           age_min=age_min, age_max=age_max,
                           gpa_min=gpa_min, gpa_max=gpa_max,
                           sel_major_id=major_id)

# Create (Requirement 1)
@app.get("/students/new")
def students_new():
    with closing(get_db()) as db:
        # Index idx_majors_name supports ORDER BY name for dropdown population
        majors = db.execute("SELECT id, name FROM majors ORDER BY name").fetchall()
    return render_template("students_form.html", student=None, majors=majors)

@app.post("/students/new")
def students_create():
    name = request.form["name"].strip()
    age = request.form["age"].strip()
    gpa = request.form["gpa"].strip()
    major_id = request.form.get("major_id")

    # Stage 3: Transaction with SQL Injection Protection
    # Parameterized query (?) prevents SQL injection
    # Transaction ensures atomicity: either all changes succeed or none do
    with closing(get_db()) as db:
        try:
            db.execute(
                "INSERT INTO students(name, age, gpa, major_id) VALUES(?,?,?,?)",
                (name, int(age), float(gpa), int(major_id) if major_id else None),
            )
            db.commit()  # Explicit commit for transaction
            flash("Student created.")
        except sqlite3.Error as e:
            db.rollback()  # Rollback on error to maintain data integrity
            flash(f"Error creating student: {str(e)}")
    return redirect(url_for("report"))

# Update (Requirement 1)
@app.get("/students/<int:student_id>/edit")
def students_edit(student_id):
    with closing(get_db()) as db:
        # Parameterized query prevents SQL injection
        student = db.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
        # Index idx_majors_name supports ORDER BY name for dropdown population
        majors = db.execute("SELECT id, name FROM majors ORDER BY name").fetchall()
    if not student:
        flash("Student not found.")
        return redirect(url_for("report"))
    return render_template("students_form.html", student=student, majors=majors)

@app.post("/students/<int:student_id>/edit")
def students_update(student_id):
    name = request.form["name"].strip()
    age = request.form["age"].strip()
    gpa = request.form["gpa"].strip()
    major_id = request.form.get("major_id")

    # Stage 3: Transaction with SQL Injection Protection
    # Parameterized query (?) prevents SQL injection
    # Transaction ensures atomicity: either all changes succeed or none do
    with closing(get_db()) as db:
        try:
            db.execute(
                "UPDATE students SET name=?, age=?, gpa=?, major_id=? WHERE id=?",
                (name, int(age), float(gpa), int(major_id) if major_id else None, student_id),
            )
            db.commit()  # Explicit commit for transaction
            flash("Student updated.")
        except sqlite3.Error as e:
            db.rollback()  # Rollback on error to maintain data integrity
            flash(f"Error updating student: {str(e)}")
    return redirect(url_for("report"))

# Delete (Requirement 1)
@app.get("/students/<int:student_id>/delete")
def students_delete_confirm(student_id):
    with closing(get_db()) as db:
        # Parameterized query prevents SQL injection
        st = db.execute("SELECT id, name FROM students WHERE id = ?", (student_id,)).fetchone()
    if not st:
        flash("Student not found.")
        return redirect(url_for("report"))
    return render_template("confirm_delete.html", student=st)

@app.post("/students/<int:student_id>/delete")
def students_delete(student_id):
    # Stage 3: Transaction with SQL Injection Protection
    # Parameterized query (?) prevents SQL injection
    # Transaction ensures atomicity: either all changes succeed or none do
    with closing(get_db()) as db:
        try:
            db.execute("DELETE FROM students WHERE id = ?", (student_id,))
            db.commit()  # Explicit commit for transaction
            flash("Student deleted.")
        except sqlite3.Error as e:
            db.rollback()  # Rollback on error to maintain data integrity
            flash(f"Error deleting student: {str(e)}")
    return redirect(url_for("report"))

if __name__ == "__main__":
    # Initialize database on startup
    init_db()
    # For App Engine, use PORT environment variable
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
