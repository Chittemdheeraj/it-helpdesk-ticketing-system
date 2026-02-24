import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# ---------- Database Initialization ----------
def init_db():
    conn = sqlite3.connect("tickets.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open'
        )
    """)

    conn.commit()
    conn.close()

# -------------

@app.route("/update-status/<int:ticket_id>/<string:new_status>")
def update_status(ticket_id, new_status):
    conn = sqlite3.connect("tickets.db")
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE tickets SET status = ? WHERE id = ?",
        (new_status, ticket_id)
    )
    conn.commit()
    conn.close()

    return redirect(url_for("view_tickets"))

@app.route("/delete-ticket/<int:ticket_id>")
def delete_ticket(ticket_id):
    conn = sqlite3.connect("tickets.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tickets WHERE id = ?", (ticket_id,))
    conn.commit()
    conn.close()

    return redirect(url_for("view_tickets"))

# ---------- Routes ----------
@app.route("/")
def home():
    return render_template("home.html")

@app.route("/create-ticket", methods=["GET", "POST"])
def create_ticket():
    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        priority = request.form["priority"]
        status = "Open"

        conn = sqlite3.connect("tickets.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tickets (title, description, priority, status) VALUES (?, ?, ?, ?)",
            (title, description, priority, status)
        )
        conn.commit()
        conn.close()

        return redirect(url_for("view_tickets"))

    return render_template("create_ticket.html")

@app.route("/tickets")
def view_tickets():
    status_filter = request.args.get("status")

    conn = sqlite3.connect("tickets.db")
    cursor = conn.cursor()

    if status_filter:
        cursor.execute(
            "SELECT id, title, description, priority, status FROM tickets WHERE status = ?",
            (status_filter,)
        )
    else:
        cursor.execute(
            "SELECT id, title, description, priority, status FROM tickets"
        )

    tickets = cursor.fetchall()
    conn.close()

    return render_template("tickets.html", tickets=tickets, status_filter=status_filter)

# ---------- App Start ----------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)