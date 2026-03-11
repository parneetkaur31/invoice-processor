import re
from datetime import datetime


# ---------------- CLEAN TEXT ---------------- #

def normalize(text):

    text = text.replace("\r", " ")
    text = re.sub(r"\n+", "\n", text)
    text = re.sub(r"[ ]+", " ", text)

    return text


def search(patterns, text):

    for p in patterns:

        m = re.search(p, text, re.IGNORECASE)

        if m:
            val = m.group(1).strip()

            if val:
                return val

    return None


# ---------------- DATE NORMALIZATION ---------------- #

def normalize_date(date):

    if not date:
        return None

    formats = [
        "%d-%m-%Y",
        "%d/%m/%Y",
        "%d.%m.%Y",
        "%Y-%m-%d"
    ]

    for f in formats:

        try:
            return datetime.strptime(date, f).strftime("%Y-%m-%d")
        except:
            pass

    return None


# ---------------- AMOUNT CLEAN ---------------- #

def clean_amount(val):

    if not val:
        return None

    val = val.replace(",", "").replace("₹", "")

    try:
        return f"{float(val):.2f}"
    except:
        return None

# ---------------- INVOICE NUMBER ----------------

def extract_invoice_number(text):

    patterns = [

        r'Invoice\s*(?:Number|No|#)\s*[:#]?\s*([A-Z0-9\-\/]{6,})',
        r'Invoice\s*Number\s*#\s*([A-Z0-9\-\/]{6,})',
        r'Original\s*Invoice\s*Number\s*[:#]?\s*([A-Z0-9\-\/]{6,})',
        r'Tax\s*Invoice\s*(?:No|Number)\s*[:#]?\s*([A-Z0-9\-\/]{6,})',
        r'Inv\s*No\s*[:#]?\s*([A-Z0-9\-\/]{6,})',
        r'Bill\s*No\s*[:#]?\s*([A-Z0-9\-\/]{6,})'

    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            value = match.group(1).strip()
            if len(value) >= 6 and any(char.isdigit() for char in value):
                return value
    return None


# ---------------- DATE EXTRACTOR (Reusable) ----------------

def extract_date(text, keywords):
    for keyword in keywords:
        pattern = rf'{keyword}[:\s]*([0-9]{{2}}[-/\.][0-9]{{2}}[-/\.][0-9]{{2,4}})'
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1)
    return None


# ---------------- ORDER DATE ---------------- #

def extract_order_date(text):

    patterns = [

        r'Order\s*Date\s*[:\-]?\s*([0-9\/\-.]{8,12})'
    ]

    return normalize_date(search(patterns, text))



# ---------------- ORDER ID ----------------

def extract_order_id(text):

    patterns = [

        r'Order\s*ID\s*[:\-]?\s*([A-Z0-9\-]{8,30})',
        r'Order\s*No\s*[:\-]?\s*([A-Z0-9\-]{8,30})',
        r'Order\s*Number\s*[:\-]?\s*([A-Z0-9\-]{8,30})',
        r'(OD[0-9]{10,})'

    ]

    return search(patterns, text)


# ---------------- GSTIN ----------------

def extract_gstin(text):
    match = re.search(r'GSTIN\s*[-:]?\s*([0-9A-Z]{15})', text)
    if match:
        return match.group(1)
    return None


# ---------------- IRN ----------------

def extract_irn(text):
    match = re.search(r'IRN\s*[-:]?\s*([A-Z0-9]{10,})', text, re.IGNORECASE)
    if match:
        return match.group(1)
    return None


# ---------------- GRAND TOTAL ----------------

def extract_grand_total(text):

    patterns = [

        r'Grand\s*Total\s*₹?\s*([\d,]+\.\d{2})',
        r'Grand\s*Total.*?([\d,]+\.\d{2})',
        r'Amount\s*Payable\s*₹?\s*([\d,]+\.\d{2})',
        r'Net\s*Amount\s*₹?\s*([\d,]+\.\d{2})',
        r'Total\s*Amount\s*₹?\s*([\d,]+\.\d{2})'

    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1)
    return None


# ---------------- QUANTITY ----------------

def extract_quantity(text):

    patterns = [

        r'Total\s+(\d+)\s+[\d,]+\.\d{2}',
        r'\n(\d+)\s+[\d,]+\.\d{2}',
        r'Qty\s*[:\-]?\s*(\d+)',
        r'Quantity\s*[:\-]?\s*(\d+)'

    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1)
    return None


