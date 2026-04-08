from flask import Flask, request, jsonify, session
from flask_cors import CORS
import mysql.connector
import qrcode
import io
import base64
from datetime import datetime, timedelta
import json
import uuid

app = Flask(__name__)
app.secret_key = 'secretkey123'
app.config['SESSION_COOKIE_SAMESITE'] = 'None'
app.config['SESSION_COOKIE_SECURE'] = False

CORS(app, resources={r"/*": {"origins": "*", "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"]}})

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Varaang@10",
        database="college_attendance"  # Changed to college_attendance
    )

# ============================================
# LOGIN API
# ============================================
@app.route('/api/login', methods=['POST', 'OPTIONS'])
def login():
    if request.method == 'OPTIONS':
        return '', 200
        
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
    user = cursor.fetchone()
    db.close()
    
    if user:
        return jsonify({'success': True, 'user': user})
    return jsonify({'success': False, 'error': 'Invalid credentials'}), 401

# ============================================
# LOGOUT
# ============================================
@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True})

# ============================================
# TEACHER COURSES
# ============================================
@app.route('/api/teacher/courses', methods=['GET'])
def teacher_courses():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT id, course_name, course_code FROM courses")
    courses = cursor.fetchall()
    db.close()
    return jsonify(courses)

# ============================================
# GENERATE QR
# ============================================
@app.route('/api/teacher/generate-qr', methods=['POST', 'OPTIONS'])
def generate_qr():
    if request.method == 'OPTIONS':
        return '', 200
        
    data = request.json
    course_id = data.get('course_id')
    course_name = data.get('course_name', 'Demo Class')
    teacher_id = data.get('teacher_id', 1)
    
    session_id = str(uuid.uuid4())[:8]
    expires_at = datetime.now() + timedelta(minutes=15)
    
    qr_data = json.dumps({
        'session_id': session_id,
        'course_id': course_id,
        'course_name': course_name,
        'expires_at': expires_at.isoformat()
    })
    
    qr = qrcode.make(qr_data)
    buffered = io.BytesIO()
    qr.save(buffered, format="PNG")
    qr_base64 = base64.b64encode(buffered.getvalue()).decode()
    
    return jsonify({
        'qr_code': f"data:image/png;base64,{qr_base64}",
        'session_id': session_id,
        'expires_at': expires_at.isoformat()
    })

# ============================================
# MARK ATTENDANCE (Student scans QR)
# ============================================
@app.route('/api/student/mark-attendance', methods=['POST', 'OPTIONS'])
def mark_attendance():
    if request.method == 'OPTIONS':
        return '', 200
        
    data = request.json
    student_id = data.get('student_id')
    qr_data = data.get('qr_data')
    
    try:
        qr_info = json.loads(qr_data)
        session_id = qr_info.get('session_id')
        course_id = qr_info.get('course_id')
    except:
        return jsonify({'success': False, 'error': 'Invalid QR code'}), 400
    
    db = get_db()
    cursor = db.cursor()
    today = datetime.now().date()
    
    cursor.execute("SELECT * FROM attendance WHERE student_id=%s AND course_id=%s AND date=%s", 
                   (student_id, course_id, today))
    existing = cursor.fetchone()
    
    if existing:
        db.close()
        return jsonify({'success': False, 'error': 'Already marked for this course today'}), 400
    
    cursor.execute("INSERT INTO attendance (student_id, course_id, date, status, method, session_id) VALUES (%s, %s, %s, 'present', 'qr', %s)",
                   (student_id, course_id, today, session_id))
    db.commit()
    db.close()
    
    return jsonify({'success': True, 'message': 'Attendance marked!'})

