# src/parsing/parse_base.py

import re
import pandas as pd
import numpy as np

# ---------------------------------------------------------
# 1. Parse model number from goods description
# ---------------------------------------------------------

def extract_model(text):
    """
    Extract model names like:
    - SG2318
    - RYX-02-021A
    - KWB-600F
    - 8001-2
    - LF-8
    """
    if not isinstance(text, str):
        return None

    pattern = r"[A-Z0-9]{2,}[-]?[A-Z0-9]{2,}[-]?[A-Z0-9]+"
    match = re.search(pattern, text.upper())
    return match.group(0) if match else None

# ---------------------------------------------------------
# 2. Parse capacity (ml / pcs / sets)
# ---------------------------------------------------------

def extract_capacity(text):
    if not isinstance(text, str):
        return None

    # look for things like: 750ML, 900ML, 1.2L, 2 L, etc.
    pattern = r"(\d+(?:\.\d+)?)\s*(ML|L|LTR)"
    match = re.search(pattern, text.upper())
    if match:
        num, unit = match.groups()
        num = float(num)
        if unit == "L":
            num = num * 1000   # convert L to ML
        return num

    return None

# ---------------------------------------------------------
# 3. Extract quantity inside parenthesis: (QTY: 120240 PCS)
# ---------------------------------------------------------

def extract_embedded_qty(text):
    if not isinstance(text, str):
        return None

    pattern = r"QTY[:\s]*([0-9]+(?:\.[0-9]+)?)"
    match = re.search(pattern, text.upper())
    return float(match.group(1)) if match else None

# ---------------------------------------------------------
# 4. Category classification (simple heuristic)
# ---------------------------------------------------------

def classify_category(desc):
    if not isinstance(desc, str):
        return "Others"

    text = desc.lower()

    if "steel" in text:
        return "Steel"
    if "glass" in text:
        return "Glass"

    return "Others"

def classify_subcategory(desc):
    if not isinstance(desc, str):
        return None

    text = desc.lower()

    if "bottle" in text:
        return "Bottle"
    if "scrubber" in text:
        return "Scrubber"
    if "hanger" in text:
        return "Hanger"
    if "container" in text:
        return "Container"
    if "stand" in text:
        return "Stand"

    return "Steel"

# ---------------------------------------------------------
# 5. Effective quantity logic
# ---------------------------------------------------------

def compute_effective_quantity(row):
    """
    Rules:
    - If embedded QTY present (QTY: XXX), use that
    - Else use 'quantity' column
    """
    if not pd.isna(row.get("embedded_pack_qty")):
        return row["embedded_pack_qty"]
    if not pd.isna(row.get("qty_in_bracket")):
        return row["qty_in_bracket"]
    if not pd.isna(row.get("quantity")):
        return row["quantity"]

    return None

# ---------------------------------------------------------
# MAIN PARSE FUNCTION (called by run_pipeline)
# ---------------------------------------------------------

def parse_columns(df):
    df = df.copy()

    # model numbers
    df["model_number_guess"] = df["goods_description"].apply(extract_model)

    # capacity
    df["capacity_spec"] = df["goods_description"].apply(extract_capacity)

    # QTY inside brackets
    df["embedded_pack_qty"] = df["goods_description"].apply(extract_embedded_qty)

    # If "Qty (XXXX PCS)" style exists
    df["qty_in_bracket"] = df["goods_description"].str.extract(r"\((\d+)\)").astype(float)

    # classification
    df["category"] = df["goods_description"].apply(classify_category)
    df["sub_category"] = df["goods_description"].apply(classify_subcategory)

    # effective qty
    df["effective_quantity"] = df.apply(compute_effective_quantity, axis=1)

    # landed cost logic
    df["landed_cost_per_unit"] = df["TOTAL VALUE_INR"] / df["effective_quantity"]

    df["landed_cost_per_unit"] = df["landed_cost_per_unit"].replace([np.inf, -np.inf], 0).fillna(0)

    return df
