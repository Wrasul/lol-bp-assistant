# ml-service/NeuralNetwork/recommender_data_pipeline.py
# --- FINAL, CORRECTED PATHS ---

import sqlite3
import pandas as pd
import os
import sys # <-- Import sys
import json
import numpy as np
from gensim.models import KeyedVectors

# --- THE DEFINITIVE PATH FIX ---
# This ensures Python can find shared_config from the root directory
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from shared_config import DB_FILE_PATH

# --- Configuration ---
# The parent 'mlservice' directory
ML_SERVICE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
EMBEDDINGS_KV_PATH = os.path.join(ML_SERVICE_DIR, 'champion_embeddings.kv')
# Output remains in the current directory
X_OUTPUT_PATH = os.path.join(os.path.dirname(__file__), 'X_recommender_data.npy')
Y_OUTPUT_PATH = os.path.join(os.path.dirname(__file__), 'y_recommender_data.npy')

NUM_DRAFT_SLOTS = 20

def create_recommender_dataset():
    """
    Processes all matches to create a step-by-step dataset for training.
    """
    print("--- Starting Recommender Data Pipeline (Corrected Paths) ---")

    print(f"Step 1: Loading champion embeddings from '{EMBEDDINGS_KV_PATH}'...")
    if not os.path.exists(EMBEDDINGS_KV_PATH):
        print("Error: Embeddings file not found in 'mlservice' directory. Please run train_embeddings.py first.")
        return
    
    embeddings = KeyedVectors.load(EMBEDDINGS_KV_PATH)
    vector_size = embeddings.vector_size
    
    # ... (the rest of the function is exactly the same and correct) ...
    # ... from conn = sqlite3.connect(DB_FILE_PATH) onwards ...
    conn = sqlite3.connect(DB_FILE_PATH)
    try:
        query = """
            SELECT m.id as match_id, bp.team, bp.type, c.api_key as champion
            FROM professional_matches m
            JOIN match_picks_bans bp ON m.id = bp.match_id
            JOIN champions c ON bp.champion_id = c.id
            ORDER BY m.id, bp.global_order ASC;
        """
        bp_df = pd.read_sql_query(query, conn)
        print(f"  Loaded {len(bp_df)} BP events from {bp_df['match_id'].nunique()} matches.")
    finally:
        conn.close()

    print("Step 2: Simulating drafts to create training examples...")
    X_data, y_data = [], []
    padding_vector = np.zeros(vector_size)
    
    for match_id, group in bp_df.groupby('match_id'):
        draft_sequence = [row for index, row in group.iterrows()]
        for i in range(len(draft_sequence) - 1):
            current_draft = draft_sequence[:i+1]
            blue_picks = [e['champion'] for e in current_draft if e['team'] == 'blue' and e['type'] == 'pick']
            red_picks = [e['champion'] for e in current_draft if e['team'] == 'red' and e['type'] == 'pick']
            blue_bans = [e['champion'] for e in current_draft if e['team'] == 'blue' and e['type'] == 'ban']
            red_bans = [e['champion'] for e in current_draft if e['team'] == 'red' and e['type'] == 'ban']
            draft_state_vectors = []
            
            for j in range(5): draft_state_vectors.append(embeddings[blue_picks[j]] if j < len(blue_picks) and blue_picks[j] in embeddings else padding_vector)
            for j in range(5): draft_state_vectors.append(embeddings[red_picks[j]] if j < len(red_picks) and red_picks[j] in embeddings else padding_vector)
            for j in range(5): draft_state_vectors.append(embeddings[blue_bans[j]] if j < len(blue_bans) and blue_bans[j] in embeddings else padding_vector)
            for j in range(5): draft_state_vectors.append(embeddings[red_bans[j]] if j < len(red_bans) and red_bans[j] in embeddings else padding_vector)
            
            next_event = draft_sequence[i+1]
            if next_event['type'] == 'pick' and next_event['champion'] in embeddings:
                X_data.append(np.array(draft_state_vectors))
                y_data.append(embeddings[next_event['champion']])

    print(f"  Generated {len(X_data)} valid training examples.")

    print("Step 3: Converting data to NumPy arrays and saving...")
    X_final, y_final = np.array(X_data), np.array(y_data)
    np.save(X_OUTPUT_PATH, X_final)
    np.save(Y_OUTPUT_PATH, y_final)
    print(f"  ✅ Input data (X) shape: {X_final.shape}")
    print(f"  ✅ Output data (y) shape: {y_final.shape}")
    print(f"  Data saved successfully.")
    print("\n--- Recommender Data Pipeline Finished ---")


if __name__ == '__main__':
    create_recommender_dataset()
