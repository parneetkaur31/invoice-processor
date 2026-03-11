import os
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

BASE_DIR = os.path.dirname(__file__)
MODEL_DIR = os.path.join(BASE_DIR, "models")

os.makedirs(MODEL_DIR, exist_ok=True)

MODEL_PATH = os.path.join(MODEL_DIR, "company_model.pkl")

vectorizer = None
model = None


# -------------------------
# TRAIN MODEL
# -------------------------
def train_model(texts, labels):

    vec = TfidfVectorizer(stop_words="english")
    X = vec.fit_transform(texts)

    clf = LogisticRegression(max_iter=1000)
    clf.fit(X, labels)

    joblib.dump((vec, clf), MODEL_PATH)

    print("✅ Model trained and saved at:", MODEL_PATH)


# -------------------------
# LOAD MODEL
# -------------------------
def load_model():

    global vectorizer, model

    if vectorizer is None:

        if not os.path.exists(MODEL_PATH):
            raise Exception("Model not trained yet")

        vectorizer, model = joblib.load(MODEL_PATH)


# -------------------------
# PREDICT COMPANY
# -------------------------
def predict_company(text):

    load_model()

    X = vectorizer.transform([text])

    pred = model.predict(X)[0]
    prob = model.predict_proba(X)[0]

    confidence = max(prob)

    return pred, float(confidence)


