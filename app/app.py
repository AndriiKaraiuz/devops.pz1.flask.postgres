from flask import Flask, jsonify, request
import psycopg2
import os
import time

app = Flask(__name__)

DB_HOST = os.getenv("DB_HOST", "db")
DB_NAME = os.getenv("DB_NAME", "devopsdb")
DB_USER = os.getenv("DB_USER", "devopsuser")
DB_PASSWORD = os.getenv("DB_PASSWORD", "devopspassword")


def get_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )


def init_db():
    while True:
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS items (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL
                );
            """)
            conn.commit()
            cur.close()
            conn.close()
            print("Database initialized successfully")
            break
        except Exception as e:
            print("Waiting for database...", e)
            time.sleep(3)


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Flask REST API is running",
        "status": "success"
    })


@app.route("/items", methods=["GET"])
def get_items():
    init_db()

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM items ORDER BY id;")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    items = [{"id": row[0], "name": row[1]} for row in rows]
    return jsonify(items)


@app.route("/items", methods=["POST"])
def add_item():
    init_db()

    data = request.get_json()

    if not data or "name" not in data:
        return jsonify({"error": "Field 'name' is required"}), 400

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO items (name) VALUES (%s) RETURNING id;",
        (data["name"],)
    )
    item_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()

    return jsonify({
        "id": item_id,
        "name": data["name"]
    }), 201

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)