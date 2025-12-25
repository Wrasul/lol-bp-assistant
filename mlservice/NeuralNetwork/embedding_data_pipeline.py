# D:\wrasul\vscode\lol-bp-assistant\mlservice\NeuralNetwork\embedding_data_pipeline.py

import sqlite3
import pandas as pd
import os
import sys
import json
from collections import defaultdict

# --- Path Configuration ---
# This ensures we can find the shared_config.py file from the root directory
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from shared_config import DB_FILE_PATH

# --- Output Configuration ---
OUTPUT_DIR = os.path.dirname(__file__)
CORPUS_OUTPUT_PATH = os.path.join(OUTPUT_DIR, 'champion_corpus.json')

def create_embedding_corpus():
    """
    Reads all valid matches from the database and creates a "corpus" of
    winning team compositions, which will be used to train the embedding model.
    """
    print("--- Starting Embedding Data Pipeline ---")

    if not os.path.exists(DB_FILE_PATH):
        print(f"Error: Database not found at {DB_FILE_PATH}. Please ensure data has been collected.")
        return

    conn = sqlite3.connect(DB_FILE_PATH)
    try:
        # We need to get the picks for every match and know who the winner was.
        query = """
            SELECT
                m.id as match_id,
                m.winner,
                bp.team,
                c.api_key as champion
            FROM professional_matches m
            JOIN match_picks_bans bp ON m.id = bp.match_id
            JOIN champions c ON bp.champion_id = c.id
            WHERE m.winner IN (1, 2) AND bp.type = 'pick';
        """
        print("Step 1: Loading all picks from the database...")
        picks_df = pd.read_sql_query(query, conn)
        print(f"  Successfully loaded {len(picks_df)} picks from {picks_df['match_id'].nunique()} matches.")
    finally:
        conn.close()

    if picks_df.empty:
        print("Error: No pick data found in the database.")
        return

    # --- Step 2: Create the Corpus of Winning Compositions ---
    print("Step 2: Processing matches to create a corpus of winning teams...")
    
    winning_teams_corpus = []
    # Group the DataFrame by match_id
    for match_id, group in picks_df.groupby('match_id'):
        winner = group['winner'].iloc[0] # Winner is the same for all rows in a group
        winning_team_str = 'blue' if winner == 1 else 'red'
        
        # Get the 5 champions from the winning team
        winning_picks = group[group['team'] == winning_team_str]['champion'].tolist()
        
        # Ensure we have a full team of 5 before adding to the corpus
        if len(winning_picks) == 5:
            winning_teams_corpus.append(winning_picks)

    print(f"  Successfully created a corpus with {len(winning_teams_corpus)} winning compositions.")

    # --- Step 3: Save the Corpus to a JSON file ---
    print(f"Step 3: Saving the corpus to '{CORPUS_OUTPUT_PATH}'...")
    try:
        with open(CORPUS_OUTPUT_PATH, 'w', encoding='utf-8') as f:
            json.dump(winning_teams_corpus, f)
        print("  ✅ Corpus saved successfully.")
    except Exception as e:
        print(f"  ❌ Error saving corpus file: {e}")

    print("\n--- Embedding Data Pipeline Finished ---")

if __name__ == '__main__':
    create_embedding_corpus()
