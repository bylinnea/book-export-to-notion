import pandas as pd
import re

df = pd.read_csv("goodreads_library_export.csv")

def clean_isbn(value):
    if pd.isna(value):
        return ""
    return re.sub(r'^="?(.*?)"?$', r"\1", str(value).strip())

def parse_date(value):
    if pd.isna(value) or str(value).strip() == "":
        return ""
    try:
        return pd.to_datetime(str(value)).strftime("%d/%m/%Y")
    except:
        return ""

def shelf_to_status(shelf):
    mapping = {
        "read": "Finished",
        "currently-reading": "In progress",
        "to-read": "Up Next",
    }
    return mapping.get(str(shelf).strip().lower(), "TBR")

def split_title(title):
    """Split title into (main, subtitle), also strips series notation first."""
    if pd.isna(title):
        return "", ""
    # Remove series notation before splitting on colon
    clean = re.sub(r'\s*\([^)]*#\d+[^)]*\)\s*$', '', str(title)).strip()
    parts = clean.split(":", 1)
    main = parts[0].strip()
    sub = parts[1].strip() if len(parts) > 1 else ""
    return main, sub

def parse_series(title):
    """Extract (series_name, position) from title like 'Book (Series Name #2)'.
    Returns ('', '') if no series notation found."""
    if pd.isna(title):
        return "", ""
    match = re.search(r'\(([^)]*#(\d+)[^)]*)\)\s*$', str(title))
    if not match:
        return "", ""
    full = match.group(1)
    position = match.group(2)
    series_name = full[:full.index("#")].strip().rstrip(",").strip()
    return series_name, position

def parse_shelves(shelf_with_positions):
    """Sort shelves by position number, return as comma-separated string.
    Also extracts fiction/non-fiction for Type field."""
    if pd.isna(shelf_with_positions):
        return "", ""
    matches = re.findall(r'([^,]+?)\s*\(#(\d+)\)', str(shelf_with_positions))
    sorted_shelves = [name.strip() for name, _ in sorted(matches, key=lambda x: int(x[1]))]

    book_type = ""
    filtered = []
    for s in sorted_shelves:
        if s.lower() == "fiction":
            book_type = "Fiction"
        elif s.lower() == "non-fiction":
            book_type = "Non-Fiction"
        else:
            filtered.append(s)

    return ", ".join(filtered), book_type

out = pd.DataFrame()

# Title and subtitle
titles           = df["Title"].apply(split_title)
out["Title"]     = titles.apply(lambda x: x[0])
out["Sub-Title"] = titles.apply(lambda x: x[1])

# Series
series                      = df["Title"].apply(parse_series)
out["Series Title Manual"]  = series.apply(lambda x: x[0])
out["Series Position"]      = series.apply(lambda x: x[1])

# Author
out["Author (Manual)"] = df["Author"].apply(
    lambda x: re.sub(r" {2,}", " ", str(x).strip()) if not pd.isna(x) else ""
)

# Contributors vs Narrator
def get_contributors(row):
    if pd.isna(row["Additional Authors"]):
        return ""
    if str(row["Binding"]).strip().lower() == "audiobook":
        return ""
    return str(row["Additional Authors"]).strip()

def get_narrator(row):
    if str(row["Binding"]).strip().lower() == "audiobook" and not pd.isna(row["Additional Authors"]):
        return str(row["Additional Authors"]).strip()
    return ""

out["Contributors (Manual)"]   = df.apply(get_contributors, axis=1)
out["Audio Narrator (Manual)"] = df.apply(get_narrator, axis=1)

# ISBN - prefer ISBN13, fall back to ISBN
def get_isbn(row):
    isbn13 = clean_isbn(row["ISBN13"])
    if isbn13:
        return isbn13
    return clean_isbn(row["ISBN"])

out["ISBN"] = df.apply(get_isbn, axis=1)

# Rating
out["Rating Number"] = df["My Rating"].apply(
    lambda x: "" if pd.isna(x) or x == 0 else str(x)
)

# Publisher
out["Publisher"] = df["Publisher"].fillna("")

# Method
def map_binding(value):
    if pd.isna(value):
        return ""
    v = str(value).strip().lower()
    if v == "audiobook":    return "Audio"
    if v in ("hardcover", "hardback"): return "Hardback"
    if v == "paperback":    return "Paperback"
    if v in ("ebook", "kindle edition"): return "E-Book"
    return str(value).strip()

out["Method"] = df["Binding"].apply(map_binding)

# Pages vs Hours (Audio)
def get_pages(row):
    if str(row["Binding"]).strip().lower() == "audiobook":
        return ""
    return "" if pd.isna(row["Number of Pages"]) else str(int(row["Number of Pages"]))

def get_hours(row):
    if str(row["Binding"]).strip().lower() == "audiobook" and not pd.isna(row["Number of Pages"]):
        return str(row["Number of Pages"])
    return ""

out["Pages"]         = df.apply(get_pages, axis=1)
out["Hours (Audio)"] = df.apply(get_hours, axis=1)

# Publishing date
def get_pub_date(row):
    year = row["Original Publication Year"]
    if pd.isna(year) or str(year).strip() == "":
        year = row["Year Published"]
    if pd.isna(year) or str(year).strip() == "":
        return ""
    return f"01/01/{int(year)}"

out["Publishing Date"] = df.apply(get_pub_date, axis=1)

# Dates
out["Date Finished"]         = df["Date Read"].apply(parse_date)
out["Date Added to Library"] = df["Date Added"].apply(parse_date)

# Status
out["Status"] = df["Exclusive Shelf"].apply(shelf_to_status)

# Shelves → Tags and Type
shelf_results        = df["Bookshelves with positions"].apply(parse_shelves)
out["Tags (Manual)"] = shelf_results.apply(lambda x: x[0])
out["Type"]          = shelf_results.apply(lambda x: x[1])

# Review
out["One Sentence Review"] = df["My Review"].fillna("")

# Owned
out["Own"] = df["Owned Copies"].apply(
    lambda x: "Yes" if not pd.isna(x) and int(x) > 0 else "No"
)

out.to_csv("library_merge_file.csv", index=False, encoding="utf-8-sig")
print(f"Done! {len(out)} books written to library_merge_file.csv")