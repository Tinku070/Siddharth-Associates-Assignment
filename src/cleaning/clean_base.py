# src/cleaning/clean_base.py
"""
Basic cleaning utilities:
- load raw file (first .xlsx/.csv in data/raw)
- normalize column names (handle common variants)
- parse dates and numeric columns
- normalize units
- drop rows missing critical info (configurable)
"""

from pathlib import Path
import pandas as pd
import numpy as np
import re

# Unit normalization map
UNIT_MAP = {
    "PCS": "PCS", "PC": "PCS", "PIECES": "PCS", "PIECE": "PCS", "NOS": "PCS",
    "NOS.": "PCS", "PCS.": "PCS",
    "KG": "KG", "KGS": "KG", "KILOGRAMS": "KG",
    "G": "KG", "GRAM": "KG",
    "SET": "SET",
    "LTR": "LTR", "L": "LTR",
    "MT": "MT", "METRIC TON": "MT"
}

# common column name variants mapping to canonical names used in pipeline
COLUMN_ALIASES = {
    "date_of_shipment": ["date of shipment", "date_of_shipment", "date", "shipment date"],
    "goods_description": ["goods description", "product description", "description", "goods_description", "GOODS DESCRIPTION"],
    "unit": ["unit", "unit_of_measure", "uom", "UNIT"],
    "quantity": ["quantity", "qty", "QUANTITY", "Quantity"],
    "total_value_inr": ["total value (inr)", "total_value_inr", "total value", "total_value", "total value inr"],
    "duty_paid_inr": ["duty paid (inr)", "duty_paid_inr", "duty_paid"],
    "hsn_code": ["hsn code", "hsn_code", "HSN Code", "HSN"],
    "hsn_description": ["hsn description", "hsn_description"],
    "supplier_name": ["supplier name", "supplier_name", "supplier"],
    "unit_price_inr": ["unit price (inr)", "unit_price_inr", "unit price"]
}

def find_column(df, aliases):
    """Return the first matching column name in df for the given alias list."""
    cols_lower = {c.lower(): c for c in df.columns}
    for a in aliases:
        if a.lower() in cols_lower:
            return cols_lower[a.lower()]
    return None

def canonicalize_columns(df):
    """Create canonical columns in df using aliases (keeps original columns)."""
    df = df.copy()
    mapping = {}
    for canon, aliases in COLUMN_ALIASES.items():
        found = find_column(df, aliases)
        if found:
            mapping[found] = canon
    # rename found columns to canonical names (non-destructive: original names remain if not found)
    df = df.rename(columns=mapping)
    return df

def normalize_unit(u):
    if pd.isna(u): 
        return None
    s = str(u).strip().upper()
    s = re.sub(r"[^\w\s]", "", s)  # drop punctuation
    return UNIT_MAP.get(s, s)

def load_first_raw_file(base_path: Path):
    raw_dir = base_path / "data" / "raw"
    files = list(raw_dir.glob("*.xlsx")) + list(raw_dir.glob("*.xls")) + list(raw_dir.glob("*.csv"))
    if not files:
        raise FileNotFoundError(f"No raw data files found in {raw_dir}")
    path = files[0]
    if path.suffix.lower() in [".xlsx", ".xls"]:
        df = pd.read_excel(path, engine="openpyxl")
    else:
        df = pd.read_csv(path)
    return df, path

def basic_clean(df):
    """Apply basic cleaning and type coercions; expects canonical column names."""
    df = df.copy()
    # canonicalize
    df = canonicalize_columns(df)

    # parse date
    if "date_of_shipment" in df.columns:
        df["date_of_shipment"] = pd.to_datetime(df["date_of_shipment"], dayfirst=True, errors="coerce")
        df["year"] = df["date_of_shipment"].dt.year
        df["month"] = df["date_of_shipment"].dt.month
    # numeric coercion
    for col in ["quantity", "total_value_inr", "duty_paid_inr", "unit_price_inr"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # normalize unit column
    if "unit" in df.columns:
        df["unit_standardized"] = df["unit"].apply(normalize_unit)
    else:
        df["unit_standardized"] = None

    # trim goods description
    if "goods_description" in df.columns:
        df["goods_description"] = df["goods_description"].astype(str).str.strip()

    # handle missing critical columns: drop rows with missing date or total value
    critical = []
    if "date_of_shipment" in df.columns:
        critical.append("date_of_shipment")
    if "total_value_inr" in df.columns:
        critical.append("total_value_inr")
    if critical:
        df = df.dropna(subset=critical)

    return df
