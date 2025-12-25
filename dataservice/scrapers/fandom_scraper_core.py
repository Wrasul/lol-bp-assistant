# data-service/scrapers/fandom_scraper_core.py
# --- THE ABSOLUTELY FINAL, COMPLETE, AND VERIFIED VERSION ---

import sys
import os
import requests
from bs4 import BeautifulSoup
import json

# This is the tool library. It does not run on its own.

def generate_query_url(event_name: str):
    """Generates the Fandom RunQuery URL for a given event."""
    formatted_event_name = event_name.replace(" ", "+")
    return f"https://lol.fandom.com/wiki/Special:RunQuery/PickBanHistory?PBH%5Bpage%5D={formatted_event_name}&PBH%5Btextonly%5D=Yes&_run="

def _get_champions_from_cell(table_cell):
    """
    The robust helper function to extract champion names from a single table cell.
    This was the function that was missing in the previous response.
    """
    if not table_cell: return []
    # Strategy 1: Find <span data-champion="..."> (most reliable)
    spans = table_cell.find_all('span', attrs={'data-champion': True})
    if spans:
        return [span['data-champion'] for span in spans]
    
    # Strategy 2: Fallback to <a title="...">
    links = table_cell.find_all('a', attrs={'title': True})
    champions = []
    for link in links:
        title = link['title']
        # Filter out non-champion links
        if '(' not in title and ' ' in title:
             if '(page does not exist)' in title:
                 champions.append(title.replace(' (page does not exist)', '').strip())
             else:
                 champions.append(title)
                 
    # Strategy 3: Fallback to plain text if all else fails
    if not champions:
        text = table_cell.get_text(strip=True)
        if ',' in text: return [name.strip() for name in text.split(',')]
        elif text: return [text]
        
    return list(dict.fromkeys(champions)) # Return unique champion names

def parse_bp_html_table(html_content: str, silent: bool = False):
    """
    The final, adaptive core parsing function. It extracts detailed pick/ban order
    and uses a flexible winner-detection strategy.
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    main_table = soup.find('table', class_='wikitable')
    if not main_table: return []

    rows = main_table.find_all('tr')
    if len(rows) < 2: return []

    header_map, header_row_index = None, -1
    for i, row in enumerate(rows[:3]):
        cells = row.find_all(['th', 'td'])
        if len(cells) > 5:
            headers_text = [cell.get_text(strip=True) for cell in cells]
            header_map = {header: i for i, header in enumerate(headers_text)}
            header_row_index = i
            if not silent: print(f"  [Parser] Found header row at index {i}. Columns: {list(header_map.keys())}")
            break
    
    if not header_map:
        if not silent: print("  [Parser] Error: Could not find a valid header row.")
        return []

    required_headers = ['Blue', 'Red', 'Patch']
    if not all(h in header_map for h in required_headers):
        if not silent: print(f"  [Parser] Error: Header is missing required columns. Needs: {required_headers}")
        return []
            
    has_winner_column = 'Winner' in header_map
    all_matches = []
    
    for row_num, row in enumerate(rows[header_row_index + 1:]):
        cols = row.find_all('td')
        if len(cols) < len(header_map): continue
        try:
            blue_team_col = cols[header_map['Blue']]
            red_team_col = cols[header_map['Red']]
            blue_team = blue_team_col.get_text(strip=True)
            red_team = red_team_col.get_text(strip=True)
            patch = cols[header_map['Patch']].get_text(strip=True)
            
            winner = 'Unknown'
            if has_winner_column:
                winner_text = cols[header_map['Winner']].get_text(strip=True)
                if winner_text == '1': winner = 'blue'
                elif winner_text == '2': winner = 'red'
            else:
                if blue_team_col.find('b'): winner = 'blue'
                elif red_team_col.find('b'): winner = 'red'

            bp_events = []
            draft_order_keys = [
                'BB1', 'RB1', 'BB2', 'RB2', 'BB3', 'RB3',
                'BP1', 'RP1-2', 'BP2-3', 'RP3',
                'RB4', 'BB4', 'RB5', 'BB5',
                'RP4', 'BP4-5', 'RP5'
            ]
            global_order_counter = 1
            for key in draft_order_keys:
                if key in header_map:
                    champions = _get_champions_from_cell(cols[header_map[key]])
                    if not champions: continue
                    team = 'blue' if key.startswith('B') else 'red'
                    bp_type = 'ban' if 'B' in key[1] else 'pick'
                    for champ in champions:
                        bp_events.append({
                            "champion": champ, "team": team, "type": bp_type,
                            "raw_key": key, "global_order": global_order_counter
                        })
                        global_order_counter += 1

            match_data = {
                "blue_team": blue_team, "red_team": red_team, "winner_team": winner, "patch": patch,
                "bp_events": bp_events,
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

