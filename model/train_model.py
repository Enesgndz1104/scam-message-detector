import os
import sys
import pandas as pd
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report

sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = os.path.dirname(__file__)
DATASET_PATH = os.path.join(BASE_DIR, "dataset.csv")
MODEL_PATH = os.path.join(BASE_DIR, "scam_model.pkl")

# Dataset oku
data = pd.read_csv(DATASET_PATH)
X = data["text"]
y = data["label"]

print(f"Veri seti boyutu: {len(data)} örnek ({(y == 1).sum()} scam, {(y == 0).sum()} güvenli)")

# AI pipeline
model = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("classifier", MultinomialNB())
])

# Veri seti çok küçük olduğu için tek train/test bölmesi yerine
# stratified k-fold cross-validation ile daha güvenilir bir performans tahmini alıyoruz.
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
cv_preds = cross_val_predict(model, X, y, cv=cv)

print("\n5-Fold Cross-Validation Sonuçları:")
print(f"accuracy={accuracy_score(y, cv_preds):.3f} "
      f"precision={precision_score(y, cv_preds):.3f} "
      f"recall={recall_score(y, cv_preds):.3f} "
      f"f1={f1_score(y, cv_preds):.3f}")
print(classification_report(y, cv_preds, target_names=["Güvenli", "Scam"]))

# Nihai modeli tüm veriyle eğitip kaydet
model.fit(X, y)
joblib.dump(model, MODEL_PATH)

print(f"AI modeli eğitildi ve '{MODEL_PATH}' konumuna kaydedildi.")
