"""Simple notes web application backed by a MySQL database."""
import os
import time

import pymysql
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "port": int(os.environ.get("DB_PORT", "3306")),
    "user": os.environ.get("DB_USER", "notes"),
    "password": os.environ.get("DB_PASSWORD", "notes"),
    "database": os.environ.get("DB_NAME", "notesdb"),
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": True,
}


def get_connection(retries=30, delay=2):
    """Connect to MySQL, retrying while the database container starts."""
    last_error = None
    for _ in range(retries):
        try:
            return pymysql.connect(**DB_CONFIG)
        except pymysql.MySQLError as error:
            last_error = error
            time.sleep(delay)
    raise last_error


def init_db():
    """Create the notes table if it does not exist."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "CREATE TABLE IF NOT EXISTS notes ("
                "id INT AUTO_INCREMENT PRIMARY KEY, "
                "title VARCHAR(200) NOT NULL, "
                "body TEXT, "
                "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"
            )


@app.route("/")
def index():
    """List all notes."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, title, body FROM notes ORDER BY id DESC")
            notes = cur.fetchall()
    return render_template("index.html", notes=notes)


@app.route("/add", methods=["POST"])
def add_note():
    """Store a new note."""
    title = request.form.get("title", "").strip()
    body = request.form.get("body", "").strip()
    if title:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO notes (title, body) VALUES (%s, %s)",
                    (title, body),
                )
    return redirect(url_for("index"))


@app.route("/delete/<int:note_id>", methods=["POST"])
def delete_note(note_id):
    """Delete a note by id."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM notes WHERE id = %s", (note_id,))
    return redirect(url_for("index"))


@app.route("/health")
def health():
    """Report whether the app can reach its database."""
    with get_connection(retries=1) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
    return {"status": "ok", "database": "connected"}


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
