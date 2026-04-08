from config import get_db
import bcrypt
from datetime import date, datetime, timedelta
import uuid

# ============================================
# USER MODEL
# ============================================
class User:
    @staticmethod
    def create(name, email, password, role):
        db = get_db()
        cursor = db.cursor()
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
        cursor.execute(
            "INSERT INTO users (name, email, password, role) VALUES (%s, %s, %s, %s)",
            (name, email, hashed, role)
        )
        db.commit()
        user_id = cursor.lastrowid
        db.close()
        return user_id
    
    @staticmethod
    def authenticate(email, password):
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        db.close()
        
        if user and bcrypt.checkpw(password.encode(), user['password'].encode()):
            return user
        return None
    
    @staticmethod
    def get_by_id(user_id):
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        db.close()
        return user
    
    @staticmethod
    def get_all():
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT id, name, email, role, created_at FROM users ORDER BY id")
        users = cursor.fetchall()
        db.close()
        return users
    
    @staticmethod
    def delete(user_id):
        db = get_db()
        cursor = db.cursor()
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        db.commit()
        db.close()
    
    @staticmethod
    def reset_password(user_id, new_password):
        db = get_db()
        cursor = db.cursor()
        hashed = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt())
        cursor.execute("UPDATE users SET password = %s WHERE id = %s", (hashed, user_id))
        db.commit()
        db.close()


