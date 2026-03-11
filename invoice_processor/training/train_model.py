import os
import pdfplumber
from invoice_processor.classifier import train_model

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TRAINING_FOLDER = os.path.join(BASE_DIR, "training_data")
MODEL_FOLDER = os.path.join(BASE_DIR, "models")

def extract_text(path):
    text = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text

training_texts = []
labels = []

for company in os.listdir(TRAINING_FOLDER):

    company_path = os.path.join(TRAINING_FOLDER, company)

    if not os.path.isdir(company_path):
        continue

    for file in os.listdir(company_path):

        if not file.endswith(".pdf"):
            continue

        path = os.path.join(company_path, file)

        try:
            text = extract_text(path)
            training_texts.append(text)
            labels.append(company)
            print("Loaded:", file, "->", company)

        except:
            print("Skipped corrupted:", file)

print("\nTraining on", len(training_texts), "documents")

train_model(training_texts, labels)
     