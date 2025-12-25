# data-service/scrapers/fandom_scraper.py
# --- FINAL, CLEAN-RUN Historical Importer ---

import sys
import os
import sqlite3

# --- Path Configuration ---
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# --- Imports ---
from dataservice.scrapers.fandom_scraper_core import scrape_event_data
from dataservice.pipelines.store_match_data import store_matches_data
from shared_config import DB_FILE_PATH

# --- Historical Target List (keeping it focused for this test) ---
HISTORICAL_TARGETS = [
    # === LCK 2025 Season ===
    "LCK/2025 Season/Cup",
    "LCK/2025 Season/Rounds 1-2",
    "LCK/2025 Season/Road to MSI",
    "LCK/2025 Season/Rounds 3-5",
    "LCK/2025 Season/Season Play-In",
    "LCK/2025 Season/Season Playoffs",
    
    # === LPL 2025 Season ===
    "LPL/2025 Season/Split 1",
    "LPL/2025 Season/Split 1 Playoffs",
    "LPL/2025 Season/Split 2 Placements",
    "LPL/2025 Season/Split 2",
    "LPL/2025 Season/Split 2 Playoffs",
    "LPL/2025 Season/Split 3",
    "LPL/2025 Season/Grand Finals",
    "LPL/2025 Season/Regional Finals",

    # === World Championship 2025 ===
    "2025 Season World Championship/Play-In Stage",
    "2025 Season World Championship/Main Event",

    # === LCK 2024 Season (As per your request) ===
    "LCK/2024 Season/Spring Season",
    "LCK/2024 Season/Spring Playoffs",
    "LCK/2024 Season/Summer Season",
    "LCK/2024 Season/Summer Playoffs",
    "LCK/2024 Season/Regional Finals",
    
    # === LPL 2024 Season (Corrected Naming) ===
    "LPL/2024 Season/Spring Season",
    "LPL/2024 Season/Spring Playoffs",
    "LPL/2024 Season/Summer Season",
    "LPL/2024 Season/Summer Playoffs",
    "LPL/2024 Season/Regional Finals",

    # === World Championship 2024 ===
    "2024 Season World Championship/Play-In Stage",
    "2024 Season World Championship/Main Event",
    
    # === Other Tournaments ===
    "Demacia Cup 2024",
]

def run_clean_historical_import():
    print("="*60 + "\n🚀 STARTING CLEAN HISTORICAL DATA IMPORT 🚀\n" + "="*60)
    
    # --- Step 1: Clean ONLY the data for the events we are about to import ---
    print("--- Preparing database by cleaning records for targeted events... ---")
    try:
        conn = sqlite3.connect(DB_FILE_PATH)
        cursor = conn.cursor()
        
        placeholders = ','.join('?' for _ in HISTORICAL_TARGETS)
        cursor.execute(f"SELECT id FROM professional_matches WHERE event IN ({placeholders})", HISTORICAL_TARGETS)
        match_ids_to_delete = [row[0] for row in cursor.fetchall()]
        
        if match_ids_to_delete:
            id_placeholders = ','.join('?' for _ in match_ids_to_delete)
            cursor.execute(f"DELETE FROM match_picks_bans WHERE match_id IN ({id_placeholders})", match_ids_to_delete)
            cursor.execute(f"DELETE FROM professional_matches WHERE id IN ({id_placeholders})", match_ids_to_delete)
            print(f"  Successfully deleted {len(match_ids_to_delete)} old match records to ensure a clean import.")
        else:
            print("  No old records found for these events. Proceeding with fresh import.")

        conn.commit()
        conn.close()
    except Exception as e:
        print(f"  An error occurred while cleaning old data: {e}")

    # --- Step 2: Scrape the data ---
    all_historical_matches = []
    for event in HISTORICAL_TARGETS:
        print(f"\n--- Processing Historical Event: {event} ---")
        matches_from_event = scrape_event_data(event)
        if matches_from_event:
            all_historical_matches.extend(matches_from_event)
    
    # --- Step 3: Store the newly scraped data ---
    if all_historical_matches:
        store_matches_data(all_historical_matches)
    else:
        print("\n--- No new historical data was scraped. ---")
        
    print("\n✅ CLEAN HISTORICAL DATA IMPORT COMPLETE ✅")

if __name__ == '__main__':
    run_clean_historical_import()
