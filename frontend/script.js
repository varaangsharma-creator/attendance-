// ============================================
// API Configuration
// ============================================
const API_URL = 'https://attendance-backend-kzjc.onrender.com';

// ============================================
// Global Variables
// ============================================
let currentUser = null;
let html5QrCode = null;

// ============================================
// Page Detection and Initialization
// ============================================
document.addEventListener('DOMContentLoaded', function() {
    const path = window.location.pathname;
    
    if (path.includes('teacher.html')) {
        initTeacherDashboard();
    } else if (path.includes('student.html')) {
        initStudentDashboard();
    } else if (path.includes('admin.html')) {
        initAdminDashboard();
    } else {
        initLoginPage();
    }
});

// ============================================
// LOGIN PAGE
// ============================================
function initLoginPage() {
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            await login();
        });
    }
}

async function login() {
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    
    try {
        const response = await fetch(`${API_URL}/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });
        
        const data = await response.json();
        
        if (data.success) {
            currentUser = data.user;
            localStorage.setItem('user', JSON.stringify(currentUser));
            
            if (currentUser.role === 'admin') {
                window.location.href = 'admin.html';
            } else if (currentUser.role === 'teacher') {
                window.location.href = 'teacher.html';
            } else {
                window.location.href = 'student.html';
            }
        } else {
            alert('Login failed! ' + (data.error || 'Invalid credentials'));
        }
    } catch (error) {
        console.error('Login error:', error);
        alert('Cannot connect to server. Make sure backend is running on port 5000');
    }
}

async function logout() {
    try {
        await fetch(`${API_URL}/logout`, { method: 'POST' });
    } catch (error) {
        console.error('Logout error:', error);
    }
    localStorage.removeItem('user');
    window.location.href = 'index.html';
}

// ============================================
// TEACHER DASHBOARD
// ============================================
async function initTeacherDashboard() {
    const storedUser = localStorage.getItem('user');
    if (!storedUser) {
        window.location.href = 'index.html';
        return;
    }
    
    currentUser = JSON.parse(storedUser);
    document.getElementById('userName').innerText = currentUser.name;
    
    await loadTeacherCourses();
    await loadTeacherStudents();
    await loadPendingLeaves();
    
    setupTeacherEventListeners();
}

function setupTeacherEventListeners() {
    document.querySelectorAll('.nav-menu li').forEach(item => {
        item.addEventListener('click', () => {
            document.querySelectorAll('.nav-menu li').forEach(li => li.classList.remove('active'));
            item.classList.add('active');
            const tab = item.getAttribute('data-tab');
            document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
            document.getElementById(`${tab}Tab`).classList.add('active');
        });
    });
    
    const generateBtn = document.getElementById('generateQRBtn');
    if (generateBtn) generateBtn.addEventListener('click', generateQR);
    
    const manualBtn = document.getElementById('markManualBtn');
    if (manualBtn) manualBtn.addEventListener('click', markManualAttendance);
    
    const eventBtn = document.getElementById('createEventBtn');
    if (eventBtn) eventBtn.addEventListener('click', createEvent);
    
    const reportBtn = document.getElementById('generateReportBtn');
    if (reportBtn) reportBtn.addEventListener('click', generateReport);
    
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) logoutBtn.addEventListener('click', logout);
}

async function loadTeacherCourses() {
    try {
        const response = await fetch(`${API_URL}/teacher/courses`);
        const courses = await response.json();
        
        const courseSelect = document.getElementById('courseSelect');
        const manualCourseSelect = document.getElementById('manualCourseSelect');
        const reportCourseSelect = document.getElementById('reportCourseSelect');
        
        if (courseSelect) {
            courseSelect.innerHTML = '<option value="">-- Select Course --</option>';
            courses.forEach(course => {
                courseSelect.innerHTML += `<option value="${course.id}">${course.course_name} (${course.course_code})</option>`;
            });
        }
        
        if (manualCourseSelect) {
            manualCourseSelect.innerHTML = '<option value="">-- Select Course --</option>';
            courses.forEach(course => {
                manualCourseSelect.innerHTML += `<option value="${course.id}">${course.course_name}</option>`;
            });
        }
        
        if (reportCourseSelect) {
            reportCourseSelect.innerHTML = '<option value="">-- Select Course --</option>';
            courses.forEach(course => {
                reportCourseSelect.innerHTML += `<option value="${course.id}">${course.course_name}</option>`;
            });
        }
    } catch (error) {
        console.error('Error loading courses:', error);
    }
}

async function loadTeacherStudents() {
    try {
        const response = await fetch(`${API_URL}/teacher/students`);
        const students = await response.json();
        
        const studentSelect = document.getElementById('manualStudentSelect');
        if (studentSelect) {
            studentSelect.innerHTML = '<option value="">-- Select Student --</option>';
            students.forEach(student => {
                studentSelect.innerHTML += `<option value="${student.id}">${student.name} (${student.roll_no})</option>`;
            });
        }
    } catch (error) {
        console.error('Error loading students:', error);
    }
}

async function generateQR() {
    const courseId = document.getElementById('courseSelect').value;
    
    if (!courseId) {
        alert('Please select a course');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/teacher/generate-qr`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ course_id: courseId, teacher_id: 1 })
        });
        
        const data = await response.json();
        
        const qrDisplay = document.getElementById('qrDisplay');
        qrDisplay.innerHTML = `<img src="${data.qr_code}" alt="QR Code"><p>QR valid for 15 minutes</p>`;
    } catch (error) {
        console.error('Error generating QR:', error);
        alert('Error generating QR code');
    }
}

