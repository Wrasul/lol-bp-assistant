# data-service/scrapers/riot_data_processor.py

import os
import json
import sys
from collections import defaultdict

# --- Configuration ---
# Path to the raw data we just downloaded
RAW_DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'riot_api_data', 'matches'))
# Where to save the processed knowledge files
OUTPUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'ml-service', 'XGBOOST'))
ROLES_OUTPUT_PATH = os.path.join(OUTPUT_DIR, 'current_champion_roles.json')
COUNTERS_OUTPUT_PATH = os.path.join(OUTPUT_DIR, 'riot_counters.json')

# --- Statistical Significance Thresholds ---
# NOTE: Your threshold of 1000 is excellent for a large dataset.
# For our initial ~188 games, we use a much lower number to get some results.
GAMES_THRESHOLD = 5
# We are looking for champions that our target champion has a low winrate against.
WINRATE_THRESHOLD_AS_COUNTER = 48.0 

def process_raw_data():
    """
    Reads all downloaded Riot API JSON files, processes them, and generates
    the champion roles and counter-pick knowledge files.
    """
    print("--- Starting Raw Riot API Data Processing ---")

    if not os.path.exists(RAW_DATA_DIR):
        print(f"Error: Raw data directory not found at '{RAW_DATA_DIR}'. Please run the collector first.")
        return

    json_files = [f for f in os.listdir(RAW_DATA_DIR) if f.endswith('.json')]
    if not json_files:
        print("No raw JSON match files found to process.")
        return
        
    print(f"Found {len(json_files)} raw match files to process.")

    # --- Data Aggregators ---
    # For roles: {'Aatrox': {'TOP', 'JUNGLE'}, 'Ahri': {'MIDDLE'}}
    champion_roles = defaultdict(set)
    # For matchups: {'TOP': {'Aatrox': {'Fiora': {'wins': 1, 'games': 2}}}}
    matchups = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: {'wins': 0, 'games': 0})))

    # --- Main Processing Loop ---
    for i, filename in enumerate(json_files):
        filepath = os.path.join(RAW_DATA_DIR, filename)
        with open(filepath, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
                info = data.get('info', {})
                if not info or info.get('gameMode') != 'CLASSIC':
                    continue # Skip ARAM, etc.
                
                participants = info.get('participants', [])
                
                # --- Aggregate Roles ---
                for p in participants:
                    role = p.get('teamPosition')
                    champ_name = p.get('championName')
                    if role and champ_name:
                        # Standardize role names
                        if role == 'MIDDLE': role = 'Mid'
                        elif role == 'BOTTOM': role = 'Bot'
                        elif role == 'UTILITY': role = 'Support'
                        champion_roles[champ_name].add(role.capitalize())

                # --- Aggregate Matchups ---
                teams = {100: [], 200: []} # Blue team, Red team
                for p in participants:
                    teams[p['teamId']].append(p)
                
                # Find winner: teamId of the winning team
                winner_team_id = 0
                for team_info in info.get('teams', []):
                    if team_info.get('win') is True:
                        winner_team_id = team_info.get('teamId')
                        break
                
                # Create lane-vs-lane matchups
                for role in ['TOP', 'JUNGLE', 'MIDDLE', 'BOTTOM', 'UTILITY']:
                    blue_player = next((p for p in teams[100] if p.get('teamPosition') == role), None)
                    red_player = next((p for p in teams[200] if p.get('teamPosition') == role), None)

                    if blue_player and red_player:
                        blue_champ = blue_player['championName']
                        red_champ = red_player['championName']
                        
                        # Update stats for Blue champ vs Red champ
                        matchups[role][blue_champ][red_champ]['games'] += 1
                        if winner_team_id == 100: # Blue team won
                            matchups[role][blue_champ][red_champ]['wins'] += 1
                        
                        # Update stats for Red champ vs Blue champ
                        matchups[role][red_champ][blue_champ]['games'] += 1
                        if winner_team_id == 200: # Red team won
                            matchups[role][red_champ][blue_champ]['wins'] += 1
            except (json.JSONDecodeError, KeyError) as e:
                print(f"  Warning: Skipping corrupted or malformed file '{filename}'. Error: {e}")
                continue

    # --- Final Calculations and Saving ---
    
    # 1. Save Roles
    # Convert sets to lists for JSON serialization
    final_champion_roles = {champ: sorted(list(roles)) for champ, roles in champion_roles.items()}
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(ROLES_OUTPUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(final_champion_roles, f, ensure_ascii=False, indent=2)
    print(f"\n✅ Champion roles processed and saved to: {ROLES_OUTPUT_PATH}")

    # 2. Calculate and Save Counters
    final_counter_map = defaultdict(list)
    for role, champs in matchups.items():
        for champ, opponents in champs.items():
            for opponent, stats in opponents.items():
                if stats['games'] >= GAMES_THRESHOLD:
                    win_rate = (stats['wins'] / stats['games']) * 100
                    if win_rate < WINRATE_THRESHOLD_AS_COUNTER:
                        final_counter_map[champ].append(opponent)

    with open(COUNTERS_OUTPUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(final_counter_map, f, ensure_ascii=False, indent=2)
    print(f"✅ Statistically significant counters processed and saved to: {COUNTERS_OUTPUT_PATH}")
    print(f"   (Used thresholds: >{GAMES_THRESHOLD} games, <{WINRATE_THRESHOLD_AS_COUNTER}% winrate)")
    
    print("\n--- Data Processing Finished ---")

if __name__ == '__main__':
    process_raw_data()

