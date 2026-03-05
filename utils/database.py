import os
import sqlite3
from datetime import datetime, timedelta
from typing import Optional, List, Dict
from dotenv import load_dotenv

load_dotenv()

class DatabaseManager:
    def __init__(self, db_path: str = os.getenv("DATABASE_PATH", "jobs.db")):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # unique fingerprint: company_name | job_title
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS jobs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fingerprint TEXT UNIQUE,
                    company_name TEXT,
                    job_title TEXT,
                    job_url TEXT,
                    platform_id TEXT,
                    applied_at TIMESTAMP,
                    status TEXT DEFAULT 'PENDING'
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS applications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id INTEGER,
                    answer_map TEXT,
                    cover_letter TEXT,
                    generated_at TIMESTAMP,
                    FOREIGN KEY (job_id) REFERENCES jobs (id)
                )
            """)
            conn.commit()

    def check_cooldown(self, company: str, title: str, cooldown_days: int = 60) -> bool:
        """Returns True if the job is in cooldown (already applied recently)."""
        fingerprint = f"{company.lower()}|{title.lower()}"
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT applied_at FROM jobs WHERE fingerprint = ? AND applied_at IS NOT NULL",
                (fingerprint,)
            )
            result = cursor.fetchone()
            if result:
                applied_at = datetime.fromisoformat(result[0])
                if datetime.now() - applied_at < timedelta(days=cooldown_days):
                    return True
        return False

    def add_job(self, company: str, title: str, url: str, platform_id: str = None) -> int:
        fingerprint = f"{company.lower()}|{title.lower()}"
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO jobs (fingerprint, company_name, job_title, job_url, platform_id) VALUES (?, ?, ?, ?, ?)",
                    (fingerprint, company, title, url, platform_id)
                )
                conn.commit()
                return cursor.lastrowid
        except sqlite3.IntegrityError:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id FROM jobs WHERE fingerprint = ?", (fingerprint,))
                return cursor.fetchone()[0]

    def mark_applied(self, job_id: int):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE jobs SET applied_at = ?, status = 'APPLIED' WHERE id = ?",
                (datetime.now().isoformat(), job_id)
            )
            conn.commit()

if __name__ == "__main__":
    db = DatabaseManager()
    print("Database initialized.")
