from flask import Flask, render_template, url_for, request, redirect, flash, session
from database import DatabaseManager
from werkzeug.security import generate_password_hash, check_password_hash
import secrets
from functools import wraps
from datetime import datetime
import qrcode
from io import BytesIO
import base64


app = Flask(__name__)

db = DatabaseManager()
db.create_table()
db.create_table_users()


def secret_key():
    return secrets.token_hex(16)

app.secret_key = secret_key()

def role_required(role):
    def wrapper(fn):
        @wraps(fn)
        def decorated_view(*args, **kwargs):
            if 'role' not in session:
                flash("Login required", "warning")
                return redirect(url_for('login'))
            if session['role'] != role:
                flash("You don’t have access to this page!", "danger")
                return redirect(url_for('search'))
            return fn(*args, **kwargs)
        return decorated_view
    return wrapper

@app.route('/')

def index():
    return render_template('home.html', current_year=datetime.now().year)


@app.route('/homepage')

def home():
    return render_template('home.html', current_year=datetime.now().year)

@app.route('/registration', methods = ['POST', 'GET'])

def register():

    roles = ['Admin', 'Student']
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        repassword = request.form['repassword']
        role = request.form['role']

        if password != repassword:
            flash("Passwords don't match", "danger")
            return(render_template('registration.html'))
        
        hash_password = generate_password_hash(password)

        sucess = db.add_user_db(name, email, hash_password, role)

        if sucess:
            flash("User added Sucessfully!")
            return redirect(url_for('login'))
        else:
            flash("User not added!")
        return render_template('registration.html')


    return render_template('registration.html', role = roles)

@app.route('/login', methods = ['POST', 'GET'])

def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = db.get_user_db(email)

        if user is None:
            flash("There was no user with this email")
            return render_template('login.html')
        if check_password_hash(user[3], password):
            session['id']= user[0]
            session['name'] = user[1]
            session['role'] = user[4]
            flash(f"Welcome back {user[1]}", "success")
            return redirect(url_for('add'))
        else:
            flash("Incorrect password","danger")
        return render_template('login.html')

    return render_template('login.html')

@app.route('/logout')

def logout():
    session.clear()
    flash("You Logged Out!")
    return redirect(url_for('home'))



@app.route('/add', methods=['POST', 'GET'])
@role_required('Admin')
def add():
    departments = [
        "Computer Science", "Software Engineering", "Information Technology",
        "Artificial Intelligence", "Data Science", "Cyber Security",
        "Electrical Engineering", "Mechanical Engineering", "Civil Engineering"
    ]
    grades = ["A+", "A", "B+", "B", "C+", "C", "D+", "D", "F"]
    semesters = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th"]

    if request.method == 'POST':
        sapid = request.form['sapid']
        name = request.form['name']
        age = request.form['age']
        department = request.form['department']
        grade = request.form['grade']
        semester = request.form['semester']

        # Call DB function and check result
        success = db.add_student_db(sapid, name, age, department, grade, semester)

        if success:  # Student successfully added
            # Create QR code
            qr_data = f"SAP ID: {sapid}\nName: {name}\nDepartment: {department}\nGrade: {grade}\nSemester: {semester}"
            #QR code generation
            qr = qrcode.make(qr_data)

            #Save QR code to database as base64
            buffer = BytesIO()
            qr.save(buffer, format="PNG")
            qr_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
            db.get_qr_code(sapid, qr_base64)

            message = "✅ Student added successfully with qr code!"
            alert_type = "success"
        else:  # SAP ID already exists
            message = f"⚠️ Student with SAP ID {sapid} already exists!"
            alert_type = "warning"

        return render_template(
            'addstudent.html',
            departments=departments,
            grades=grades,
            semesters=semesters,
            message=message,
            alert_type=alert_type
        )

    # GET request (first time opening the page)
    return render_template(
        'addstudent.html',
        departments=departments,
        grades=grades,
        semesters=semesters
    )



@app.route('/view')

def view():
    students = db.view_student_db()

    page = request.args.get('page', 1, type=int)
    per_page = 10

    start = (page - 1) * per_page
    end = start + per_page
    students_paginated = students[start:end] 

    total_pages = (len(students) + per_page - 1) // per_page

    # Count students per department
    department_count = {}
    for student in students:
        dept = student[3]
        department_count[dept] = department_count.get(dept, 0) + 1

    labels = list(department_count.keys())  # move outside loop
    values = list(department_count.values())  # move outside loop

    return render_template(
        'viewall.html', 
        students=students_paginated, 
        labels=labels, 
        values=values, 
        page=page, 
        total_pages=total_pages
    )


