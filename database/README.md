厄斐琉斯为什么叫哑哑
看到卢仙出来飘过的弹幕都是卢仙，但谁还记得，其实他叫奥巴马呢？
嫌弃外号随意？我们来做个游戏。
这是麦林炮手崔丝塔娜，她叫炮形态波比。
这是愁云使者薇古丝，他叫熬夜波比。
基础介绍就到这里，请分别辨认云南波比，炸弹波比，红温波比，喻文波比和双形态波比。

# Database Directory (`/database`)

This directory serves as the central data storage and management hub for the entire project. It contains the SQLite database file itself, along with essential scripts for creating, upgrading, and verifying the database schema and its contents.

## File Structure

/database/
|
|-- lol_bp.db # The single-file SQLite database. This is the project's "source of truth".
|
|-- db_setup.py # A script to create the initial, empty database with the correct table structures.
|
|-- upgrade_schema.py # A non-destructive script to add new columns to existing tables without deleting data.
|
|-- verify_database.py # A script to run various checks and verify the integrity and correctness of the data.


---

## Database Schema (`lol_bp.db`)

The database consists of several interconnected tables designed to store all champion, match, and pick/ban information in a structured, relational format.

### 1. `champions`

This table stores the core, static information about every champion in the game.

-   **Purpose**: To act as a central dictionary for all champions.
-   **Populated By**: `backend-api/import_all_data.py` (which uses both the official Riot API and local data).

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | `INTEGER` | **Primary Key**. A unique auto-incrementing ID for each champion. |
| `api_key` | `TEXT` | The champion's standard English name, used by APIs (e.g., "Aatrox"). Unique. |
| `name` | `TEXT` | The champion's Chinese name (e.g., "亚托克斯"). Unique. |
| `title` | `TEXT` | The champion's Chinese title (e.g., "暗裔剑魔"). |
| `playstyle_laning` | `TEXT` | The expert-defined playstyle for the laning phase (e.g., "Poke", "强开"). |
| `playstyle_late` | `TEXT` | The expert-defined playstyle for the mid-to-late game (e.g., "阵地"). |

### 2. `champion_aliases`

This table stores all known aliases, nicknames, and pinyin initials for every champion, enabling a powerful search experience.

-   **Purpose**: To map any possible user input to a standard champion `api_key`.
-   **Populated By**: `backend-api/import_all_data.py`.

| Column | Type | Description |
| :--- | :--- | :--- |
| `alias` | `TEXT` | **Primary Key**. A unique alias, always stored in lowercase (e.g., "jj", "剑魔"). |
| `champion_id` | `INTEGER` | **Foreign Key**. The `id` of the champion this alias refers to, linking to `champions.id`. |

### 3. `professional_matches`

This table stores the high-level information for every single professional match scraped from Fandom.

-   **Purpose**: To record the context of a match.
-   **Populated By**: `dataservice/pipelines/store_match_data.py`.

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | `INTEGER` | **Primary Key**. A unique auto-incrementing ID for each match. |
| `event` | `TEXT` | The name of the tournament (e.g., "LPL/2024 Season/Spring Playoffs"). |
| `patch` | `TEXT` | The game patch the match was played on (e.g., "14.10"). |
| `blue_team_name` | `TEXT` | The name of the team playing on the blue side. |
| `red_team_name` | `TEXT` | The name of the team playing on the red side. |
| `winner` | `INTEGER` | The result of the match. `1` if the Blue team won, `2` if the Red team won. |

### 4. `match_picks_bans`

This is the most detailed and important table, storing every single pick and ban event for every match in the correct order.

-   **Purpose**: To record the entire draft sequence for every match.
-   **Populated By**: `dataservice/pipelines/store_match_data.py`.

| Column | Type | Description |
| :--- | :--- | :--- |
| `match_id` | `INTEGER` | **Foreign Key**. The `id` of the match this event belongs to, linking to `professional_matches.id`. |
| `champion_id` | `INTEGER` | **Foreign Key**. The `id` of the champion who was picked or banned, linking to `champions.id`. |
| `team` | `TEXT` | The team that made the action ('blue' or 'red'). |
| `type` | `TEXT` | The type of action ('pick' or 'ban'). |
| `global_order`| `INTEGER` | The overall order of this event in the draft (from 1 to 20). |
| `draft_key` | `TEXT` | The raw key from the Fandom table (e.g., 'BB1', 'RP3', 'BP5'), representing the exact draft slot. |

*(Note: The `champion_roles` table mentioned in earlier development was deprecated in favor of a more flexible, dynamically generated JSON file created by the `dataservice`.)*

---

## Management Scripts

-   **`db_setup.py`**: A **destructive** script used only for initial project setup or when a complete schema overhaul is needed. It drops all tables and recreates them from scratch, resulting in an empty but perfectly structured database. **Warning: Running this will erase all data.**
-   **`upgrade_schema.py`**: A **non-destructive** "microsurgery" script. It is designed to connect to an existing, data-filled database and add or modify columns on specific tables without deleting any existing data. This is the preferred method for making schema changes after the project is live.
-   **`verify_database.py`**: An essential diagnostic tool. It connects to the database and runs a series of checks to ensure data integrity, such as verifying that the pick/ban order in the database matches a fresh scrape from the source. It is used to confirm that the data collection and storage pipelines are working as expected.

