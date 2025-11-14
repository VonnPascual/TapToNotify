# For QR scanning
import cv2
from pyzbar.pyzbar import decode
from pyzbar.pyzbar import ZBarSymbol

# For QR generation
import qrcode

# For MySQL connection
import mysql.connector
from mysql.connector import Error

# For file handling and directories
import os

# For sending automated email
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# For date and time
from datetime import datetime
import time

# -----------------------------------------------------------------------------------------#
# Ensure the directory for saving QR codes exists
qr_folder = "TapToNotify_QR-Codes"
os.makedirs(qr_folder, exist_ok=True)

# -----------------------------------------------------------------------------------------#
# Function to create MySQL database connection
def create_connection():
    """Create and return a MySQL database connection."""
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='May31971P@$$',
            database='TAPTONOTIFY_V2'
        )
        if connection.is_connected():
            print("Successfully connected to the database")
            return connection
    except Error as e:
        print(f"Error while connecting to MySQL: {e}")
        return None

# Function to fetch all student IDs from the database
def fetch_student_ids(connection):
    """Fetch all student IDs from the Student table."""
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT student_id FROM Student")
        student_ids = [row[0] for row in cursor.fetchall()]
        cursor.close()
        return student_ids
    except Error as e:
        print(f"Error fetching data: {e}")
        return []

# Function to fetch student name by student ID
def fetch_student_name(connection, student_id):
    """Fetch the student's full name for a given student_id."""
    try:
        cursor = connection.cursor()
        query = "SELECT first_name, last_name FROM Student WHERE student_id = %s"
        cursor.execute(query, (student_id,))
        result = cursor.fetchone()
        cursor.close()
        if result:
            first_name, last_name = result
            full_name = f"{first_name} {last_name}"
            return full_name
        else:
            return None
    except Error as e:
        print(f"Error fetching student name: {e}")
        return None

# Function to fetch parent's email by student ID
def fetch_parent_email(connection, student_id):
    """Fetch parent email for notification."""
    try:
        cursor = connection.cursor()
        query = """
            SELECT p.parent_email
            FROM Student s
            JOIN Parent p ON s.parent_id = p.parent_id
            WHERE s.student_id = %s
        """
        cursor.execute(query, (student_id,))
        result = cursor.fetchone()
        cursor.close()
        return result[0] if result else None
    except Error as e:
        print(f"Error fetching parent email: {e}")
        return None

# Function to close the database connection
def close_connection(connection):
    """Close the database connection."""
    if connection.is_connected():
        connection.close()
        print("MySQL connection is closed")

# -----------------------------------------------------------------------------------------#
# Function to generate QR codes for existing students
def generate_qr_for_existing_students(connection):
    """Generate QR codes using student_id."""
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT student_id, first_name, last_name FROM Student")
        students = cursor.fetchall()
        cursor.close()
        
        qr_folder = "TapToNotify_QR-Codes"
        os.makedirs(qr_folder, exist_ok=True)
        
        for student_id, first_name, last_name in students:
            # Use student_id for QR data (simple and unique)
            qr_data = str(student_id)
            qr = qrcode.make(qr_data)
            qr_filename = os.path.join(qr_folder, f"student_{student_id}.png")
            qr.save(qr_filename)
            
            # Update the database with QR info
            update_qr_in_database(connection, student_id, qr_data, qr_filename)
            
            print(f"QR code for {first_name} {last_name} (ID: {student_id}) saved as {qr_filename}")
            
        print("QR code generation completed successfully!")
        
    except Error as e:
        print(f"Error generating QR codes: {e}")

def update_qr_in_database(connection, student_id, qr_data, qr_image_path):
    """Update the Student table with QR code information."""
    try:
        cursor = connection.cursor()
        cursor.execute(
            "UPDATE Student SET qr_data = %s, qr_image_path = %s WHERE student_id = %s",
            (qr_data, qr_image_path, student_id)
        )
        connection.commit()
        cursor.close()
        print(f"Updated QR data for student {student_id} in database")
    except Error as e:
        print(f"Error updating QR data in database: {e}")

