# Front-End Directory (`/frontend`)

This directory contains all the client-side files responsible for rendering the user interface and interacting with the user for the **LOL BP AI-Powered Draft Analyzer**. The front-end is built with standard HTML, CSS, and JavaScript, and it communicates with the Python Flask back-end to get AI-powered insights.

## File Structure

/frontend/
|
|-- index.html # The main HTML file (the "skeleton").
|
|-- 📂 static/
| |-- style.css # All visual styling for the application (the "clothes").
| |-- script.js # All interactive logic and API calls (the "brain").
| |-- 📂 images/
| |-- 📂 champions/
| |-- (Champion icon .png files would go here if hosted locally)


---

## File Breakdown

### 1. `index.html`

This is the main entry point for the user interface.

-   **Purpose**: To define the structural layout of the application using standard HTML5 tags. It creates all the main containers for the ban/pick panels, the central information column, the AI recommendation panel, and the champion pool at the bottom.
-   **Key Feature**: It contains a hidden `<div id="flask-data">`. This element is critically important as it acts as the bridge for passing initial data from the Flask back-end (Python) to the front-end (JavaScript) when the page first loads.

### 2. `static/style.css`

This file controls the entire visual appearance of the application.

-   **Purpose**: To provide a clean, modern, and game-themed "dark mode" interface that is intuitive for the user. It handles the layout, colors, fonts, and responsive behavior of all elements.
-   **Key Sections**:
    -   **Layout**: Defines the main flexbox layout for the `bp-panel` and `recommend-panel`.
    -   **Team Panels**: Styles the blue and red team sections, including colors and borders.
    -   **Champion Icons**: Defines the size, border, and hover effects for all champion icons, including the "banned" and "unavailable" states.
    -   **Recommendation List**: Styles the AI recommendation panel for clarity and readability.
    -   **Hero Pool & Search**: Styles the champion selection grid and the search input field.

### 3. `static/script.js`

This is the most complex file and contains the "brain" of the front-end application. It is executed entirely within the user's browser.

-   **Purpose**: To handle all user interactions, manage the state of the draft, and communicate with the back-end AI models via API calls.
-   **Initialization (`DOMContentLoaded`)**:
    -   It first reads the `hero_data` and `alias_map` from the hidden `<div id="flask-data">`. This is its initial "knowledge" of the game's champions.
    -   It calls `populateHeroPool()` to dynamically create and display all the champion icons.
    -   It calls `initializePanels()` to set up the placeholder slots for the draft.
    -   It makes an initial call to `getAIRecommendations()` to provide suggestions for the very first pick.
-   **Core Logic (`handleChampionSelect(championKey)`)**:
    -   This function is triggered every time a user clicks a champion icon in the hero pool.
    -   It identifies whose turn it is based on the `BP_ORDER` array.
    -   It updates the internal `draftState` object with the new pick or ban.
    -   It updates the UI by placing the champion's icon in the correct slot.
    -   It makes the icon in the hero pool unavailable.
    -   **Crucially**, it then automatically calls `getAIRecommendations()` to get new suggestions for the *next* turn, and if the draft is complete, it calls `getWinPrediction()`.
-   **API Functions (`getAIRecommendations()`, `getWinPrediction()`)**:
    -   These are `async` functions that use the browser's `fetch` API.
    -   They send the current `draftState` object as a JSON payload to the `/get_recommendation` or `/predict_winner` endpoints on the Flask server.
    -   They wait for the AI model's response and then update the corresponding divs (`#recommendation-list`, `#win-prediction-display`) with the new data.
-   **Search Functionality**:
    -   An event listener on the search input filters the champion pool in real-time by checking the search term against the `ALIAS_MAP`.

---

## Data Structures Passed from Back-End

The `script.js` file relies on the following data structures being correctly passed into the `flask-data` div in `index.html`:

-   **`hero_data`**: A large JSON object.
    -   **Key**: The champion's English `api_key` (e.g., `"Aatrox"`).
    -   **Value**: An object containing details like:
        -   `name`: Chinese Name (e.g., "亚托克斯")
        -   `title`: Chinese Title (e.g., "暗裔剑魔")
        -   `icon`: The full URL to the champion's icon.
        -   `aliases`: A list of other names.
-   **`alias_map`**: A large JSON object used for searching.
    -   **Key**: A lowercase alias (e.g., `"jj"`, `"剑魔"`).
    -   **Value**: The champion's English `api_key` (e.g., `"Aatrox"`).

This separation of concerns allows for a clean and maintainable front-end architecture where the structure (HTML), style (CSS), and logic (JS) are all independent.

