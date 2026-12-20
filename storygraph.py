import pandas as pd
import re

from helpers import clean_names, link_people, clean_isbn, parse_date, smart_title, title_list, year_of, month_page


_STATUS_MAP = {
    "read": "Finished",
    "currently-reading": "In progress",
    "paused": "Paused",
    "to-read": "TBR",
    "did-not-finish": "DNF",
}

_FORMAT_MAP = {
    "audio": "Audio",
    "audiobook": "Audio",
    "digital": "E-Book",
    "ebook": "E-Book",
    "hardcover": "Hardcover",
    "hardback": "Hardcover",
    "paperback": "Paperback",
    "physical": "Paperback",
}


def _split_title(title):
    if pd.isna(title):
        return "", ""
    parts = str(title).split(":", 1)
    return parts[0].strip(), parts[1].strip() if len(parts) > 1 else ""


def _parse_dates(value):
    """Returns (starting_date, date_finished) from the first date range in Dates Read.
    Single dates (legacy entries without a start) are treated as finish date only.
    Format: YYYY/MM/DD or YYYY/MM/DD-YYYY/MM/DD; multiple reads comma-separated."""
    if pd.isna(value) or str(value).strip() == "":
        return "", ""

    first_range = str(value).split(",")[0].strip()
    parts = re.split(r'(?<=\d)-(?=\d)', first_range, maxsplit=1)

    if len(parts) == 2:
        start = parts[0].strip().replace("/", "-")
        end = parts[1].strip().replace("/", "-")
        return parse_date(start), parse_date(end)
    else:
        end = parts[0].strip().replace("/", "-")
        return "", parse_date(end)


def _parse_contributors(value):
    """Returns (narrators_str, other_contributors_str).
    Entries tagged (Narrator) → Audio Narrator (Manual).
    Entries tagged (Editor) → skipped.
    All others (no tag, Translator, Illustrator, etc.) → Contributors (Manual).
    """
    if pd.isna(value) or str(value).strip() == "":
        return "", ""

    narrators = []
    others = []

    for entry in str(value).split(","):
        entry = entry.strip()
        if not entry:
            continue
        role_match = re.search(r'\(([^)]+)\)\s*$', entry)
        if role_match:
            role = role_match.group(1).strip().lower()
            name = entry[:role_match.start()].strip()
            if not name:
                continue
            if "narrator" in role:
                narrators.append(name)
            elif "editor" in role:
                pass
            else:
                others.append(name)
        else:
            others.append(entry)

    return ", ".join(narrators), ", ".join(others)


def _parse_content_warnings(value):
    if pd.isna(value) or str(value).strip() == "":
        return ""
    names = []
    for group in re.split(r"[;\n]", str(value)):
        group = re.sub(r"^\s*(graphic|moderate|minor)\s*:", "", group.strip(), flags=re.IGNORECASE)
        for item in group.split(","):
            item = re.sub(r"\s*\([^)]*\)\s*$", "", item).strip()
            if item:
                names.append(smart_title(item))
    return ", ".join(dict.fromkeys(names))


def convert(input_path):
    df = pd.read_csv(input_path)
    out = pd.DataFrame()

    titles = df["Title"].apply(_split_title)
    out["Title"] = titles.apply(lambda x: x[0])
    out["Sub-Title"] = titles.apply(lambda x: x[1])

    out["Series Title (Manual)"] = ""
    out["Series Position"] = ""

    out["Author (Manual)"] = df["Authors"].apply(clean_names)

    contrib_results = df["Contributors"].apply(_parse_contributors)
    out["Audio Narrator (Manual)"] = contrib_results.apply(lambda x: clean_names(x[0]))
    out["Contributors (Manual)"] = contrib_results.apply(lambda x: clean_names(x[1]))

    out["ISBN"] = df["ISBN/UID"].apply(clean_isbn)

    def clean_rating(x):
        if pd.isna(x):
            return ""
        try:
            v = float(x)
            if v == 0:
                return ""
            return str(int(v)) if v == int(v) else str(v)
        except Exception:
            return ""

    out["Rating Number"] = df["Star Rating"].apply(clean_rating)

    out["Publisher"] = ""

    out["Method"] = df["Format"].apply(
        lambda x: _FORMAT_MAP.get(str(x).strip().lower(), str(x).strip()) if not pd.isna(x) else ""
    )

    out["Pages"] = ""
    out["Hours (Audio)"] = ""

    out["Publishing Date"] = ""

    date_results = df["Dates Read"].apply(_parse_dates)
    out["Starting Date"] = date_results.apply(lambda x: x[0])
    out["Date Finished"] = date_results.apply(lambda x: x[1])
    out["Date Added to Library"] = df["Date Added"].apply(
        lambda x: parse_date(str(x).replace("/", "-")) if not pd.isna(x) else ""
    )
    out["Year"] = out["Date Finished"].apply(year_of)
    out["Month"] = out["Date Finished"].apply(month_page)

    out["Status"] = df["Read Status"].apply(
        lambda x: _STATUS_MAP.get(str(x).strip().lower(), str(x).strip()) if not pd.isna(x) and str(x).strip() else "TBR"
    )

    out["Tags (Manual)"] = df["Tags"].fillna("")
    out["Type"] = ""

    out["Moods"] = df["Moods"].apply(title_list)
    out["Pace"] = df["Pace"].apply(title_list)
    out["Content Warnings"] = df["Content Warnings"].apply(_parse_content_warnings)

    out["One Sentence Review"] = df["Review"].fillna("")

    out["Own"] = df["Owned?"].apply(
        lambda x: "Yes" if not pd.isna(x) and str(x).strip().lower() == "yes" else "No"
    )

    out.insert(2, "Author", out["Author (Manual)"])
    out.insert(3, "Audio Narrator", out["Audio Narrator (Manual)"])
    out.insert(4, "Contributors", out["Contributors (Manual)"])

    return link_people(out)
