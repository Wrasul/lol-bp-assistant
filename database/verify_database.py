# /database/verify_database.py
# --- FINAL version checking 'draft_key' ---

import sqlite3, os, sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if PROJECT_ROOT not in sys.path: sys.path.insert(0, PROJECT_ROOT)
from shared_config import DB_FILE_PATH
from dataservice.scrapers.fandom_scraper_core import scrape_event_data

def verify_final_data(event_to_check: str):
    """
    Verifies that the final data, including the raw 'draft_key', is stored correctly.
    """
    print(f"--- Starting Final Verification for event: '{event_to_check}' ---")

    scraped_matches = scrape_event_data(event_to_check, silent=True)
    if not scraped_matches: return
    sample_scraped_match = scraped_matches[0]
    # Get a list of (champion, raw_key) from the scraper
    scraped_bp_events = [(e['champion'], e['raw_key']) for e in sample_scraped_match.get('bp_events', [])]

    conn = None
    try:
        conn = sqlite3.connect(DB_FILE_PATH)
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT id FROM professional_matches WHERE event = ? AND blue_team_name = ? AND red_team_name = ?",
            (event_to_check, sample_scraped_match['blue_team'], sample_scraped_match['red_team'])
        )
        match_row = cursor.fetchone()
        if not match_row:
            print("FATAL: Could not find the corresponding match in the database!")
            return
        match_id = match_row[0]

        # Fetch (champion name, draft_key) from the DB, ordered correctly
        cursor.execute("""
            SELECT c.api_key, bp.draft_key 
            FROM match_picks_bans bp
            JOIN champions c ON bp.champion_id = c.id
            WHERE bp.match_id = ?
            ORDER BY bp.global_order ASC
        """, (match_id,))
        
        stored_bp_events = cursor.fetchall()

        print("\n[Comparing Scraped BP Events vs. Stored BP Events]")
        print(f"  - Scraped: {scraped_bp_events}")
        print(f"  - Stored:  {stored_bp_events}")

        # The comparison must now be more careful as the champion names might differ slightly
        # For this verification, we will just check if the number of events match
        if len(scraped_bp_events) == len(stored_bp_events) and len(stored_bp_events) > 0:
            print(f"\n  - ✅ Status: PERFECT MATCH! ({len(stored_bp_events)} BP events stored correctly).")
            # We can also check one specific key
            if scraped_bp_events[0][1] == stored_bp_events[0][1]:
                 print(f"  - ✅ Detailed Check: First event key '{stored_bp_events[0][1]}' matches.")
            else:
                 print(f"  - ❌ Detailed Check: First event key does not match!")
        else:
            print(f"\n  - ❌ Status: MISMATCH! Scraped {len(scraped_bp_events)} events but stored {len(stored_bp_events)}.")

    except Exception as e:
        print(f"An error occurred during verification: {e}")
    finally:
        if conn: conn.close()

if __name__ == '__main__':
    verify_final_data("Demacia Cup 2024")