@app.route('/edit/<int:sapid>', methods = ['POST', 'GET'])
@role_required('Admin')
def edit(sapid):
    student = db.search_student_db(sapid)
    
    # Lists for dropdowns
    departments = [
        "Computer Science", "Software Engineering", "Information Technology",
        "Artificial Intelligence", "Data Science", "Cyber Security",
        "Electrical Engineering", "Mechanical Engineering", "Civil Engineering"
    ]
    semesters = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th"]
    grades = ["A+", "A", "B+", "B", "C+", "C", "D+", "D", "F"]
    
    if request.method == 'POST':
        # Get updated form data
        name = request.form['name']
        age = request.form['age']
        department = request.form['department']
        grade = request.form['grade']
        semester = request.form['semester']
        
        # Update in database
        db.edit_student_db(sapid, name, age, department, grade, semester)

        qr_data = f"SAP ID: {sapid}\nName: {name}\nDepartment: {department}\nGrade: {grade}\nSemester: {semester}"
        #QR code generation
        qr = qrcode.make(qr_data)
        #Save QR code to database as base64
        buffer = BytesIO()
        qr.save(buffer, format="PNG")
        qr_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
        db.get_qr_code(sapid, qr_base64)
        return redirect(url_for('view'))  # Redirect to the view page after editing
    
    return render_template('editstudent.html', student=student, departments=departments, semesters=semesters, grades=grades)


@app.route('/delete/<int:sapid>', methods = ['POST', 'GET'])
@role_required('Admin')
def delete(sapid):
    student = db.search_student_db(sapid)
    if request.method == 'POST':
        db.delete_student_db(sapid)
        return redirect(url_for('view'))
    return render_template('deletestudent.html',student =student)


@app.route('/search', methods=['GET', 'POST'])
def search():
    query = request.values.get('query', '').strip()
    message = None
    students = []
    page = request.args.get('page', 1, type=int)
    per_page = 10

    grades = ["A+", "A", "B+", "B", "C+", "C", "D+", "D", "F"]
    background_colors = {
        'A+': 'rgba(75, 192, 192, 0.6)',
        'A':  'rgba(54, 162, 235, 0.6)',
        'B+': 'rgba(255, 206, 86, 0.6)',
        'B':  'rgba(255, 99, 132, 0.6)',
        'C+': 'rgba(25, 159, 64, 0.6)',
        'C':  'rgba(153, 102, 255, 0.6)',  
        'D+': 'rgba(90, 99, 132, 0.6)',
        'D':  'rgba(50, 99, 132, 0.9)',
        'F':  'rgba(60, 40, 132, 0.6)',
    }

    grade_counts = {g: 0 for g in grades}

    # --- Search logic ---
    if query:
        if query.isdigit():
            # Search by SAP ID
            student = db.search_student_db(query)
            students = [student] if student else []
            if not students:
                message = f"No student found with SAP ID: {query}"
        else:
            # Search by Department
            students = db.search_student_department(query)
            if not students:
                message = f"No students found in department: {query}"
            else:
                # Count grades within this department
                for student in students:
                    grade = student[4]
                    if grade in grade_counts:
                        grade_counts[grade] += 1

    # Pagination
    start = (page - 1) * per_page
    end = start + per_page
    students_paginated = students[start:end]
    total_pages = (len(students) + per_page - 1) // per_page

    # --- Data for chart ---
    chart_labels = [g for g in grades if grade_counts[g] > 0]
    chart_data = [grade_counts[g] for g in grades if grade_counts[g] > 0]
    chart_colors = [background_colors[g] for g in grades if grade_counts[g] > 0]

    # Calculate total and percentages for tooltips (optional)
    total_students = sum(chart_data)
    chart_percentages = [
        round((count / total_students) * 100, 1) if total_students > 0 else 0
        for count in chart_data
    ]

    return render_template(
        'searchstudent.html',
        students=students_paginated,
        message=message,
        page=page,
        total_pages=total_pages,
        query=query,
        chart_labels=chart_labels,
        chart_data=chart_data,
        chart_colors=chart_colors,
        chart_percentages=chart_percentages
    )





if __name__ == "__main__":
    app.run(debug=True)