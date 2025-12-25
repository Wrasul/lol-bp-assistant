好了现在我们已经完全存储好所有数据文件了，这是一个巨大的成功，我们第一阶段的目标也只是如此。现在我们要进行数据处理和人工智能机器学习部分的代码搭建，我们的目标是：能够通过对比赛BP的顺序观察、选取率、英雄胜率、先后手、版本改动、游戏胜负等等方面，并且结合一些别的因素比如数据库中区分的阵地强开poke，一些规则性建议等作为权重来进行训练，机器学习或人工智能训练的结果讲得到一些可执行建议和预测，能够在最后前端运行时给出预测，包括敌方可能选择的英雄，己方应该选择的英雄，最后的游戏胜率等等。这是一个巨大的工程，我们将慢慢完成它。首先第一步请给我介绍不同的机器学习算法的区别，并推荐能运用到此的算法和模型，给出它们的选择原因，或许我们可能结合多个模型进行不同的训练。
我们先开始进行Improve the Recommender Model，在最初我们的设想就是，让排位和比赛分离，因为职业战队的竞技内容和阵容搭配包括版本理解可能是完全不同于排位赛的，典型的例子比如沙皇，因为这个英雄拥有后期优质的强开和阵地属性，且职业比赛往往能拖到游戏后期让它发力，所以对这个英雄来说比赛就是非ban必选的。而在排位赛，出于这个英雄的前期战斗力很差，不能适应排位赛节奏紧的前期对抗，所以无论pick率还是胜率都会很糟糕。这是比赛和排位的巨大差异，甚至对于设计师进行版本平衡时也难以弥合其中的鸿沟。所以我们最后的预测模型上，也会区分为两套，一套用于指导玩家进行排位赛，一套用于指导教练进行职业比赛的BP。但是目前来说，我们要优先进行的目标就是，先完整的实现整体的功能，后续再对其内容进行补充和完善，因此，我们就要开始building the "Champion Recommender" model，且我们要借助别的模型，比如神经网络相关模型，来进行更多数据的学习和训练，可能还要借助到cuda等进行显卡训练，这是一个巨大的工程，因为我希望我们的AI模型给出的决策建议足够科学可行，所以我们将慢慢实现它。首先请你来介绍你的想法，包括可能适合的模型和它们的适用范围。

The Path Forward: Where Do We Go From Here?
前进的道路：我们接下来该往哪里走？
You are now at the final stage, with a universe of possibilities.
你现在处于最后阶段，拥有无限可能。

Option 1: Build the Application (Prediction & Recommendation)
选项1：构建应用（预测与推荐）

We can now create a new script, let's call it draft_recommender.py.
我们现在可以创建一个新脚本，叫它 draft_recommender.py。

This script will load the recommender_model.h5 and the champion_embeddings_final.kv.
这个脚本会加载 recommender_model.h5 和 champion_embeddings_final.kv。

It will have a function where you can input the current draft state (e.g., blue_picks=['Aatrox'], red_picks=['Fiora']).
它会有一个函数，你可以输入当前的草稿状态（例如， blue_picks=['Aatrox'], red_picks=['Fiora'] ）。

The function will use the trained model to predict the probabilities for all remaining champions and will output the Top 5 most likely next picks for the opponent, or the Top 5 highest win-rate picks for your team (this would require training a second, slightly different model).
该函数会利用训练好的模型预测所有剩余英雄的概率，并输出对手最可能的前 5 个下一个选手 ，或者你队伍的前 5 个胜率最高的选秀 （这需要训练第二个稍有不同的模型）。

Option 2: Improve the Model
选项二：改进模型

Train for More Epochs: We only trained for 10 epochs. The validation accuracy was still climbing. Training for 30 or 50 epochs could yield significant improvements.
为更多时代训练 ：我们只训练了 10 个时代。验证准确度仍在上升。训练 30 到 50 个时代可能会带来显著的进步。

