from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect("inventory.db")
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS inventory (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        barcode TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        status TEXT NOT NULL,
        last_modified TEXT
    )""")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        barcode TEXT,
        action TEXT,
        timestamp TEXT
    )""")
    conn.commit()
    conn.close()

@app.route("/", methods=["GET", "POST"])
def index():
    message = ""
    if request.method == "POST":
        barcode = request.form["barcode"].strip()
        action = request.form["action"]
        name = request.form["name"].strip()

        conn = sqlite3.connect("inventory.db")
        cursor = conn.cursor()

        cursor.execute("SELECT name FROM inventory WHERE barcode = ?", (barcode,))
        result = cursor.fetchone()

        if not result:
            if not name:
                message = "Item is not in the listed Items"
            else:
                cursor.execute(
                    "INSERT INTO inventory (barcode, name, status, last_modified) VALUES (?, ?, ?, ?)",
                    (barcode, name, action, datetime.now())
                )
                message = f"New item '{name}' marked as {action}."
        else:
            cursor.execute(
                "UPDATE inventory SET status=?, last_modified=? WHERE barcode=?",
                (action, datetime.now(), barcode)
            )
            message = f"Item '{result[0]}' marked as {action}."

        cursor.execute("INSERT INTO logs (barcode, action, timestamp) VALUES (?, ?, ?)",
                       (barcode, action, datetime.now()))
        conn.commit()
        conn.close()

    return render_template("index.html", message=message)

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
