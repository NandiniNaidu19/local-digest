import sqlite3
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DB_PATH = "news.db"


@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "API is running", "endpoint": "/api/news"})


@app.route("/api/news", methods=["GET"])
def get_news():
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Fetches all available columns sorted by most recent
        cursor.execute("SELECT * FROM articles ORDER BY id DESC")
        rows = cursor.fetchall()
        conn.close()

        return jsonify([dict(row) for row in rows])
    except sqlite3.OperationalError as e:
        return jsonify({"error": f"Database error: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)