# /database/upgrade_schema.py
# --- FINAL Upgrade: Replacing columns ---

import sqlite3, os, sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if PROJECT_ROOT not in sys.path: sys.path.insert(0, PROJECT_ROOT)
from shared_config import DB_FILE_PATH

def get_table_columns(cursor, table_name):
    cursor.execute(f"PRAGMA table_info({table_name})")
    return [info[1] for info in cursor.fetchall()]

def upgrade_bp_table_final():
    if not os.path.exists(DB_FILE_PATH):
        print("Error: Database not found.")
        return

    print("--- Starting FINAL Database Schema Upgrade ---")
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE_PATH)
        cursor = conn.cursor()
        table_name = "match_picks_bans"
        columns = get_table_columns(cursor, table_name)
        
        print(f"  Current columns in '{table_name}': {columns}")

        # SQLite doesn't directly support dropping columns.
        # The standard, safe way is to rebuild the table.
        
        print("  - Rebuilding table to fix order-related columns...")

        # 1. Rename the old table
        cursor.execute(f"ALTER TABLE {table_name} RENAME TO {table_name}_old;")
        print("  - Step 1: Renamed old table.")

        # 2. Create the new, correct table with 'draft_key'
        cursor.execute(f"""
            CREATE TABLE {table_name} (
                match_id INTEGER,
                champion_id INTEGER NOT NULL,
                team TEXT NOT NULL,
                type TEXT NOT NULL,
                global_order INTEGER,
                draft_key TEXT, -- The new, correct column
                FOREIGN KEY (match_id) REFERENCES professional_matches (id),
                FOREIGN KEY (champion_id) REFERENCES champions (id)
            );
        """)
        print("  - Step 2: Created new table with correct schema.")

        # 3. We will NOT copy the old data, because it was incorrect. We will drop the old table.
        cursor.execute(f"DROP TABLE {table_name}_old;")
        print("  - Step 3: Dropped old temporary table.")
        
        conn.commit()
        print("\n  Upgrade complete. Table 'match_picks_bans' has been rebuilt with the correct 'draft_key' column.")
        
    except sqlite3.Error as e:
        print(f"An error occurred during schema upgrade: {e}")
        if conn: conn.rollback()
    finally:
        if conn: conn.close()
        print("--- Database Schema Upgrade Finished ---")

if __name__ == '__main__':
    upgrade_bp_table_final()
