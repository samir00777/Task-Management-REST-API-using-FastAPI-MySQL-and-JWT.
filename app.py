from fastapi import FastAPI
import mysql.connector
import bcrypt
import jwt
from datetime import datetime, timedelta


# http://127.0.0.1:8000/docs

app = FastAPI()

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="taskdb"
)

cursor = db.cursor()

@app.post("/register")
def register(name: str, email: str, password: str):

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

    query = "INSERT INTO users (name,email,password) VALUES (%s,%s,%s)"
    cursor.execute(query, (name, email, hashed))
    db.commit()

    return {"message": "User registered"}


# @app.post("/login")
# def login(email: str, password: str):

#     query = "SELECT id,password FROM users WHERE email=%s"
#     cursor.execute(query,(email,))
#     user = cursor.fetchone()

#     if user and bcrypt.checkpw(password.encode(), user[1].encode()):
#         return {"message":"Login success"}

#     return {"message":"Invalid credentials"}



SECRET = "mysecret"

@app.post("/login")
def login(email: str, password: str):

    query = "SELECT id,password FROM users WHERE email=%s"
    cursor.execute(query, (email,))
    user = cursor.fetchone()

    if user:
        stored_password = user[1].encode()

        if bcrypt.checkpw(password.encode(), stored_password):

            payload = {
                "user_id": user[0],
                "exp": datetime.utcnow() + timedelta(hours=1)
            }

            token = jwt.encode(payload, SECRET, algorithm="HS256")

            return {"token": token}

    return {"message": "Invalid credentials"}




@app.post("/task")
def create_task(token: str, title: str, description: str, due_date: str):

    try:
        data = jwt.decode(token, SECRET, algorithms=["HS256"])
        user_id = data["user_id"]

        query = "INSERT INTO tasks (user_id,title,description,due_date,status) VALUES (%s,%s,%s,%s,%s)"
        cursor.execute(query, (user_id, title, description, due_date, "Pending"))
        db.commit()

        return {"message": "Task created"}

    except:
        return {"message": "Invalid token"}
    

@app.delete("/task/{task_id}")
def delete_task(task_id: int, token: str):

    try:
        data = jwt.decode(token, SECRET, algorithms=["HS256"])
        user_id = data["user_id"]

        query = "DELETE FROM tasks WHERE id=%s AND user_id=%s"
        cursor.execute(query, (task_id, user_id))
        db.commit()

        return {"message": "Task deleted"}

    except:
        return {"message": "Invalid token"}