import pandas as pd
import pymysql
from sqlalchemy import create_engine
from pathlib import Path

# -------------------------------
# 1. Load cleaned CSV
# -------------------------------
BASE = Path(__file__).resolve().parent
cleaned_path = BASE / "data" / "processed" / "trade_cleaned.csv"

df = pd.read_csv(cleaned_path)
print(f"Loaded cleaned data: {df.shape} rows")

# -------------------------------
# 2. MySQL connection details
# -------------------------------
DB_USER = "root"
DB_PASSWORD = "Root@123"         # For PyMySQL
DB_PASSWORD_URL = "Root%40123"   # For SQLAlchemy
DB_HOST = "localhost"
DB_NAME = "siddharth_trade_pipeline"

# SQLAlchemy connection string (URL-encoded password)
engine = create_engine(
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD_URL}@{DB_HOST}/{DB_NAME}"
)

# -------------------------------
# 3. Create database if missing
# -------------------------------
conn = pymysql.connect(
    user=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=3306
)

cursor = conn.cursor()
cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
conn.commit()
cursor.close()
conn.close()

# -------------------------------
# 4. Load data to MySQL
# -------------------------------
df.to_sql("trade_data", engine, if_exists="replace", index=False)

print("Data successfully loaded to MySQL table: trade_data")