# ============================================
# STUDENT MODEL
# ============================================
class Student:
    @staticmethod
    def create(user_id, roll_no, batch, department):
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO students (user_id, roll_no, batch, department) VALUES (%s, %s, %s, %s)",
            (user_id, roll_no, batch, department)
        )
        db.commit()
        student_id = cursor.lastrowid
        db.close()
        return student_id
    
    @staticmethod
    def get_by_user_id(user_id):
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM students WHERE user_id = %s", (user_id,))
        student = cursor.fetchone()
        db.close()
        return student
    
    @staticmethod
    def get_by_id(student_id):
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.*, u.name, u.email 
            FROM students s 
            JOIN users u ON s.user_id = u.id 
            WHERE s.id = %s
        """, (student_id,))
        student = cursor.fetchone()
        db.close()
        return student
    
    @staticmethod
    def get_all():
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.*, u.name, u.email 
            FROM students s 
            JOIN users u ON s.user_id = u.id
            ORDER BY s.roll_no
        """)
        students = cursor.fetchall()
        db.close()
        return students
    
    @staticmethod
    def search(search_term):
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.*, u.name, u.email 
            FROM students s 
            JOIN users u ON s.user_id = u.id
            WHERE u.name LIKE %s OR s.roll_no LIKE %s
            ORDER BY s.roll_no
        """, (f'%{search_term}%', f'%{search_term}%'))
        students = cursor.fetchall()
        db.close()
        return students


# ============================================
# TEACHER MODEL
# ============================================
class Teacher:
    @staticmethod
    def create(user_id, emp_id, department):
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO teachers (user_id, emp_id, department) VALUES (%s, %s, %s)",
            (user_id, emp_id, department)
        )
        db.commit()
        teacher_id = cursor.lastrowid
        db.close()
        return teacher_id
    
    @staticmethod
    def get_by_user_id(user_id):
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM teachers WHERE user_id = %s", (user_id,))
        teacher = cursor.fetchone()
        db.close()
        return teacher
    
    @staticmethod
    def get_by_id(teacher_id):
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT t.*, u.name, u.email 
            FROM teachers t 
            JOIN users u ON t.user_id = u.id 
            WHERE t.id = %s
        """, (teacher_id,))
        teacher = cursor.fetchone()
        db.close()
        return teacher
    
    @staticmethod
    def get_all():
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT t.*, u.name, u.email 
            FROM teachers t 
            JOIN users u ON t.user_id = u.id
        """)
        teachers = cursor.fetchall()
        db.close()
        return teachers


# ============================================
# COURSE MODEL
# ============================================
class Course:
    @staticmethod
    def create(course_code, course_name, credits, teacher_id):
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO courses (course_code, course_name, credits, teacher_id) VALUES (%s, %s, %s, %s)",
            (course_code, course_name, credits, teacher_id)
        )
        db.commit()
        course_id = cursor.lastrowid
        db.close()
        return course_id
    
    @staticmethod
    def get_all():
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT c.*, t.emp_id, u.name as teacher_name 
            FROM courses c 
            JOIN teachers t ON c.teacher_id = t.id
            JOIN users u ON t.user_id = u.id
        """)
        courses = cursor.fetchall()
        db.close()
        return courses
    
    @staticmethod
    def get_by_teacher(teacher_id):
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM courses WHERE teacher_id = %s", (teacher_id,))
        courses = cursor.fetchall()
        db.close()
        return courses
    
    @staticmethod
    def get_by_id(course_id):
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM courses WHERE id = %s", (course_id,))
        course = cursor.fetchone()
        db.close()
        return course
    
    @staticmethod
    def update(course_id, course_code, course_name, credits, teacher_id):
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "UPDATE courses SET course_code=%s, course_name=%s, credits=%s, teacher_id=%s WHERE id=%s",
            (course_code, course_name, credits, teacher_id, course_id)
        )
        db.commit()
        db.close()
    
    @staticmethod
    def delete(course_id):
        db = get_db()
        cursor = db.cursor()
        cursor.execute("DELETE FROM courses WHERE id = %s", (course_id,))
        db.commit()
        db.close()
    
    @staticmethod
    def enroll_student(student_id, course_id):
        db = get_db()
        cursor = db.cursor()
        try:
            cursor.execute(
                "INSERT INTO enrollments (student_id, course_id) VALUES (%s, %s)",
                (student_id, course_id)
            )
            db.commit()
            success = True
        except:
            success = False
        db.close()
        return success
    
    @staticmethod
    def remove_enrollment(student_id, course_id):
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "DELETE FROM enrollments WHERE student_id=%s AND course_id=%s",
            (student_id, course_id)
        )
        db.commit()
        db.close()
    
    @staticmethod
    def get_student_courses(student_id):
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT c.* FROM courses c
            JOIN enrollments e ON c.id = e.course_id
            WHERE e.student_id = %s
        """, (student_id,))
        courses = cursor.fetchall()
        db.close()
        return courses
    
    @staticmethod
    def get_enrolled_students(course_id):
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.*, u.name, u.email 
            FROM students s
            JOIN users u ON s.user_id = u.id
            JOIN enrollments e ON s.id = e.student_id
            WHERE e.course_id = %s
        """, (course_id,))
        students = cursor.fetchall()
        db.close()
        return students
    
    @staticmethod
    def get_all_enrollments():
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT e.id, s.roll_no, u.name as student_name, c.course_code, c.course_name
            FROM enrollments e
            JOIN students s ON e.student_id = s.id
            JOIN users u ON s.user_id = u.id
            JOIN courses c ON e.course_id = c.id
            ORDER BY s.roll_no
        """)
        enrollments = cursor.fetchall()
        db.close()
        return enrollments


# ============================================
# ATTENDANCE MODEL
# ============================================
class Attendance:
    @staticmethod
    def mark(student_id, course_id, status, method, session_id=None):
        db = get_db()
        cursor = db.cursor()
        today = date.today()
        
        cursor.execute(
            "SELECT id FROM attendance WHERE student_id = %s AND course_id = %s AND date = %s",
            (student_id, course_id, today)
        )
        existing = cursor.fetchone()
        
        if existing:
            db.close()
            return False, "Already marked for this course today"
        
        cursor.execute(
            """INSERT INTO attendance (student_id, course_id, date, status, method, session_id) 
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (student_id, course_id, today, status, method, session_id)
        )
        db.commit()
        db.close()
        return True, "Attendance marked successfully"
    
    @staticmethod
    def get_student_attendance(student_id):
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT a.*, c.course_name, c.course_code 
            FROM attendance a
            JOIN courses c ON a.course_id = c.id
            WHERE a.student_id = %s
            ORDER BY a.date DESC
        """, (student_id,))
        records = cursor.fetchall()
        db.close()
        return records
    
    @staticmethod
    def get_student_course_attendance(student_id, course_id):
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT * FROM attendance 
            WHERE student_id = %s AND course_id = %s
            ORDER BY date DESC
        """, (student_id, course_id))
        records = cursor.fetchall()
        db.close()
        return records
    
    @staticmethod
    def get_course_attendance(course_id):
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.roll_no, u.name, a.status, a.date, a.method
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            JOIN users u ON s.user_id = u.id
            WHERE a.course_id = %s
            ORDER BY a.date DESC, s.roll_no
        """, (course_id,))
        records = cursor.fetchall()
        db.close()
        return records
    
    @staticmethod
    def get_attendance_summary(student_id):
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT 
                c.id as course_id,
                c.course_name,
                c.course_code,
                COUNT(a.id) as total_classes,
                SUM(CASE WHEN a.status = 'present' THEN 1 ELSE 0 END) as present_count,
                SUM(CASE WHEN a.status = 'late' THEN 1 ELSE 0 END) as late_count,
                SUM(CASE WHEN a.status = 'medical' THEN 1 ELSE 0 END) as medical_count
            FROM courses c
            JOIN enrollments e ON c.id = e.course_id
            LEFT JOIN attendance a ON c.id = a.course_id AND a.student_id = %s
            WHERE e.student_id = %s
            GROUP BY c.id
        """, (student_id, student_id))
        summary = cursor.fetchall()
        
        for item in summary:
            total = item['total_classes'] or 0
            present = item['present_count'] or 0
            item['percentage'] = round((present / total * 100), 2) if total > 0 else 0
            item['total_classes'] = total
            item['present_count'] = present
        
        db.close()
        return summary


