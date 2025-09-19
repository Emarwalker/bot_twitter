import os
import time
import random
import tweepy
import schedule

# Optional: load .env if present (useful for local dev)
try:
    from dotenv import load_dotenv  # type: ignore
    load_dotenv()
except Exception:
    pass

# Read credentials from environment variables
API_KEY = os.getenv("API_KEY")
API_SECRET = os.getenv("API_SECRET")
ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")
ACCESS_SECRET = os.getenv("ACCESS_SECRET")

if not all([API_KEY, API_SECRET, ACCESS_TOKEN, ACCESS_SECRET]):
    raise RuntimeError("Missing API credentials. Please set API_KEY, API_SECRET, ACCESS_TOKEN, ACCESS_SECRET.")

# Create v2 client (OAuth 1.0a user context)
client = tweepy.Client(
    consumer_key=API_KEY,
    consumer_secret=API_SECRET,
    access_token=ACCESS_TOKEN,
    access_token_secret=ACCESS_SECRET,
)

TWEETS_FILE = os.getenv("TWEETS_FILE", "tweets.txt")
MAX_LEN = int(os.getenv("TWEET_MAX_LEN", "280"))

def pick_tweet(path: str) -> str:
    # อ่านไฟล์ทั้งหมด
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # แยกโพสต์ตาม ---
    posts = [p.strip() for p in content.split("---") if p.strip()]
    if not posts:
        raise RuntimeError("tweets.txt is empty or no posts separated by ---")

    # สุ่มเลือกโพสต์
    tweet = random.choice(posts)

    # วนโพสต์ไปท้ายไฟล์
    posts.remove(tweet)
    posts.append(tweet)

    # เขียนไฟล์กลับ
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n\n---\n\n".join(posts) + "\n")

    # คืนค่าข้อความ (ไม่เกิน MAX_LEN)
    return tweet[:MAX_LEN]

def post_tweet():
    try:
        text = pick_tweet(TWEETS_FILE)
        client.create_tweet(text=text)
        print("✅ Posted:\n", text, "\n")
    except Exception as e:
        print("❌ Error:", e)

def main():
    # Schedules (default: 09:00, 15:00, 21:00) – override via env if desired
    times = os.getenv("POST_TIMES=02:00,08:00,14:00").split(",")
    for t in times:
        t = t.strip()
        if not t:
            continue
        schedule.every().day.at(t).do(post_tweet)
        print(f"⏰ Scheduled posting at {t} daily")
    print("🤖 Bot started. Running 24/7...")
    while True:
        schedule.run_pending()
        time.sleep(30)

if __name__ == "__main__":
    main()
