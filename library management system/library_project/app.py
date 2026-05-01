from flask import Flask, request, redirect, url_for, session
import sqlite3
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "secret123"

# ---------- DATABASE ----------
def init_db():
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        password TEXT,
        role TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        author TEXT,
        quantity INTEGER,
        available INTEGER
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS loans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        book_id INTEGER,
        issue_date TEXT,
        due_date TEXT,
        return_date TEXT
    )
    """)

    conn.commit()
    conn.close()

# ---------- LAYOUT ----------
def layout(content):
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Library Dashboard</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">

        <style>
            body {{
                display: flex;
                background: #f5f7fa;
            }}

            .sidebar {{
                width: 220px;
                height: 100vh;
                background: #343a40;
                color: white;
                padding: 20px;
            }}

            .sidebar a {{
                display: block;
                color: white;
                padding: 10px;
                text-decoration: none;
                margin: 5px 0;
                border-radius: 5px;
            }}

            .sidebar a:hover {{
                background: #495057;
            }}

            .main {{
                flex: 1;
                padding: 20px;
            }}

            .card {{
                border-radius: 10px;
                box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            }}
        </style>
    </head>

    <body>

    <div class="sidebar">
        <h4>📚 Library</h4>
        <a href="/"><i class="bi bi-house"></i> Dashboard</a>
        <a href="/books"><i class="bi bi-book"></i> Books</a>
        <a href="/add_book"><i class="bi bi-plus"></i> Add Book</a>
        <a href="/issue"><i class="bi bi-arrow-up"></i> Issue</a>
        <a href="/return"><i class="bi bi-arrow-down"></i> Return</a>
        <a href="/overdue"><i class="bi bi-exclamation"></i> Overdue</a>
        <a href="/logout"><i class="bi bi-box-arrow-right"></i> Logout</a>
    </div>

    <div class="main">
        {content}
    </div>

    </body>
    </html>
    """

# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        conn = sqlite3.connect("library.db")
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE email=? AND password=?",
                       (request.form["email"], request.form["password"]))
        user = cursor.fetchone()

        conn.close()

        if user:
            session["user"] = user[1]
            return redirect("/")
        else:
            return "<h3>Invalid Login</h3>"

    return """
    <div class="container mt-5 col-md-4">
        <h3>Login</h3>
        <form method="POST">
            <input name="email" class="form-control mb-2" placeholder="Email">
            <input name="password" type="password" class="form-control mb-2" placeholder="Password">
            <button class="btn btn-primary w-100">Login</button>
        </form>
    </div>
    """

# ---------- HOME DASHBOARD ----------
@app.route("/")
def home():
    if "user" not in session:
        return redirect("/login")

    return layout(f"""
    <h2>Welcome, {session['user']} 👋</h2>

    <div class="row mt-4">
        <div class="col-md-4">
            <div class="card p-3 text-center bg-primary text-white">
                <h4>📚 Books</h4>
                <a href="/books" class="btn btn-light mt-2">View</a>
            </div>
        </div>

        <div class="col-md-4">
            <div class="card p-3 text-center bg-success text-white">
                <h4>➕ Add Book</h4>
                <a href="/add_book" class="btn btn-light mt-2">Add</a>
            </div>
        </div>

        <div class="col-md-4">
            <div class="card p-3 text-center bg-warning text-dark">
                <h4>🔄 Issue</h4>
                <a href="/issue" class="btn btn-dark mt-2">Issue</a>
            </div>
        </div>
    </div>
    """)

# ---------- BOOKS ----------
@app.route("/books")
def books():
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books")
    data = cursor.fetchall()
    conn.close()

    rows = ""
    for b in data:
        rows += f"<tr><td>{b[0]}</td><td>{b[1]}</td><td>{b[2]}</td><td>{b[4]}</td></tr>"

    return layout(f"""
    <h3>Books</h3>
    <table class="table table-striped">
        <tr><th>ID</th><th>Title</th><th>Author</th><th>Available</th></tr>
        {rows}
    </table>
    """)

# ---------- ADD ----------
@app.route("/add_book", methods=["GET","POST"])
def add_book():
    if request.method=="POST":
        conn=sqlite3.connect("library.db")
        cursor=conn.cursor()
        cursor.execute("INSERT INTO books (title,author,quantity,available) VALUES (?,?,?,?)",
                       (request.form["title"],request.form["author"],int(request.form["quantity"]),int(request.form["quantity"])))
        conn.commit()
        conn.close()
        return layout("<div class='alert alert-success'>Book Added</div>")

    return layout("""
    <h3>Add Book</h3>
    <form method="POST">
        <input name="title" class="form-control mb-2" placeholder="Title">
        <input name="author" class="form-control mb-2" placeholder="Author">
        <input name="quantity" class="form-control mb-2" placeholder="Quantity">
        <button class="btn btn-success">Add</button>
    </form>
    """)

# ---------- ISSUE ----------
@app.route("/issue", methods=["GET","POST"])
def issue():
    if request.method=="POST":
        conn=sqlite3.connect("library.db")
        cursor=conn.cursor()
        cursor.execute("INSERT INTO loans (user_id,book_id,issue_date,due_date) VALUES (?,?,?,?)",
                       (1,request.form["book_id"],datetime.now(),datetime.now()+timedelta(days=7)))
        cursor.execute("UPDATE books SET available=available-1 WHERE id=?",(request.form["book_id"],))
        conn.commit()
        conn.close()
        return layout("<div class='alert alert-success'>Issued</div>")

    return layout("""
    <h3>Issue Book</h3>
    <form method="POST">
        <input name="book_id" class="form-control mb-2" placeholder="Book ID">
        <button class="btn btn-warning">Issue</button>
    </form>
    """)

# ---------- RETURN ----------
@app.route("/return", methods=["GET","POST"])
def return_book():
    if request.method=="POST":
        conn=sqlite3.connect("library.db")
        cursor=conn.cursor()
        cursor.execute("SELECT book_id FROM loans WHERE id=?",(request.form["loan_id"],))
        b=cursor.fetchone()
        if b:
            cursor.execute("UPDATE loans SET return_date=? WHERE id=?",(datetime.now(),request.form["loan_id"]))
            cursor.execute("UPDATE books SET available=available+1 WHERE id=?",(b[0],))
            conn.commit()
        conn.close()
        return layout("<div class='alert alert-success'>Returned</div>")

    return layout("""
    <h3>Return Book</h3>
    <form method="POST">
        <input name="loan_id" class="form-control mb-2" placeholder="Loan ID">
        <button class="btn btn-danger">Return</button>
    </form>
    """)

# ---------- RUN ----------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)