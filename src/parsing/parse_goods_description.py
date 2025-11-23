# src/parsing/parse_goods_description.py
"""
Regex-driven parsing for GOODS DESCRIPTION column.
Extracts:
- model_number_guess
- capacity_spec (e.g., 750ML, 900ML, 2 LAYER)
- embedded_pack_qty (like '3PCS', '6 PCS', 'PACK OF 50')
- unit_price_usd (USD price inside .../USD 0.70)
- qty_in_bracket (the QTY: number often present inside parentheses)
This file returns a dataframe with new columns appended.
"""

import re
import pandas as pd
from typing import Optional

USD_PATTERN = re.compile(r"(?:USD|\$)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)", re.IGNORECASE)
CAPACITY_PATTERN = re.compile(r"(\d+(?:\.\d+)?\s*(?:ML|L|LTR|LT|MM|CM|INCH|IN))\b", re.IGNORECASE)
MODEL_PATTERN = re.compile(r"\b([A-Z0-9]+(?:[-_\/][A-Z0-9]+){0,2})\b", re.IGNORECASE)
PACK_PATTERN = re.compile(r"(?:PACK OF|PKT OF|PACK)\s*(\d+)", re.IGNORECASE)
EMBED_QTY_PATTERN = re.compile(r"(?:QTY[:\-\s]*|QTY\s*[-:])\s*(\d+)", re.IGNORECASE)
EMBED_PCS_PATTERN = re.compile(r"(\d+)\s*(?:PCS|PC|NOS|PIECES)\b", re.IGNORECASE)
SET_PATTERN = re.compile(r"(\d+)\s*(?:SET|SETS)\b", re.IGNORECASE)

def extract_unit_price_usd(text: str) -> Optional[float]:
    if not isinstance(text, str): return None
    m = USD_PATTERN.search(text)
    if m:
        try:
            return float(m.group(1))
        except:
            return None
    return None

def extract_capacity(text: str) -> Optional[str]:
    if not isinstance(text, str): return None
    m = CAPACITY_PATTERN.search(text)
    return m.group(1).upper().replace(" ", "") if m else None

def extract_model_guess(text: str) -> Optional[str]:
    if not isinstance(text, str): return None
    # find tokens that look like model codes following letters+digits etc.
    candidates = MODEL_PATTERN.findall(text)
    # Heuristic: choose candidate with letters and digits or containing dash and >3 chars
    for c in candidates:
        c_str = c.strip()
        if re.search(r"[A-Za-z]", c_str) and re.search(r"\d", c_str) and len(c_str) >= 3:
            return c_str
    # fallback: return the first candidate longer than 3
    for c in candidates:
        if len(c.strip()) >= 3:
            return c.strip()
    return None

def extract_embedded_pack_qty(text: str) -> Optional[int]:
    if not isinstance(text, str): return None
    m = PACK_PATTERN.search(text)
    if m:
        return int(m.group(1))
    m2 = SET_PATTERN.search(text)
    if m2:
        return int(m2.group(1))
    m3 = EMBED_PCS_PATTERN.search(text)
    if m3:
        return int(m3.group(1))
    # look for explicit QTY: inside parentheses
    m4 = EMBED_QTY_PATTERN.search(text)
    if m4:
        try:
            return int(m4.group(1))
        except:
            return None
    return None

def extract_qty_in_brackets(text: str) -> Optional[int]:
    """Sometimes strings contain (TOTAL 22236 PCS) or similar; extract the numeric value."""
    if not isinstance(text, str): return None
    m = re.search(r"\(?\s*(?:TOTAL|TOTAL NET WT|TOTAL QTY|TOTAL NOS|TOTAL PCS|QTY)\s*[:\-]?\s*(\d{2,})", text, re.IGNORECASE)
    if m:
        return int(m.group(1))
    # fallback to first large integer inside parentheses
    m2 = re.search(r"\((?:[^)]*?)(\d{3,})(?:[^)]*?)\)", text)
    if m2:
        return int(m2.group(1))
    return None

def parse_goods_description_column(df, source_col="goods_description"):
    df = df.copy()
    if source_col not in df.columns:
        return df
    gd = df[source_col].astype(str).fillna("")
    df["unit_price_usd"] = gd.apply(extract_unit_price_usd)
    df["capacity_spec"] = gd.apply(extract_capacity)
    df["model_number_guess"] = gd.apply(extract_model_guess)
    df["embedded_pack_qty"] = gd.apply(extract_embedded_pack_qty)
    df["qty_in_bracket"] = gd.apply(extract_qty_in_brackets)
    # quick material heuristics
    df["material_type"] = gd.str.upper().apply(lambda s:
                                              ("STAINLESS STEEL" if "STAINLESS" in s or "SS " in s else
                                               "STEEL" if "STEEL" in s else
                                               "PLASTIC" if "PLASTIC" in s else
                                               "GLASS" if "GLASS" in s else
                                               None))
    return df
