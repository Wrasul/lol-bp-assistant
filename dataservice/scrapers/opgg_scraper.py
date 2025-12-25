# data-service/scrapers/opgg_scraper.py

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json
import os
import re

# --- Configuration ---
BASE_URL = "https://op.gg/zh-CN/lol/champions"
# The output files will be saved in the 'ml-service/XGBOOST' directory
OUTPUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'ml-service', 'XGBOOST'))
ROLES_OUTPUT_PATH = os.path.join(OUTPUT_DIR, 'current_champion_roles.json')
COUNTERS_OUTPUT_PATH = os.path.join(OUTPUT_DIR, 'opgg_counters.json')

# Your statistical significance thresholds
GAMES_THRESHOLD = 1000
WINRATE_THRESHOLD_AS_COUNTER = 49.0 # If winrate is LESS than this, the opponent is a counter.

def setup_driver():
    """Sets up the Selenium WebDriver."""
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")  # Run in background without opening a browser window
    options.add_argument("--log-level=3") # Suppress console logs
    options.add_experimental_option('excludeSwitches', ['enable-logging'])
    service = ChromeService(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    return driver

def scrape_champion_roles(driver):
    """Job 1: Scrapes the primary roles for all champions."""
    print("--- Starting Job 1: Scraping Champion Roles ---")
    driver.get(BASE_URL)
    
    # Wait for the champion list to be present
    try:
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'div.champion-list > a'))
        )
    except Exception as e:
        print("Error: Timed out waiting for champion list to load.")
        return None

    champion_links = driver.find_elements(By.CSS_SELECTOR, "div.champion-list > a")
    champion_data = {}
    
    for link in champion_links:
        name = link.find_element(By.TAG_NAME, 'span').text
        positions = [pos.text for pos in link.find_elements(By.CSS_SELECTOR, 'div.position > span')]
        if name and positions:
            champion_data[name] = positions

    print(f"  Successfully scraped roles for {len(champion_data)} champions.")
    return champion_data

def scrape_champion_counters(driver, champion_list):
    """Job 2: Scrapes statistically significant counters for each champion."""
    print("\n--- Starting Job 2: Scraping Statistically Significant Counters ---")
    counter_map = {}
    
    for i, champion_name in enumerate(champion_list):
        # OPGG uses lowercase names in URLs
        champion_url_name = champion_name.lower().replace(" ", "")
        url = f"https://op.gg/zh-CN/lol/champions/{champion_url_name}/counters"
        
        print(f"  ({i+1}/{len(champion_list)}) Scraping counters for: {champion_name}...")
        driver.get(url)

        try:
            # Wait for the counter list rows to appear
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'div.css-114df3e.e1p3albf0 table tbody tr'))
            )
            time.sleep(1) # Allow a brief moment for dynamic content to settle
            
            rows = driver.find_elements(By.CSS_SELECTOR, 'div.css-114df3e.e1p3albf0 table tbody tr')
            strong_against = []
            for row in rows:
                cells = row.find_elements(By.TAG_NAME, 'td')
                if len(cells) < 4: continue

                opponent_name = cells[0].find_element(By.TAG_NAME, 'span').text
                # Winrate is in the format "51.23 %"
                winrate_str = cells[2].text.replace(' %', '')
                # Games played is in the format "1,234"
                games_str = cells[3].text.replace(',', '')

                try:
                    winrate = float(winrate_str)
                    games = int(games_str)
                    
                    # Your statistical significance logic
                    if games >= GAMES_THRESHOLD and winrate < WINRATE_THRESHOLD_AS_COUNTER:
                        strong_against.append(opponent_name)

                except (ValueError, IndexError):
                    continue # Skip row if data is not in the expected format
            
            if strong_against:
                counter_map[champion_name] = strong_against
        except Exception:
            print(f"    - Warning: Could not find counter data for {champion_name}. Page might be structured differently.")
            continue
            
    print(f"  Successfully built counter map for {len(counter_map)} champions.")
    return counter_map

def run_opgg_scraper():
    driver = None
    try:
        driver = setup_driver()
        
        # --- Execute Job 1 ---
        roles = scrape_champion_roles(driver)
        if roles:
            os.makedirs(OUTPUT_DIR, exist_ok=True)
            with open(ROLES_OUTPUT_PATH, 'w', encoding='utf-8') as f:
                json.dump(roles, f, ensure_ascii=False, indent=2)
            print(f"  ✅ Champion roles saved to: {ROLES_OUTPUT_PATH}")

        # --- Execute Job 2 ---
        if roles: # We use the champion names from the roles scrape
            champion_names = list(roles.keys())
            counters = scrape_champion_counters(driver, champion_names)
            if counters:
                with open(COUNTERS_OUTPUT_PATH, 'w', encoding='utf-8') as f:
                    json.dump(counters, f, ensure_ascii=False, indent=2)
                print(f"  ✅ Statistically significant counters saved to: {COUNTERS_OUTPUT_PATH}")

    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        if driver:
            driver.quit()
    print("\n--- OPGG Scraper Finished ---")

if __name__ == '__main__':
    run_opgg_scraper()
