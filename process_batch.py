import json
import os
import sqlite3
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables from .env file
load_dotenv()

# Initialize client using GEMINI_API_KEY environment variable
client = genai.Client()
DB_PATH = "news.db"


def ensure_columns_exist():
    """Ensures database schema has required tracking columns."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(articles);")
    existing_cols = [row[1] for row in cursor.fetchall()]

    if "processed" not in existing_cols:
        cursor.execute(
            "ALTER TABLE articles ADD COLUMN processed BOOLEAN DEFAULT 0;"
        )
    if "story_id" not in existing_cols:
        cursor.execute("ALTER TABLE articles ADD COLUMN story_id TEXT;")

    conn.commit()
    conn.close()


def fetch_unprocessed_articles(batch_size=3):
    """Retrieves unprocessed articles from SQLite."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, title, summary, link 
        FROM articles 
        WHERE processed = 0 OR processed IS NULL 
        LIMIT ?
        """,
        (batch_size,),
    )
    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "id": row[0],
            "title": row[1],
            "body": row[2][:500] if row[2] else "",  # Truncated to stay under token limits
            "source": row[3],
        }
        for row in rows
    ]


def process_with_gemini(articles_data):
    """Sends articles to Gemini using gemini-2.5-flash with retry handling."""
    prompt = f"""
    Analyze the following news articles:
    {json.dumps(articles_data, indent=2)}

    Tasks:
    1. Provide a concise 2-line summary for each.
    2. Assign a broad category (Infrastructure, Governance, Economy, Traffic, National, Technology).
    3. Cluster identical stories with a shared `story_id` (e.g. "story_01"). Unique stories get distinct IDs.
    """

    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model="gemini-3.6-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema={
                        "type": "ARRAY",
                        "items": {
                            "type": "OBJECT",
                            "properties": {
                                "id": {"type": "INTEGER"},
                                "category": {"type": "STRING"},
                                "summary": {"type": "STRING"},
                                "story_id": {"type": "STRING"},
                            },
                            "required": [
                                "id",
                                "category",
                                "summary",
                                "story_id",
                            ],
                        },
                    },
                ),
            )
            return json.loads(response.text)

        except Exception as e:
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                print(
                    f"Rate limit reached. Waiting 20 seconds before retry {attempt + 1}/{max_retries}..."
                )
                time.sleep(20)
            else:
                raise e

    raise Exception("Rate limit retries exhausted. Try again in a few minutes.")


def save_enrichment_results(results):
    """Saves generated LLM summaries, categories, and story IDs back to SQLite."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    for item in results:
        cursor.execute(
            """
            UPDATE articles 
            SET llm_summary = ?, category = ?, story_id = ?, processed = 1 
            WHERE id = ?
            """,
            (item["summary"], item["category"], item["story_id"], item["id"]),
        )

    conn.commit()
    conn.close()


def run_pipeline(batch_size=3):
    ensure_columns_exist()
    articles = fetch_unprocessed_articles(batch_size)

    if not articles:
        print("No unprocessed articles remaining in database.")
        return

    print(f"Processing batch of {len(articles)} articles with Gemini...")
    enriched_data = process_with_gemini(articles)
    save_enrichment_results(enriched_data)
    print(
        f"Batch completed successfully! Enriched and clustered {len(enriched_data)} items."
    )


if __name__ == "__main__":
    run_pipeline(batch_size=3)