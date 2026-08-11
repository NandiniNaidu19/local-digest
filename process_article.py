from dotenv import load_dotenv
import google.generativeai as genai
import sqlite3
import os
import time

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-flash-latest")

conn = sqlite3.connect("news.db")
cur = conn.cursor()

cur.execute("SELECT id, title, summary FROM articles WHERE category IS NULL")
rows = cur.fetchall()

print(f"Processing {len(rows)} articles...")

for article_id, title, summary in rows:
    prompt = f"""Categorize this news article into exactly one category:
infrastructure, water, traffic, governance, sanitation, or other.
infrastructure = construction, bridges, buildings, power supply
traffic = roads, congestion, accidents, public transport
water = water supply, drainage, flooding
governance = policy, officials, elections, budgets
sanitation = garbage, cleanliness, waste management

Then write a 2-3 line summary that mentions the specific location and issue if present.

Title: {title}
Description: {summary}

Respond in this format:
Category: <category>
Summary: <summary>
"""
    try:
        response = model.generate_content(prompt)
        text = response.text

        category = text.split("Category:")[1].split("\n")[0].strip()
        new_summary = text.split("Summary:")[1].strip()

        cur.execute(
            "UPDATE articles SET category=?, llm_summary=? WHERE id=?",
            (category, new_summary, article_id)
        )
        conn.commit()
        print(f"Processed: {title[:50]}... -> {category}")

    except Exception as e:
        print(f"Failed on article {article_id}: {e}")

    time.sleep(1)  # small delay to avoid hitting rate limits

conn.close()
print("Done!")