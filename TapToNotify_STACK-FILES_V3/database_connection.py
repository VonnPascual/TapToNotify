# database_connection.py
import mysql.connector

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="May31971P@$$",
        database="TAPTONOTIFY_V2"
    )
    return connection

