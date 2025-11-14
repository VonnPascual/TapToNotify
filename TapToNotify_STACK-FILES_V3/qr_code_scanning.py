from flask import Flask, render_template, request, jsonify
from TapToNotify_V2_111125 import (
    create_connection,
    close_connection,
    fetch_student_name,
    fetch_parent_email,
    log_campus_movement,
    send_email_notification
)
import time
import threading

app = Flask(__name__)

# FIXED: Use thread-safe storage for cooldown tracking
cooldown_data = {}
cooldown_seconds = 5
cooldown_lock = threading.Lock()  # Thread lock for safety

@app.route('/')
def index():
    return render_template('admin-scanner.html')

@app.route('/process-scan', methods=['POST'])
def process_scan():
    data = request.get_json()
    qr_data = data.get('qr_data')

    if not qr_data:
        return jsonify({'message': 'No QR data received'}), 400

    current_time = time.time()
    student_id = qr_data.strip()
    
    print(f"🎯 SCAN ATTEMPT: {student_id} at {time.strftime('%H:%M:%S')}")
    
    with cooldown_lock:
        if student_id in cooldown_data:
            last_scan_time = cooldown_data[student_id]
            time_since_last = current_time - last_scan_time
            print(f"   ⏰ Last scan: {time_since_last:.2f}s ago")
            
            if time_since_last < cooldown_seconds:
                remaining_time = cooldown_seconds - time_since_last
                print(f"   🚫 BLOCKED - {remaining_time:.2f}s cooldown remaining")
                return jsonify({
                    'success': False, 
                    'message': f'Please wait {remaining_time:.1f} seconds before scanning this student again.'
                }), 429
    
    print(f"   ✅ PROCESSING scan for {student_id}")

    connection = create_connection()
    if not connection:
        return jsonify({'message': 'Database connection failed'}), 500

    try:
        student_name = fetch_student_name(connection, student_id)
        parent_email = fetch_parent_email(connection, student_id)

        if student_name:
            # Log campus movement
            log_action = log_campus_movement(connection, student_id)
            
            # Send email notification
            if parent_email:
                send_email_notification(student_name, student_id, parent_email, log_action)
                message = f"{student_name} ({student_id}) - {log_action}. Email sent to {parent_email}."
            else:
                message = f"{student_name} ({student_id}) - {log_action}, but no parent email found."
            
            # FIXED: Update cooldown with thread safety
            with cooldown_lock:
                cooldown_data[student_id] = current_time
            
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

@app.route('/scan-status', methods=['GET'])
def scan_status():
    # FIXED: Thread-safe cooldown status check
    current_time = time.time()
    student_id = request.args.get('student_id')
    
    if student_id and student_id in cooldown_data:
        last_scan_time = cooldown_data[student_id]
        if current_time - last_scan_time < cooldown_seconds:
            remaining_time = cooldown_seconds - (current_time - last_scan_time)
            return jsonify({
                'on_cooldown': True,
                'last_student_id': student_id,
                'remaining_seconds': round(remaining_time, 1)
            })
    
    return jsonify({
        'on_cooldown': False,
        'last_student_id': None,
        'remaining_seconds': 0
    })

# FIXED: Add cleanup for old cooldown entries (optional but recommended)
def cleanup_old_cooldowns():
    """Remove cooldown entries older than 1 hour to prevent memory leaks"""
    current_time = time.time()
    with cooldown_lock:
        # Create list of keys to remove to avoid modifying dict during iteration
        to_remove = [student_id for student_id, last_time in cooldown_data.items() 
                    if current_time - last_time > 3600]  # 1 hour
        for student_id in to_remove:
            del cooldown_data[student_id]

# Schedule cleanup (optional)
@app.before_request
def before_request():
    cleanup_old_cooldowns()

if __name__ == '__main__':
    app.run(debug=True, port="5001")