# ---------------- HSN ----------------

def extract_hsn(text):

    patterns = [

        r'HSN/SAC\s*[:\-]?\s*([0-9]{4,8})',
        r'HSN\s*[:\-]?\s*([0-9]{4,8})',
        r'SAC\s*[:\-]?\s*([0-9]{4,8})'

    ]

    return search(patterns, text)

# ---------------- IMEI ----------------

def extract_imei(text):

    patterns = [

        r'IMEI.*?:\s*\]?\s*([A-Z0-9]{8,20})',
        r'Serial\s*No.*?:\s*\]?\s*([A-Z0-9]{8,20})',
        r'\[IMEI\/Serial\s*No:\s*\]?\s*([A-Z0-9]{8,20})'

    ]

    return search(patterns, text)

# ---------------- TITLE ----------------

def extract_product_title(text):

    patterns = [

        r'SAC:\s*\d+\s*([A-Za-z0-9\s\-\(\),&]+)',
        r'Product\s*Title\s*[:\-]?\s*([A-Za-z0-9\s\-\(\),&]+)',
        r'\n([A-Za-z0-9\s\-\(\),]{5,50})\nWarranty'

    ]

    return search(patterns, text)

#-----------------Seller Address----------------#

def extract_seller_address(text):

    patterns = [

        r'Sold\s*By\s*:\s*(.*?)Ship-from Address',
        r'Sold\s*By\s*:\s*(.*?)GSTIN',
        r'Seller\s*:\s*(.*?)Ship-from Address'

    ]

    for p in patterns:

        m = re.search(p, text, re.DOTALL | re.IGNORECASE)

        if m:
            addr = m.group(1)
            addr = addr.replace("\n"," ")
            addr = re.sub(r"\s+"," ",addr)

            return addr.strip()

    return None

#----------------Ship TO Bill Address----------#

def extract_ship_to_address(text):

    patterns = [

        r'Ship-from Address\s*:\s*(.*?)GSTIN',
        r'Ship\s*To\s*(.*?)Order ID',
        r'Ship\s*To\s*(.*?)Invoice Date'

    ]

    for p in patterns:

        m = re.search(p, text, re.DOTALL | re.IGNORECASE)

        if m:

            addr = m.group(1)
            addr = addr.replace("\n"," ")
            addr = re.sub(r"\s+"," ",addr)

            return addr.strip()

    return None

#---------------- Bill TO Address------------

def extract_bill_to_address(text):

    patterns = [

        r'Bill\s*To\s*(.*?)Order ID',
        r'Bill\s*To\s*(.*?)Invoice Date',
        r'Bill\s*To\s*(.*?)Sold By',
        r'Billing\s*Address\s*(.*?)Order ID',
        r'Billing\s*Address\s*(.*?)Invoice Date'

    ]

    for p in patterns:

        m = re.search(p, text, re.DOTALL | re.IGNORECASE)

        if m:

            addr = m.group(1)

            addr = re.sub(r'Phone.*','',addr)
            addr = re.sub(r'[0-9A-Z]{15}','',addr)

            addr = addr.replace("\n"," ")
            addr = re.sub(r"\s+"," ",addr)

            return addr.strip()

    return None

# ---------------- MAIN EXTRACTOR ----------------

def extract_fields(text, company):

    data = {}

    data["Invoice No"] = extract_invoice_number(text)
    data["Invoice Date"] = normalize_date(extract_date(text, ["Invoice Date", "Date of Invoice", "Dated"]))
    data["ORDER DATE"] = extract_order_date(text)
    data["Order ID"] = extract_order_id(text)
    data["GSTIN"] = extract_gstin(text)
    data["IRN"] = extract_irn(text)
    grand_total = clean_amount(extract_grand_total(text))
    data["GRAND TOTAL"] = grand_total
    data["TOTAL"] = grand_total
    data["Quantity"] = extract_quantity(text)
    data["HSN/SAC"] = extract_hsn(text)
    data["IMEI/ SERIAL NO."] = extract_imei(text)
    data["SOLD BY WITH ADDRESS"] = extract_seller_address(text)
    data["TITLE"] = extract_product_title(text)
    data["BILL TO WITH ADDRESS"] = extract_bill_to_address(text)
    data["SHIP TO WITH ADDRESS"] = extract_ship_to_address(text)

    
    return data