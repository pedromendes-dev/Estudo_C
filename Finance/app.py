import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required, lookup, usd

# Configure application
app = Flask(__name__)

# Custom filter
app.jinja_env.filters["usd"] = usd

# Configure session to use filesystem
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///finance.db")


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    """Show portfolio of stocks"""
    user_id = session["user_id"]

    user = db.execute(
        "SELECT cash FROM users WHERE id = ?",
        user_id
    )[0]

    stocks = db.execute("""
        SELECT symbol, SUM(shares) AS total_shares
        FROM transactions
        WHERE user_id = ?
        GROUP BY symbol
        HAVING total_shares > 0
    """, user_id)

    portfolio = []
    total_stocks_value = 0

    for stock in stocks:
        quote = lookup(stock["symbol"])
        if quote:
            total = quote["price"] * stock["total_shares"]
            portfolio.append({
                "symbol": stock["symbol"],
                "name": quote["name"],
                "shares": stock["total_shares"],
                "price": quote["price"],
                "total": total
            })
            total_stocks_value += total

    total_assets = user["cash"] + total_stocks_value

    return render_template(
        "index.html",
        portfolio=portfolio,
        cash=user["cash"],
        total=total_assets
    )


@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Buy shares of stock"""
    if request.method == "GET":
        return render_template("buy.html")

    symbol = request.form.get("symbol")
    shares = request.form.get("shares")

    if not symbol:
        return apology("must provide symbol", 400)

    if not shares or not shares.isdigit() or int(shares) <= 0:
        return apology("must provide positive integer number of shares", 400)

    shares = int(shares)
    quote = lookup(symbol)

    if not quote:
        return apology("invalid symbol", 400)

    user_id = session["user_id"]
    cash = db.execute(
        "SELECT cash FROM users WHERE id = ?",
        user_id
    )[0]["cash"]

    total_cost = quote["price"] * shares

    if total_cost > cash:
        return apology("can't afford", 400)

    db.execute("""
        INSERT INTO transactions (user_id, symbol, shares, price)
        VALUES (?, ?, ?, ?)
    """, user_id, symbol.upper(), shares, quote["price"])

    db.execute(
        "UPDATE users SET cash = cash - ? WHERE id = ?",
        total_cost, user_id
    )

    flash("Bought!")
    return redirect("/")


@app.route("/history")
@login_required
def history():
    """Show history of transactions"""
    user_id = session["user_id"]

    transactions = db.execute("""
        SELECT symbol, shares, price, transacted
        FROM transactions
        WHERE user_id = ?
        ORDER BY transacted DESC
    """, user_id)

    return render_template("history.html", transactions=transactions)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""
    session.clear()

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if not username:
            return apology("must provide username", 403)
        if not password:
            return apology("must provide password", 403)

        rows = db.execute(
            "SELECT * FROM users WHERE username = ?",
            username
        )

        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], password
        ):
            return apology("invalid username and/or password", 403)

        session["user_id"] = rows[0]["id"]
        return redirect("/")

    return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""
    session.clear()
    return redirect("/login")


@app.route("/quote", methods=["GET", "POST"])
@login_required
def quote():
    """Get stock quote"""
    if request.method == "GET":
        return render_template("quote.html")

    symbol = request.form.get("symbol")

    if not symbol:
        return apology("must provide symbol", 400)

    quote_data = lookup(symbol)
    if not quote_data:
        return apology("invalid symbol", 400)

    return render_template("quoted.html", quote=quote_data)


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    if request.method == "GET":
        return render_template("register.html")

    username = request.form.get("username")
    password = request.form.get("password")
    confirmation = request.form.get("confirmation")

    if not username:
        return apology("must provide username", 400)
    elif not password:
        return apology("must provide password", 400)
    elif not confirmation:
        return apology("must confirm password", 400)
    elif password != confirmation:
        return apology("passwords do not match", 400)

    hash = generate_password_hash(password)

    try:
        db.execute(
            "INSERT INTO users (username, hash) VALUES (?, ?)",
            username,
            hash
        )
    except:
        return apology("username already exists", 400)

    rows = db.execute(
        "SELECT * FROM users WHERE username = ?",
        username
    )

    session["user_id"] = rows[0]["id"]
    return redirect("/")


@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Sell shares of stock"""
    user_id = session["user_id"]

    if request.method == "GET":
        stocks = db.execute("""
            SELECT symbol
            FROM transactions
            WHERE user_id = ?
            GROUP BY symbol
            HAVING SUM(shares) > 0
        """, user_id)

        return render_template("sell.html", stocks=stocks)

    symbol = request.form.get("symbol")
    shares = request.form.get("shares")

    if not symbol:
        return apology("must select symbol", 400)

    if not shares or not shares.isdigit() or int(shares) <= 0:
        return apology("must provide positive integer number of shares", 400)

    shares = int(shares)

    owned = db.execute("""
        SELECT SUM(shares) AS total
        FROM transactions
        WHERE user_id = ? AND symbol = ?
    """, user_id, symbol)[0]["total"]

    if shares > owned:
        return apology("too many shares", 400)

    quote = lookup(symbol)
    if not quote:
        return apology("invalid symbol", 400)

    db.execute("""
        INSERT INTO transactions (user_id, symbol, shares, price)
        VALUES (?, ?, ?, ?)
    """, user_id, symbol.upper(), -shares, quote["price"])

    total_sale = quote["price"] * shares
    db.execute(
        "UPDATE users SET cash = cash + ? WHERE id = ?",
        total_sale, user_id
    )

    flash("Sold!")
    return redirect("/")


@app.route("/add_cash", methods=["GET", "POST"])
@login_required
def add_cash():
    """Add cash to account"""
    if request.method == "GET":
        return render_template("add_cash.html")

    amount = request.form.get("amount")

    if not amount or not amount.replace(".", "", 1).isdigit() or float(amount) <= 0:
        return apology("must provide positive amount", 400)

    amount = float(amount)
    user_id = session["user_id"]

    db.execute(
        "UPDATE users SET cash = cash + ? WHERE id = ?",
        amount, user_id
    )

    flash(f"Added ${amount:,.2f} to your account!")
    return redirect("/")