async function markManualAttendance() {
    const studentId = document.getElementById('manualStudentSelect').value;
    const courseId = document.getElementById('manualCourseSelect').value;
    const status = document.getElementById('manualStatusSelect').value;
    
    if (!studentId || !courseId) {
        alert('Please select both student and course');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/teacher/manual-attendance`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ student_id: parseInt(studentId), course_id: parseInt(courseId), status })
        });
        
        const data = await response.json();
        const resultDiv = document.getElementById('manualResult');
        resultDiv.innerHTML = `<div class="success">${data.message}</div>`;
        setTimeout(() => resultDiv.innerHTML = '', 3000);
    } catch (error) {
        console.error('Error:', error);
        alert('Error marking attendance');
    }
}

async function loadPendingLeaves() {
    try {
        const response = await fetch(`${API_URL}/teacher/medical-leaves`);
        const leaves = await response.json();
        const container = document.getElementById('leaveRequestsList');
        if (!container) return;
        
        if (leaves.length === 0) {
            container.innerHTML = '<p>No pending leave requests</p>';
            return;
        }
        
        let html = '';
        leaves.forEach(leave => {
            html += `<div class="request-item">
                        <div><strong>${leave.student_name}</strong><br>${leave.start_date} to ${leave.end_date}<br>${leave.reason}</div>
                        <div>
                            <button onclick="approveLeave(${leave.id}, 'approve')">Approve</button>
                            <button onclick="approveLeave(${leave.id}, 'reject')">Reject</button>
                        </div>
                    </div>`;
        });
        container.innerHTML = html;
    } catch (error) {
        console.error('Error loading leaves:', error);
    }
}

async function approveLeave(leaveId, action) {
    try {
        const response = await fetch(`${API_URL}/teacher/approve-leave`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ leave_id: leaveId, action })
        });
        const data = await response.json();
        if (data.success) {
            alert('Leave ' + action + 'd successfully');
            loadPendingLeaves();
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

async function createEvent() {
    const eventName = document.getElementById('eventName').value;
    const eventDate = document.getElementById('eventDate').value;
    const startTime = document.getElementById('eventStartTime').value;
    const endTime = document.getElementById('eventEndTime').value;
    const venue = document.getElementById('eventVenue').value;
    
    if (!eventName || !eventDate || !startTime || !endTime) {
        alert('Please fill all required fields');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/teacher/create-event`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ event_name: eventName, event_date: eventDate, start_time: startTime, end_time: endTime, venue, teacher_id: 1 })
        });
        
        const data = await response.json();
        const resultDiv = document.getElementById('eventResult');
        if (data.success) {
            resultDiv.innerHTML = `<div class="success">${data.message}</div>`;
            if (data.qr_code) {
                resultDiv.innerHTML += `<div><img src="${data.qr_code}" alt="Event QR" style="max-width:150px;"></div>`;
            }
        }
        setTimeout(() => resultDiv.innerHTML = '', 5000);
    } catch (error) {
        console.error('Error:', error);
        alert('Error creating event');
    }
}

