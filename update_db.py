import sqlite3

conn = sqlite3.connect("news.db")
cursor = conn.cursor()

# Add columns to store LLM enrichment outputs
cursor.execute("ALTER TABLE articles ADD COLUMN processed BOOLEAN DEFAULT 0;")
cursor.execute("ALTER TABLE articles ADD COLUMN category TEXT;")
cursor.execute("ALTER TABLE articles ADD COLUMN summary TEXT;")
cursor.execute("ALTER TABLE articles ADD COLUMN story_id TEXT;")

conn.commit()
conn.close()
print("Database schema updated successfully.")