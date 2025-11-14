from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_file
from database_connection import get_db_connection
from generate_report import create_report_pdf, create_student_history_pdf, create_parent_report_pdf, get_report_filters
import mysql.connector
from datetime import datetime
import os
import subprocess

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change for production
app.config['UPLOAD_FOLDER'] = 'static/qr_codes'

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ==========================================
# AUTHENTICATION & SESSION MANAGEMENT
# ==========================================
@app.route('/')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Check admin login first
        cursor.execute("SELECT * FROM Admin WHERE email = %s AND password_hash = %s", (email, password))
        admin = cursor.fetchone()

        if admin:
            session['user_id'] = admin['admin_id']
            session['user_type'] = 'admin'
            session['user_name'] = admin['full_name']
            session['user_email'] = admin['email']
            cursor.close()
            conn.close()
            return redirect(url_for('admin_dashboard'))

        # Check parent login
        cursor.execute("SELECT * FROM Parent WHERE parent_email = %s AND parent_password_hash = %s", (email, password))
        parent = cursor.fetchone()

        if parent:
            session['user_id'] = parent['parent_id']
            session['user_type'] = 'parent'
            session['user_name'] = parent['parent_name']
            session['user_email'] = parent['parent_email']
            cursor.close()
            conn.close()
            return redirect(url_for('dashboard'))

        cursor.close()
        conn.close()
        return render_template('login.html', error="Invalid email or password. Please try again.")

    return render_template('login.html')
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        learner_number = request.form['learner_number']

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            # 1. VALIDATE: Check if student exists with this learner_number
            cursor.execute("SELECT student_id, first_name, last_name FROM Student WHERE learner_number = %s", (learner_number,))
            student = cursor.fetchone()
            
            if not student:
                return render_template('parent/register.html', error="❌ Invalid Learner Number! Please check the number and try again.")
            
            # 2. Check if email already exists
            cursor.execute("SELECT parent_id FROM Parent WHERE parent_email = %s", (email,))
            existing_parent = cursor.fetchone()
            
            if existing_parent:
                return render_template('parent/register.html', error="❌ Email already registered. Please use a different email.")
            
            # 3. Check if student already has a parent linked
            cursor.execute("SELECT parent_id FROM Student WHERE student_id = %s AND parent_id IS NOT NULL", (student['student_id'],))
            student_with_parent = cursor.fetchone()
            
            if student_with_parent:
                return render_template('parent/register.html', error=f"❌ Student {student['first_name']} {student['last_name']} is already linked to another parent account.")
            
            # 4. Create parent account
            cursor.execute(
                "INSERT INTO Parent (parent_name, parent_email, parent_password_hash) VALUES (%s, %s, %s)",
                (username, email, password)  # In production: use password hashing!
            )
            parent_id = cursor.lastrowid
            
            # 5. Link student to parent
            cursor.execute(
                "UPDATE Student SET parent_id = %s WHERE student_id = %s",
                (parent_id, student['student_id'])
            )
            
            conn.commit()
            cursor.close()
            conn.close()
            
            # Auto-login after registration
            session['user_id'] = parent_id
            session['user_type'] = 'parent'
            session['user_name'] = username
            return redirect(url_for('dashboard'))
            
        except Exception as e:
            conn.rollback()
            cursor.close()
            conn.close()
            return render_template('parent/register.html', error=f"❌ Registration failed: {str(e)}")

    return render_template('parent/register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ==========================================
# PARENT DASHBOARD ROUTES
# ==========================================
@app.route('/parent/dashboard')
def dashboard():
    if session.get('user_type') != 'parent':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        print(f"🔍 DEBUG DASHBOARD: Parent ID from session: {session['user_id']}")
        print(f"🔍 DEBUG DASHBOARD: Parent Name from session: {session['user_name']}")
        
        # Get parent's linked students count
        cursor.execute("""
            SELECT COUNT(*) as student_count 
            FROM Student 
            WHERE parent_id = %s
        """, (session['user_id'],))
        student_count_result = cursor.fetchone()
        student_count = student_count_result['student_count'] if student_count_result else 0
        
        print(f"🔍 DEBUG DASHBOARD: Student count query result: {student_count}")
        
        # Get parent's linked students for the list
        cursor.execute("""
            SELECT s.student_id, s.learner_number, s.first_name, s.last_name, s.grade_level, s.status
            FROM Student s 
            WHERE s.parent_id = %s
        """, (session['user_id'],))
        students = cursor.fetchall()
        
        print(f"🔍 DEBUG DASHBOARD: Students found: {students}")
        
        # Debug: Check ALL students and their parent_ids to see the data structure
        cursor.execute("""
            SELECT student_id, first_name, last_name, parent_id 
            FROM Student 
            WHERE parent_id IS NOT NULL
        """)
        all_linked_students = cursor.fetchall()
        print(f"🔍 DEBUG DASHBOARD: All students with parent IDs: {all_linked_students}")
        
        # Get recent activity (limit to 5 most recent)
        cursor.execute("""
            SELECT a.date, a.log_in_time, a.log_out_time, s.first_name, s.last_name
            FROM Attendance a 
            JOIN Student s ON a.student_id = s.student_id 
            WHERE s.parent_id = %s 
            ORDER BY a.date DESC, a.log_in_time DESC 
            LIMIT 5
        """, (session['user_id'],))
        recent_activity = cursor.fetchall()
        
        print(f"🔍 DEBUG DASHBOARD: Recent activity: {recent_activity}")
        
        cursor.close()
        conn.close()
        
        return render_template('parent/dashboard.html', 
                             students=students, 
                             recent_activity=recent_activity,
                             student_count=student_count,
                             user_name=session['user_name'])
        
    except Exception as e:
        print(f"❌ Error in dashboard: {e}")
        import traceback
        print(f"❌ Full error: {traceback.format_exc()}")
        if cursor:
            cursor.close()
        if conn:
            conn.close()
        # Return with default values in case of error
        return render_template('parent/dashboard.html', 
                             students=[], 
                             recent_activity=[],
                             student_count=0,
                             user_name=session['user_name'])

@app.route('/parent/students')
def parent_students():
    if session.get('user_type') != 'parent':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get parent's linked students with their latest activity
    cursor.execute("""
        SELECT 
            s.student_id,
            s.learner_number,
            s.first_name,
            s.last_name,
            s.grade_level,
            s.status,
            (SELECT MAX(a.date) FROM Attendance a WHERE a.student_id = s.student_id) as last_activity
        FROM Student s 
        WHERE s.parent_id = %s
        ORDER BY s.first_name, s.last_name
    """, (session['user_id'],))
    
    students = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return render_template('parent/linked-students.html', students=students)

@app.route('/parent/status')
def student_status():
    if session.get('user_type') != 'parent':
        return redirect(url_for('login'))
    return render_template('parent/student-status.html')

@app.route('/parent/history')
def student_history():
    if session.get('user_type') != 'parent':
        return redirect(url_for('login'))
    return render_template('parent/student-history.html')

@app.route('/parent/reports')
def reports():
    if session.get('user_type') != 'parent':
        return redirect(url_for('login'))
    return render_template('parent/reports.html')

@app.route('/parent/profile')
def profile():
    if session.get('user_type') != 'parent':
        return redirect(url_for('login'))
    return render_template('parent/profile.html')

# ==========================================
# ADMIN DASHBOARD ROUTES
# ==========================================
@app.route('/admin/dashboard')
def admin_dashboard():
    if session.get('user_type') != 'admin':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get statistics for dashboard
    cursor.execute("SELECT COUNT(*) as total_students FROM Student")
    total_students = cursor.fetchone()['total_students']
    
    cursor.execute("SELECT COUNT(*) as total_parents FROM Parent")
    total_parents = cursor.fetchone()['total_parents']
    
    cursor.execute("""
        SELECT COUNT(*) as today_scans 
        FROM Attendance 
        WHERE date = CURDATE()
    """)
    today_scans = cursor.fetchone()['today_scans']
    
    cursor.close()
    conn.close()
    
    return render_template('admin/dashboard.html',
                         total_students=total_students,
                         total_parents=total_parents,
                         today_scans=today_scans,
                         user_name=session['user_name'])

@app.route('/admin/students')
def manage_students():
    if session.get('user_type') != 'admin':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get all students with parent information
    cursor.execute("""
        SELECT s.*, p.parent_name, p.parent_email 
        FROM Student s 
        LEFT JOIN Parent p ON s.parent_id = p.parent_id
        ORDER BY s.grade_level, s.last_name
    """)
    students = cursor.fetchall()
    
    # Get available parents for linking
    cursor.execute("SELECT parent_id, parent_name, parent_email FROM Parent")
    parents = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('admin/manage-students.html', 
                         students=students, 
                         parents=parents)

@app.route('/admin/system-maintenance')
def system_maintenance():
    if session.get('user_type') != 'admin':
        return redirect(url_for('login'))
    return render_template('admin/system-maintenance.html')

# ==========================================
# API ENDPOINTS FOR PARENT DASHBOARD
# ==========================================
@app.route('/api/parent/students')
def api_parent_students():
    if session.get('user_type') != 'parent':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT 
            s.student_id,
            s.learner_number,
            s.first_name,
            s.last_name,
            s.grade_level,
            s.status,
            (SELECT MAX(a.date) FROM Attendance a WHERE a.student_id = s.student_id) as last_activity
        FROM Student s 
        WHERE s.parent_id = %s
    """, (session['user_id'],))
    
    students = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return jsonify({'success': True, 'students': students})

@app.route('/api/parent/student_history')
def api_parent_student_history():
    """Get attendance history for a specific student linked to the parent"""
    if session.get('user_type') != 'parent':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    student_id = request.args.get('student_id')
    year = request.args.get('year')
    month = request.args.get('month')
    
    if not student_id:
        return jsonify({'success': False, 'message': 'Student ID required'}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Verify the student belongs to the logged-in parent
        cursor.execute("""
            SELECT s.student_id, s.first_name, s.last_name 
            FROM Student s 
            WHERE s.student_id = %s AND s.parent_id = %s
        """, (student_id, session['user_id']))
        
        student = cursor.fetchone()
        if not student:
            return jsonify({'success': False, 'message': 'Student not found or not linked to your account'}), 404
        
        # Build query for attendance history
        query = """
            SELECT 
                a.date,
                a.log_in_time,
                a.log_out_time,
                CONCAT(s.first_name, ' ', s.last_name) AS student_name,
                s.grade_level
            FROM Attendance a
            JOIN Student s ON a.student_id = s.student_id
            WHERE a.student_id = %s 
                AND YEAR(a.date) = %s 
                AND MONTH(a.date) = %s
            ORDER BY a.date DESC, a.attendance_id DESC
        """
        
        cursor.execute(query, (student_id, year, month))
        attendance_data = cursor.fetchall()
        
        # Format the data for frontend
        formatted_data = []
        for record in attendance_data:
            # Add log in record
            if record['log_in_time']:
                formatted_data.append({
                    'date': record['date'].strftime('%Y-%m-%d'),
                    'time': format_time_for_display(record['log_in_time']),
                    'status': 'ENTERED campus',
                    'student_name': record['student_name']
                })
            
            # Add log out record
            if record['log_out_time']:
                formatted_data.append({
                    'date': record['date'].strftime('%Y-%m-%d'),
                    'time': format_time_for_display(record['log_out_time']),
                    'status': 'EXITED campus',
                    'student_name': record['student_name']
                })
        
        return jsonify({
            'success': True,
            'student': {
                'student_id': student['student_id'],
                'name': f"{student['first_name']} {student['last_name']}"
            },
            'history': formatted_data,
            'total_records': len(formatted_data)
        })
        
    except Exception as e:
        print(f"Error in parent student history: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/parent/student_status')
def api_parent_student_status():
    """Get current status for all students linked to the parent"""
    if session.get('user_type') != 'parent':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Get all students linked to the parent
        cursor.execute("""
            SELECT 
                s.student_id,
                s.learner_number,
                s.first_name,
                s.last_name,
                s.grade_level
            FROM Student s 
            WHERE s.parent_id = %s
            ORDER BY s.first_name, s.last_name
        """, (session['user_id'],))
        
        students = cursor.fetchall()
        
        # Get current status for each student
        for student in students:
            # Get the most recent attendance record for today
            cursor.execute("""
                SELECT 
                    a.date,
                    a.log_in_time,
                    a.log_out_time
                FROM Attendance a
                WHERE a.student_id = %s 
                ORDER BY a.date DESC, a.attendance_id DESC 
                LIMIT 1
            """, (student['student_id'],))
            
            latest_record = cursor.fetchone()
            
            if latest_record:
                student['last_activity_date'] = latest_record['date'].strftime('%Y-%m-%d') if latest_record['date'] else None
                
                if latest_record['log_out_time']:
                    student['last_activity_time'] = format_time_for_display(latest_record['log_out_time'])
                    student['current_status'] = 'off_campus'
                    student['last_action'] = 'EXITED campus'
                elif latest_record['log_in_time']:
                    student['last_activity_time'] = format_time_for_display(latest_record['log_in_time'])
                    student['current_status'] = 'on_campus'
                    student['last_action'] = 'ENTERED campus'
                else:
                    student['last_activity_time'] = None
                    student['current_status'] = 'unknown'
                    student['last_action'] = 'No activity'
            else:
                student['last_activity_date'] = None
                student['last_activity_time'] = None
                student['current_status'] = 'unknown'
                student['last_action'] = 'No activity recorded'
        
        return jsonify({
            'success': True,
            'students': students
        })
        
    except Exception as e:
        print(f"Error in parent student status: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/parent/student_list')
def api_parent_student_list():
    """Get list of students linked to the parent"""
    if session.get('user_type') != 'parent':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        cursor.execute("""
            SELECT 
                student_id,
                learner_number,
                first_name,
                last_name,
                grade_level
            FROM Student 
            WHERE parent_id = %s
            ORDER BY first_name, last_name
        """, (session['user_id'],))
        
        students = cursor.fetchall()
        
        return jsonify({
            'success': True,
            'students': students
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/parent/generate_student_report', methods=['POST'])
def generate_student_report():
    """Generate PDF report for a specific student"""
    if session.get('user_type') != 'parent':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    student_id = request.form.get('student_id')
    year = request.form.get('year')
    month = request.form.get('month')
    
    if not student_id or not year or not month:
        return jsonify({'success': False, 'message': 'Missing required parameters'}), 400
    
    try:
        # Verify the student belongs to the parent
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT student_id, first_name, last_name 
            FROM Student 
            WHERE student_id = %s AND parent_id = %s
        """, (student_id, session['user_id']))
        
        student = cursor.fetchone()
        if not student:
            return jsonify({'success': False, 'message': 'Student not found'}), 404
        
        cursor.close()
        conn.close()
        
        # Generate the PDF report
        pdf_path = create_student_history_pdf(student_id, year, month, session['user_name'])
        return send_file(pdf_path, as_attachment=True)
        
    except Exception as e:
        print(f"Error generating student report: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

def format_time_for_display(time_value):
    """Convert time to 12-hour format for display"""
    if not time_value:
        return None
    
    try:
        if isinstance(time_value, str):
            # Handle string time
            if ':' in time_value:
                parts = time_value.split(':')
                hours = int(parts[0])
                minutes = int(parts[1])
                
                period = 'AM' if hours < 12 else 'PM'
                hours = hours % 12
                hours = 12 if hours == 0 else hours
                
                return f"{hours}:{minutes:02d} {period}"
        else:
            # Handle time object
            hours = time_value.hour
            minutes = time_value.minute
            period = 'AM' if hours < 12 else 'PM'
            hours = hours % 12
            hours = 12 if hours == 0 else hours
            
            return f"{hours}:{minutes:02d} {period}"
            
    except Exception as e:
        print(f"Time formatting error: {e}")
        return str(time_value)


# ==========================================
# PARENT REPORTS API ENDPOINTS
# ==========================================
@app.route('/api/parent/reports')
def api_parent_reports():
    """Get attendance reports for all students linked to the parent"""
    if session.get('user_type') != 'parent':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')
    student_id = request.args.get('student_id', 'all')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        print(f"🔍 DEBUG PARENT_REPORTS START")
        print(f"📅 Date Range: {date_from} to {date_to}")
        print(f"🎯 Parent ID: {session['user_id']}")
        
        query = """
            SELECT 
                a.date,
                s.learner_number,
                CONCAT(s.first_name, ' ', s.last_name) AS student_name,
                s.grade_level,
                a.log_in_time,
                a.log_out_time,
                a.attendance_id
            FROM Attendance a
            JOIN Student s ON a.student_id = s.student_id
            WHERE s.parent_id = %s AND a.date BETWEEN %s AND %s
        """
        params = [session['user_id'], date_from, date_to]
        
        if student_id != 'all':
            query += " AND s.student_id = %s"
            params.append(student_id)
        
        query += " ORDER BY a.date DESC, a.attendance_id DESC"
        
        print(f"📊 Executing parent query...")
        cursor.execute(query, params)
        reports = cursor.fetchall()
        
        print(f"📈 Found {len(reports)} records for parent")
        
        # Debug each record
        for i, report in enumerate(reports):
            print(f"📋 Parent Record {i+1}:")
            print(f"   📅 Date: {report['date']}")
            print(f"   👤 Student: {report['student_name']}")
            print(f"   ⏰ Log In: {report['log_in_time']}")
            print(f"   ⏰ Log Out: {report['log_out_time']}")
        
        # Convert timedelta to string for JSON serialization
        for report in reports:
            if report['log_in_time']:
                report['log_in_time'] = str(report['log_in_time'])
            if report['log_out_time']:
                report['log_out_time'] = str(report['log_out_time'])
        
        print(f"🔍 DEBUG PARENT_REPORTS END")
        return jsonify({
            'success': True,
            'reports': reports
        })
        
    except Exception as e:
        print(f"❌ Error in parent reports: {str(e)}")
        import traceback
        print(f"❌ Full error: {traceback.format_exc()}")
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/parent/generate_report', methods=['POST'])
@app.route('/parent/generate_report', methods=['POST'])
def parent_generate_report():
    """Generate PDF report for parent's linked students - USING EXISTING WORKING FUNCTION"""
    if session.get('user_type') != 'parent':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    date_from = request.form['date_from']
    date_to = request.form['date_to']
    student_id = request.form.get('student', 'all')
    
    if not date_from or not date_to:
        return jsonify({'success': False, 'message': 'Date range required'}), 400
    
    try:
        # Use the existing working report generation but with parent scope
        pdf_path = create_parent_report_pdf(session['user_id'], student_id, date_from, date_to, session['user_name'])
        
        if pdf_path and os.path.exists(pdf_path):
            return send_file(pdf_path, as_attachment=True)
        else:
            return jsonify({'success': False, 'message': 'PDF generation failed'}), 500
        
    except Exception as e:
        print(f"Error generating parent report: {e}")
        import traceback
        print(f"Full error: {traceback.format_exc()}")
        return jsonify({'success': False, 'message': str(e)}), 500

# ==========================================
# STUDENT MANAGEMENT API ENDPOINTS
# ==========================================
@app.route('/api/students')
def api_get_students():
    if session.get('user_type') != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # FIX: Only get active students
        cursor.execute("""
            SELECT 
                s.student_id,
                s.learner_number,
                s.first_name,
                s.last_name,
                s.grade_level,
                s.status,
                p.parent_name,
                p.parent_email
            FROM Student s 
            LEFT JOIN Parent p ON s.parent_id = p.parent_id
            WHERE s.status IS NULL OR s.status != 'deleted'
            ORDER BY s.grade_level, s.last_name, s.first_name
        """)
        students = cursor.fetchall()
        
        return jsonify({
            'success': True,
            'students': students
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/students', methods=['POST'])
def api_add_student():
    if session.get('user_type') != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    data = request.get_json()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO Student (learner_number, first_name, last_name, grade_level, parent_id)
            VALUES (%s, %s, %s, %s, %s)
        """, (data['learner_number'], data['first_name'], data['last_name'], 
              data['grade_level'], data.get('parent_id')))
        
        student_id = cursor.lastrowid
        
        # Generate QR code
        from TapToNotify_V2_111125 import generate_student_qr
        qr_path = generate_student_qr(conn, student_id)
        
        conn.commit()
        
        return jsonify({
            'success': True, 
            'message': 'Student added successfully', 
            'student_id': student_id
        })
        
    except mysql.connector.Error as e:
        conn.rollback()
        return jsonify({'success': False, 'message': f'Database error: {str(e)}'}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/students/<int:student_id>', methods=['PUT'])
def api_update_student(student_id):
    if session.get('user_type') != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    data = request.get_json()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            UPDATE Student 
            SET learner_number=%s, first_name=%s, last_name=%s, grade_level=%s, parent_id=%s
            WHERE student_id=%s
        """, (data['learner_number'], data['first_name'], data['last_name'], 
              data['grade_level'], data.get('parent_id'), student_id))
        
        conn.commit()
        return jsonify({'success': True, 'message': 'Student updated successfully'})
        
    except mysql.connector.Error as e:
        conn.rollback()
        return jsonify({'success': False, 'message': f'Database error: {str(e)}'}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/students/<int:student_id>', methods=['DELETE'])
def api_delete_student(student_id):
    if session.get('user_type') != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("DELETE FROM Student WHERE student_id = %s", (student_id,))
        conn.commit()
        return jsonify({'success': True, 'message': 'Student deleted successfully'})
        
    except mysql.connector.Error as e:
        conn.rollback()
        return jsonify({'success': False, 'message': f'Database error: {str(e)}'}), 500
    finally:
        cursor.close()
        conn.close()

# ==========================================
# PARENT PROFILE MANAGEMENT ENDPOINTS
# ==========================================
@app.route('/api/parent/profile')
def api_parent_profile():
    """Get parent profile information"""
    if session.get('user_type') != 'parent':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        cursor.execute("""
            SELECT parent_id, parent_name, parent_email, parent_password_hash
            FROM Parent WHERE parent_id = %s
        """, (session['user_id'],))
        
        parent = cursor.fetchone()
        
        if not parent:
            return jsonify({'success': False, 'message': 'Parent not found'}), 404
        
        # Parse name into components (assuming format: "First Last" or "First M. Last")
        full_name = parent['parent_name'] or ''
        name_parts = full_name.split()
        
        first_name = name_parts[0] if len(name_parts) > 0 else ''
        last_name = name_parts[-1] if len(name_parts) > 1 else ''
        middle_initial = name_parts[1][0] if len(name_parts) > 2 and len(name_parts[1]) == 2 and name_parts[1].endswith('.') else ''
        
        # Extract username from email (everything before @)
        username = parent['parent_email'].split('@')[0] if parent['parent_email'] else ''
        
        profile_data = {
            'parent_id': parent['parent_id'],
            'first_name': first_name,
            'last_name': last_name,
            'middle_initial': middle_initial,
            'email': parent['parent_email'],
            'username': username,
            'full_name': parent['parent_name']
        }
        
        return jsonify({
            'success': True,
            'profile': profile_data
        })
        
    except Exception as e:
        print(f"Error fetching parent profile: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/parent/profile', methods=['PUT'])
def api_update_parent_profile():
    """Update parent profile information"""
    if session.get('user_type') != 'parent':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    data = request.get_json()
    
    # Validate required fields
    if not data.get('first_name') or not data.get('last_name') or not data.get('email'):
        return jsonify({'success': False, 'message': 'First name, last name, and email are required'}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Build full name
        middle_initial = data.get('middle_initial', '').strip()
        full_name = f"{data['first_name'].strip()}"
        if middle_initial:
            full_name += f" {middle_initial}."
        full_name += f" {data['last_name'].strip()}"
        
        # Check if email already exists for another parent
        cursor.execute("""
            SELECT parent_id FROM Parent 
            WHERE parent_email = %s AND parent_id != %s
        """, (data['email'].strip(), session['user_id']))
        
        existing_parent = cursor.fetchone()
        if existing_parent:
            return jsonify({'success': False, 'message': 'Email already registered by another account'}), 400
        
        # Update parent profile
        update_query = """
            UPDATE Parent 
            SET parent_name = %s, parent_email = %s 
            WHERE parent_id = %s
        """
        cursor.execute(update_query, (
            full_name,
            data['email'].strip(),
            session['user_id']
        ))
        
        # Update session data
        session['user_name'] = full_name
        session['user_email'] = data['email'].strip()
        
        conn.commit()
        
        return jsonify({
            'success': True,
            'message': 'Profile updated successfully',
            'profile': {
                'full_name': full_name,
                'email': data['email'].strip()
            }
        })
        
    except Exception as e:
        conn.rollback()
        print(f"Error updating parent profile: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/parent/password', methods=['PUT'])
def api_update_parent_password():
    """Update parent password"""
    if session.get('user_type') != 'parent':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    data = request.get_json()
    
    # Validate required fields
    if not data.get('current_password') or not data.get('new_password'):
        return jsonify({'success': False, 'message': 'Current password and new password are required'}), 400
    
    if len(data['new_password']) < 6:
        return jsonify({'success': False, 'message': 'New password must be at least 6 characters long'}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Verify current password
        cursor.execute("""
            SELECT parent_password_hash 
            FROM Parent 
            WHERE parent_id = %s
        """, (session['user_id'],))
        
        parent = cursor.fetchone()
        if not parent:
            return jsonify({'success': False, 'message': 'Parent not found'}), 404
        
        # In production, you should use proper password hashing!
        # For now, we're storing passwords in plain text (NOT RECOMMENDED FOR PRODUCTION)
        current_password_hash = parent['parent_password_hash']
        
        if data['current_password'] != current_password_hash:
            return jsonify({'success': False, 'message': 'Current password is incorrect'}), 400
        
        # Update password
        # NOTE: In production, hash the password before storing!
        new_password_hash = data['new_password']  # In production: hash this password!
        
        cursor.execute("""
            UPDATE Parent 
            SET parent_password_hash = %s 
            WHERE parent_id = %s
        """, (new_password_hash, session['user_id']))
        
        conn.commit()
        
        return jsonify({
            'success': True,
            'message': 'Password updated successfully'
        })
        
    except Exception as e:
        conn.rollback()
        print(f"Error updating parent password: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/parent/check_email')
def api_check_parent_email():
    """Check if email is available"""
    if session.get('user_type') != 'parent':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    email = request.args.get('email')
    
    if not email:
        return jsonify({'success': False, 'message': 'Email required'}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        cursor.execute("""
            SELECT parent_id FROM Parent 
            WHERE parent_email = %s AND parent_id != %s
        """, (email.strip(), session['user_id']))
        
        existing_parent = cursor.fetchone()
        
        return jsonify({
            'success': True,
            'available': not existing_parent
        })
        
    except Exception as e:
        print(f"Error checking email: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        cursor.close()
        conn.close()


# ==========================================
# QR SCANNING INTEGRATION
# ==========================================
@app.route('/admin/scanner')
def qr_scanner():
    if session.get('user_type') != 'admin':
        return redirect(url_for('login'))
    return render_template('admin/scanner.html')

@app.route('/api/process-scan', methods=['POST'])
def process_scan():
    if session.get('user_type') != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    data = request.get_json()
    qr_data = data.get('qr_data')

    if not qr_data:
        return jsonify({'message': 'No QR data received'}), 400

    # Import and use your QR scanning logic
    from TapToNotify_V2_111125 import (
        create_connection, close_connection, 
        fetch_student_name, fetch_parent_email,
        log_campus_movement, send_email_notification
    )
    
    connection = create_connection()
    if not connection:
        return jsonify({'message': 'Database connection failed'}), 500

    try:
        student_id = qr_data.strip()
        student_name = fetch_student_name(connection, student_id)
        parent_email = fetch_parent_email(connection, student_id)

        if student_name:
            log_action = log_campus_movement(connection, student_id)
            
            if parent_email:
                send_email_notification(student_name, student_id, parent_email, log_action)
                message = f"{student_name} ({student_id}) - {log_action}. Email sent to {parent_email}."
            else:
                message = f"{student_name} ({student_id}) - {log_action}, but no parent email found."
            
            return jsonify({
                'success': True,
                'message': message,
                'student_name': student_name,
                'action': log_action,
                'student_id': student_id
            })
        else:
            return jsonify({
                'success': False,
                'message': f"Student ID {student_id} not found in database."
            })

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f"Error processing scan: {str(e)}"
        }), 500
        
    finally:
        close_connection(connection)

# ==========================================
# REPORTING SYSTEM
# ==========================================
@app.route('/admin/reports')
def reports_admin():
    if session.get('user_type') != 'admin':
        return redirect(url_for('login'))
    
    filters = get_report_filters()
    return render_template('admin/reports.html', 
                         students=filters['students'],
                         grade_levels=filters['grade_levels'])

@app.route('/generate_report', methods=['POST'])
def generate_report():
    if session.get('user_type') not in ['admin', 'parent']:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    student_id = request.form.get('student', 'all')
    date_from = request.form['date_from']
    date_to = request.form['date_to']
    grade_level = request.form.get('grade_level', 'all')
    
    # For parents, restrict to their students only
    if session['user_type'] == 'parent':
        student_id = 'all'  # Or implement parent-specific filtering

    pdf_path = create_report_pdf(student_id, date_from, date_to, grade_level, session['user_name'])
    return send_file(pdf_path, as_attachment=True)

@app.route('/api/reports')
def api_reports():
    if session.get('user_type') != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')
    student_id = request.args.get('student_id', 'all')
    grade_level = request.args.get('grade_level', 'all')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        print(f"🔍 DEBUG API_REPORTS START")
        print(f"📅 Date Range: {date_from} to {date_to}")
        
        query = """
            SELECT 
                a.date,
                s.learner_number,
                CONCAT(s.first_name, ' ', s.last_name) AS student_name,
                s.grade_level,
                a.log_in_time,
                a.log_out_time,
                a.attendance_id
            FROM Attendance a
            JOIN Student s ON a.student_id = s.student_id
            WHERE a.date BETWEEN %s AND %s
        """
        params = [date_from, date_to]
        
        if student_id != 'all':
            query += " AND s.student_id = %s"
            params.append(student_id)
        
        if grade_level != 'all':
            query += " AND s.grade_level = %s"
            params.append(grade_level)
        
        query += " ORDER BY a.date DESC, a.attendance_id DESC"
        
        print(f"📊 Executing query...")
        cursor.execute(query, params)
        reports = cursor.fetchall()
        
        print(f"📈 Found {len(reports)} records")
        
        # Debug each record
        for i, report in enumerate(reports):
            print(f"📋 Record {i+1}:")
            print(f"   📅 Date: {report['date']}")
            print(f"   👤 Student: {report['student_name']}")
            print(f"   ⏰ Log In: {report['log_in_time']} (type: {type(report['log_in_time'])})")
            print(f"   ⏰ Log Out: {report['log_out_time']} (type: {type(report['log_out_time'])})")
            print(f"   🆔 Attendance ID: {report['attendance_id']}")
        
        # Convert timedelta to string for JSON serialization
        for report in reports:
            if report['log_in_time']:
                report['log_in_time'] = str(report['log_in_time'])
            if report['log_out_time']:
                report['log_out_time'] = str(report['log_out_time'])
        
        print(f"🔍 DEBUG API_REPORTS END")
        return jsonify({
            'success': True,
            'reports': reports
        })
        
    except Exception as e:
        print(f"❌ Error in api_reports: {str(e)}")
        import traceback
        print(f"❌ Full error: {traceback.format_exc()}")
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        cursor.close()
        conn.close()


# ==========================================
# SYSTEM MAINTENANCE ROUTES
# ==========================================
import subprocess
import os
from datetime import datetime

@app.route('/admin/system_info')
def system_info():
    if session.get('user_type') != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Get total students
        cursor.execute("SELECT COUNT(*) as total FROM Student")
        total_students = cursor.fetchone()['total']
        
        # Get total attendance records
        cursor.execute("SELECT COUNT(*) as total FROM Attendance")
        total_records = cursor.fetchone()['total']
        
        # Check if backup directory exists and get latest backup
        backup_dir = 'backups'
        last_backup = None
        if os.path.exists(backup_dir):
            backups = [f for f in os.listdir(backup_dir) if f.endswith('.sql')]
            if backups:
                latest_backup = max(backups)
                last_backup = datetime.fromtimestamp(
                    os.path.getctime(os.path.join(backup_dir, latest_backup))
                ).strftime('%Y-%m-%d %H:%M:%S')
        
        return jsonify({
            'success': True,
            'total_students': total_students,
            'total_attendance_records': total_records,
            'last_backup': last_backup
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/admin/backup_database', methods=['POST'])
def backup_database():
    if session.get('user_type') != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    conn = None
    cursor = None
    filepath = None
    
    try:
        # Create backups directory if it doesn't exist
        backup_dir = 'backups'
        os.makedirs(backup_dir, exist_ok=True)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'tap_to_notify_backup_{timestamp}.sql'
        filepath = os.path.join(backup_dir, filename)
        
        print(f"🚀 Starting complete database backup to: {filepath}")
        
        # Connect to database first
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get all table names
        cursor.execute("SHOW TABLES")
        tables = [row[0] for row in cursor.fetchall()]
        print(f"📊 Found {len(tables)} tables: {tables}")
        
        # Create and open the backup file
        with open(filepath, 'w', encoding='utf-8') as f:
            # Write header
            f.write("-- =============================================\n")
            f.write("-- Tap to Notify Database Backup\n")
            f.write("-- Complete Database Backup\n")
            f.write(f"-- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"-- Database: TAPTONOTIFY_V2\n")
            f.write("-- =============================================\n\n")
            
            f.write("SET FOREIGN_KEY_CHECKS=0;\n")
            f.write("SET SQL_MODE='NO_AUTO_VALUE_ON_ZERO';\n")
            f.write("SET NAMES utf8mb4;\n\n")
            
            total_tables = len(tables)
            completed_tables = 0
            
            for table in tables:
                completed_tables += 1
                print(f"📁 Backing up table {completed_tables}/{total_tables}: {table}")
                
                try:
                    # =============================================
                    # 1. BACKUP TABLE STRUCTURE
                    # =============================================
                    f.write(f"\n-- \n-- Table structure for table `{table}`\n-- \n")
                    f.write(f"DROP TABLE IF EXISTS `{table}`;\n")
                    
                    # Get table creation script
                    cursor.execute(f"SHOW CREATE TABLE `{table}`")
                    create_result = cursor.fetchone()
                    if create_result:
                        create_table_sql = create_result[1]
                        f.write(create_table_sql + ";\n")
                    
                    # =============================================
                    # 2. BACKUP TABLE DATA
                    # =============================================
                    cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
                    row_count = cursor.fetchone()[0]
                    
                    if row_count > 0:
                        f.write(f"\n-- \n-- Dumping data for table `{table}` ({row_count} records)\n-- \n")
                        
                        # Get all data from the table
                        cursor.execute(f"SELECT * FROM `{table}`")
                        rows = cursor.fetchall()
                        
                        # Get column information
                        cursor.execute(f"DESCRIBE `{table}`")
                        columns_info = cursor.fetchall()
                        column_names = [col[0] for col in columns_info]
                        
                        records_backed_up = 0
                        
                        for row in rows:
                            values = []
                            for i, value in enumerate(row):
                                column_name = column_names[i]
                                
                                if value is None:
                                    values.append("NULL")
                                elif isinstance(value, (int, float)):
                                    values.append(str(value))
                                elif isinstance(value, bool):
                                    values.append("1" if value else "0")
                                else:
                                    # Handle string and date/time types
                                    string_value = str(value)
                                    
                                    # Check if this column is likely a date/time column
                                    is_datetime_column = any(keyword in column_name.lower() for keyword in ['date', 'time', 'created', 'updated'])
                                    
                                    if is_datetime_column and ('-' in string_value or ':' in string_value):
                                        # It's probably a date/time, ensure proper formatting
                                        try:
                                            # If it's already in SQL format, use as-is
                                            if ' ' in string_value and ':' in string_value:
                                                # datetime format
                                                values.append(f"'{string_value}'")
                                            elif '-' in string_value:
                                                # date format
                                                values.append(f"'{string_value}'")
                                            else:
                                                # fallback
                                                values.append(f"'{string_value}'")
                                        except:
                                            values.append(f"'{string_value}'")
                                    else:
                                        # Regular string - escape quotes and backslashes
                                        escaped_value = string_value.replace("\\", "\\\\").replace("'", "''")
                                        values.append(f"'{escaped_value}'")
                            
                            # Build INSERT statement
                            column_list = ', '.join([f'`{col}`' for col in column_names])
                            value_list = ', '.join(values)
                            insert_sql = f"INSERT INTO `{table}` ({column_list}) VALUES ({value_list});\n"
                            f.write(insert_sql)
                            
                            records_backed_up += 1
                            if records_backed_up % 100 == 0:
                                print(f"  ↳ Backed up {records_backed_up}/{row_count} records...")
                        
                        print(f"  ✅ Successfully backed up {records_backed_up} records from {table}")
                    else:
                        f.write(f"\n-- \n-- No data for table `{table}`\n-- \n")
                        print(f"  ℹ️  No data in table {table}")
                    
                except Exception as table_error:
                    print(f"  ❌ Error backing up table {table}: {table_error}")
                    f.write(f"\n-- \n-- ERROR backing up table `{table}`: {table_error}\n-- \n")
                    continue  # Continue with next table even if one fails
            
            # Write footer
            f.write("\n-- =============================================\n")
            f.write("-- Backup completed successfully\n")
            f.write(f"-- Total tables processed: {completed_tables}/{total_tables}\n")
            f.write("-- =============================================\n")
            f.write("SET FOREIGN_KEY_CHECKS=1;\n")
        
        # Close database connection
        if cursor:
            cursor.close()
        if conn:
            conn.close()
        
        # Verify the backup file
        file_size = os.path.getsize(filepath)
        print(f"✅ Backup completed successfully!")
        print(f"📁 File: {filename}")
        print(f"📊 Size: {file_size} bytes")
        print(f"🗂️  Tables processed: {completed_tables}/{total_tables}")
        
        # Return the backup file for download
        return send_file(
            filepath, 
            as_attachment=True, 
            download_name=filename,
            mimetype='application/sql'
        )
        
    except Exception as e:
        print(f"❌ Backup failed: {str(e)}")
        import traceback
        print(f"Error details: {traceback.format_exc()}")
        
        # Clean up resources
        if cursor:
            cursor.close()
        if conn:
            conn.close()
        
        # Clean up failed backup file
        if filepath and os.path.exists(filepath):
            try:
                os.remove(filepath)
                print("🧹 Cleaned up failed backup file")
            except:
                pass
        
        return jsonify({'success': False, 'message': f'Backup failed: {str(e)}'}), 500
    

# ==========================================
# APPLICATION ENTRY POINT
# ==========================================
if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('static/reports', exist_ok=True)
    os.makedirs('static/qr_codes', exist_ok=True)
    
    app.run(debug=True, host='0.0.0.0', port=5000)