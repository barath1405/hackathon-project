import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DB = "booking.db"


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute(
        """CREATE TABLE IF NOT EXISTS resources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            type TEXT NOT NULL,
            location TEXT
        )"""
    )
    # Starting data: only added when the table is empty
    if conn.execute("SELECT COUNT(*) FROM resources").fetchone()[0] == 0:
        seed = [
            ("Smart Classroom 101", "Smart Classroom", "Block A"),
            ("Computer Lab 1", "Laboratory", "Block B"),
            ("Projector P1", "Projector", "Store Room"),
        ]
        conn.executemany(
            "INSERT INTO resources (name, type, location) VALUES (?, ?, ?)", seed
        )
    conn.commit()
    conn.close()


init_db()


@app.route("/")
def home():
    return redirect(url_for("admin_resources"))


@app.route("/admin/resources")
def admin_resources():
    conn = get_db()
    resources = conn.execute("SELECT * FROM resources ORDER BY id").fetchall()
    conn.close()
    return render_template("admin_resources.html", resources=resources)


@app.route("/admin/resources/add", methods=["POST"])
def add_resource():
    name = request.form["name"].strip()
    rtype = request.form["type"].strip()
    location = request.form["location"].strip()
    if name and rtype:
        conn = get_db()
        try:
            conn.execute(
                "INSERT INTO resources (name, type, location) VALUES (?, ?, ?)",
                (name, rtype, location),
            )
            conn.commit()
        except sqlite3.IntegrityError:
            pass  # a resource with this name already exists
        conn.close()
    return redirect(url_for("admin_resources"))


@app.route("/admin/resources/<int:resource_id>/delete", methods=["POST"])
def delete_resource(resource_id):
    conn = get_db()
    conn.execute("DELETE FROM resources WHERE id = ?", (resource_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("admin_resources"))


if __name__ == "__main__":
    app.run(debug=True)
