# mlservice/NeuralNetwork/train_recommender_network.py
# --- FINAL VERSION with Corrected TensorFlow/Keras Imports ---

import os
# This MUST be set before importing tensorflow
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2' 

import json
import numpy as np
import sqlite3
import pandas as pd
import sys

# --- Corrected TensorFlow/Keras Imports ---
import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Embedding, LSTM, Dense, Lambda
from tensorflow.keras import backend as K

# --- Other Imports ---
from gensim.models import KeyedVectors

# --- Path Configuration (remains the same) ---
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from shared_config import DB_FILE_PATH

INPUT_DIR = os.path.dirname(__file__)
CHAMP_CORPUS_PATH = os.path.join(INPUT_DIR, 'champion_corpus.json')
MODEL_SAVE_PATH = os.path.join(INPUT_DIR, 'recommender_model.h5')
FINAL_EMBEDDINGS_KV_PATH = os.path.join(INPUT_DIR, 'champion_embeddings_final.kv')

# --- Hyperparameters (remains the same) ---
VECTOR_DIMENSION = 64
NUM_DRAFT_SLOTS = 20

# --- All function definitions remain exactly the same as before ---
# (Including them here for completeness)

def create_champion_indexer():
    print("  Creating champion-to-index mapping...")
    with open(CHAMP_CORPUS_PATH, 'r', encoding='utf-8') as f:
        corpus = json.load(f)
    all_champions = sorted(list(set(champ for team in corpus for champ in team)))
    champ_to_idx = {champ: i for i, champ in enumerate(all_champions, 1)} # Start index from 1 for padding
    idx_to_champ = {i: champ for champ, i in champ_to_idx.items()}
    print(f"    -> Found {len(champ_to_idx)} unique champions.")
    return champ_to_idx, idx_to_champ

def prepare_data_for_nn(champ_to_idx):
    print("  Preparing data for Neural Network training...")
    conn = sqlite3.connect(DB_FILE_PATH)
    query = "SELECT m.id as match_id, bp.team, bp.type, c.api_key as champion FROM professional_matches m JOIN match_picks_bans bp ON m.id = bp.match_id JOIN champions c ON bp.champion_id = c.id ORDER BY m.id, bp.global_order ASC;"
    bp_df = pd.read_sql_query(query, conn)
    conn.close()

    X_indices, y_indices = [], []
    padding_idx = 0

    for match_id, group in bp_df.groupby('match_id'):
        draft_sequence = [row for _, row in group.iterrows()]
        for i in range(len(draft_sequence) - 1):
            current_draft = draft_sequence[:i+1]
            next_event = draft_sequence[i+1]

            if next_event['type'] == 'pick' and next_event['champion'] in champ_to_idx:
                draft_state_indices = [padding_idx] * NUM_DRAFT_SLOTS
                blue_picks = [champ_to_idx[e['champion']] for e in current_draft if e['team'] == 'blue' and e['type'] == 'pick' and e['champion'] in champ_to_idx]
                red_picks = [champ_to_idx[e['champion']] for e in current_draft if e['team'] == 'red' and e['type'] == 'pick' and e['champion'] in champ_to_idx]
                blue_bans = [champ_to_idx[e['champion']] for e in current_draft if e['team'] == 'blue' and e['type'] == 'ban' and e['champion'] in champ_to_idx]
                red_bans = [champ_to_idx[e['champion']] for e in current_draft if e['team'] == 'red' and e['type'] == 'ban' and e['champion'] in champ_to_idx]

                draft_state_indices[0:len(blue_picks)] = blue_picks
                draft_state_indices[5:5+len(red_picks)] = red_picks
                draft_state_indices[10:10+len(blue_bans)] = blue_bans
                draft_state_indices[15:15+len(red_bans)] = red_bans
                
                X_indices.append(draft_state_indices)
                y_indices.append(champ_to_idx[next_event['champion']])

    return np.array(X_indices), np.array(y_indices)

def train_recommender():
    print("--- Starting Recommender Neural Network Training ---")

    champ_to_idx, idx_to_champ = create_champion_indexer()
    X_train, y_train_indices = prepare_data_for_nn(champ_to_idx)
    
    num_champions = len(champ_to_idx)
    
    draft_input = Input(shape=(NUM_DRAFT_SLOTS,), name='draft_input')
    # The Embedding layer input_dim should be vocabulary size + 1 for the padding mask (index 0)
    embedding_layer = Embedding(input_dim=num_champions + 1, output_dim=VECTOR_DIMENSION, name='champion_embedding')
    draft_vectors = embedding_layer(draft_input)
    
    draft_sequence_embedding = LSTM(128)(draft_vectors)
    dense_1 = Dense(128, activation='relu')(draft_sequence_embedding)
    # Output layer size must also be num_champions + 1
    output = Dense(num_champions + 1, activation='softmax')(dense_1)

    model = Model(inputs=draft_input, outputs=output)
    model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])
    model.summary()

    print("\n--- Training the main model ---")
    model.fit(X_train, y_train_indices, epochs=10, batch_size=64, validation_split=0.1)

    print("\n--- Saving model and final embeddings ---")
    model.save(MODEL_SAVE_PATH)
    print(f"  ✅ Recommender model saved to: {MODEL_SAVE_PATH}")
    
    trained_embedding_weights = model.get_layer('champion_embedding').get_weights()[0]
    final_keyed_vectors = KeyedVectors(vector_size=VECTOR_DIMENSION)
    
    # We create the list of champion names in the correct order
    # idx_to_champ uses 1-based indexing, so we need to be careful
    vocab_list = ["" for _ in range(num_champions + 1)]
    for i, champ in idx_to_champ.items():
        vocab_list[i] = champ
    
    # We add vectors for indices 1 to N, skipping the 0th (padding) vector
    final_keyed_vectors.add_vectors(vocab_list[1:], trained_embedding_weights[1:])
    final_keyed_vectors.save(FINAL_EMBEDDINGS_KV_PATH)
    print(f"  ✅ Final, high-quality embeddings saved to: {FINAL_EMBEDDINGS_KV_PATH}")

if __name__ == '__main__':
    train_recommender()
