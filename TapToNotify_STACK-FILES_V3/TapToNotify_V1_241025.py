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

# -----------------------------------------------------------------------------------------#
# Ensure the directory for saving QR codes exists
qr_folder = "TapToNotify_QR-Codes"  # Name of the folder where QR codes will be saved
os.makedirs(qr_folder, exist_ok=True)

# -----------------------------------------------------------------------------------------#
# Function to create MySQL database connection
def create_connection():
    """Create and return a MySQL database connection."""
    try:
        connection = mysql.connector.connect(
            host='localhost',         # e.g., 'localhost' or IP address
            user='root',              # your MySQL username
            password='May31971P@$$',  # your MySQL password
            database='AttendanceSystem'  # the database name
        )
        if connection.is_connected():
            print("Successfully connected to the database")
            return connection
    except Error as e:
        print(f"Error while connecting to MySQL: {e}")
        return None

# Function to fetch all student IDs from the database
def fetch_student_ids(connection):
    """Fetch all student IDs from the students table."""
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT student_id FROM student")  # Adjust table/column names
        student_ids = [row[0] for row in cursor.fetchall()]
        cursor.close()
        return student_ids
    except Error as e:
        print(f"Error fetching data: {e}")
        return []

# Function to fetch student name by student ID
def fetch_student_name(connection, student_id):
    """Fetch the student's full name (first and last) for a given student_id."""
    try:
        cursor = connection.cursor()
        query = "SELECT first_name, last_name FROM student WHERE student_id = %s"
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
    cursor = connection.cursor()
    query = """
        SELECT p.email
        FROM student s
        JOIN parent p ON s.parent_id = p.parent_id
        WHERE s.student_id = %s
    """
    cursor.execute(query, (student_id,))
    result = cursor.fetchone()
    cursor.close()
    return result[0] if result else None

# Function to close the database connection
def close_connection(connection):
    """Close the database connection."""
    if connection.is_connected():
        connection.close()
        print("MySQL connection is closed")

# -----------------------------------------------------------------------------------------#
# Function to generate QR codes for existing students
def generate_qr_for_existing_students(connection):
    student_ids = fetch_student_ids(connection)
    qr_folder = "TapToNotify_QR-Codes"
    os.makedirs(qr_folder, exist_ok=True)
    for student_id in student_ids:
        qr = qrcode.make(str(student_id))
        qr_filename = os.path.join(qr_folder, f"{student_id}.png")
        qr.save(qr_filename)
        print(f"QR code saved as {qr_filename}")

# -----------------------------------------------------------------------------------------#
# Function to scan QR code using webcam and display student name and ID
def scan_qr_from_webcam(connection):
    from pyzbar.pyzbar import decode, ZBarSymbol
    import time
    import cv2
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart

    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        print("Cannot open camera")
        return

    print("Starting webcam QR code scanner. Press 'q' to quit.")

    last_scanned_id = None
    last_scan_time = 0
    cooldown_seconds = 5

    cursor = connection.cursor()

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
                
                # Toggle student status
                new_status = toggle_student_status(connection, student_id)
                print(f"Student {student_name} is now {new_status}")

                # Send email notification
                if parent_email:
                    send_email_notification(student_name, student_id, parent_email, new_status)
                else:
                    print("[INFO] No parent email found in database.")

                display_text = f"{student_name} ({student_id})"
            else:
                print(f"Scanned student ID: {student_id}, Name not found")
                display_text = f"ID: {student_id} (Name not found)"

            # Draw rectangle and label
            (x, y, w, h) = barcode.rect
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(frame, display_text, (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

        cv2.imshow('QR Code Scanner', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    cursor.close()

# Function to toggle student status between ACTIVE and INACTIVE
def toggle_student_status(connection, student_id):
    cursor = connection.cursor()

    # Check current status
    cursor.execute("SELECT status FROM student WHERE student_id = %s", (student_id,))
    result = cursor.fetchone()

    if result:
        current_status = result[0]
        new_status = 'INACTIVE' if current_status == 'ACTIVE' else 'ACTIVE'

        # Update status
        cursor.execute("UPDATE student SET status = %s WHERE student_id = %s", (new_status, student_id))
        connection.commit()

        cursor.close()
        return new_status
    else:
        cursor.close()
        return None

# -----------------------------------------------------------------------------------------#
# Function to send automated email notification to the associated parent
def send_email_notification(student_name, student_id, recipient_email, status):
    sender_email = "taptonotify@gmail.com"
    sender_password = "vbbx oqvy ymwx rzsn"

    subject = "TapToNotify QR Scan Alert"
    body = f"""
    Hello,

    This is to notify you that your child's QR code was scanned:

    Student: {student_name}
    ID: {student_id}
    Status: {status}
    Time: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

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
# Main entry point
if __name__ == "__main__":
    conn = create_connection()
    if conn:
        # generate_qr_for_existing_students(conn)

        scan_qr_from_webcam(conn)
        close_connection(conn)