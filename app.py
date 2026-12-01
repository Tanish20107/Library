"""
Library Inventory Management System - Web Version
Simple Mini Project using Flask + SQLite + Bootstrap
For B.Tech 2nd Year Students
"""

from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import datetime, timedelta
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "library_secret_key_123")  # Use env var in production

DB_NAME = "library.db"


def get_db():
    """Connect to SQLite database"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist"""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS books (
            book_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            category TEXT,
            quantity INTEGER DEFAULT 1,
            available INTEGER DEFAULT 1
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS members (
            member_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS issued_books (
            issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER,
            member_id INTEGER,
            issue_date TEXT,
            due_date TEXT,
            return_date TEXT,
            status TEXT DEFAULT 'Issued',
            FOREIGN KEY (book_id) REFERENCES books (book_id),
            FOREIGN KEY (member_id) REFERENCES members (member_id)
        )
    ''')

    conn.commit()
    conn.close()


# Initialize database when the app starts (needed for Railway / cloud)
init_db()


# ==================== HOME ====================
@app.route('/')
def home():
    conn = get_db()
    total_books = conn.execute("SELECT COUNT(*) as c FROM books").fetchone()['c']
    total_members = conn.execute("SELECT COUNT(*) as c FROM members").fetchone()['c']
    issued = conn.execute("SELECT COUNT(*) as c FROM issued_books WHERE status='Issued'").fetchone()['c']
    available = conn.execute("SELECT SUM(available) as s FROM books").fetchone()['s'] or 0
    conn.close()

    return render_template('home.html',
                           total_books=total_books,
                           total_members=total_members,
                           issued=issued,
                           available=available)


# ==================== BOOKS ====================
@app.route('/books')
def books():
    conn = get_db()
    search = request.args.get('search', '').strip()

    if search:
        books_list = conn.execute('''
            SELECT * FROM books 
            WHERE title LIKE ? OR author LIKE ? OR category LIKE ?
            ORDER BY book_id
        ''', (f'%{search}%', f'%{search}%', f'%{search}%')).fetchall()
    else:
        books_list = conn.execute("SELECT * FROM books ORDER BY book_id").fetchall()

    conn.close()
    return render_template('books.html', books=books_list, search=search)


@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        author = request.form.get('author', '').strip()
        category = request.form.get('category', '').strip()
        quantity = request.form.get('quantity', '1')

        if not title or not author:
            flash("Title and Author are required!", "danger")
            return redirect(url_for('add_book'))

        try:
            quantity = int(quantity)
            if quantity < 1:
                raise ValueError
        except ValueError:
            flash("Quantity must be a positive number!", "danger")
            return redirect(url_for('add_book'))

        conn = get_db()
        conn.execute('''
            INSERT INTO books (title, author, category, quantity, available)
            VALUES (?, ?, ?, ?, ?)
        ''', (title, author, category, quantity, quantity))
        conn.commit()
        conn.close()

        flash(f"Book '{title}' added successfully!", "success")
        return redirect(url_for('books'))

    return render_template('add_book.html')


@app.route('/delete_book/<int:book_id>')
def delete_book(book_id):
    conn = get_db()

    # Check if issued
    issued = conn.execute(
        "SELECT COUNT(*) as c FROM issued_books WHERE book_id=? AND status='Issued'",
        (book_id,)
    ).fetchone()['c']

    if issued > 0:
        flash("Cannot delete! This book is currently issued.", "danger")
        conn.close()
        return redirect(url_for('books'))

    book = conn.execute("SELECT title FROM books WHERE book_id=?", (book_id,)).fetchone()
    if book:
        conn.execute("DELETE FROM books WHERE book_id=?", (book_id,))
        conn.commit()
        flash(f"Book '{book['title']}' deleted successfully!", "success")
    else:
        flash("Book not found!", "danger")

    conn.close()
    return redirect(url_for('books'))


# ==================== MEMBERS ====================
@app.route('/members')
def members():
    conn = get_db()
    members_list = conn.execute("SELECT * FROM members ORDER BY member_id").fetchall()
    conn.close()
    return render_template('members.html', members=members_list)


@app.route('/add_member', methods=['GET', 'POST'])
def add_member():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()

        if not name:
            flash("Name is required!", "danger")
            return redirect(url_for('add_member'))

        conn = get_db()
        conn.execute('''
            INSERT INTO members (name, email, phone)
            VALUES (?, ?, ?)
        ''', (name, email or None, phone or None))
        conn.commit()
        conn.close()

        flash(f"Member '{name}' registered successfully!", "success")
        return redirect(url_for('members'))

    return render_template('add_member.html')


# ==================== ISSUE / RETURN ====================
@app.route('/issue', methods=['GET', 'POST'])
def issue_book():
    conn = get_db()
    books_list = conn.execute(
        "SELECT * FROM books WHERE available > 0 ORDER BY title"
    ).fetchall()
    members_list = conn.execute("SELECT * FROM members ORDER BY name").fetchall()
    conn.close()

    if request.method == 'POST':
        book_id = request.form.get('book_id')
        member_id = request.form.get('member_id')

        if not book_id or not member_id:
            flash("Please select both Book and Member!", "danger")
            return redirect(url_for('issue_book'))

        conn = get_db()
        book = conn.execute("SELECT * FROM books WHERE book_id=?", (book_id,)).fetchone()
        member = conn.execute("SELECT * FROM members WHERE member_id=?", (member_id,)).fetchone()

        if not book or book['available'] < 1:
            flash("Book is not available!", "danger")
            conn.close()
            return redirect(url_for('issue_book'))

        if not member:
            flash("Member not found!", "danger")
            conn.close()
            return redirect(url_for('issue_book'))

        issue_date = datetime.now().strftime("%Y-%m-%d")
        due_date = (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d")

        conn.execute('''
            INSERT INTO issued_books (book_id, member_id, issue_date, due_date, status)
            VALUES (?, ?, ?, ?, 'Issued')
        ''', (book_id, member_id, issue_date, due_date))

        conn.execute(
            "UPDATE books SET available = available - 1 WHERE book_id=?",
            (book_id,)
        )
        conn.commit()
        conn.close()

        flash(f"Book '{book['title']}' issued to '{member['name']}' successfully! Due: {due_date}", "success")
        return redirect(url_for('issued'))

    return render_template('issue.html', books=books_list, members=members_list)


@app.route('/return/<int:issue_id>')
def return_book(issue_id):
    conn = get_db()
    record = conn.execute('''
        SELECT ib.*, b.title, m.name 
        FROM issued_books ib
        JOIN books b ON ib.book_id = b.book_id
        JOIN members m ON ib.member_id = m.member_id
        WHERE ib.issue_id = ? AND ib.status = 'Issued'
    ''', (issue_id,)).fetchone()

    if not record:
        flash("Record not found or already returned!", "danger")
        conn.close()
        return redirect(url_for('issued'))

    return_date = datetime.now().strftime("%Y-%m-%d")

    conn.execute('''
        UPDATE issued_books 
        SET return_date = ?, status = 'Returned'
        WHERE issue_id = ?
    ''', (return_date, issue_id))

    conn.execute(
        "UPDATE books SET available = available + 1 WHERE book_id=?",
        (record['book_id'],)
    )
    conn.commit()
    conn.close()

    flash(f"Book '{record['title']}' returned by '{record['name']}' successfully!", "success")
    return redirect(url_for('issued'))


@app.route('/issued')
def issued():
    conn = get_db()
    records = conn.execute('''
        SELECT ib.issue_id, b.title, m.name, ib.issue_date, ib.due_date, ib.status
        FROM issued_books ib
        JOIN books b ON ib.book_id = b.book_id
        JOIN members m ON ib.member_id = m.member_id
        WHERE ib.status = 'Issued'
        ORDER BY ib.issue_id DESC
    ''').fetchall()
    conn.close()
    return render_template('issued.html', records=records)


# ==================== RUN ====================
if __name__ == '__main__':
    # Local development only
    port = int(os.environ.get("PORT", 5000))
    print("\n" + "="*50)
    print("  Library Inventory Management System (Web)")
    print(f"  Open in browser: http://127.0.0.1:{port}")
    print("="*50 + "\n")
    app.run(debug=True, host='0.0.0.0', port=port)
