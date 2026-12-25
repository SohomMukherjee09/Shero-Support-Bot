import pandas as pd
from pathlib import Path

def load_faq(file_path):
    if not Path(file_path).exists():
        raise FileNotFoundError("FAQ CSV file not found")

    df = pd.read_csv(file_path)

    if "question" not in df.columns or "answer" not in df.columns:
        raise ValueError("CSV must contain question and answer columns")

    if df.empty:
        raise ValueError("FAQ CSV is empty")

    return df