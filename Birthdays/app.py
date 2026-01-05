import os
from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request

# Configure application
app = Flask(__name__)

# Ensure templates are auto-reloaded
app.config["TEMPLATES_AUTO_RELOAD"] = True

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///birthdays.db")  # APENAS UMA VEZ!

@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        # Add the user's entry into the database
        name = request.form.get("name")
        month = request.form.get("month")
        day = request.form.get("day")

        # Validate input
        if not name or not month or not day:
            return redirect("/")

        try:
            month = int(month)
            day = int(day)

            # Validate month and day
            if month < 1 or month > 12 or day < 1 or day > 31:
                return redirect("/")

        except ValueError:
            return redirect("/")

        # Insert into database
        db.execute(
            "INSERT INTO birthdays (name, month, day) VALUES (?, ?, ?)",
            name, month, day
        )

        return redirect("/")

    else:
        # Display the entries in the database on index.html
        birthdays = db.execute("SELECT * FROM birthdays ORDER BY month, day")
        return render_template("index.html", birthdays=birthdays)


# Optional: Delete functionality
@app.route("/delete", methods=["POST"])
def delete():
    """Delete a birthday entry"""
    id = request.form.get("id")
    if id:
        try:
            db.execute("DELETE FROM birthdays WHERE id = ?", id)
        except:
            pass
    return redirect("/")


# Optional: Edit functionality
@app.route("/edit", methods=["POST"])
def edit():
    """Edit a birthday entry"""
    id = request.form.get("id")
    name = request.form.get("name")
    month = request.form.get("month")
    day = request.form.get("day")

    if id and name and month and day:
        try:
            month = int(month)
            day = int(day)

            # Validate month and day
            if month >= 1 and month <= 12 and day >= 1 and day <= 31:
                db.execute(
                    "UPDATE birthdays SET name = ?, month = ?, day = ? WHERE id = ?",
                    name, month, day, id
                )
        except (ValueError, TypeError):
            pass

    return redirect("/")