Tune Hyperparameters: We can wrap this Keras model in a tool like KerasTuner (the equivalent of GridSearchCV for neural networks) to find even better parameters.
调优超参数 ：我们可以将 Keras 模型包裹在 KerasTuner（相当于神经网络的 GridSearchCV）等工具中，以获得更优的参数。

Enrich the Input: We can make the input to the LSTM layer even richer. Instead of just the champion vectors, we can concatenate the champion vector with a one-hot encoded vector representing the player's role (Top, Jgl, etc.).
丰富输入 ：我们可以让 LSTM 层的输入更加丰富。除了冠军向量，我们还可以将冠军向量与代表玩家角色的单热编码向量（如 Top、JGL 等）连接起来。

Option 3: Create the "Ranked Game" Model
选项3：创建“排名赛”模型

You now have the complete, proven pipeline. To create the model for ranked games, you would "simply":
你现在拥有了完整且经过验证的储备管道。要创建排位赛模型，你可以“简单”地：

Use the riot_api_collector.py to download thousands of Platinum/Emerald games instead of Challenger games.
用 riot_api_collector.py 下载成千上万的白金/翡翠游戏，而不是挑战者游戏。

Re-run the entire pipeline (embedding_data_pipeline.py, train_embeddings.py, recommender_data_pipeline.py, train_recommender_network.py) on this new dataset.
在这个新数据集上重新运行整个流程（embedding_data_pipeline.py、train_embeddings.py、recommender_data_pipeline.py、train_recommender_network.py）。

This would produce a second set of models, specifically tuned to the ranked game meta.
这会产生第二套模型，专门针对排位赛的主流玩法进行调整。

My Recommendation:  我的建议：

Let's start with Option 1. The most rewarding next step is to see your AI in action. Let's build the draft_recommender.py script so you can interact with the model you've worked so hard to create.
我们先从选项一开始 。最有成就感的下一步是看到你的 AI 实际作。让我们构建 draft_recommender.py 脚本，这样你就能与你辛苦打造的模型互动。

Are you ready to build the script that will finally make predictions?
你准备好编写最终能做出预测的脚本了吗？

# Machine Learning Service Directory (`/mlservice`)

This directory contains all the Python scripts and related files for data processing, feature engineering, and training the AI models used by the application. This is the "research and development lab" where the AI "brains" are created.

The scripts here are not run by the live web server. Instead, they are run manually by a data scientist or via an automated process to generate the model artifacts, which are then copied to the `/backend-api/models` directory to be used in production.

## Directory Structure

/ml-service/
|
|-- 📂 XGBOOST/
| |-- domain_knowledge.py # Our expert knowledge base (counters, etc.).
| |-- feature_pipeline.py # Creates the feature set for the XGBoost model.
| |-- train_win_predictor.py # Trains the XGBoost win prediction model.
| |-- processed_features_final.csv # (Output) The final dataset used for training.
|
|-- 📂 NeuralNetwork/
| |-- embedding_data_pipeline.py # Creates the corpus for training embeddings.
| |-- train_embeddings.py # Trains the "Champ2Vec" model.
| |-- recommender_data_pipeline.py # Creates the dataset for the recommender network.
| |-- train_recommender_network.py # Builds and trains the final recommender AI.
| |-- champion_corpus.json # (Output) List of winning team comps.
| |-- X_recommender_data.npy # (Output) Input data for the recommender.
| |-- y_recommender_data.npy # (Output) Target data for the recommender.
|
|-- current_champion_roles.json # (Generated by scraper) Dynamic role data.
|-- riot_counters.json # (Generated by scraper) Dynamic counter data.

*(Note: some output files are saved here during development and then copied to the backend)*

---

## The Machine Learning Workflow

The process is divided into two main pipelines that produce our two distinct AI models.

### Pipeline 1: XGBoost Win Predictor

This pipeline creates a model that predicts the final match winner based on the complete draft.

