from fastapi import FastAPI, HTTPException, Depends
from typing import Mapping, Any, Optional, Dict
from db import get_connection
from models import Student, StudentUpdate, UserCreate
from auth import get_password_hash, verify_password, create_access_token, get_current_user

app = FastAPI(title="Students API", version="1.0")


# -------- CREATE TABLES IF NOT EXISTS -------- #
conn = get_connection()
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS members (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE,
    password VARCHAR(255)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    age INT,
    mobile VARCHAR(15) UNIQUE,
    email VARCHAR(100) UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
conn.close()

# -------- USER REGISTRATION -------- #
@app.post("/register")
def register(user: UserCreate):
    conn = get_connection()
    cursor = conn.cursor()
    hashed_password = get_password_hash(user.password)
    try:
        cursor.execute(
            "INSERT INTO members (username, password) VALUES (%s, %s)",
            (user.username, hashed_password)
        )
        conn.commit()
    except Exception:
        conn.close()
        raise HTTPException(status_code=400, detail="Username already exists")
    conn.close()
    return {"message": "User registered successfully"}

# -------- LOGIN -------- #
@app.post("/login")
def login(user: UserCreate):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM members WHERE username = %s", (user.username,))
    row = cursor.fetchone()
    conn.close()

    db_user: Optional[Mapping[str, Any]] = row if isinstance(row, dict) else None

    if not db_user or not verify_password(user.password, str(db_user["password"])):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_access_token({"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}

# -------- STUDENTS CRUD -------- #
@app.post("/students")
def create_student(student: Student, current_user: Dict = Depends(get_current_user)):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO students (name, age, mobile, email) VALUES (%s, %s, %s, %s)",
        (student.name, student.age, student.mobile, student.email)
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return {"id": new_id, "name": student.name, "age": student.age, "mobile": student.mobile, "email": student.email}

@app.get("/students")
def get_students(current_user: Dict = Depends(get_current_user)):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()
    conn.close()
    return students

# @app.get("/students/{student_id}")
# def get_student(student_id: int, current_user: Dict = Depends(get_current_user)):
#     conn = get_connection()
#     cursor = conn.cursor(dictionary=True)
#     cursor.execute("SELECT * FROM students WHERE id=%s", (student_id,))
#     student: Optional[Dict[str, str]] = cursor.fetchone()
#     conn.close()
#     if not student:
#         raise HTTPException(status_code=404, detail="Student not found")
#     return student

@app.put("/students/{student_id}")
def update_student(student_id: int, student: StudentUpdate, current_user: Dict = Depends(get_current_user)):
    conn = get_connection()
    cursor = conn.cursor()

    updates = []
    values = []

    if student.name:
        updates.append("name=%s")
        values.append(student.name)
    if student.age:
        updates.append("age=%s")
        values.append(student.age)
    if student.mobile:
        updates.append("mobile=%s")
        values.append(student.mobile)
    if student.email:
        updates.append("email=%s")
        values.append(student.email)

    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")

    values.append(student_id)
    sql = f"UPDATE students SET {', '.join(updates)} WHERE id=%s"
    cursor.execute(sql, tuple(values))
    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"id": student_id, "message": "Student updated successfully"}

@app.delete("/students/{student_id}")
def delete_student(student_id: int, current_user: Dict = Depends(get_current_user)):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE id=%s", (student_id,))
    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"id": student_id, "message": "Student deleted successfully"}
