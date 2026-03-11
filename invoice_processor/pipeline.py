import os
import shutil
import pdfplumber
import pandas as pd
import pytesseract
from pdf2image import convert_from_path

from .classifier import predict_company
from .extractor import extract_fields

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


# Excel column order (STRICT)
COLUMNS = [
    "PDF Name",
    "Invoice Date",
    "Invoice No",
    "IRN",
    "Order ID",
    "ORDER DATE",
    "TITLE",
    "HSN/SAC",
    "Quantity",
    "IMEI/ SERIAL NO.",
    "TOTAL",
    "GRAND TOTAL",
    "SOLD BY WITH ADDRESS",
    "GSTIN",
    "BILL TO WITH ADDRESS",
    "SHIP TO WITH ADDRESS"
]


# ---------------- TEXT EXTRACTION ---------------- #

def extract_text(pdf_path):

    text = ""

    try:
        with pdfplumber.open(pdf_path) as pdf:

            for page in pdf.pages:

                t = page.extract_text()

                if t:
                    text += t + "\n"

    except Exception as e:
        print("PDFPlumber failed:", str(e))

    # If text extracted successfully
    if text.strip():
        return text

    print("Trying OCR for:", pdf_path)

    # OCR fallback
    try:

        images = convert_from_path(pdf_path)

        for img in images:
            text += pytesseract.image_to_string(img)

    except Exception as e:
        print("OCR failed:", str(e))

    return text


# ---------------- PROCESS SINGLE PDF ---------------- #

def process_invoice(pdf_path):

    print("\n=============================")
    print("Processing:", pdf_path)
    print("=============================\n")

    text = extract_text(pdf_path)

    if not text or len(text.strip()) < 20:
        raise Exception("Text extraction failed")

    company, confidence = predict_company(text)

    # company detection fail
    if confidence < 0.40:
        company = "Unknown"

    # 🔹 STEP 1 — extract fields
    fields = extract_fields(text, company)

    if not fields:
        raise Exception("Extraction failed")

    # 🔹 STEP 2 — validation

    required_fields = [
        "Invoice No",
        "Invoice Date",
        "GRAND TOTAL"
    ]

    for f in required_fields:

        if not fields.get(f):

            raise Exception(f"{f} missing")


    fields["Company"] = company
    fields["PDF Name"] = os.path.basename(pdf_path)

    return fields

# ---------------- MAIN PIPELINE ---------------- #

def run_pipeline(
        input_folder,
        processed_folder,
        unknown_folder,
        error_folder,
        output_folder
):

    results = []

    os.makedirs(processed_folder, exist_ok=True)
    os.makedirs(unknown_folder, exist_ok=True)
    os.makedirs(error_folder, exist_ok=True)
    os.makedirs(output_folder, exist_ok=True)

    for file in os.listdir(input_folder):

        if not file.lower().endswith(".pdf"):
            continue

        path = os.path.join(input_folder, file)

        try:

            data = process_invoice(path)

            # If extraction returned nothing
            if not data:
                print("Unknown invoice:", file)
                shutil.move(path, os.path.join(unknown_folder, file))
                continue

            results.append(data)

            shutil.move(path, os.path.join(processed_folder, file))

        except Exception as e:

            print("\n=============================")
            print("ERROR processing:", file)
            print("ERROR:", str(e))
            print("=============================\n")

            shutil.move(path, os.path.join(error_folder, file))
    

    if not results:
        return None, None

    # Convert to dataframe
    df = pd.DataFrame(results)

    # Ensure column order
    df = df.reindex(columns=COLUMNS)

    # Fill empty cells
    df = df.fillna("")

    excel_path = os.path.join(output_folder, "processed_invoices.xlsx")

    df.to_excel(excel_path, index=False)

    return results, excel_path
