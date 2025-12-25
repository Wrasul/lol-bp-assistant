# ml-service/XGBOOST/feature_pipeline.py
# --- THE FINAL AND ULTIMATE FEATURE PIPELINE (V4) ---

import sqlite3
import pandas as pd
import os
import sys
from collections import defaultdict

# --- Path Configuration & Knowledge Base Import ---
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

try:
    from mlservice.XGBOOST.domain_knowledge import KnowledgeBase
except ImportError:
    from mlservice.XGBOOST.domain_knowledge import KnowledgeBase
from shared_config import DB_FILE_PATH

def run_ultimate_feature_engineering():
    """
    Builds the ultimate feature set, including LANE-SPECIFIC counter-pick advantages.
    """
    print("--- Starting ULTIMATE Feature Engineering Pipeline (V4) ---")

    if not os.path.exists(DB_FILE_PATH):
        print(f"Error: Database not found. Please run data processors first.")
        return

    # --- Step 1: Load Data and Knowledge Base ---
    print("Step 1: Loading data and initializing Knowledge Base...")
    kb = KnowledgeBase()
    if not kb.roles or not kb.counters:
        print("Error: Knowledge Base is missing critical data.")
        return
        
    conn = sqlite3.connect(DB_FILE_PATH)
    try:
        matches_df = pd.read_sql_query("SELECT id as match_id, winner, patch FROM professional_matches WHERE winner IN (1, 2)", conn)
        bp_df = pd.read_sql_query("""
            SELECT bp.match_id, bp.team, bp.type, c.api_key as champion,
                   c.playstyle_laning, c.playstyle_late
            FROM match_picks_bans bp JOIN champions c ON bp.champion_id = c.id;
        """, conn)
    finally:
        conn.close()
    
    print(f"  Loaded {len(matches_df)} valid matches.")
    features_df = matches_df.set_index('match_id')

    # --- Step 2: Basic One-Hot Encoding ---
    print("Step 2: Performing basic one-hot encoding...")
    bp_df['feature_col'] = bp_df['team'] + '_' + bp_df['type'] + '_' + bp_df['champion']
    one_hot_bp = pd.get_dummies(bp_df.set_index('match_id')['feature_col']).groupby('match_id').sum()
    features_df = features_df.join(one_hot_bp)
    patch_dummies = pd.get_dummies(features_df['patch'], prefix='patch')
    features_df = pd.concat([features_df.drop('patch', axis=1), patch_dummies], axis=1)

    # --- Step 3: ULTIMATE Strategic Feature Engineering ---
    print("Step 3: Engineering Lane-Specific and Compositional Features...")
    
    picks_only_df = bp_df[bp_df['type'] == 'pick'].copy()
    picks_only_df['role'] = picks_only_df['champion'].apply(kb.get_primary_role)

    # Dictionary to hold our advanced features for each match
    # --- CORE UPGRADE: Initialize lane-specific advantage scores ---
    initial_adv_scores = {
        'top_adv': 0, 'jungle_adv': 0, 'mid_adv': 0, 'bot_adv': 0, 'support_adv': 0
    }
    advanced_features = defaultdict(lambda: initial_adv_scores.copy())
    
    for match_id, group in picks_only_df.groupby('match_id'):
        blue_picks = group[group['team'] == 'blue']
        red_picks = group[group['team'] == 'red']

        # Compositional Playstyle Advantage (logic is unchanged)
        for style_type in ['laning', 'late']:
            for style in ['Poke', '强开', '阵地']:
                blue_count = blue_picks[f'playstyle_{style_type}'].eq(style).sum()
                red_count = red_picks[f'playstyle_{style_type}'].eq(style).sum()
                advanced_features[match_id][f'{style_type}_{style}_advantage'] = blue_count - red_count

        # --- CORE UPGRADE: Lane-Specific Counter-Pick Advantage ---
        for role in ['Top', 'Jungle', 'Mid', 'Bot', 'Support']:
            blue_champ_series = blue_picks[blue_picks['role'] == role]['champion']
            red_champ_series = red_picks[red_picks['role'] == role]['champion']
            
            if not blue_champ_series.empty and not red_champ_series.empty:
                blue_champ = blue_champ_series.iloc[0]
                red_champ = red_champ_series.iloc[0]
                
                # Check if Blue counters Red in this specific lane
                if red_champ in kb.counters.get(blue_champ, []):
                    advanced_features[match_id][f'{role.lower()}_adv'] = 1
                
                # Check if Red counters Blue in this specific lane
                elif blue_champ in kb.counters.get(red_champ, []):
                    advanced_features[match_id][f'{role.lower()}_adv'] = -1
    
    advanced_features_df = pd.DataFrame.from_dict(advanced_features, orient='index')
    features_df = features_df.join(advanced_features_df)
    print(f"  Created {len(advanced_features_df.columns)} new advanced features.")

    # --- Final Steps ---
    print("Step 4: Finalizing the dataset...")
    features_df.fillna(0, inplace=True)
    features_df['winner'] = (features_df['winner'] == 1).astype(int)
    for col in features_df.columns:
        if col != 'winner': features_df[col] = features_df[col].astype(int)

    # Save to a new, final file name
    output_path = os.path.join(os.path.dirname(__file__), 'processed_features_final.csv')
    features_df.to_csv(output_path)
    
    print(f"\n--- ULTIMATE Feature Engineering Complete! ---")
    print(f"  Final DataFrame has {features_df.shape[0]} rows and {features_df.shape[1]} columns.")
    print(f"  Ultimate feature data saved to: {output_path}")

if __name__ == '__main__':
    run_ultimate_feature_engineering()
