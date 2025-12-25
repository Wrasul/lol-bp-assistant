# mlservice/NeuralNetwork/train_embeddings.py

import json
import os
from gensim.models import Word2Vec
import multiprocessing

# --- Configuration ---
# The input corpus is in the current directory
CORPUS_FILE_PATH = os.path.join(os.path.dirname(__file__), 'champion_corpus.json')

# --- CORE FIX: Output path is the parent 'mlservice' directory ---
OUTPUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
EMBEDDINGS_JSON_PATH = os.path.join(OUTPUT_DIR, 'champion_embeddings.json')
EMBEDDINGS_KV_PATH = os.path.join(OUTPUT_DIR, 'champion_embeddings.kv')

# --- Model Hyperparameters ---
VECTOR_DIMENSION = 64
WINDOW_SIZE = 5
MINIMUM_COUNT = 1
CPU_WORKERS = multiprocessing.cpu_count()

# In ml-service/NeuralNetwork/train_embeddings.py

def train_embedding_model():
    """
    Loads the champion corpus and trains a Word2Vec model to generate
    champion embeddings. (Corrected for modern gensim versions)
    """
    print("--- Starting 'Champ2Vec' Embedding Model Training ---")

    # 1. Load the Corpus
    print(f"Step 1: Loading corpus from '{CORPUS_FILE_PATH}'...")
    if not os.path.exists(CORPUS_FILE_PATH):
        print("  Error: Corpus file not found. Please run embedding_data_pipeline.py first.")
        return
        
    with open(CORPUS_FILE_PATH, 'r', encoding='utf-8') as f:
        corpus = json.load(f)
    print(f"  Successfully loaded {len(corpus)} winning compositions.")

    # 2. Initialize and Train the Word2Vec Model
    print("\nStep 2: Initializing and training the Word2Vec model...")
    print(f"  Parameters: vector_size={VECTOR_DIMENSION}, window={WINDOW_SIZE}, min_count={MINIMUM_COUNT}")
    model = Word2Vec(
        sentences=corpus,
        vector_size=VECTOR_DIMENSION,
        window=WINDOW_SIZE,
        min_count=MINIMUM_COUNT,
        workers=CPU_WORKERS,
        sg=1,           # Use skip-gram
        hs=0,           # Use negative sampling
        negative=5,     # Number of "negative" samples
        epochs=15       # Increase epochs slightly
    )
    print("  Model training complete.")

    # 3. Save the Learned Embeddings
    print(f"\nStep 3: Saving the trained embeddings to the '{OUTPUT_DIR}' directory...")
    word_vectors = model.wv
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    word_vectors.save(EMBEDDINGS_KV_PATH)
    print(f"  ✅ Embeddings saved in efficient binary format to: {EMBEDDINGS_KV_PATH}")
    
    # --- THE CORE FIX ---
    # In modern gensim, you iterate through the index_to_key list
    # and access each vector individually.
    embedding_dict = {word: word_vectors[word].tolist() for word in word_vectors.index_to_key}
    
    with open(EMBEDDINGS_JSON_PATH, 'w', encoding='utf-8') as f:
        json.dump(embedding_dict, f, indent=2)
    print(f"  ✅ Embeddings saved in human-readable JSON format to: {EMBEDDINGS_JSON_PATH}")

    # 4. Show some insights (this part remains the same and correct)
    print("\n--- Model Insights ---")
    try:
        similar_to_lulu = word_vectors.most_similar('Lulu', topn=5)
        print("Champions most similar to 'Lulu':")
        for champ, score in similar_to_lulu: print(f"  - {champ} (Similarity: {score:.4f})")

        similar_to_malphite = word_vectors.most_similar('Malphite', topn=5)
        print("\nChampions most similar to 'Malphite':")
        for champ, score in similar_to_malphite: print(f"  - {champ} (Similarity: {score:.4f})")
            
    except KeyError as e:
        print(f"\nCould not run similarity tests. Champion '{e.args[0]}' might not be in the corpus.")
    
    print("\n--- Embedding Model Training Finished ---")

# The if __name__ == '__main__' block remains the same


if __name__ == '__main__':
    train_embedding_model()