# ============================================
# STUDENT ATTENDANCE VIEW
# ============================================
@app.route('/api/student/attendance', methods=['GET'])
def student_attendance():
    student_id = request.args.get('student_id', 2)
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT c.course_name, c.course_code, 
               COUNT(a.id) as total,
               SUM(CASE WHEN a.status = 'present' THEN 1 ELSE 0 END) as present
        FROM courses c
        LEFT JOIN attendance a ON c.id = a.course_id AND a.student_id = %s
        GROUP BY c.id
    """, (student_id,))
    summary = cursor.fetchall()
    
    for item in summary:
        total = item['total'] or 0
        present = item['present'] or 0
        item['percentage'] = round((present / total * 100), 2) if total > 0 else 0
    
    cursor.execute("""
        SELECT a.*, c.course_name 
        FROM attendance a
        JOIN courses c ON a.course_id = c.id
        WHERE a.student_id = %s
        ORDER BY a.date DESC
    """, (student_id,))
    records = cursor.fetchall()
    db.close()
    
    return jsonify({'summary': summary, 'records': records})

# ============================================
# APPLY MEDICAL LEAVE
# ============================================
@app.route('/api/student/apply-leave', methods=['POST', 'OPTIONS'])
def apply_leave():
    if request.method == 'OPTIONS':
        return '', 200
        
    data = request.json
    student_id = data.get('student_id', 2)
    start_date = data.get('start_date')
    end_date = data.get('end_date')
    reason = data.get('reason')
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
        INSERT INTO medical_leaves (student_id, start_date, end_date, reason, status)
        VALUES (%s, %s, %s, %s, 'pending')
    """, (student_id, start_date, end_date, reason))
    db.commit()
    db.close()
    
    return jsonify({'success': True, 'message': 'Leave request submitted'})

# ============================================
# STUDENT LEAVES VIEW
# ============================================
@app.route('/api/student/leaves', methods=['GET'])
def student_leaves():
    student_id = request.args.get('student_id', 2)
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM medical_leaves WHERE student_id=%s ORDER BY created_at DESC", (student_id,))
    leaves = cursor.fetchall()
    db.close()
    
    return jsonify(leaves)

# ============================================
# TEACHER: GET PENDING LEAVES
# ============================================
@app.route('/api/teacher/medical-leaves', methods=['GET'])
def pending_leaves():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT ml.*, u.name as student_name 
        FROM medical_leaves ml
        JOIN students s ON ml.student_id = s.id
        JOIN users u ON s.user_id = u.id
        WHERE ml.status = 'pending'
    """)
    leaves = cursor.fetchall()
    db.close()
    return jsonify(leaves)

# ============================================
# TEACHER: APPROVE/REJECT LEAVE
# ============================================
@app.route('/api/teacher/approve-leave', methods=['POST', 'OPTIONS'])
def approve_leave():
    if request.method == 'OPTIONS':
        return '', 200
        
    data = request.json
    leave_id = data.get('leave_id')
    action = data.get('action')
    
    db = get_db()
    cursor = db.cursor()
    
    if action == 'approve':
        cursor.execute("UPDATE medical_leaves SET status='approved' WHERE id=%s", (leave_id,))
    else:
        cursor.execute("UPDATE medical_leaves SET status='rejected' WHERE id=%s", (leave_id,))
    
    db.commit()
    db.close()
    return jsonify({'success': True})

# ============================================
# TEACHER: GET ALL STUDENTS
# ============================================
@app.route('/api/teacher/students', methods=['GET'])
def teacher_students():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT s.id, u.name, s.roll_no 
        FROM students s
        JOIN users u ON s.user_id = u.id
    """)
    students = cursor.fetchall()
    db.close()
    return jsonify(students)

# ============================================
# TEACHER: MANUAL ATTENDANCE
# ============================================
@app.route('/api/teacher/manual-attendance', methods=['POST', 'OPTIONS'])
def manual_attendance():
    if request.method == 'OPTIONS':
        return '', 200
        
    data = request.json
    student_id = data.get('student_id')
    course_id = data.get('course_id')
    status = data.get('status')
    
    db = get_db()
    cursor = db.cursor()
    today = datetime.now().date()
    
    cursor.execute("SELECT * FROM attendance WHERE student_id=%s AND course_id=%s AND date=%s", 
                   (student_id, course_id, today))
    existing = cursor.fetchone()
    
    if existing:
        cursor.execute("UPDATE attendance SET status=%s WHERE student_id=%s AND course_id=%s AND date=%s",
                       (status, student_id, course_id, today))
    else:
        cursor.execute("INSERT INTO attendance (student_id, course_id, date, status, method) VALUES (%s, %s, %s, %s, 'manual')",
                       (student_id, course_id, today, status))
    
    db.commit()
    db.close()
    return jsonify({'success': True, 'message': f'Attendance marked as {status}'})

