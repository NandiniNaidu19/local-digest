import feedparser

FEED_URL = "https://timesofindia.indiatimes.com/rssfeedstopstories.cms"

def fetch_articles():
    print(f"Fetching news from: {FEED_URL}\n")
    feed = feedparser.parse(FEED_URL)
    
    if feed.bozo:
        print("Warning: Issue parsing feed or feed unavailable.")
    
    # Display the top 5 articles
    for entry in feed.entries[:5]:
        title = entry.get("title", "No Title")
        link = entry.get("link", "No Link")
        published = entry.get("published", "No Date")
        
        print(f"📌 {title}")
        print(f"🔗 {link}")
        print(f"📅 {published}")
        print("-" * 50)

if __name__ == "__main__":
    fetch_articles()

    