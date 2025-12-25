# data-service/scrapers/fandom_scraper_core.py
# --- FINAL, COMPLETE, AND VERIFIED VERSION ---

import sys
import os
import requests
from bs4 import BeautifulSoup
import json
import sqlite3

# This is the tool library. It does not run on its own.

def generate_query_url(event_name: str):
    """Generates the Fandom RunQuery URL for a given event."""
    formatted_event_name = event_name.replace(" ", "+")
    return f"https://lol.fandom.com/wiki/Special:RunQuery/PickBanHistory?PBH%5Bpage%5D={formatted_event_name}&PBH%5Btextonly%5D=Yes&_run="

def _get_champions_from_cell(table_cell):
    """Extracts champion names from a single table cell."""
    if not table_cell: return []
    spans = table_cell.find_all('span', attrs={'data-champion': True})
    if spans: return [span['data-champion'] for span in spans]
    links = table_cell.find_all('a', attrs={'title': True})
    champions = []
    for link in links:
        title = link['title']
        if '(' not in title and ' ' in title:
             if '(page does not exist)' in title:
                 champions.append(title.replace(' (page does not exist)', '').strip())
             else:
                 champions.append(title)
    if not champions:
        text = table_cell.get_text(strip=True)
        if ',' in text: return [name.strip() for name in text.split(',')]
        elif text: return [text]
    return list(dict.fromkeys(champions))

def parse_bp_html_table(html_content: str, silent: bool = False):
    """
    Core parsing function - FINAL version with CORRECTED winner detection.
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    main_table = soup.find('table', class_='wikitable')
    if not main_table: return []
    rows = main_table.find_all('tr')
    if len(rows) < 2: return []
    header_map, header_row_index = None, -1
    for i, row in enumerate(rows[:3]):
        cells = row.find_all(['th', 'td'])
        if len(cells) > 10:
            headers_text = [cell.get_text(strip=True) for cell in cells]
            header_map = {header: i for i, header in enumerate(headers_text)}
            header_row_index = i
            if not silent: print(f"  [Parser] Found header row at index {i}.")
            break
    if not header_map:
        if not silent: print("  [Parser] Error: Could not find a valid header row.")
        return []
    
    # --- We now require the 'Winner' column for reliability ---
    required_headers = ['Blue', 'Red', 'Patch', 'Winner']
    if not all(h in header_map for h in required_headers):
        if not silent: print(f"  [Parser] Error: Header is missing required columns. Needs: {required_headers}")
        return []
            
    all_matches = []
    for row_num, row in enumerate(rows[header_row_index + 1:]):
        cols = row.find_all('td')
        if len(cols) < len(header_map): continue
        try:
            blue_team = cols[header_map['Blue']].get_text(strip=True)
            red_team = cols[header_map['Red']].get_text(strip=True)
            patch = cols[header_map['Patch']].get_text(strip=True)
            
            # --- THE ACTUAL WINNER FIX ---
            # Read winner directly from the dedicated 'Winner' column
            winner_text = cols[header_map['Winner']].get_text(strip=True)
            winner = 'blue' if winner_text == '1' else ('red' if winner_text == '2' else 'Unknown')

            # ... (the rest of the pick/ban extraction logic is correct and remains unchanged) ...
            blue_bans, red_bans, blue_picks, red_picks = [], [], [], []
            for h, i in header_map.items():
                if h.startswith('BB'): blue_bans.extend(_get_champions_from_cell(cols[i]))
                elif h.startswith('RB'): red_bans.extend(_get_champions_from_cell(cols[i]))
                elif h.startswith('BP'): blue_picks.extend(_get_champions_from_cell(cols[i]))
                elif h.startswith('RP'): red_picks.extend(_get_champions_from_cell(cols[i]))

            match_data = {
                "blue_team": blue_team, "red_team": red_team, "winner_team": winner, "patch": patch,
                "bans": {"blue": [b for b in blue_bans if b], "red": [r for r in red_bans if r]},
                "picks": {"blue": [p for p in blue_picks if p], "red": [p for p in red_picks if p]}
            }
            all_matches.append(match_data)
        except Exception as e:
            if not silent: print(f"  [Parser] Warning: Skipping a row due to error: {e}")
            continue
    return all_matches

def scrape_event_data(event_name: str, silent: bool = False):
    """Main scraping function, calls other helpers."""
    url = generate_query_url(event_name)
    if not silent: print(f"Fetching data from URL: {url}")
    try:
        headers = {'User-Agent': 'LOL-BP-Assistant-Bot/1.0 (contact: yuguotianqingnie@gmail.com)'}
        response = requests.get(url, headers=headers, timeout=60)
        response.raise_for_status()
        if not silent: print("Fetch successful. Parsing HTML...")
        matches = parse_bp_html_table(response.text, silent)
        if matches:
            if not silent: print(f"Successfully parsed {len(matches)} matches.")
            for match in matches: match["event"] = event_name
        elif not silent: print("Parsing complete, but no matches were extracted.")
        return matches
    except requests.RequestException as e:
        if not silent: print(f"Error fetching data: {e}")
        return []
