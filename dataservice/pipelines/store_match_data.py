# data-service/pipelines/store_match_data.py
# --- FINAL, ROBUST, and CORRECT Version ---

import sqlite3, os, sys, re

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if PROJECT_ROOT not in sys.path: sys.path.insert(0, PROJECT_ROOT)
from shared_config import DB_FILE_PATH

# (HARD_CODED_MAPPING, normalize_string, get_champion_mapping functions are unchanged and correct)
HARD_CODED_MAPPING = {'renata glasc': 'Renata', 'wukong': 'MonkeyKing', 'nunu & willump': 'Nunu'}
def normalize_string(s: str):
    if not isinstance(s, str): return ""
    return re.sub(r'[^a-z0-9]', '', s.lower())
def get_champion_mapping(conn):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT api_key, id FROM champions")
        mapping = {normalize_string(api_key): champ_id for api_key, champ_id in cursor.fetchall()}
        return mapping
    except Exception: return None


def store_matches_data(matches: list):
    """
    Stores match data, now saving the raw draft_key directly.
    """
    if not matches: return
    print(f"\n--- Starting DB Storage Process for {len(matches)} matches ---")
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE_PATH)
        cursor = conn.cursor()
        champion_map = get_champion_mapping(conn)
        if not champion_map: return

        matches_inserted, bp_records_inserted = 0, 0
        for match in matches:
            try:
                winner_val = 1 if match.get("winner_team") == 'blue' else (2 if match.get("winner_team") == 'red' else 0)
                cursor.execute(
                    "INSERT INTO professional_matches (event, patch, blue_team_name, red_team_name, winner) VALUES (?, ?, ?, ?, ?)",
                    (match.get("event"), match.get("patch"), match.get("blue_team"), match.get("red_team"), winner_val)
                )
                match_id = cursor.lastrowid
                matches_inserted += 1

                bp_to_insert = []
                for event in match.get('bp_events', []):
                    champion_name = event['champion']
                    normalized_name = normalize_string(HARD_CODED_MAPPING.get(champion_name.lower(), champion_name))
                    champion_id = champion_map.get(normalized_name)
                    
                    if champion_id:
                        bp_to_insert.append((
                            match_id, 
                            champion_id, 
                            event['team'], 
                            event['type'], 
                            event.get('global_order'),
                            event.get('raw_key') # Get the raw key (e.g., 'BB1')
                        ))
                    else:
                        print(f"  [DB Pipeline] WARNING: Could not find mapping for '{champion_name}'. Skipping.")
                
                if bp_to_insert:
                    cursor.executemany(
                        """
                        INSERT INTO match_picks_bans 
                        (match_id, champion_id, team, type, global_order, draft_key) 
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        bp_to_insert
                    )
                    bp_records_inserted += len(bp_to_insert)
            
            except sqlite3.Error as e:
                print(f"  [DB Pipeline] ERROR while processing match: {e}")
                continue
                
        conn.commit()
        print(f"\n--- Storage Process Finished ---")
        print(f"  Successfully inserted {matches_inserted} new matches.")
        print(f"  Successfully inserted {bp_records_inserted} new Pick/Ban records with draft keys.")
        
    except Exception as e:
        print(f"  [DB Pipeline] FATAL DB Error: {e}")
    finally:
        if conn: conn.close()
