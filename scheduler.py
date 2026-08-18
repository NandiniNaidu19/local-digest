import os
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

from apscheduler.schedulers.blocking import BlockingScheduler
from fetch_news import fetch_and_store_news
from process_batch import run_pipeline

def scheduled_job():
    print("\n==========================================")
    print("⏰ [SCHEDULER] Running news update pipeline...")
    print("==========================================")
    
    try:
        print("[1/2] Fetching new RSS articles...")
        fetch_and_store_news()
    except Exception as e:
        print(f"❌ Error fetching RSS: {e}")

    try:
        print("[2/2] Running Gemini AI enrichment batch...")
        run_pipeline(batch_size=3)
    except Exception as e:
        print(f"Gemini processing note: {e}")

    print("==========================================")
    print("[SCHEDULER] Complete. Waiting 1 hour for next run...\n")

if __name__ == "__main__":
    # 1. Run once immediately when launched
    scheduled_job()

    # 2. Schedule to repeat every hour
    scheduler = BlockingScheduler()
    scheduler.add_job(scheduled_job, "interval", hours=1)

    print("Background scheduler started. Press Ctrl+C to stop.")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("Scheduler stopped.")