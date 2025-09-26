import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",     # Your MySQL server
        user="root",          # Change to your MySQL username
        password="root",  # Change to your MySQL password
        database="task"     # Make sure this DB exists
    )
