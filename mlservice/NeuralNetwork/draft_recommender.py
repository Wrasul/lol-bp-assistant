# mlservice/NeuralNetwork/draft_recommender.py

import os
# Set TensorFlow logging before import
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2' 
import numpy as np
import json
from tensorflow.keras.models import load_model
from gensim.models import KeyedVectors

# --- Configuration ---
# Load all necessary assets that were created during training
INPUT_DIR = os.path.dirname(__file__)
MODEL_PATH = os.path.join(INPUT_DIR, 'recommender_model.h5')
EMBEDDINGS_PATH = os.path.join(INPUT_DIR, 'champion_embeddings_final.kv')
CORPUS_PATH = os.path.join(INPUT_DIR, 'champion_corpus.json')

# --- Main Recommender Class ---

class DraftRecommender:
    def __init__(self):
        print("--- Initializing Draft Recommender ---")
        print("Loading model, embeddings, and champion mappings...")
        
        try:
            self.model = load_model(MODEL_PATH)
            self.embeddings = KeyedVectors.load(EMBEDDINGS_PATH)
            
            # Re-create the champion-to-index mapping from the corpus file
            with open(CORPUS_PATH, 'r', encoding='utf-8') as f:
                corpus = json.load(f)
            all_champions = sorted(list(set(champ for team in corpus for champ in team)))
            
            self.champ_to_idx = {champ: i for i, champ in enumerate(all_champions, 1)}
            self.idx_to_champ = {i: champ for champ, i in self.champ_to_idx.items()}
            
            self.num_champions = len(self.champ_to_idx)
            self.vector_dim = self.embeddings.vector_size
            self.padding_idx = 0
            
            print("✅ Recommender initialized successfully.")
            
        except FileNotFoundError as e:
            print(f"❌ FATAL ERROR: Could not initialize recommender. Missing a required file: {e.filename}")
            print("   Please ensure recommender_model.h5, champion_embeddings_final.kv, and champion_corpus.json are all present.")
            self.model = None # Set model to None to indicate failure
        except Exception as e:
            print(f"❌ FATAL ERROR during initialization: {e}")
            self.model = None

    def get_recommendations(self, blue_picks, red_picks, blue_bans, red_bans, top_n=5):
        """
        Takes the current draft state and returns the top N recommended champion picks.

        Args:
            blue_picks (list[str]): List of champion names picked by Blue team.
            red_picks (list[str]): List of champion names picked by Red team.
            blue_bans (list[str]): List of champion names banned by Blue team.
            red_bans (list[str]): List of champion names banned by Red team.
            top_n (int): The number of recommendations to return.

        Returns:
            A list of (champion_name, score) tuples, sorted by score.
        """
        if not self.model:
            print("Recommender is not initialized. Cannot provide recommendations.")
            return []

        # 1. Prepare the input vector
        draft_state_indices = [self.padding_idx] * 20 # 20 draft slots

        # Convert champion names to their integer indices
        blue_pick_indices = [self.champ_to_idx[c] for c in blue_picks if c in self.champ_to_idx]
        red_pick_indices = [self.champ_to_idx[c] for c in red_picks if c in self.champ_to_idx]
        blue_ban_indices = [self.champ_to_idx[c] for c in blue_bans if c in self.champ_to_idx]
        red_ban_indices = [self.champ_to_idx[c] for c in red_bans if c in self.champ_to_idx]

        # Fill the state vector
        draft_state_indices[0:len(blue_pick_indices)] = blue_pick_indices
        draft_state_indices[5:5+len(red_pick_indices)] = red_pick_indices
        draft_state_indices[10:10+len(blue_ban_indices)] = blue_ban_indices
        draft_state_indices[15:15+len(red_ban_indices)] = red_ban_indices
        
        # The model expects a batch of inputs, so we wrap our single input in a list
        input_vector = np.array([draft_state_indices])

        # 2. Make Prediction
        # The model outputs probabilities for all champions (including the padding index)
        predicted_probabilities = self.model.predict(input_vector)[0]

        # 3. Process and Rank the Output
        results = []
        for champion_idx, score in enumerate(predicted_probabilities):
            # Skip the padding index (0)
            if champion_idx == 0:
                continue
            
            champion_name = self.idx_to_champ.get(champion_idx)
            if champion_name:
                results.append((champion_name, score))

        # 4. Filter out unavailable champions
        unavailable_champs = set(blue_picks + red_picks + blue_bans + red_bans)
        available_results = [res for res in results if res[0] not in unavailable_champs]

        # 5. Sort by score and return the top N
        sorted_recommendations = sorted(available_results, key=lambda item: item[1], reverse=True)
        
        return sorted_recommendations[:top_n]


# --- Example Usage ---
if __name__ == '__main__':
    # This block will only run when you execute this script directly
    
    # Create an instance of our recommender
    recommender = DraftRecommender()

    # Make sure initialization was successful before proceeding
    if recommender.model:
        # --- Simulate a draft scenario ---
        # It's early in the draft. Blue team first-picked a strong jungler.
        # Red team responded with a popular ADC and Support duo.
        current_blue_picks = ['LeeSin']
        current_red_picks = ['KaiSa', 'Nautilus']
        current_blue_bans = ['Ashe', 'Kalista', 'Varus', 'LeBlanc', 'Akali']
        current_red_bans = ['Senna', 'Lucian', 'Caitlyn', 'Orianna', 'Azir']

        print("\n" + "="*60)
        print(">>> SIMULATION: It's Blue Team's turn to pick (BP2).")
        print(f"  Blue Picks: {current_blue_picks}")
        print(f"  Red Picks:  {current_red_picks}")
        print(f"  Bans:       {current_blue_bans + current_red_bans}")
        print("="*60)
        
        # Get recommendations
        recommendations = recommender.get_recommendations(
            current_blue_picks,
            current_red_picks,
            current_blue_bans,
            current_red_bans
        )

        print("\n--- TOP 5 RECOMMENDED PICKS FOR BLUE TEAM ---")
        if recommendations:
            for i, (champ, score) in enumerate(recommendations):
                print(f"  {i+1}. {champ:<15} (Score: {score:.4f})")
        else:
            print("  Could not generate recommendations.")