async function generateReport() {
    const courseId = document.getElementById('reportCourseSelect').value;
    if (!courseId) {
        alert('Please select a course');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/teacher/course-report/${courseId}`);
        const report = await response.json();
        const container = document.getElementById('reportResult');
        
        if (report.length === 0) {
            container.innerHTML = '<p>No records found</p>';
            return;
        }
        
        let html = '<table><th>Student</th><th>Roll No</th><th>Date</th><th>Status</th><th>Method</th></tr>';
        report.forEach(r => {
            html += `<tr><td>${r.student_name}</td><td>${r.roll_no}</td><td>${r.date}</td><td>${r.status}</td><td>${r.method}</td></tr>`;
        });
        container.innerHTML = `<table>${html}</table>`;
    } catch (error) {
        console.error('Error:', error);
        alert('Error generating report');
    }
}

// ============================================
// STUDENT DASHBOARD
// ============================================
async function initStudentDashboard() {
    const storedUser = localStorage.getItem('user');
    if (!storedUser) {
        window.location.href = 'index.html';
        return;
    }
    
    currentUser = JSON.parse(storedUser);
    document.getElementById('userName').innerText = currentUser.name;
    
    await loadStudentAttendance();
    await loadStudentLeaves();
    await loadStudentEvents();
    
    setupStudentEventListeners();
    startStudentQRScanner();
}

function setupStudentEventListeners() {
    document.querySelectorAll('.nav-menu li').forEach(item => {
        item.addEventListener('click', () => {
            document.querySelectorAll('.nav-menu li').forEach(li => li.classList.remove('active'));
            item.classList.add('active');
            const tab = item.getAttribute('data-tab');
            document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
            document.getElementById(`${tab}Tab`).classList.add('active');
            if (tab === 'scan') setTimeout(() => startStudentQRScanner(), 500);
        });
    });
    
    const applyBtn = document.getElementById('applyLeaveBtn');
    if (applyBtn) applyBtn.addEventListener('click', applyMedicalLeave);
    
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) logoutBtn.addEventListener('click', logout);
}

async function loadStudentAttendance() {
    try {
        const response = await fetch(`${API_URL}/student/attendance?student_id=1`);
        const data = await response.json();
        
        const statsContainer = document.getElementById('attendanceStats');
        if (statsContainer && data.summary) {
            let html = '';
            data.summary.forEach(course => {
                html += `<div class="stat-card"><div class="stat-number">${course.percentage}%</div><div class="stat-label">${course.course_name}</div></div>`;
            });
            statsContainer.innerHTML = html || '<p>No records</p>';
        }
        
        const recordsContainer = document.getElementById('attendanceList');
        if (recordsContainer && data.records) {
            let html = '';
            data.records.forEach(record => {
                let displayDate = new Date(record.date).toLocaleDateString();
html += `<div class="attendance-item">${displayDate} - ${record.course_name} - ${record.status}</div>`;
            });
            recordsContainer.innerHTML = html || '<p>No records</p>';
        }
    } catch (error) {
        console.error('Error loading attendance:', error);
    }
}

async function loadStudentLeaves() {
    try {
        const response = await fetch(`${API_URL}/student/leaves?student_id=1`);
        const leaves = await response.json();
        const container = document.getElementById('leaveHistory');
        if (!container) return;
        
        if (leaves.length === 0) {
            container.innerHTML = '<p>No leave requests</p>';
            return;
        }
        
        let html = '';
        leaves.forEach(leave => {
            html += `<div class="attendance-item">${leave.start_date} to ${leave.end_date} - ${leave.status} - ${leave.reason}</div>`;
        });
        container.innerHTML = html;
    } catch (error) {
        console.error('Error loading leaves:', error);
    }
}

async function loadStudentEvents() {
    try {
        const response = await fetch(`${API_URL}/student/events`);
        const events = await response.json();
        const container = document.getElementById('eventsList');
        if (!container) return;
        
        if (events.length === 0) {
            container.innerHTML = '<p>No upcoming events</p>';
            return;
        }
        
        let html = '';
        events.forEach(event => {
            html += `<div class="event-item"><strong>${event.event_name}</strong><br>Date: ${event.event_date}<br>Venue: ${event.venue || 'TBA'}</div>`;
        });
        container.innerHTML = html;
    } catch (error) {
        console.error('Error loading events:', error);
    }
}

function startStudentQRScanner() {
    const readerElement = document.getElementById('reader');
    if (!readerElement) {
        console.error('Reader element not found');
        return;
    }
    
    // Stop existing scanner if any
    if (html5QrCode) {
        html5QrCode.stop().then(() => {
            html5QrCode = null;
            initNewScanner();
        }).catch(err => {
            console.log("Stop error:", err);
            html5QrCode = null;
            initNewScanner();
        });
    } else {
        initNewScanner();
    }
    
    function initNewScanner() {
        // Clear the container
        readerElement.innerHTML = '';
        
        html5QrCode = new Html5Qrcode("reader");
        
        const config = {
            fps: 10,
            qrbox: { width: 200, height: 200 },
            aspectRatio: 1.0,
            showTorchButton: false,
            showZoomSlider: false,
            defaultZoomValue: 2,
            supportedScanTypes: [Html5QrcodeScanType.SCAN_TYPE_CAMERA]
        };
        
        html5QrCode.start(
            { facingMode: "environment" },
            config,
            onScanSuccess,
            onScanFailure
        ).catch(err => {
            console.error("Camera error:", err);
            document.getElementById('scanResult').innerHTML = '<div class="error">Cannot access camera. Please allow camera permission and refresh.</div>';
            
            // Try with back camera as fallback
            setTimeout(() => {
                html5QrCode.start(
                    { facingMode: { exact: "environment" } },
                    config,
                    onScanSuccess,
                    onScanFailure
                ).catch(err2 => {
                    console.error("Fallback camera error:", err2);
                    document.getElementById('scanResult').innerHTML = '<div class="error">No camera found. Please use a device with a camera.</div>';
                });
            }, 1000);
        });
    }
    
    async function onScanSuccess(decodedText) {
        try {
            // Stop scanner temporarily to prevent multiple scans
            if (html5QrCode) {
                await html5QrCode.stop();
            }
            
            const response = await fetch(`${API_URL}/student/mark-attendance`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ student_id: 1, qr_data: decodedText })
            });
            
            const data = await response.json();
            const resultDiv = document.getElementById('scanResult');
            
            if (data.success) {
                resultDiv.innerHTML = `<div class="success">${data.message}</div>`;
                await loadStudentAttendance();
            } else {
                resultDiv.innerHTML = `<div class="error">${data.error}</div>`;
            }
            
            setTimeout(() => {
                resultDiv.innerHTML = '';
            }, 3000);
            
            // Restart scanner after 3 seconds
            setTimeout(() => {
                if (html5QrCode) {
                    html5QrCode.start(
                        { facingMode: "environment" },
                        { fps: 10, qrbox: { width: 200, height: 200 } },
                        onScanSuccess,
                        onScanFailure
                    ).catch(err => console.log("Restart error:", err));
                }
            }, 3500);
            
        } catch (error) {
            console.error('Error marking attendance:', error);
            document.getElementById('scanResult').innerHTML = '<div class="error">Error marking attendance</div>';
            
            // Restart scanner
            setTimeout(() => {
                if (html5QrCode) {
                    html5QrCode.start(
                        { facingMode: "environment" },
                        { fps: 10, qrbox: { width: 200, height: 200 } },
                        onScanSuccess,
                        onScanFailure
                    ).catch(err => console.log("Restart error:", err));
                }
            }, 2000);
        }
    }
    
    function onScanFailure(error) {
        // Silent - keep scanning
        // Only log occasionally to avoid console spam
        if (Math.random() < 0.01) {
            console.log("Scanning...");
        }
    }
}

async function applyMedicalLeave() {
    const startDate = document.getElementById('leaveStartDate').value;
    const endDate = document.getElementById('leaveEndDate').value;
    const reason = document.getElementById('leaveReason').value;
    
    if (!startDate || !endDate || !reason) {
        alert('Please fill all fields');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/student/apply-leave`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ student_id: 1, start_date: startDate, end_date: endDate, reason })
        });
        const data = await response.json();
        const resultDiv = document.getElementById('leaveResult');
        if (data.success) {
            resultDiv.innerHTML = `<div class="success">${data.message}</div>`;
            document.getElementById('leaveStartDate').value = '';
            document.getElementById('leaveEndDate').value = '';
            document.getElementById('leaveReason').value = '';
            await loadStudentLeaves();
        }
        setTimeout(() => resultDiv.innerHTML = '', 3000);
    } catch (error) {
        console.error('Error:', error);
        alert('Error applying leave');
    }
}

