import pandas as pd
import re


def clean_isbn(value):
    if pd.isna(value):
        return ""
    return re.sub(r'^="?(.*?)"?$', r"\1", str(value).strip())


def parse_date(value):
    if pd.isna(value) or str(value).strip() == "":
        return ""
    try:
        return pd.to_datetime(str(value)).strftime("%d/%m/%Y")
    except Exception:
        return ""