**Execution Order:**
1.  **`XGBOOST/feature_pipeline.py`**
    -   **Input**: Reads data directly from the main `lol_bp.db` database and loads strategic rules from `domain_knowledge.py`.
    -   **Process**: This is a heavy-duty script that performs all feature engineering:
        -   One-hot encodes all picks and bans.
        -   One-hot encodes the game patch.
        -   Uses the `KnowledgeBase` to determine lane matchups.
        -   Generates advanced, lane-specific **counter-pick advantage** features (e.g., `top_adv`, `mid_adv`).
        -   Generates **compositional playstyle advantage** features (e.g., `late_强开_advantage`).
    -   **Output**: `processed_features_final.csv`. A large, purely numerical CSV file where each row is a match and each column is a feature.

2.  **`XGBOOST/train_win_predictor.py`**
    -   **Input**: `processed_features_final.csv`.
    -   **Process**:
        -   Loads the feature-engineered dataset.
        -   Splits the data into training (80%) and testing (20%) sets.
        -   Uses `GridSearchCV` to automatically test multiple combinations of hyperparameters (like `max_depth`, `learning_rate`) to find the best possible model.
        -   Applies a `scale_pos_weight` to counteract the model's natural bias towards the Blue team, forcing it to learn Red team win conditions.
        -   Trains the best XGBoost classifier model.
        -   Evaluates the final model on the unseen test set and prints a detailed classification report.
    -   **Output**: `win_predictor_model.json`. This is the final, trained XGBoost model file, ready for production.

### Pipeline 2: Keras/TensorFlow Champion Recommender

This pipeline creates an advanced neural network that recommends the next best champion to pick.

**Execution Order:**
1.  **`NeuralNetwork/embedding_data_pipeline.py`**
    -   **Input**: Reads data from the main `lol_bp.db`.
    -   **Process**: Queries all matches and extracts the 5-champion composition for every **winning team**.
    -   **Output**: `champion_corpus.json`. A simple JSON file containing a list of lists (e.g., `[['Aatrox', 'Viego', ...], ['Ornn', 'Sejuani', ...]]`). This is the "textbook" for learning champion relationships.

2.  **`NeuralNetwork/train_embeddings.py` (DEPRECATED - For reference only)**
    -   *Note: This script was part of our development process but is superseded by the end-to-end training in the final recommender network. It is kept for reference on how to train a standalone Word2Vec model.*
    -   **Input**: `champion_corpus.json`.
    -   **Process**: Uses the `gensim` library to train a Word2Vec ("Champ2Vec") model on the winning compositions.
    -   **Output**: `champion_embeddings.kv`. A file containing the learned numerical "DNA" vector for each champion.

3.  **`NeuralNetwork/recommender_data_pipeline.py` (DEPRECATED - For reference only)**
    -   *Note: The logic of this script was integrated into the final training script. It is kept for reference.*
    -   **Input**: The database.
    -   **Process**: Simulates the draft process for every match, step-by-step, to generate input/output pairs for the neural network.
    -   **Output**: `X_recommender_data.npy` and `y_recommender_data.npy`.

4.  **`NeuralNetwork/train_recommender_network.py`**
    -   **Input**: Reads data directly from the database (it incorporates the logic from `recommender_data_pipeline.py`).
    -   **Process**: This is the most complex training script.
        -   It defines a custom neural network architecture using Keras, including an `Embedding` layer, `LSTM` layers to understand sequence, and `Dense` layers for "thinking."
        -   It performs **end-to-end training**: The model learns to predict the next champion pick, and in the process, the `Embedding` layer automatically learns the high-quality champion vectors. This is more powerful than pre-training them.
        -   It trains the model over multiple epochs, minimizing the loss between its prediction and the actual next pick.
    -   **Output**:
        -   `recommender_model.h5`: The final, trained Keras model.
        -   `champion_embeddings_final.kv`: The high-quality champion embeddings extracted from the trained model's `Embedding` layer.

---

## Finalizing for Production

After running the training pipelines, the following files must be copied from their output locations within `/ml-service` to the `/backend-api/models/` directory for the web application to use them:

-   `win_predictor_model.json`
-   `processed_features_final.csv`
-   `recommender_model.h5`
-   `champion_embeddings_final.kv`
-   `champion_corpus.json` (used for creating name/ID maps)