# ============================================
# TEACHER: CREATE EVENT
# ============================================
@app.route('/api/teacher/create-event', methods=['POST', 'OPTIONS'])
def create_event():
    if request.method == 'OPTIONS':
        return '', 200
        
    data = request.json
    event_name = data.get('event_name')
    event_date = data.get('event_date')
    start_time = data.get('start_time')
    end_time = data.get('end_time')
    venue = data.get('venue')
    teacher_id = data.get('teacher_id', 1)
    
    qr_session_id = str(uuid.uuid4())[:8]
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
        INSERT INTO events (event_name, event_date, start_time, end_time, venue, teacher_id, qr_session_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (event_name, event_date, start_time, end_time, venue, teacher_id, qr_session_id))
    db.commit()
    db.close()
    
    qr_data = json.dumps({'event_id': cursor.lastrowid, 'qr_session_id': qr_session_id, 'type': 'event'})
    qr = qrcode.make(qr_data)
    buffered = io.BytesIO()
    qr.save(buffered, format="PNG")
    qr_base64 = base64.b64encode(buffered.getvalue()).decode()
    
    return jsonify({'success': True, 'message': 'Event created', 'qr_code': f"data:image/png;base64,{qr_base64}"})

# ============================================
# TEACHER: GET COURSE REPORT
# ============================================
@app.route('/api/teacher/course-report/<int:course_id>', methods=['GET'])
def course_report(course_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT u.name as student_name, s.roll_no, a.date, a.status, a.method
        FROM attendance a
        JOIN students s ON a.student_id = s.id
        JOIN users u ON s.user_id = u.id
        WHERE a.course_id = %s
        ORDER BY a.date DESC
    """, (course_id,))
    report = cursor.fetchall()
    db.close()
    return jsonify(report)

# ============================================
# STUDENT: GET EVENTS
# ============================================
@app.route('/api/student/events', methods=['GET'])
def student_events():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM events WHERE event_date >= CURDATE() ORDER BY event_date ASC")
    events = cursor.fetchall()
    db.close()
    return jsonify(events)

# ============================================
# ============================================
# ADMIN APIs - ALL OF THEM
# ============================================
# ============================================

@app.route('/api/admin/users', methods=['GET'])
def admin_users():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT id, name, email, role FROM users")
    users = cursor.fetchall()
    db.close()
    return jsonify(users)

@app.route('/api/admin/teachers', methods=['GET'])
def admin_teachers():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT t.id, t.emp_id, t.department, u.name, u.email
        FROM teachers t
        JOIN users u ON t.user_id = u.id
    """)
    teachers = cursor.fetchall()
    db.close()
    return jsonify(teachers)

@app.route('/api/admin/students', methods=['GET'])
def admin_students():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT s.id, s.roll_no, s.batch, s.department, u.name, u.email
        FROM students s
        JOIN users u ON s.user_id = u.id
    """)
    students = cursor.fetchall()
    db.close()
    return jsonify(students)

@app.route('/api/admin/courses', methods=['GET'])
def admin_courses():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT c.*, u.name as teacher_name 
        FROM courses c
        JOIN teachers t ON c.teacher_id = t.id
        JOIN users u ON t.user_id = u.id
    """)
    courses = cursor.fetchall()
    db.close()
    return jsonify(courses)

