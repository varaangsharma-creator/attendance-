from flask import Blueprint, request, jsonify, session
from models import User, Student, Teacher, Course, Attendance

admin_bp = Blueprint('admin', __name__)

def is_admin():
    return 'user_id' in session and session.get('role') == 'admin'

@admin_bp.route('/api/admin/users', methods=['GET'])
def get_users():
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 401
    
    users = User.get_all()
    return jsonify(users)

@admin_bp.route('/api/admin/create-user', methods=['POST'])
def create_user():
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    name = data.get('name')
    email = data.get('email')
    password = data.get('password', '123')
    role = data.get('role')
    extra = data.get('extra', {})
    
    user_id = User.create(name, email, password, role)
    
    if role == 'student':
        Student.create(user_id, extra.get('roll_no'), extra.get('batch'), extra.get('department'))
    elif role == 'teacher':
        Teacher.create(user_id, extra.get('emp_id'), extra.get('department'))
    
    return jsonify({'success': True, 'message': 'User created successfully', 'user_id': user_id})

@admin_bp.route('/api/admin/delete-user/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 401
    
    User.delete(user_id)
    return jsonify({'success': True, 'message': 'User deleted'})

@admin_bp.route('/api/admin/reset-password', methods=['POST'])
def reset_password():
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    user_id = data.get('user_id')
    new_password = data.get('new_password', '123')
    
    User.reset_password(user_id, new_password)
    return jsonify({'success': True, 'message': 'Password reset successfully'})

@admin_bp.route('/api/admin/teachers', methods=['GET'])
def get_teachers():
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 401
    
    teachers = Teacher.get_all()
    return jsonify(teachers)

@admin_bp.route('/api/admin/students', methods=['GET'])
def get_students():
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 401
    
    students = Student.get_all()
    return jsonify(students)

@admin_bp.route('/api/admin/courses', methods=['GET'])
def get_courses():
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 401
    
    courses = Course.get_all()
    return jsonify(courses)

@admin_bp.route('/api/admin/create-course', methods=['POST'])
def create_course():
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    course_id = Course.create(
        data.get('course_code'),
        data.get('course_name'),
        data.get('credits'),
        data.get('teacher_id')
    )
    return jsonify({'success': True, 'message': 'Course created', 'course_id': course_id})

@admin_bp.route('/api/admin/delete-course/<int:course_id>', methods=['DELETE'])
def delete_course(course_id):
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 401
    
    Course.delete(course_id)
    return jsonify({'success': True, 'message': 'Course deleted'})

@admin_bp.route('/api/admin/enroll-student', methods=['POST'])
def enroll_student():
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    student_id = data.get('student_id')
    course_id = data.get('course_id')
    
    # Implementation for enrolling student in a course
    return jsonify({'success': True, 'message': 'Student enrolled successfully'})
@admin_bp.route('/api/admin/enroll-student', methods=['POST'])
def enroll_student():
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    student_id = data.get('student_id')
    course_id = data.get('course_id')
    
    success = Course.enroll_student(student_id, course_id)
    if success:
        return jsonify({'success': True, 'message': 'Student enrolled successfully'})
    else:
        return jsonify({'success': False, 'message': 'Already enrolled or invalid data'}), 400

@admin_bp.route('/api/admin/enrollments', methods=['GET'])
def get_enrollments():
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 401
    
    enrollments = Course.get_all_enrollments()
    return jsonify(enrollments)

@admin_bp.route('/api/admin/attendance-report', methods=['GET'])
def attendance_report():
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 401
    
    student_id = request.args.get('student_id')
    course_id = request.args.get('course_id')
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    query = """
        SELECT s.roll_no, u.name as student_name, c.course_code, c.course_name, 
               a.date, a.status, a.method
        FROM attendance a
        JOIN students s ON a.student_id = s.id
        JOIN users u ON s.user_id = u.id
        JOIN courses c ON a.course_id = c.id
        WHERE 1=1
    """
    params = []
    
    if student_id:
        query += " AND s.id = %s"
        params.append(student_id)
    if course_id:
        query += " AND c.id = %s"
        params.append(course_id)
    
    query += " ORDER BY a.date DESC"
    
    cursor.execute(query, params)
    report = cursor.fetchall()
    db.close()
    
    return jsonify(report)