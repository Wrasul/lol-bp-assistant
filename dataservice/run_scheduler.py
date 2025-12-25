# dataservice/run_scheduler.py
# --- FINAL, CLEANED, AND CORRECT VERSION ---

import time
from apscheduler.schedulers.blocking import BlockingScheduler
from datetime import datetime, timedelta
import os
import sqlite3

# === 核心修正：删除了所有 sys.path 的修改 ===
# Python现在会自动处理路径，因为我们将从根目录运行。

# === 导入语句保持不变，因为它们从项目根的角度看是正确的 ===
from dataservice.scrapers.fandom_scraper_core import scrape_event_data
from dataservice.pipelines.store_match_data import store_matches_data
from shared_config import DB_FILE_PATH # <-- 这个导入现在也能正确工作了

# --- 文件的其余所有功能代码，完全保持不变 ---

DAILY_UPDATE_TARGETS = [
    "Demacia Cup 2025",
    
    # === LCK 2026 Season ===
    "LCK/2026 Season/Cup",
    "LCK/2026 Season/Rounds 1-2",
    "LCK/2026 Season/Road to MSI",
    "LCK/2026 Season/Rounds 3-5",
    "LCK/2026 Season/Season Play-In",
    "LCK/2026 Season/Season Playoffs",
    
    # === LPL 2026 Season ===
    "LPL/2026 Season/Split 1",
    "LPL/2026 Season/Split 1 Playoffs",
    "LPL/2026 Season/Split 2 Placements",
    "LPL/2026 Season/Split 2",
    "LPL/2026 Season/Split 2 Playoffs",
    "LPL/2026 Season/Split 3",
    "LPL/2026 Season/Grand Finals",
    "LPL/2026 Season/Regional Finals",

    # === World Championship 2026 ===
    "2026 Season World Championship/Play-In Stage",
    "2026 Season World Championship/Main Event",
    "Demacia Cup 2026",
]

def daily_update_job():
    print(f"\n{'='*20} [DAILY UPDATER] - {datetime.now()} {'='*20}")
    print("--- Starting daily quick update for current events ---")
    all_new_matches = []
    for event in DAILY_UPDATE_TARGETS:
        matches_from_event = scrape_event_data(event, silent=True)
        if matches_from_event:
            all_new_matches.extend(matches_from_event)
    
    if all_new_matches:
        events_scraped = tuple(set(m['event'] for m in all_new_matches))
        print(f"\n--- Found new data for events: {', '.join(events_scraped)} ---")
        try:
            conn = sqlite3.connect(DB_FILE_PATH)
            cursor = conn.cursor()
            placeholders = ','.join('?' for _ in events_scraped)
            cursor.execute(f"SELECT id FROM professional_matches WHERE event IN ({placeholders})", events_scraped)
            match_ids_to_delete = [row[0] for row in cursor.fetchall()]
            if match_ids_to_delete:
                id_placeholders = ','.join('?' for _ in match_ids_to_delete)
                cursor.execute(f"DELETE FROM match_picks_bans WHERE match_id IN ({id_placeholders})", match_ids_to_delete)
                cursor.execute(f"DELETE FROM professional_matches WHERE id IN ({id_placeholders})", match_ids_to_delete)
                print(f"  Deleted {len(match_ids_to_delete)} old records for these events.")
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"  Error while cleaning old data: {e}")
        store_matches_data(all_new_matches)
    else:
        print("\n--- No new match data found for current events. Database is up to date. ---")
    print("\n--- Daily quick update finished ---")


if __name__ == '__main__':
    scheduler = BlockingScheduler(timezone="Asia/Shanghai")
    scheduler.add_job(daily_update_job, 'cron', hour=6, minute=0, jitter=300)
    scheduler.add_job(daily_update_job, 'date', run_date=datetime.now() + timedelta(seconds=5))
    
    print("="*60)
    print("✅ Automated DAILY UPDATE Service is now RUNNING.")
    print("  Press Ctrl+C to stop the service.")
    print("="*60)
    
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("\n🛑 Daily update service stopped.")