@app.route('/api/admin/enrollments', methods=['GET'])
def admin_enrollments():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT e.id, s.roll_no, u.name as student_name, c.course_code, c.course_name
        FROM enrollments e
        JOIN students s ON e.student_id = s.id
        JOIN users u ON s.user_id = u.id
        JOIN courses c ON e.course_id = c.id
    """)
    enrollments = cursor.fetchall()
    db.close()
    return jsonify(enrollments)

@app.route('/api/admin/create-user', methods=['POST', 'OPTIONS'])
def admin_create_user():
    if request.method == 'OPTIONS':
        return '', 200
        
    data = request.json
    name = data.get('name')
    email = data.get('email')
    password = data.get('password', '123')
    role = data.get('role')
    extra = data.get('extra', {})
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute("INSERT INTO users (name, email, password, role) VALUES (%s, %s, %s, %s)",
                   (name, email, password, role))
    user_id = cursor.lastrowid
    db.commit()
    
    if role == 'student':
        cursor.execute("INSERT INTO students (user_id, roll_no, batch, department) VALUES (%s, %s, %s, %s)",
                       (user_id, extra.get('roll_no'), extra.get('batch'), extra.get('department')))
    elif role == 'teacher':
        cursor.execute("INSERT INTO teachers (user_id, emp_id, department) VALUES (%s, %s, %s)",
                       (user_id, extra.get('emp_id'), extra.get('department')))
    
    db.commit()
    db.close()
    return jsonify({'success': True, 'message': 'User created'})

@app.route('/api/admin/delete-user/<int:user_id>', methods=['DELETE', 'OPTIONS'])
def admin_delete_user(user_id):
    if request.method == 'OPTIONS':
        return '', 200
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM users WHERE id=%s", (user_id,))
    db.commit()
    db.close()
    return jsonify({'success': True, 'message': 'User deleted'})

@app.route('/api/admin/reset-password', methods=['POST', 'OPTIONS'])
def admin_reset_password():
    if request.method == 'OPTIONS':
        return '', 200
    
    data = request.json
    user_id = data.get('user_id')
    new_password = data.get('new_password', '123')
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute("UPDATE users SET password=%s WHERE id=%s", (new_password, user_id))
    db.commit()
    db.close()
    return jsonify({'success': True, 'message': 'Password reset'})

@app.route('/api/admin/create-course', methods=['POST', 'OPTIONS'])
def admin_create_course():
    if request.method == 'OPTIONS':
        return '', 200
        
    data = request.json
    db = get_db()
    cursor = db.cursor()
    cursor.execute("INSERT INTO courses (course_code, course_name, credits, teacher_id) VALUES (%s, %s, %s, %s)",
                   (data.get('course_code'), data.get('course_name'), data.get('credits'), data.get('teacher_id')))
    db.commit()
    db.close()
    return jsonify({'success': True, 'message': 'Course created'})

@app.route('/api/admin/delete-course/<int:course_id>', methods=['DELETE', 'OPTIONS'])
def admin_delete_course(course_id):
    if request.method == 'OPTIONS':
        return '', 200
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM courses WHERE id=%s", (course_id,))
    db.commit()
    db.close()
    return jsonify({'success': True, 'message': 'Course deleted'})

@app.route('/api/admin/enroll-student', methods=['POST', 'OPTIONS'])
def admin_enroll_student():
    if request.method == 'OPTIONS':
        return '', 200
        
    data = request.json
    db = get_db()
    cursor = db.cursor()
    cursor.execute("INSERT INTO enrollments (student_id, course_id) VALUES (%s, %s)",
                   (data.get('student_id'), data.get('course_id')))
    db.commit()
    db.close()
    return jsonify({'success': True, 'message': 'Student enrolled'})

@app.route('/api/admin/attendance-report', methods=['GET'])
def admin_attendance_report():
    student_id = request.args.get('student_id')
    course_id = request.args.get('course_id')
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    query = """
        SELECT u.name as student_name, s.roll_no, c.course_name, a.date, a.status, a.method
        FROM attendance a
        JOIN students s ON a.student_id = s.id
        JOIN users u ON s.user_id = u.id
        JOIN courses c ON a.course_id = c.id
        WHERE 1=1
    """
    params = []
    
    if student_id and student_id != 'all':
        query += " AND a.student_id = %s"
        params.append(student_id)
    if course_id and course_id != 'all':
        query += " AND a.course_id = %s"
        params.append(course_id)
    
    query += " ORDER BY a.date DESC"
    
    cursor.execute(query, params)
    report = cursor.fetchall()
    db.close()
    return jsonify(report)

# ============================================
# RUN APP
# ============================================
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)