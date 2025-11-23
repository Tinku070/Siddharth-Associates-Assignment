# src/feature_engineering/features.py
"""
Compute derived fields:
- grand_total_inr = total_value_inr + duty_paid_inr
- landed_cost_per_unit = grand_total_inr / effective_quantity (choosing Quantity, qty_in_bracket, or embedded_pack_qty)
- category & sub_category (simple keyword-based)
"""

import pandas as pd
import numpy as np

def compute_grand_total(df):
    df = df.copy()
    if "total_value_inr" in df.columns or "Total Value (INR)" in df.columns:
        tv = df.get("total_value_inr") if "total_value_inr" in df.columns else df.get("Total Value (INR)")
    else:
        tv = pd.Series([0]*len(df), index=df.index)
    dp = df.get("duty_paid_inr", pd.Series([0]*len(df), index=df.index))
    df["grand_total_inr"] = tv.fillna(0) + dp.fillna(0)
    return df

def compute_effective_quantity(row):
    # prefer canonical 'quantity' if present
    q = row.get("quantity")
    if pd.notna(q) and q > 0:
        return q
    # try qty_in_bracket (from parsing)
    q2 = row.get("qty_in_bracket")
    if pd.notna(q2) and q2 > 0:
        return q2
    # try embedded_pack_qty * 1 (if it's per-set/pack this may be approximate)
    q3 = row.get("embedded_pack_qty")
    if pd.notna(q3) and q3 > 0:
        return q3
    return None

def compute_landed_cost(df):
    df = df.copy()
    df["effective_quantity"] = df.apply(compute_effective_quantity, axis=1)
    def landed(row):
        q = row.get("effective_quantity")
        if pd.notna(q) and q > 0:
            return row.get("grand_total_inr", 0) / q
        return None
    df["landed_cost_per_unit"] = df.apply(landed, axis=1)
    return df

def assign_category_subcategory(df):
    df = df.copy()
    def pick_cat(desc, hsn_desc):
        s = f"{desc or ''} {hsn_desc or ''}".upper()
        if "GLASS" in s:
            return "Glass"
        if "STEEL" in s or "STAINLESS" in s or "SS " in s:
            return "Steel"
        if "WOOD" in s or "WOODEN" in s:
            return "Wooden"
        if "PLASTIC" in s:
            return "Plastic"
        if "BOTTLE" in s or "JUG" in s:
            return "Bottle"
        return "Others"
    df["category"] = df.apply(lambda r: pick_cat(r.get("goods_description"), r.get("hsn_description")), axis=1)
    # simple subcategory rules
    df["sub_category"] = df["category"].copy()
    return df
