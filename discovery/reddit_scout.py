import os
import praw
from dotenv import load_dotenv
from typing import List, Dict

load_dotenv()

class RedditScout:
    def __init__(self):
        self.reddit = praw.Reddit(
            client_id=os.getenv("REDDIT_CLIENT_ID"),
            client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
            user_agent=os.getenv("REDDIT_USER_AGENT", "job-hunter-bot-v1"),
            username=os.getenv("REDDIT_USERNAME"),
            password=os.getenv("REDDIT_PASSWORD")
        )

    def get_job_leads(self, subreddits: List[str] = ["forhire", "jobbit"]) -> List[Dict]:
        """
        Scans subreddits for new job postings.
        """
        leads = []
        try:
            for sub_name in subreddits:
                subreddit = self.reddit.subreddit(sub_name)
                for submission in subreddit.new(limit=10):
                    # Simple filter for [Hiring] posts
                    if "[Hiring]" in submission.title or "Hiring" in submission.link_flair_text or "hiring" in submission.title.lower():
                        leads.append({
                            "company": "Reddit User",
                            "title": submission.title,
                            "url": submission.url,
                            "platform": f"Reddit/r/{sub_name}",
                            "platform_id": submission.id
                        })
        except Exception as e:
            print(f"Reddit API Error: {e}")
            
        return leads

if __name__ == "__main__":
    scout = RedditScout()
    # leads = scout.get_job_leads()
    # print(f"Found {len(leads)} leads from Reddit.")
