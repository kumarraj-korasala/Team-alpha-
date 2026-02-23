import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import xgboost as xgb
import joblib
import re
import os

# ================= CONFIGURATION =================
DATA_PATH = "combined_phishing_dataset.csv" # Update to your dataset path
TEXT_COLUMN = "text"                # Column containing email text
LABEL_COLUMN = "label"               # Column containing 1 (phishing) / 0 (legitimate)
TEST_SIZE = 0.2
RANDOM_STATE = 42
MAX_FEATURES = 10000
NGRAM_RANGE = (1, 2)
MODEL_PATH = "model.pkl"
VECTORIZER_PATH = "vectorizer.pkl"

# ================= DATA LOADING =================
print("📥 Loading dataset...")
df = pd.read_csv(DATA_PATH)

# Drop missing values
df = df[[TEXT_COLUMN, LABEL_COLUMN]].dropna()

# Optional: sample if dataset is too large
if len(df) > 20000:
    df = df.sample(n=20000, random_state=RANDOM_STATE)

print(f"✅ Loaded {len(df)} samples. Class distribution:\n{df[LABEL_COLUMN].value_counts()}")

# ================= TEXT CLEANING =================
def clean_text(text):
    """Basic text cleaning: lowercase, remove punctuation/digits, keep spaces."""
    text = str(text).lower()
    text = re.sub(r'[^\w\s]', '', text)  # remove punctuation
    text = re.sub(r'\d+', '', text)       # remove digits
    text = re.sub(r'\s+', ' ', text).strip()
    return text

print("🧹 Cleaning text...")
df['clean_text'] = df[TEXT_COLUMN].apply(clean_text)

# ================= TRAIN/TEST SPLIT =================
X_train, X_test, y_train, y_test = train_test_split(
    df['clean_text'], df[LABEL_COLUMN], test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=df[LABEL_COLUMN]
)

# ================= TF-IDF VECTORIZATION =================
print("🔧 Creating TF-IDF features...")
vectorizer = TfidfVectorizer(max_features=MAX_FEATURES, ngram_range=NGRAM_RANGE, stop_words='english')
X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)

print(f"✅ TF-IDF matrix shape: {X_train_tfidf.shape}")

# ================= MODEL TRAINING =================
print("🚀 Training XGBoost classifier...")
model = xgb.XGBClassifier(
    n_estimators=200,
    max_depth=6,
    learning_rate=0.1,
    random_state=RANDOM_STATE,
    use_label_encoder=False,
    eval_metric='logloss'
)
model.fit(X_train_tfidf, y_train)

# ================= EVALUATION =================
y_pred = model.predict(X_test_tfidf)
accuracy = accuracy_score(y_test, y_pred)
print(f"\n🎯 Accuracy: {accuracy:.4f}")
print("\n📊 Classification Report:")
print(classification_report(y_test, y_pred))
print("\n🔍 Confusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# ================= SAVE MODEL & VECTORIZER =================
print(f"\n💾 Saving model to {MODEL_PATH} and vectorizer to {VECTORIZER_PATH}...")
joblib.dump(model, MODEL_PATH)
joblib.dump(vectorizer, VECTORIZER_PATH)
print("✅ Done!")