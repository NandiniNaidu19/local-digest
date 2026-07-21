import ssl

# --- WINDOWS 7 / PYTHON 3.4 SSL FIX ---
try:
    ssl._create_default_https_context = ssl._create_unverified_context
except AttributeError:
    pass

try:
    import feedparser
except ImportError:
    print("[ERROR] 'feedparser' library is not installed.")
    print("Please run: pip install feedparser\n")
    exit(1)

# Times of India Feed (or replace with any RSS URL)
FEED_URL = "https://timesofindia.indiatimes.com/rssfeedstopstories.cms"


def clean_text(text):
    """Safely handles Unicode characters for Windows 7 terminal."""
    if not text:
        return ""
    text = str(text)

    # Replace smart quotes and dashes with standard ASCII equivalents
    replacements = {
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2013": "-",
        "\u2014": "-",
    }
    for orig, replacement in replacements.items():
        text = text.replace(orig, replacement)

    # Strip out any remaining unsupported Unicode characters safely
    return text.encode("ascii", "ignore").decode("ascii")


def fetch_articles():
    print("Fetching news from: {}\n".format(FEED_URL))

    feed = feedparser.parse(FEED_URL)

    if feed.bozo:
        print("[WARNING] Issue parsing feed or feed unavailable.")

    if not feed.entries:
        print("No articles found.")
        return

    # Display the top 5 articles
    for entry in feed.entries[:5]:
        title = clean_text(entry.get("title", "No Title"))
        link = clean_text(entry.get("link", "No Link"))
        published = clean_text(entry.get("published", "No Date"))

        print("[TITLE]     : " + title)
        print("[LINK]      : " + link)
        print("[PUBLISHED] : " + published)
        print("-" * 50)


if __name__ == "__main__":
    fetch_articles()