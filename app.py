from flask import Flask, render_template, request, redirect
import sqlite3
import os
from datetime import datetime

app = Flask(__name__, static_folder='uploads')

# Database init function
def init_db():
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    # Students table
    cur.execute('''
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        phone TEXT,
        dob TEXT,
        photo TEXT
    )
    ''')

    # Templates table
    cur.execute('''
    CREATE TABLE IF NOT EXISTS templates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        message TEXT
    )
    ''')

    # Insert default templates if empty
    cur.execute("SELECT COUNT(*) FROM templates")
    count = cur.fetchone()[0]

    if count == 0:
        cur.execute("INSERT INTO templates (title, message) VALUES (?, ?)",
                    ("Birthday Wish 1", "Happy Birthday {name}! 🎉🎂"))

        cur.execute("INSERT INTO templates (title, message) VALUES (?, ?)",
                    ("Birthday Wish 2", "Dear {name}, many more happy returns! 🎊"))

    conn.commit()
    conn.close()


# ✅ HOME ROUTE
@app.route('/')
def home():
    return "AutoWish Backend is Running 🚀"


# ✅ ADD STUDENT ROUTE (ADD HERE 👇)
@app.route('/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        dob = request.form['dob']
        photo = request.files['photo']

        # Save photo
        filepath = os.path.join('uploads', photo.filename)
        photo.save(filepath)

        # Save to DB
        conn = sqlite3.connect('database.db')
        cur = conn.cursor()

        cur.execute("""
        INSERT INTO students (name, phone, dob, photo)
        VALUES (?, ?, ?, ?)
        """, (name, phone, dob, filepath))

        conn.commit()
        conn.close()

        return redirect('/add')

    return render_template('add_student.html')

@app.route('/students')
def view_students():
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute("SELECT * FROM students")
    data = cur.fetchall()

    conn.close()

    return render_template('students.html', students=data)

@app.route('/delete/<int:id>')
def delete_student(id):
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute("DELETE FROM students WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect('/students')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_student(id):
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        dob = request.form['dob']

        cur.execute("""
        UPDATE students
        SET name=?, phone=?, dob=?
        WHERE id=?
        """, (name, phone, dob, id))

        conn.commit()
        conn.close()

        return redirect('/students')

    cur.execute("SELECT * FROM students WHERE id=?", (id,))
    student = cur.fetchone()
    conn.close()

    return render_template('edit_student.html', student=student)


import webbrowser

@app.route('/send_wishes')
def send_wishes():
    from datetime import datetime

    today = datetime.now().strftime("%m-%d")

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute("SELECT name, phone, dob FROM students")
    students = cur.fetchall()   

    conn.close()

    for student in students:
        name, phone, dob = student
        dob_md = dob[5:]

        if dob_md == today:
            message = f"Happy Birthday {name}! 🎉🎂"

            # remove + from number
            phone_number = phone.replace("+", "")

            url = f"https://wa.me/{phone_number}?text={message}"

            webbrowser.open(url)

    return "Wishes triggered ✅"

# RUN APP
if __name__ == '__main__':
    print("Starting Flask Server...")
    init_db()   # ⭐ VERY IMPORTANT
    app.run(debug=True, use_reloader=False)