// ============================================
// ADMIN DASHBOARD
// ============================================
async function initAdminDashboard() {
    const storedUser = localStorage.getItem('user');
    if (!storedUser || JSON.parse(storedUser).role !== 'admin') {
        window.location.href = 'index.html';
        return;
    }
    
    currentUser = JSON.parse(storedUser);
    document.getElementById('userName').innerText = currentUser.name;
    
    await loadAdminUsers();
    await loadAdminTeachers();
    await loadAdminStudents();
    await loadAdminCourses();
    await loadAdminEnrollments();
    
    setupAdminEventListeners();
}

function setupAdminEventListeners() {
    document.querySelectorAll('.nav-menu li').forEach(item => {
        item.addEventListener('click', () => {
            document.querySelectorAll('.nav-menu li').forEach(li => li.classList.remove('active'));
            item.classList.add('active');
            const tab = item.getAttribute('data-tab');
            document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
            document.getElementById(`${tab}Tab`).classList.add('active');
        });
    });
    
    const roleSelect = document.getElementById('newRole');
    if (roleSelect) {
        roleSelect.addEventListener('change', () => {
            document.getElementById('studentFields').style.display = roleSelect.value === 'student' ? 'block' : 'none';
            document.getElementById('teacherFields').style.display = roleSelect.value === 'teacher' ? 'block' : 'none';
        });
    }
    
    const createUserBtn = document.getElementById('createUserBtn');
    if (createUserBtn) createUserBtn.addEventListener('click', adminCreateUser);
    
    const createCourseBtn = document.getElementById('createCourseBtn');
    if (createCourseBtn) createCourseBtn.addEventListener('click', adminCreateCourse);
    
    const enrollBtn = document.getElementById('enrollBtn');
    if (enrollBtn) enrollBtn.addEventListener('click', adminEnrollStudent);
    
    const generateReportBtn = document.getElementById('generateAdminReportBtn');
    if (generateReportBtn) generateReportBtn.addEventListener('click', adminGenerateReport);
    
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) logoutBtn.addEventListener('click', logout);
}

