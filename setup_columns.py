import sqlite3
conn = sqlite3.connect("news.db")
cur = conn.cursor()
cur.execute("SELECT title, category, llm_summary FROM articles LIMIT 10")
for row in cur.fetchall():
    print(row)
    print("---")
    