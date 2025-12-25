# data-service/scrapers/riot_api_collector.py
# --- FINAL, FOCUSED RIOT API DATA COLLECTOR ---

import os
import sys
import json
import time
from riotwatcher import LolWatcher, ApiError

# --- CONFIGURATION ---
#
# ----------------- PASTE YOUR VALID 24-HOUR RIOT API KEY HERE -----------------
#
RIOT_API_KEY = "RGAPI-38855d7e-a30d-497e-ba93-b16c7e5f2ed4" # <--- IMPORTANT: REPLACE WITH YOUR KEY
#
# --------------------------------------------------------------------------------
#

# We will target a high-elo queue in a major region. KR is a great choice.
MY_REGION = 'kr' 
# The Match-V5 endpoint uses regional routing values (americas, asia, europe)
MATCH_REGION = 'asia' 

# Define where to save the raw match data
OUTPUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'riot_api_data'))
MATCHES_DIR = os.path.join(OUTPUT_DIR, 'matches')

def get_high_elo_match_ids(lol_watcher, region):
    """Gets a list of match IDs from the Challenger league."""
    print("--- Step 1: Fetching High-Elo Player List ---")
    try:
        challenger_league = lol_watcher.league.challenger_by_queue(region, 'RANKED_SOLO_5x5')
        print(f"  Successfully fetched Challenger league with {len(challenger_league['entries'])} players.")
        
        # Get the PUUIDs for the top 15 players to get a good variety of matches
        player_puuids = [player['puuid'] for player in challenger_league['entries'][:15]]
        
        print("\n--- Step 2: Fetching Match IDs for Top Players ---")
        match_ids = set()
        for puuid in player_puuids:
            try:
                # Fetch the last 30 matches for each player to build a larger pool
                player_matches = lol_watcher.match.matchlist_by_puuid(MATCH_REGION, puuid, count=30)
                match_ids.update(player_matches)
                print(f"  Fetched {len(player_matches)} matches for a player. Total unique matches so far: {len(match_ids)}")
                time.sleep(1) # Be respectful of the API rate limit
            except ApiError as err:
                print(f"  Riot API error fetching matchlist: {err}")
                
        return list(match_ids)

    except ApiError as err:
        if err.response.status_code == 429:
            print("  Rate limit exceeded on fetching league. Please wait and try again later.")
        else:
            print(f"  Riot API error on fetching league: {err}")
        return []

def download_match_details(lol_watcher, match_ids):
    """Downloads and saves the detailed JSON data for each match ID."""
    print(f"\n--- Step 3: Downloading Full Data for {len(match_ids)} Matches ---")
    
    os.makedirs(MATCHES_DIR, exist_ok=True)
    downloaded_count = 0
    
    for i, match_id in enumerate(match_ids):
        match_filepath = os.path.join(MATCHES_DIR, f"{match_id}.json")
        if os.path.exists(match_filepath):
            continue # Skip files we already have
            
        print(f"  ({i+1}/{len(match_ids)}) Downloading {match_id}...")
        try:
            match_data = lol_watcher.match.by_id(MATCH_REGION, match_id)
            with open(match_filepath, 'w', encoding='utf-8') as f:
                json.dump(match_data, f)
            downloaded_count += 1
            
            # CRITICAL: Wait 1.2 seconds between requests to stay under the 100 requests/2 minutes limit.
            time.sleep(1.2) 
            
        except ApiError as err:
            if err.response.status_code == 429:
                print("  !!! RATE LIMIT EXCEEDED. Stopping download. !!!")
                print("  Please wait a few minutes before running the script again to continue downloading.")
                break # Stop the loop immediately if we hit the rate limit
            else:
                print(f"  Could not download match {match_id}. Error: {err}")
                
    print(f"\n--- Raw Match Data Download Complete ---")
    print(f"  Downloaded {downloaded_count} new match files.")

if __name__ == '__main__':
    if "RGAPI-Your-Key-Goes-Here" in RIOT_API_KEY or not RIOT_API_KEY:
        print("="*60)
        print("!!! FATAL ERROR: You have not configured your Riot API key. !!!")
        print("Please edit the 'riot_api_collector.py' script and paste your key.")
        print("="*60)
    else:
        # Initialize the API watcher library
        try:
            from riotwatcher import LolWatcher
            lol_watcher = LolWatcher(RIOT_API_KEY)
            
            # 1. Get a list of match IDs
            high_elo_matches = get_high_elo_match_ids(lol_watcher, MY_REGION)
            
            # 2. Download the data for those matches
            if high_elo_matches:
                download_match_details(lol_watcher, high_elo_matches)
            else:
                print("Could not retrieve any match IDs to download.")
        except ImportError:
            print("Error: riotwatcher library not found. Please install it with 'pip install riotwatcher'")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
