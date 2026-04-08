from flask import Blueprint, request, jsonify, session
from models import Student, Course, Attendance, MedicalLeave, QRSession, Event
import json

student_bp = Blueprint('student', __name__)

def get_student_id():
    from models import Student as StudentModel
    student = StudentModel.get_by_user_id(session['user_id'])
    return student['id'] if student else None

@student_bp.route('/api/student/courses', methods=['GET'])
def get_courses():
    if 'user_id' not in session or session.get('role') != 'student':
        return jsonify({'error': 'Unauthorized'}), 401
    
    student_id = get_student_id()
    courses = Course.get_student_courses(student_id)
    return jsonify(courses)

@student_bp.route('/api/student/attendance', methods=['GET'])
def get_attendance():
    if 'user_id' not in session or session.get('role') != 'student':
        return jsonify({'error': 'Unauthorized'}), 401
    
    student_id = get_student_id()
    summary = Attendance.get_attendance_summary(student_id)
    records = Attendance.get_student_attendance(student_id)
    
    return jsonify({
        'summary': summary,
        'records': records
    })

@student_bp.route('/api/student/mark-attendance', methods=['POST'])
def mark_attendance():
    if 'user_id' not in session or session.get('role') != 'student':
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    qr_data = data.get('qr_data')
    
    try:
        qr_info = json.loads(qr_data)
        
        if qr_info.get('type') == 'event':
            # Handle event attendance
            event_id = qr_info.get('event_id')
            student_id = get_student_id()
            success = Event.mark_attendance(event_id, student_id)
            if success:
                return jsonify({'success': True, 'message': 'Event attendance marked!'})
            else:
                return jsonify({'success': False, 'error': 'Already marked for this event'}), 400
        else:
            # Handle regular class attendance
            session_id = qr_info.get('session_id')
            qr_session = QRSession.validate(session_id)
            
            if not qr_session:
                return jsonify({'success': False, 'error': 'QR code expired or invalid'}), 400
            
            student_id = get_student_id()
            success, message = Attendance.mark(student_id, qr_session['course_id'], 'present', 'qr', session_id)
            return jsonify({'success': success, 'message': message})
            
    except json.JSONDecodeError:
        return jsonify({'success': False, 'error': 'Invalid QR code'}), 400

@student_bp.route('/api/student/apply-leave', methods=['POST'])
def apply_leave():
    if 'user_id' not in session or session.get('role') != 'student':
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    start_date = data.get('start_date')
    end_date = data.get('end_date')
    reason = data.get('reason')
    
    student_id = get_student_id()
    leave_id = MedicalLeave.create(student_id, start_date, end_date, reason, None)
    
    return jsonify({'success': True, 'message': 'Leave request submitted', 'leave_id': leave_id})

@student_bp.route('/api/student/leaves', methods=['GET'])
def get_leaves():
    if 'user_id' not in session or session.get('role') != 'student':
        return jsonify({'error': 'Unauthorized'}), 401
    
    student_id = get_student_id()
    leaves = MedicalLeave.get_by_student(student_id)
    return jsonify(leaves)

@student_bp.route('/api/student/events', methods=['GET'])
def get_events():
    if 'user_id' not in session or session.get('role') != 'student':
        return jsonify({'error': 'Unauthorized'}), 401
    
    events = Event.get_all()
    return jsonify(events)