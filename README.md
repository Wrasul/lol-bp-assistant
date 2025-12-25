# LOL BP AI-Powered Draft Analyzer

## 📖 Project Overview

This project is a sophisticated, full-stack application designed to provide AI-powered analysis and recommendations for the `League of Legends` champion drafting (Ban/Pick) phase. It leverages a comprehensive backend data pipeline, multiple machine learning models, and an interactive web interface to deliver insights for both professional play and regular ranked games.

The system is architected to be a complete, end-to-end solution:
1.  **Automated Data Collection**: It automatically scrapes and collects data from professional matches and game APIs.
2.  **Intelligent Data Processing**: It processes and enriches raw data, creating a dynamic knowledge base of the game's meta.
3.  **Advanced AI Modeling**: It uses this data to train two distinct AI models:
    -   An **XGBoost Win Predictor** to forecast match outcomes.
    -   A **Keras/TensorFlow Recommender Network** to suggest optimal champion picks.
4.  **Interactive Web Application**: It serves a user-friendly front-end that allows users to simulate a draft and receive real-time AI feedback.

---

## 🏛️ Project Architecture

The project is divided into several distinct, high-cohesion, low-coupling modules:

### 📄 `/frontend/`
-   **Contains**: All client-side code (`index.html`, `style.css`, `script.js`).
-   **Responsibility**: Renders the user interface in the browser. It handles all user input (clicking champions) and makes API calls to the back-end to fetch AI-generated insights, updating the UI dynamically.
-   [See the frontend README for more details](./frontend/README.md)

### ⚙️ `/backendapi/`
-   **Contains**: The main Flask web server (`app.py`) and the production-ready AI models (`/models`).
-   **Responsibility**: The core of the live application. It serves the front-end files, loads the trained AI models into memory, and exposes API endpoints (`/get_recommendation`, `/predict_winner`) for the front-end to call.
-   [See the backend-api README for more details](./backend-api/README.md)

### ☁️ `/dataservice/`
-   **Contains**: All data collection and processing scripts (scrapers, pipelines, schedulers).
-   **Responsibility**: The project's data engine. This service runs independently to fetch data from external sources like the Fandom wiki and official Riot Games APIs. It cleans, processes, and stores this data in the central database. It includes an automated scheduler to keep the data fresh daily.
-   [See the dataservice README for more details](./dataservice/README.md)

### 🧠 `/mlservice/`
-   **Contains**: All scripts related to training the AI models (`feature_pipeline.py`, `train_win_predictor.py`, `train_recommender_network.py`, etc.).
-   **Responsibility**: The research and development lab. Scripts in this directory are run manually by a data scientist to perform feature engineering and train the models. The final, trained model files (e.g., `.json`, `.h5`) are then copied to the `/backend-api/models/` directory for use in the live application.
-   [See the ml-service README for more details](./ml-service/README.md)

### 🗃️ `/database/`
-   **Contains**: The central `lol_bp.db` SQLite database and schema management scripts.
-   **Responsibility**: The single source of truth for all data in the project. It stores champion information, historical match results, and detailed pick/ban sequences in a structured, relational format.
-   [See the database README for more details](./database/README.md)

---

## 🚀 Getting Started: Setup and Usage

Follow these steps to set up and run the entire application.

### 1. Prerequisites


Open your terminal (PowerShell, Command Prompt, etc.).

Make sure you are in your project's root directory. Your prompt should look like this:

PS D:\..\vscode\lol-bp-assistant>
Execute the following command:

bash
pip install -r requirements.txt




2. Initial Data Setup (Run Once)
This sequence builds your database and populates it with foundational data.

bash
# Step 2.1: Create the database schema
python database/db_setup.py

# Step 2.2: Populate the database with champion info and historical match data
# (This script calls both the Riot API importer and the Fandom scraper)
# Make sure your Riot API key is set in riot_api_collector.py first!
python dataservice/scrapers/riot_api_collector.py
python dataservice/scrapers/fandom_scraper.py


3. Train the AI Models (Run Once)
This sequence creates the feature sets and trains both machine learning models.

bash
# Step 3.1: Generate the feature set for the XGBoost win predictor
python ml-service/XGBOOST/feature_pipeline.py

# Step 3.2: Train the XGBoost model
python ml-service/XGBOOST/train_win_predictor.py

# Step 3.3: Generate the corpus and data for the recommender network
python ml-service/NeuralNetwork/embedding_data_pipeline.py
python ml-service/NeuralNetwork/recommender_data_pipeline.py

# Step 3.4: Train the Keras recommender model and generate embeddings
python ml-service/NeuralNetwork/train_recommender_network.py


4. Deploy Models to Production
After training, you must copy the generated artifact files to the back-end's model directory.

Copy these files:

From ml-service/XGBOOST/ to backend-api/models/:

win_predictor_model.json

processed_features_final.csv

From ml-service/NeuralNetwork/ to backend-api/models/:

recommender_model.h5

champion_embeddings_final.kv

champion_corpus.json


5. Run the Main Application
Once the models are in place, you can start the web server.

bash
# This command starts the back-end server
python backend-api/app.py
You can now access the LOL BP AI-Powered Draft Analyzer by opening your web browser and navigating to http://127.0.0.1:5000.

6. Automated Daily Updates (Optional)
To keep your match database automatically updated with the latest games, you can run the scheduler service in a separate terminal.

bash
# This service will run forever in the background, updating data daily
python dataservice/run_scheduler.py

---

Congratulations! You have now fully documented every aspect of your complex and powerfu