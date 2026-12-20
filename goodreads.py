import pandas as pd
import re

from helpers import clean_names, link_people, clean_isbn, parse_date, year_of, month_page


def _shelf_to_status(shelf):
    mapping = {
        "read": "Finished",
        "currently-reading": "In progress",
        "to-read": "TBR",
    }
    return mapping.get(str(shelf).strip().lower(), "TBR")


def _split_title(title):
    if pd.isna(title):
        return "", ""
    clean = re.sub(r'\s*\([^)]*#\d+[^)]*\)\s*$', '', str(title)).strip()
    parts = clean.split(":", 1)
    return parts[0].strip(), parts[1].strip() if len(parts) > 1 else ""


def _parse_series(title):
    if pd.isna(title):
        return "", ""
    match = re.search(r'\(([^)]*#(\d+)[^)]*)\)\s*$', str(title))
    if not match:
        return "", ""
    full = match.group(1)
    position = match.group(2)
    series_name = full[:full.index("#")].strip().rstrip(",").strip()
    return series_name, position


def _parse_shelves(shelf_with_positions):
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


def _map_binding(value):
    if pd.isna(value):
        return ""
    v = str(value).strip().lower()
    if v in ("unknown binding", ""):
        return ""
    if v in ("audiobook", "audible audio", "audio cd", "mp3 cd"):
        return "Audio"
    if v in ("hardcover", "hardback", "leather bound", "library binding"):
        return "Hardcover"
    if "paperback" in v:
        return "Paperback"
    if v in ("ebook", "kindle edition", "nook"):
        return "E-Book"
    return str(value).strip()


def convert(input_path):
    df = pd.read_csv(input_path)
    out = pd.DataFrame()

    titles = df["Title"].apply(_split_title)
    out["Title"] = titles.apply(lambda x: x[0])
    out["Sub-Title"] = titles.apply(lambda x: x[1])

    series = df["Title"].apply(_parse_series)
    out["Series Title (Manual)"] = series.apply(lambda x: x[0])
    out["Series Position"] = series.apply(lambda x: x[1])

    out["Author (Manual)"] = df["Author"].apply(clean_names)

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

    out["Contributors (Manual)"] = df.apply(get_contributors, axis=1).apply(clean_names)
    out["Audio Narrator (Manual)"] = df.apply(get_narrator, axis=1).apply(clean_names)

    def get_isbn(row):
        isbn13 = clean_isbn(row["ISBN13"])
        return isbn13 if isbn13 else clean_isbn(row["ISBN"])

    out["ISBN"] = df.apply(get_isbn, axis=1)

    out["Rating Number"] = df["My Rating"].apply(
        lambda x: "" if pd.isna(x) or x == 0 else str(int(x))
    )

    out["Publisher"] = df["Publisher"].fillna("")

    out["Method"] = df["Binding"].apply(_map_binding)

    def get_pages(row):
        if str(row["Binding"]).strip().lower() == "audiobook":
            return ""
        return "" if pd.isna(row["Number of Pages"]) else str(int(row["Number of Pages"]))

    def get_hours(row):
        if str(row["Binding"]).strip().lower() == "audiobook" and not pd.isna(row["Number of Pages"]):
            return str(row["Number of Pages"])
        return ""

    out["Pages"] = df.apply(get_pages, axis=1)
    out["Hours (Audio)"] = df.apply(get_hours, axis=1)

    def get_pub_date(row):
        year = row["Original Publication Year"]
        if pd.isna(year) or str(year).strip() == "":
            year = row["Year Published"]
        if pd.isna(year) or str(year).strip() == "":
            return ""
        return f"{int(year)}-01-01"

    out["Publishing Date"] = df.apply(get_pub_date, axis=1)

    out["Date Finished"] = df["Date Read"].apply(parse_date)
    out["Starting Date"] = ""
    out["Date Added to Library"] = df["Date Added"].apply(parse_date)
    out["Year"] = out["Date Finished"].apply(year_of)
    out["Month"] = out["Date Finished"].apply(month_page)

    out["Status"] = df["Exclusive Shelf"].apply(_shelf_to_status)

    shelf_results = df["Bookshelves with positions"].apply(_parse_shelves)
    out["Tags (Manual)"] = shelf_results.apply(lambda x: x[0])
    out["Type"] = shelf_results.apply(lambda x: x[1])

    out["One Sentence Review"] = df["My Review"].fillna("")

    out["Own"] = df["Owned Copies"].apply(
        lambda x: "Yes" if not pd.isna(x) and int(x) > 0 else "No"
    )

    out.insert(2, "Author", out["Author (Manual)"])
    out.insert(3, "Contributors", out["Contributors (Manual)"])
    out.insert(4, "Audio Narrator", out["Audio Narrator (Manual)"])
    out.insert(5, "Series Title", out["Series Title (Manual)"])

    return link_people(out)
