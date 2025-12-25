# Data Service Directory (`/dataservice`)

This directory contains the automated data collection and processing services for the project. These scripts are the "miners" and "refiners" of our data operation. They are responsible for fetching raw data from external sources (like the official Riot API and Fandom wiki), processing it, and storing it in our central SQLite database (`/database/lol_bp.db`).

These scripts are designed to be run on a schedule to keep our database perpetually up-to-date with the latest professional matches and game meta.

## Directory Structure

/dataservice/
|
|-- riot_api_data/ # (Output) Stores raw JSON data downloaded from the Riot API.
| |-- matches/
| |-- KR_12345.json
|
|-- 📂 scrapers/
| |-- fandom_scraper_core.py # The core "tool" for parsing Fandom HTML.
| |-- fandom_scraper.py # The "executor" for importing historical Fandom data.
| |-- riot_api_collector.py # Fetches raw match data from the official Riot API.
| |-- riot_data_processor.py # Processes raw Riot data into roles & counters.
| |-- (Other scrapers like lolalytics_scraper.py are now deprecated)
|
|-- 📂 pipelines/
| |-- store_match_data.py # Handles writing scraped Fandom data into the database.
|
|-- run_scheduler.py # The main scheduler to automate daily data collection.


---

## The Data Workflow & Script Breakdown

The service operates in two primary modes: **One-Time Historical Import** and **Automated Daily Updates**.

### Mode 1: One-Time Historical Import

This process is run manually to build the initial, large database of past professional matches.

**Execution Order:**
1.  **`scrapers/fandom_scraper.py`**
    -   **Purpose**: To perform a massive backfill of historical match data from the Fandom wiki.
    -   **Process**:
        -   It reads a hard-coded list (`HISTORICAL_TARGETS`) of past tournament pages (e.g., "LPL/2024 Season/Spring Playoffs").
        -   For each tournament, it calls the `scrape_event_data` function from the `fandom_scraper_core.py` library.
        -   It aggregates all the scraped matches into a single large list.
    -   **Output**: Passes the list of match data to the storage pipeline.

2.  **`pipelines/store_match_data.py`**
    -   **Purpose**: To receive a list of scraped matches and correctly save them to the database.
    -   **Process**:
        -   Connects to the `/database/lol_bp.db` file.
        -   Performs a "targeted cleaning" by deleting any existing records for the events about to be imported, preventing duplicates.
        -   Loads a mapping of champion names to champion IDs from the `champions` table.
        -   Uses a `HARD_CODED_MAPPING` to fix known inconsistencies in champion names (e.g., 'Wukong' vs 'MonkeyKing').
        -   Iterates through each match, inserting a record into `professional_matches`.
        -   For each pick/ban, it uses the champion ID mapping and inserts a fully detailed record into `match_picks_bans`, including the crucial `draft_key` (e.g., 'BB1', 'RP2').
    -   **Output**: A fully populated database with historical match data.

### Mode 2: Automated Daily Updates

This process is designed to run continuously in the background to keep the data fresh.

**Execution Order:**
1.  **`run_scheduler.py`**
    -   **Purpose**: The master controller for all automated tasks.
    -   **Process**:
        -   Uses the `APScheduler` library.
        -   Defines a job (`daily_update_job`) that is scheduled to run once every day (e.g., at 6:00 AM).
        -   This job reads a list of **current and future** tournament pages (`DAILY_UPDATE_TARGETS`).
        -   It then executes the same workflow as the historical importer (calling `scrape_event_data` and `store_matches_data`) but only for this smaller, forward-looking set of pages.
    -   **Output**: An up-to-date database every day.

### Mode 3: Dynamic Meta Data Generation (Riot API)

This is a separate, powerful workflow for generating our dynamic `KnowledgeBase` files.

**Execution Order:**
1.  **`scrapers/riot_api_collector.py`**
    -   **Purpose**: To download high-quality, raw match data directly from the official Riot Games API.
    -   **Process**:
        -   Requires a valid, 24-hour Riot API key.
        -   Fetches a list of high-elo players from a specific region (e.g., KR Challenger).
        -   Retrieves the match history for these players.
        -   Downloads the full, detailed JSON data for each unique match, pausing between requests to respect API rate limits.
    -   **Output**: A folder (`riot_api_data/matches/`) filled with thousands of raw match JSON files.

2.  **`scrapers/riot_data_processor.py`**
    -   **Purpose**: To process the raw JSON files into our clean, aggregated knowledge files.
    -   **Input**: The folder of raw match JSON files.
    -   **Process**:
        -   It reads every JSON file.
        -   It aggregates data on which champion was played in which `teamPosition` to determine the current meta roles.
        -   It analyzes head-to-head lane matchups and records the winner of each game to calculate win rates.
        -   It applies a **statistical significance filter** (e.g., must have > 5 games) to identify true counter-picks.
    -   **Output**: Two clean JSON files saved to the `/ml-service/XGBOOST` directory:
        -   `current_champion_roles.json`
        -   `riot_counters.json`

This service is the foundation of the entire project's intelligence. Its ability to automatically collect, clean, and process data is what enables the machine learning models to have high-quality material to learn from.
