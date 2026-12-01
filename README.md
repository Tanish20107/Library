# Library Inventory Management System (Web Version)

### Simple Mini Project for B.Tech 2nd Year  
**Technology:** Python + Flask + SQLite + Bootstrap 5

---

## 📌 Overview

A clean, modern **web-based Library Inventory Management System**.  
You can manage books, members, issue and return books through a beautiful website interface.

Perfect for college mini project submission.

---

## ✨ Features

- Dashboard with live statistics
- Add / View / Search / Delete Books
- Register Library Members
- Issue Book (14 days due period)
- Return Book
- View Currently Issued Books
- Responsive design (works on mobile too)
- Flash messages for success/error

---

## 🛠️ Requirements

- Python 3.7 or higher
- Flask

---

## 🚀 How to Run (Step by Step)

### 1. Install Flask

Open terminal / command prompt and run:

```bash
pip install flask
```

or

```bash
pip install -r requirements.txt
```

### 2. Go to project folder

```bash
cd Library_Web_App
```

### 3. Run the application

```bash
python app.py
```

or

```bash
python3 app.py
```

### 4. Open in browser

Go to:

```
http://127.0.0.1:5000
```

or

```
http://localhost:5000
```

You will see the Library website!

---

## 📁 Project Structure

```
Library_Web_App/
│
├── app.py                  ← Main Flask application
├── requirements.txt
├── README.md
├── library.db              ← Created automatically on first run
│
├── templates/
│   ├── base.html           ← Common layout + navbar
│   ├── home.html           ← Dashboard
│   ├── books.html          ← Book list + search
│   ├── add_book.html
│   ├── members.html
│   ├── add_member.html
│   ├── issue.html
│   └── issued.html
│
└── static/                 ← (empty - for future CSS/JS if needed)
```

---

## 🗄️ Database (SQLite)

Same as console version:

- **books** → book_id, title, author, category, quantity, available
- **members** → member_id, name, email, phone
- **issued_books** → issue_id, book_id, member_id, issue_date, due_date, return_date, status

Database file `library.db` is created automatically when you first run the app.

---

## 📸 Pages

1. **Home** – Dashboard with total books, available copies, members, issued count
2. **Books** – List + Search + Delete + Add New
3. **Members** – List + Register New Member
4. **Issue Book** – Select book & member → Issue
5. **Issued** – Currently issued books + Return button

---

## 🎓 Suitable For

- B.Tech CSE / IT (2nd Year Mini Project)
- BCA / MCA
- Diploma projects

---

## Tips for Viva

- Explain Flask routes (`@app.route`)
- How SQLite is used without a separate server
- Difference between GET and POST methods
- Why we use `flash()` messages
- Foreign keys between tables

---

**Happy Coding!** 🚀
