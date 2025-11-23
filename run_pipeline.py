import pandas as pd
from pathlib import Path

from src.cleaning.clean_base import basic_clean
from src.parsing.parse_base import parse_columns


# ----------------------------------------
# Paths
# ----------------------------------------
BASE = Path(__file__).resolve().parent
RAW_DIR = BASE / "data" / "raw"
PROCESSED_DIR = BASE / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# ----------------------------------------
# 1. Load RAW file
# ----------------------------------------
file_list = list(RAW_DIR.glob("*.xlsx")) + list(RAW_DIR.glob("*.xls")) + list(RAW_DIR.glob("*.csv"))

if not file_list:
    raise FileNotFoundError(f"No raw files found in {RAW_DIR}. Please place your Excel/CSV there.")

raw_path = file_list[0]
print("Using file:", raw_path)

df = pd.read_excel(raw_path) if raw_path.suffix in [".xlsx", ".xls"] else pd.read_csv(raw_path)
print("Loaded raw:", df.shape)

# ----------------------------------------
# 2. Basic Cleaning
# ----------------------------------------
df = basic_clean(df)
print("After basic_clean:", df.shape)

# ----------------------------------------
# 3. Parsing Project Columns
# ----------------------------------------
df = parse_columns(df)
print("After parsing:", df.shape)

# ----------------------------------------
# 4. Save Cleaned Output
# ----------------------------------------
out_path = PROCESSED_DIR / "trade_cleaned.csv"
df.to_csv(out_path, index=False)

print("Cleaned file saved to:", out_path)
print("Pipeline completed successfully!")