# -----------------------------------------------------------------------------------------#
# Function to scan QR code using webcam and log campus entry/exit
def scan_qr_from_webcam(connection):
    """Scan QR codes and log campus entry/exit."""
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        print("Cannot open camera")
        return

    print("Starting webcam QR code scanner. Press 'q' to quit.")
    print("System will log campus entry and exit only.")

    last_scanned_id = None
    last_scan_time = 0
    cooldown_seconds = 5

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame")
            break

        detected_barcodes = decode(frame, symbols=[ZBarSymbol.QRCODE])

        for barcode in detected_barcodes:
            student_id = barcode.data.decode('utf-8')
            current_time = time.time()

            # Prevent duplicate scans within cooldown
            if student_id == last_scanned_id and (current_time - last_scan_time < cooldown_seconds):
                continue

            last_scanned_id = student_id
            last_scan_time = current_time

            # Fetch student details
            student_name = fetch_student_name(connection, student_id)
            parent_email = fetch_parent_email(connection, student_id)

            if student_name:
                print(f"\n[QR DETECTED]")
                print(f"Student ID: {student_id}")
                print(f"Student Name: {student_name}")
                print(f"Parent Email: {parent_email if parent_email else 'Not found'}")
                
                # Log campus entry/exit (no status toggling)
                log_action = log_campus_movement(connection, student_id)
                print(f"Campus movement: {log_action}")

                # Send email notification
                if parent_email:
                    send_email_notification(student_name, student_id, parent_email, log_action)
                else:
                    print("[INFO] No parent email found in database.")

                display_text = f"{student_name} - {log_action}"
            else:
                print(f"Scanned student ID: {student_id}, Student not found")
                display_text = f"ID: {student_id} (Not found)"

            # Draw rectangle and label
            (x, y, w, h) = barcode.rect
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(frame, display_text, (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

        cv2.imshow('QR Code Scanner - Campus Flow Monitoring', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

# NEW FUNCTION: Log campus entry/exit only
def log_campus_movement(connection, student_id):
    """Log campus entry and exit movements with simplified logic."""
    try:
        cursor = connection.cursor()
        today = datetime.now().date()
        current_time = datetime.now().time()
        
        print(f"🔍 DEBUG LOG_CAMPUS_MOVEMENT START")
        print(f"📅 Today: {today} (type: {type(today)})")
        print(f"🕒 Current Time: {current_time} (type: {type(current_time)})")
        print(f"🎯 Student ID: {student_id}")
        
        # Check for the most recent attendance record for today
        cursor.execute(
            """SELECT attendance_id, log_in_time, log_out_time 
               FROM Attendance 
               WHERE student_id = %s AND date = %s 
               ORDER BY attendance_id DESC 
               LIMIT 1""",
            (student_id, today)
        )
        existing = cursor.fetchone()
        
        print(f"📊 Existing record: {existing}")
        
        if not existing:
            # No record for today - CREATE NEW ENTRY
            print(f"➡️ Creating NEW ENTRY record")
            cursor.execute(
                "INSERT INTO Attendance (student_id, date, log_in_time) VALUES (%s, %s, %s)",
                (student_id, today, current_time)
            )
            action = "ENTERED campus"
            print(f"✅ Student {student_id} entered campus at {current_time}")
            
        else:
            attendance_id, log_in_time, log_out_time = existing
            print(f"📋 Record details - ID: {attendance_id}, In: {log_in_time} (type: {type(log_in_time)}), Out: {log_out_time} (type: {type(log_out_time)})")
            
            if log_out_time is None:
                # Has entry but no exit - LOG EXIT
                print(f"➡️ Adding EXIT time to existing record")
                cursor.execute(
                    "UPDATE Attendance SET log_out_time = %s WHERE attendance_id = %s",
                    (current_time, attendance_id)
                )
                action = "EXITED campus"
                print(f"✅ Student {student_id} exited campus at {current_time}")
            else:
                # Has both entry and exit - CREATE NEW ENTRY
                print(f"➡️ Creating NEW ENTRY record (multiple entries today)")
                cursor.execute(
                    "INSERT INTO Attendance (student_id, date, log_in_time) VALUES (%s, %s, %s)",
                    (student_id, today, current_time)
                )
                action = "ENTERED campus"
                print(f"✅ Student {student_id} entered campus again at {current_time}")
        
        connection.commit()
        
        # Verify the data was inserted correctly
        cursor.execute(
            "SELECT attendance_id, log_in_time, log_out_time FROM Attendance WHERE student_id = %s AND date = %s ORDER BY attendance_id DESC LIMIT 1",
            (student_id, today)
        )
        verify_record = cursor.fetchone()
        print(f"✅ VERIFICATION - Stored record: {verify_record}")
        if verify_record:
            print(f"✅ VERIFICATION - Log In: {verify_record[1]} (type: {type(verify_record[1])})")
            print(f"✅ VERIFICATION - Log Out: {verify_record[2]} (type: {type(verify_record[2])})")
        
        cursor.close()
        print(f"🔍 DEBUG LOG_CAMPUS_MOVEMENT END")
        return action
        
    except Error as e:
        print(f"❌ Error logging campus movement: {e}")
        import traceback
        print(f"❌ Full error: {traceback.format_exc()}")
        return "Error logging movement"

# -----------------------------------------------------------------------------------------#
# Function to send automated email notification to the associated parent
def send_email_notification(student_name, student_id, recipient_email, action):
    """Send email notification about campus movement."""
    sender_email = "taptonotify@gmail.com"
    sender_password = "vbbx oqvy ymwx rzsn"

    subject = "TapToNotify Campus Movement Alert"
    body = f"""
    Hello,

    This is to notify you about your child's campus movement:

    Student: {student_name}
    Student ID: {student_id}
    Action: {action}
    Time: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

    This is an automated notification from the campus flow monitoring system.

    Regards,
    TapToNotify System
    """

    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = recipient_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)
            print(f"[EMAIL SENT] Notification sent to {recipient_email}")
    except Exception as e:
        print(f"[EMAIL ERROR] Failed to send email: {e}")


# -----------------------------------------------------------------------------------------#
#Function to generate QR code for a specific student
def generate_student_qr(connection, student_id):
    """Generate QR code for a specific student and return the path"""
    cursor = connection.cursor()
    cursor.execute("SELECT student_id, first_name, last_name FROM Student WHERE student_id = %s", (student_id,))
    student = cursor.fetchone()
    
    if student:
        student_id, first_name, last_name = student
        qr_data = str(student_id)
        qr = qrcode.make(qr_data)
        
        qr_folder = "static/qr_codes"
        os.makedirs(qr_folder, exist_ok=True)
        
        qr_filename = f"student_{student_id}.png"
        qr_path = os.path.join(qr_folder, qr_filename)
        qr.save(qr_path)
        
        # Update database
        cursor.execute(
            "UPDATE Student SET qr_data = %s, qr_image_path = %s WHERE student_id = %s",
            (qr_data, qr_path, student_id)
        )
        
        cursor.close()
        return qr_path
    
    cursor.close()
    return None

def get_student_qr_url(student_id):
    """Get the URL for a student's QR code"""
    return f"/static/qr_codes/student_{student_id}.png"

# -----------------------------------------------------------------------------------------#
# Main entry point
if __name__ == "__main__":
    conn = create_connection()
    if conn:
        # Uncomment the line below to generate QR codes for all students
        # generate_qr_for_existing_students(conn)

        scan_qr_from_webcam(conn)
        close_connection(conn)

