from flask import Blueprint, request, jsonify, session
from models import Teacher, Course, Attendance, MedicalLeave, QRSession, Event, Student
from config import Config
from datetime import datetime, timedelta
import qrcode
import io
import base64
import json

teacher_bp = Blueprint('teacher', __name__)

def get_teacher_id():
    from models import Teacher as TeacherModel
    teacher = TeacherModel.get_by_user_id(session['user_id'])
    return teacher['id'] if teacher else None

@teacher_bp.route('/api/teacher/courses', methods=['GET'])
def get_courses():
    if 'user_id' not in session or session.get('role') != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 401
    
    teacher_id = get_teacher_id()
    courses = Course.get_by_teacher(teacher_id)
    return jsonify(courses)

@teacher_bp.route('/api/teacher/generate-qr', methods=['POST'])
def generate_qr():
    if 'user_id' not in session or session.get('role') != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    course_id = data.get('course_id')
    
    teacher_id = get_teacher_id()
    expires_at = datetime.now() + timedelta(minutes=Config.QR_VALIDITY_MINUTES)
    session_id = QRSession.create(course_id, teacher_id, expires_at)
    
    qr_data = {
        'session_id': session_id,
        'course_id': course_id,
        'expires_at': expires_at.isoformat()
    }
    
    qr_json = json.dumps(qr_data)
    qr = qrcode.make(qr_json)
    buffered = io.BytesIO()
    qr.save(buffered, format="PNG")
    qr_base64 = base64.b64encode(buffered.getvalue()).decode()
    
    return jsonify({
        'qr_code': f"data:image/png;base64,{qr_base64}",
        'session_id': session_id,
        'expires_at': expires_at.isoformat()
    })

@teacher_bp.route('/api/teacher/students', methods=['GET'])
def get_students():
    if 'user_id' not in session or session.get('role') != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 401
    
    students = Student.get_all()
    return jsonify(students)

@teacher_bp.route('/api/teacher/manual-attendance', methods=['POST'])
def manual_attendance():
    if 'user_id' not in session or session.get('role') != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    student_id = data.get('student_id')
    course_id = data.get('course_id')
    status = data.get('status')
    
    success, message = Attendance.mark(student_id, course_id, status, 'manual')
    return jsonify({'success': success, 'message': message})

@teacher_bp.route('/api/teacher/medical-leaves', methods=['GET'])
def get_medical_leaves():
    if 'user_id' not in session or session.get('role') != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 401
    
    leaves = MedicalLeave.get_pending()
    return jsonify(leaves)

@teacher_bp.route('/api/teacher/approve-leave', methods=['POST'])
def approve_leave():
    if 'user_id' not in session or session.get('role') != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    leave_id = data.get('leave_id')
    action = data.get('action')
    reason = data.get('reason')
    
    teacher_id = get_teacher_id()
    
    if action == 'approve':
        MedicalLeave.approve(leave_id, teacher_id)
        return jsonify({'success': True, 'message': 'Leave approved'})
    else:
        MedicalLeave.reject(leave_id, teacher_id, reason)
        return jsonify({'success': True, 'message': 'Leave rejected'})

@teacher_bp.route('/api/teacher/create-event', methods=['POST'])
def create_event():
    if 'user_id' not in session or session.get('role') != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    event_name = data.get('event_name')
    event_date = data.get('event_date')
    start_time = data.get('start_time')
    end_time = data.get('end_time')
    venue = data.get('venue')
    
    teacher_id = get_teacher_id()
    event_id, qr_session_id = Event.create(event_name, event_date, start_time, end_time, venue, teacher_id)
    
    # Generate QR for event
    qr_data = {
        'event_id': event_id,
        'qr_session_id': qr_session_id,
        'type': 'event'
    }
    
    qr_json = json.dumps(qr_data)
    qr = qrcode.make(qr_json)
    buffered = io.BytesIO()
    qr.save(buffered, format="PNG")
    qr_base64 = base64.b64encode(buffered.getvalue()).decode()
    
    return jsonify({
        'success': True,
        'message': 'Event created successfully',
        'qr_code': f"data:image/png;base64,{qr_base64}"
    })

@teacher_bp.route('/api/teacher/events', methods=['GET'])
def get_events():
    if 'user_id' not in session or session.get('role') != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 401
    
    events = Event.get_all()
    return jsonify(events)

@teacher_bp.route('/api/teacher/course-report/<int:course_id>', methods=['GET'])
def course_report(course_id):
    if 'user_id' not in session or session.get('role') != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 401
    
    report = Attendance.get_course_attendance(course_id)
    return jsonify(report)