import logging
import psycopg2
import json
import azure.functions as func
import os

# Database settings from environment
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")
DB_PORT = os.getenv("DB_PORT", "5432")

def main(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('Processing student_api request...')

    try:
        if req.method == "GET":
            # Get all students
            conn = psycopg2.connect(
                host=DB_HOST, dbname=DB_NAME,
                user=DB_USER, password=DB_PASS, port=DB_PORT
            )
            cur = conn.cursor()
            cur.execute("SELECT student_id, name, age, enrollment_date FROM students;")
            rows = cur.fetchall()
            result = [
                {"student_id": r[0], "name": r[1], "age": r[2], "enrollment_date": str(r[3])}
                for r in rows
            ]
            cur.close()
            conn.close()
            return func.HttpResponse(json.dumps(result), mimetype="application/json")

        elif req.method == "POST":
            # Insert student
            try:
                body = req.get_json()
            except ValueError:
                return func.HttpResponse("Invalid JSON", status_code=400)

            name = body.get("name")
            age = body.get("age")

            if not name or not age:
                return func.HttpResponse("Name and Age required", status_code=400)

            conn = psycopg2.connect(
                host=DB_HOST, dbname=DB_NAME,
                user=DB_USER, password=DB_PASS, port=DB_PORT
            )
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO students (name, age) VALUES (%s, %s) RETURNING student_id;",
                (name, age)
            )
            new_id = cur.fetchone()[0]
            conn.commit()
            cur.close()
            conn.close()

            return func.HttpResponse(
                json.dumps({"message": "Student inserted", "student_id": new_id}),
                mimetype="application/json"
            )

        else:
            return func.HttpResponse("Only GET and POST supported", status_code=405)

    except Exception as e:
        logging.error(f"Error: {e}")
        return func.HttpResponse(f"Internal Server Error: {e}", status_code=500)
