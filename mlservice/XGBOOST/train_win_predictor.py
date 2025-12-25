# ml-service/XGBOOST/train_win_predictor.py
# --- ADVANCED VERSION with GridSearchCV and Class Weighting ---

import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import accuracy_score, classification_report
import os
import numpy as np

# --- Configuration ---
PROCESSED_DATA_PATH = os.path.join(os.path.dirname(__file__), 'processed_features_final.csv')
MODEL_OUTPUT_PATH = os.path.join(os.path.dirname(__file__), 'win_predictor_model.json')

def train_advanced_model():
    """
    Trains an XGBoost model using GridSearchCV for hyperparameter tuning and
    class weighting to handle bias.
    """
    print("--- Starting ADVANCED Model Training Pipeline ---")

    # 1. Load Data
    print("Step 1: Loading processed data...")
    features_df = pd.read_csv(PROCESSED_DATA_PATH, index_col='match_id')
    X = features_df.drop('winner', axis=1)
    y = features_df['winner']
    X.columns = [str(col) for col in X.columns]

    # 2. Split Data
    print("Step 2: Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    # --- 3. CORE FIX: Calculate Class Weight ---
    # scale_pos_weight = count(negative class) / count(positive class)
    # Our positive class is Blue Win (1), negative is Red Win (0)
    scale_pos_weight = np.sum(y_train == 0) / np.sum(y_train == 1)
    print(f"\nStep 3: Calculated scale_pos_weight to balance classes: {scale_pos_weight:.2f}")
    print("  (This tells the model to treat each 'Red Win' case as more important)")

    # --- 4. ADVANCED: Set up GridSearchCV ---
    print("\nStep 4: Setting up GridSearchCV for hyperparameter tuning...")
    print("  This will train multiple models to find the best parameters. This will take some time...")

    # Define the model
    model = xgb.XGBClassifier(
        objective='binary:logistic',
        eval_metric='logloss',
        use_label_encoder=False,
        scale_pos_weight=scale_pos_weight, # Apply the class weight
        subsample=0.8,
        colsample_bytree=0.8,
    )

    # Define the grid of parameters to search through
    # This is a focused grid around our previous best parameters.
    param_grid = {
        'max_depth': [4, 5, 6],
        'n_estimators': [500, 1000],
        'learning_rate': [0.05, 0.1],
        'gamma': [0, 0.1, 0.2] # New regularization parameter
    }

    # Set up the grid search with 3-fold cross-validation
    grid_search = GridSearchCV(
        estimator=model,
        param_grid=param_grid,
        scoring='accuracy',
        n_jobs=-1,  # Use all available CPU cores
        cv=3,       # 3-fold cross-validation
        verbose=1   # Print progress
    )
    
    # Run the grid search
    grid_search.fit(X_train, y_train)

    print("\nGrid search complete.")
    print(f"  Best parameters found: {grid_search.best_params_}")
    
    # Use the best model found by the search
    best_model = grid_search.best_estimator_

    # 5. Evaluate the Best Model
    print("\nStep 5: Evaluating BEST model performance on the unseen testing set...")
    y_pred = best_model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"  🎯 Final Accuracy: {accuracy:.4f}\n")
    print("  Final Classification Report:")
    print(classification_report(y_test, y_pred, target_names=['Red Win', 'Blue Win']))

    # 6. Save the Final, Best Model
    print(f"\nStep 6: Saving the best trained model...")
    best_model.save_model(MODEL_OUTPUT_PATH)
    print(f"  Model saved successfully to '{MODEL_OUTPUT_PATH}'")
    
    print("\n--- ADVANCED Model Training Pipeline Finished ---")

if __name__ == '__main__':
    train_advanced_model()