async function loadAdminUsers() {
    try {
        const response = await fetch(`${API_URL}/admin/users`);
        const users = await response.json();
        const container = document.getElementById('usersList');
        if (!container) return;
        
        let html = '<table><th>ID</th><th>Name</th><th>Email</th><th>Role</th><th>Actions</th></tr>';
        users.forEach(user => {
            html += `<tr>
                        <td>${user.id}</td>
                        <td>${user.name}</td>
                        <td>${user.email}</td>
                        <td>${user.role}</td>
                        <td>
                            <button onclick="adminResetPassword(${user.id})">Reset Pwd</button>
                            <button onclick="adminDeleteUser(${user.id})">Delete</button>
                        </td>
                     </tr>`;
        });
        container.innerHTML = `<table>${html}</table>`;
    } catch (error) {
        console.error('Error loading users:', error);
    }
}

async function loadAdminTeachers() {
    try {
        const response = await fetch(`${API_URL}/admin/teachers`);
        const teachers = await response.json();
        const select = document.getElementById('courseTeacher');
        if (select) {
            select.innerHTML = '<option value="">-- Select Teacher --</option>';
            teachers.forEach(teacher => {
                select.innerHTML += `<option value="${teacher.id}">${teacher.name} (${teacher.emp_id})</option>`;
            });
        }
    } catch (error) {
        console.error('Error loading teachers:', error);
    }
}

