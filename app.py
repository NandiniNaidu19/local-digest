import sqlite3
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enables Cross-Origin Resource Sharing for frontend access

DB_PATH = "news.db"


def get_db_connection():
    """Helper function to create a dictionary-like cursor connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Returns rows as dictionary-like objects
    return conn


@app.route("/api/health", methods=["GET"])
def health_check():
    """Simple status route to confirm server is active."""
    return jsonify({"status": "ok", "message": "Civic News Tracker API is running"})


@app.route("/api/articles", methods=["GET"])
def get_articles():
    """Fetch all processed articles with optional category filtering."""
    category = request.args.get("category")
    conn = get_db_connection()
    cursor = conn.cursor()

    if category:
        cursor.execute(
            """
            SELECT id, title, link, published, summary, category, llm_summary, story_id 
            FROM articles 
            WHERE processed = 1 AND LOWER(category) = LOWER(?)
            ORDER BY id DESC
            """,
            (category,),
        )
    else:
        cursor.execute(
            """
            SELECT id, title, link, published, summary, category, llm_summary, story_id 
            FROM articles 
            ORDER BY id DESC
            """
        )

    rows = cursor.fetchall()
    conn.close()

    articles = [dict(row) for row in rows]
    return jsonify({"count": len(articles), "articles": articles})


@app.route("/api/stories", methods=["GET"])
def get_clustered_stories():
    """Returns clustered stories, or falls back to raw articles if unclustered."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Try fetching clustered stories
    cursor.execute(
        """
        SELECT story_id, category, llm_summary, 
               COUNT(id) as coverage_count,
               GROUP_CONCAT(title, ' || ') as headlines,
               GROUP_CONCAT(link, ' || ') as sources
        FROM articles
        WHERE story_id IS NOT NULL
        GROUP BY story_id
        ORDER BY coverage_count DESC
        """
    )
    rows = cursor.fetchall()

    stories = []
    for row in rows:
        stories.append(
            {
                "story_id": row["story_id"],
                "category": row["category"] or "General",
                "summary": row["llm_summary"] or "No summary available.",
                "coverage_count": row["coverage_count"],
                "headlines": (
                    row["headlines"].split(" || ") if row["headlines"] else []
                ),
                "sources": row["sources"].split(" || ") if row["sources"] else [],
            }
        )

    # Fallback: If no clustered stories exist, return raw articles
    if not stories:
        cursor.execute("SELECT id, title, link, summary, category FROM articles")
        raw_rows = cursor.fetchall()
        for row in raw_rows:
            stories.append(
                {
                    "story_id": f"raw_{row['id']}",
                    "category": row["category"] or "Uncategorized",
                    "summary": row["summary"] or row["title"],
                    "coverage_count": 1,
                    "headlines": [row["title"]],
                    "sources": [row["link"]],
                }
            )

    conn.close()
    return jsonify({"count": len(stories), "stories": stories})

@app.route("/api/trending", methods=["GET"])
def get_trending_issues():
    """Returns stories covered by more than 1 source (trending issues)."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT story_id, category, llm_summary, 
               COUNT(id) as coverage_count,
               GROUP_CONCAT(title, ' || ') as headlines,
               GROUP_CONCAT(link, ' || ') as sources
        FROM articles
        WHERE processed = 1 AND story_id IS NOT NULL
        GROUP BY story_id
        HAVING coverage_count > 1
        ORDER BY coverage_count DESC
        """
    )

    rows = cursor.fetchall()
    conn.close()

    trending = [
        {
            "story_id": row["story_id"],
            "category": row["category"],
            "summary": row["llm_summary"],
            "coverage_count": row["coverage_count"],
            "headlines": (
                row["headlines"].split(" || ") if row["headlines"] else []
            ),
            "sources": row["sources"].split(" || ") if row["sources"] else [],
        }
        for row in rows
    ]

    return jsonify({"count": len(trending), "trending_stories": trending})

@app.route("/")
def home():
    return send_from_directory(".", "index.html")

if __name__ == "__main__":
    # Runs local server on http://127.0.0.1:5000
    app.run(debug=True, port=5000)