# ============================================
# MEDICAL LEAVE MODEL
# ============================================
class MedicalLeave:
    @staticmethod
    def create(student_id, start_date, end_date, reason, certificate_path):
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            """INSERT INTO medical_leaves (student_id, start_date, end_date, reason, certificate_path) 
               VALUES (%s, %s, %s, %s, %s)""",
            (student_id, start_date, end_date, reason, certificate_path)
        )
        db.commit()
        leave_id = cursor.lastrowid
        db.close()
        return leave_id
    
    @staticmethod
    def get_pending():
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT ml.*, s.roll_no, u.name as student_name, u.email as student_email
            FROM medical_leaves ml
            JOIN students s ON ml.student_id = s.id
            JOIN users u ON s.user_id = u.id
            WHERE ml.status = 'pending'
            ORDER BY ml.created_at DESC
        """)
        leaves = cursor.fetchall()
        db.close()
        return leaves
    
    @staticmethod
    def get_by_student(student_id):
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT * FROM medical_leaves 
            WHERE student_id = %s 
            ORDER BY created_at DESC
        """, (student_id,))
        leaves = cursor.fetchall()
        db.close()
        return leaves
    
    @staticmethod
    def approve(leave_id, teacher_id):
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "UPDATE medical_leaves SET status = 'approved', approved_by = %s, approved_at = NOW() WHERE id = %s",
            (teacher_id, leave_id)
        )
        db.commit()
        
        # Get leave details to update attendance
        cursor.execute("SELECT student_id, start_date, end_date FROM medical_leaves WHERE id = %s", (leave_id,))
        leave = cursor.fetchone()
        
        if leave:
            current_date = leave[1]
            end_date = leave[2]
            student_id = leave[0]
            
            # Get all courses the student is enrolled in
            cursor.execute("SELECT course_id FROM enrollments WHERE student_id = %s", (student_id,))
            courses = cursor.fetchall()
            
            while current_date <= end_date:
                for course in courses:
                    cursor.execute("""
                        UPDATE attendance SET status = 'medical' 
                        WHERE student_id = %s AND course_id = %s AND date = %s
                    """, (student_id, course[0], current_date))
                current_date += timedelta(days=1)
            db.commit()
        
        db.close()
    
    @staticmethod
    def reject(leave_id, teacher_id, reason):
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            """UPDATE medical_leaves 
               SET status = 'rejected', rejection_reason = %s, approved_by = %s, approved_at = NOW() 
               WHERE id = %s""",
            (reason, teacher_id, leave_id)
        )
        db.commit()
        db.close()


# ============================================
# QR SESSION MODEL
# ============================================
class QRSession:
    @staticmethod
    def create(course_id, teacher_id, expires_at):
        session_id = str(uuid.uuid4())[:8]
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO qr_sessions (session_id, course_id, teacher_id, expires_at) VALUES (%s, %s, %s, %s)",
            (session_id, course_id, teacher_id, expires_at)
        )
        db.commit()
        db.close()
        return session_id
    
    @staticmethod
    def validate(session_id):
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM qr_sessions WHERE session_id = %s AND expires_at > NOW() AND is_active = TRUE",
            (session_id,)
        )
        session = cursor.fetchone()
        db.close()
        return session


# ============================================
# EVENT MODEL
# ============================================
class Event:
    @staticmethod
    def create(event_name, event_date, start_time, end_time, venue, teacher_id):
        db = get_db()
        cursor = db.cursor()
        qr_session_id = str(uuid.uuid4())[:8]
        
        cursor.execute(
            """INSERT INTO events (event_name, event_date, start_time, end_time, venue, teacher_id, qr_session_id) 
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (event_name, event_date, start_time, end_time, venue, teacher_id, qr_session_id)
        )
        db.commit()
        event_id = cursor.lastrowid
        db.close()
        return event_id, qr_session_id
    
    @staticmethod
    def get_all():
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT e.*, u.name as teacher_name 
            FROM events e
            JOIN teachers t ON e.teacher_id = t.id
            JOIN users u ON t.user_id = u.id
            WHERE e.event_date >= CURDATE()
            ORDER BY e.event_date ASC
        """)
        events = cursor.fetchall()
        db.close()
        return events
    
    @staticmethod
    def get_by_teacher(teacher_id):
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT * FROM events 
            WHERE teacher_id = %s AND event_date >= CURDATE()
            ORDER BY event_date ASC
        """, (teacher_id,))
        events = cursor.fetchall()
        db.close()
        return events
    
    @staticmethod
    def mark_attendance(event_id, student_id):
        db = get_db()
        cursor = db.cursor()
        try:
            cursor.execute(
                "INSERT INTO event_attendance (event_id, student_id) VALUES (%s, %s)",
                (event_id, student_id)
            )
            db.commit()
            success = True
        except:
            success = False
        db.close()
        return success