async function loadAdminStudents() {
    try {
        const response = await fetch(`${API_URL}/admin/students`);
        const students = await response.json();
        const enrollStudent = document.getElementById('enrollStudent');
        if (enrollStudent) {
            enrollStudent.innerHTML = '<option value="">-- Select Student --</option>';
            students.forEach(student => {
                enrollStudent.innerHTML += `<option value="${student.id}">${student.name} (${student.roll_no})</option>`;
            });
        }
    } catch (error) {
        console.error('Error loading students:', error);
    }
}

async function loadAdminCourses() {
    try {
        const response = await fetch(`${API_URL}/admin/courses`);
        const courses = await response.json();
        const container = document.getElementById('coursesList');
        const enrollCourse = document.getElementById('enrollCourse');
        
        if (container) {
            let html = '<tr><th>Code</th><th>Name</th><th>Credits</th><th>Teacher</th><th>Action</th></tr>';
            courses.forEach(course => {
                html += `<tr><td>${course.course_code}</td><td>${course.course_name}</td><td>${course.credits}</td><td>${course.teacher_name}</td><td><button onclick="adminDeleteCourse(${course.id})">Delete</button></td></tr>`;
            });
            container.innerHTML = `<table>${html}</table>`;
        }
        
        if (enrollCourse) {
            enrollCourse.innerHTML = '<option value="">-- Select Course --</option>';
            courses.forEach(course => {
                enrollCourse.innerHTML += `<option value="${course.id}">${course.course_name} (${course.course_code})</option>`;
            });
        }
    } catch (error) {
        console.error('Error loading courses:', error);
    }
}

async function loadAdminEnrollments() {
    try {
        const response = await fetch(`${API_URL}/admin/enrollments`);
        const enrollments = await response.json();
        const container = document.getElementById('enrollmentsList');
        if (!container) return;
        
        let html = ' places<th>Roll No</th><th>Student Name</th><th>Course Code</th><th>Course Name</th></tr>';
        enrollments.forEach(e => {
            html += `<tr><td>${e.roll_no}</td><td>${e.student_name}</td><td>${e.course_code}</td><td>${e.course_name}</td></tr>`;
        });
        container.innerHTML = `<table>${html}</table>`;
    } catch (error) {
        console.error('Error loading enrollments:', error);
    }
}

async function adminCreateUser() {
    const name = document.getElementById('newName').value;
    const email = document.getElementById('newEmail').value;
    const role = document.getElementById('newRole').value;
    const password = document.getElementById('newPassword').value || '123';
    
    if (!name || !email) {
        alert('Please fill name and email');
        return;
    }
    
    const extra = {};
    if (role === 'student') {
        extra.roll_no = document.getElementById('newRollNo').value;
        extra.batch = document.getElementById('newBatch').value;
        extra.department = document.getElementById('newDepartment').value;
    } else if (role === 'teacher') {
        extra.emp_id = document.getElementById('newEmpId').value;
        extra.department = document.getElementById('newTeacherDept').value;
    }
    
    try {
        const response = await fetch(`${API_URL}/admin/create-user`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, email, password, role, extra })
        });
        const data = await response.json();
        alert(data.message);
        if (data.success) {
            document.getElementById('newName').value = '';
            document.getElementById('newEmail').value = '';
            await loadAdminUsers();
            await loadAdminTeachers();
            await loadAdminStudents();
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Error creating user');
    }
}

