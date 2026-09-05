from flask import Flask, jsonify
from flask_cors import CORS
import sqlite3
from apscheduler.schedulers.background import BackgroundScheduler

from fetch_news import fetch_and_store_news 
from process_batch import run_pipeline

app = Flask(__name__)
CORS(app)

DB_NAME = "news.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "status": "online",
        "message": "The Local Digest API is running. Access news endpoint at /api/news"
    }), 200

@app.route('/api/news', methods=['GET'])
def get_news():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Explicitly pull enriched columns and prioritize processed records
        cursor.execute('''
            SELECT id, title, link, summary, llm_summary, category, story_id, processed
            FROM articles
            ORDER BY processed DESC, id DESC
            LIMIT 50
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        articles = [dict(row) for row in rows]
        return jsonify(articles), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

def scheduled_job():
    print("[INFO] Running scheduled news fetch and AI processing job...")
    try:
        fetch_and_store_news()
        run_pipeline(batch_size=5)
        print("[SUCCESS] Scheduled job completed successfully.")
    except Exception as e:
        print(f"[ERROR] Error in scheduled job: {e}")

# Initialize and start background scheduler
scheduler = BackgroundScheduler()
scheduler.add_job(func=scheduled_job, trigger="interval", minutes=60)
scheduler.start()

if __name__ == '__main__':
    # Run an initial fetch and enrichment pass on startup
    scheduled_job()
    
    try:
        app.run(debug=True, port=5000)
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()