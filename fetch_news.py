import feedparser
import sqlite3

FEED_URL = "https://timesofindia.indiatimes.com/rssfeedstopstories.cms"
DB_NAME="news.db"

def init_db():
    """Create the SQLite database and articles table if they don't exist."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS articles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        link TEXT UNIQUE NOT NULL,
        published TEXT,
        summary TEXT,
        fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
"""
)

    conn.commit()
    conn.close()

def save_articles(articles):
    """Save a list of articles to the database, ignoring duplicates."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    new_count = 0
    for article in articles:
        try:
            cursor.execute(
                """
                INSERT INTO articles (title, link, published, summary)
                VALUES (?, ?, ?, ?)
            """,
                (article["title"], article["link"], article["published"], article["summary"]),
            )
            new_count += 1
        except sqlite3.IntegrityError:
            # Ignore duplicate links (thanks to UNIQUE constraint on 'link')
            pass

    conn.commit()
    conn.close()
    return new_count


def fetch_and_store_news():
    """Fetch RSS news and save new items to SQLite."""
    init_db()

    print(f"Fetching news from: {FEED_URL}...")
    feed = feedparser.parse(FEED_URL)

    if feed.bozo:
        print("Warning: Issue parsing feed or network error.")

    articles_to_insert = []
    for entry in feed.entries[:10]:  
        articles_to_insert.append(
            {
                "title": entry.get("title", "No Title"),
                "link": entry.get("link", "No Link"),
                "published": entry.get("published", "No Date"),
                "summary": entry.get("summary", ""),
            }
        )

    saved_count = save_articles(articles_to_insert)
    print(
        f"Success! Saved {saved_count} new articles to '{DB_NAME}' database."
    )


if __name__ == "__main__":
    fetch_and_store_news()