async function adminResetPassword(userId) {
    const newPassword = prompt('Enter new password:', '123');
    if (!newPassword) return;
    
    try {
        const response = await fetch(`${API_URL}/admin/reset-password`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ user_id: userId, new_password: newPassword })
        });
        const data = await response.json();
        alert(data.message);
    } catch (error) {
        console.error('Error:', error);
        alert('Error resetting password');
    }
}

async function adminDeleteUser(userId) {
    if (!confirm('Are you sure?')) return;
    
    try {
        const response = await fetch(`${API_URL}/admin/delete-user/${userId}`, { method: 'DELETE' });
        const data = await response.json();
        alert(data.message);
        await loadAdminUsers();
    } catch (error) {
        console.error('Error:', error);
        alert('Error deleting user');
    }
}

async function adminCreateCourse() {
    const courseCode = document.getElementById('courseCode').value;
    const courseName = document.getElementById('courseName').value;
    const credits = document.getElementById('courseCredits').value;
    const teacherId = document.getElementById('courseTeacher').value;
    
    if (!courseCode || !courseName || !teacherId) {
        alert('Please fill all fields');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/admin/create-course`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ course_code: courseCode, course_name: courseName, credits: parseInt(credits), teacher_id: parseInt(teacherId) })
        });
        const data = await response.json();
        alert(data.message);
        if (data.success) {
            document.getElementById('courseCode').value = '';
            document.getElementById('courseName').value = '';
            await loadAdminCourses();
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Error creating course');
    }
}

async function adminDeleteCourse(courseId) {
    if (!confirm('Are you sure?')) return;
    
    try {
        const response = await fetch(`${API_URL}/admin/delete-course/${courseId}`, { method: 'DELETE' });
        const data = await response.json();
        alert(data.message);
        await loadAdminCourses();
    } catch (error) {
        console.error('Error:', error);
        alert('Error deleting course');
    }
}

async function adminEnrollStudent() {
    const studentId = document.getElementById('enrollStudent').value;
    const courseId = document.getElementById('enrollCourse').value;
    
    if (!studentId || !courseId) {
        alert('Please select both student and course');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/admin/enroll-student`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ student_id: parseInt(studentId), course_id: parseInt(courseId) })
        });
        const data = await response.json();
        alert(data.message);
        await loadAdminEnrollments();
    } catch (error) {
        console.error('Error:', error);
        alert('Error enrolling student');
    }
}

async function adminGenerateReport() {
    const studentId = document.getElementById('reportStudent')?.value || 'all';
    const courseId = document.getElementById('reportCourse')?.value || 'all';
    
    try {
        const response = await fetch(`${API_URL}/admin/attendance-report?student_id=${studentId}&course_id=${courseId}`);
        const report = await response.json();
        const container = document.getElementById('adminReportResult');
        
        if (report.length === 0) {
            container.innerHTML = '<p>No records found</p>';
            return;
        }
        
        let html = '板<th>Student</th><th>Roll No</th><th>Course</th><th>Date</th><th>Status</th><th>Method</th>肋';
        report.forEach(r => {
            html += `<tr><td>${r.student_name}</td><td>${r.roll_no}</td><td>${r.course_name}</td><td>${r.date}</td><td>${r.status}</td><td>${r.method}</td></tr>`;
        });
        container.innerHTML = `<table>${html}</table>`;
    } catch (error) {
        console.error('Error:', error);
        alert('Error generating report');
    }
}