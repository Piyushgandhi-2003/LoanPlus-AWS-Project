import os
import re
import logging

import pymysql
from flask import Flask, jsonify, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024  # 16 KB request limit
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO").upper())

# Configure these values through the process environment. Never commit real values.
DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME", "loanplus_db")

def get_db_connection():
    missing = [name for name, value in {
        "DB_HOST": DB_HOST, "DB_USER": DB_USER, "DB_PASSWORD": DB_PASSWORD
    }.items() if not value]
    if missing:
        raise RuntimeError("Missing required database environment configuration")
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        connect_timeout=5,
        cursorclass=pymysql.cursors.DictCursor,
        charset="utf8mb4",
        autocommit=False,
    )

@app.get("/api/health")
def health_check():
    return jsonify({"status": "healthy", "service": "LoanPlus Backend"}), 200

@app.post("/api/apply")
def apply_loan():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON"}), 400

    required_fields = [
        "fullName", "email", "mobileNumber", "uidNumber",
        "panNumber", "cibilScore", "loanType"
    ]
    for field in required_fields:
        value = data.get(field)
        if value is None or str(value).strip() == "":
            return jsonify({"error": f"Missing required field: {field}"}), 400

    full_name = str(data["fullName"]).strip()
    email = str(data["email"]).strip()
    mobile = re.sub(r"\s+", "", str(data["mobileNumber"]))
    uid = re.sub(r"\s+", "", str(data["uidNumber"]))
    pan = str(data["panNumber"]).strip().upper()
    loan_type = str(data["loanType"]).strip()

    if len(full_name) > 150:
        return jsonify({"error": "Full name is too long"}), 400
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) or len(email) > 150:
        return jsonify({"error": "Enter a valid email address"}), 400
    if not re.fullmatch(r"[0-9]{10,15}", mobile):
        return jsonify({"error": "Enter a valid mobile number"}), 400
    # Format validation only; this application must not be used to verify identity.
    if not re.fullmatch(r"[0-9]{12}", uid):
        return jsonify({"error": "UID must contain 12 digits"}), 400
    if not re.fullmatch(r"[A-Z]{5}[0-9]{4}[A-Z]", pan):
        return jsonify({"error": "Enter a valid PAN format"}), 400
    if loan_type not in {"Home Loan", "Vehicle Loan", "Gold Loan", "Personal Loan"}:
        return jsonify({"error": "Select a valid loan type"}), 400

    try:
        cibil = int(data["cibilScore"])
    except (TypeError, ValueError):
        return jsonify({"error": "CIBIL score must be a whole number"}), 400
    if not 300 <= cibil <= 900:
        return jsonify({"error": "CIBIL score must be between 300 and 900"}), 400

    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO loan_applications
                (full_name, email, mobile_number, uid_number, pan_number,
                 cibil_score, loan_type)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (full_name, email, mobile, uid, pan, cibil, loan_type),
            )
        conn.commit()
        return jsonify({
            "message": "Loan application submitted successfully!",
            "status": "SUCCESS",
        }), 201
    except Exception:
        if conn:
            conn.rollback()
        # Keep credentials, SQL details, and personal data out of client responses/logs.
        app.logger.exception("Loan application database operation failed")
        return jsonify({"error": "Unable to process the application right now"}), 500
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    # Local development only. Use Gunicorn in deployment; debug stays disabled.
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
