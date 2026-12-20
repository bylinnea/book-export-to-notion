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
        return pd.to_datetime(str(value)).strftime("%Y-%m-%d")
    except Exception:
        return ""


_SMALL_WORDS = {"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to", "vs", "with"}

_MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July",
                "August", "September", "October", "November", "December"]


def smart_title(text):
    words = str(text).strip().split()
    out = []
    for i, w in enumerate(words):
        if i > 0 and w.lower() in _SMALL_WORDS:
            out.append(w.lower())
        else:
            out.append(w[:1].upper() + w[1:])
    return " ".join(out)


def title_list(value):
    if pd.isna(value) or str(value).strip() == "":
        return ""
    items = [smart_title(v) for v in str(value).split(",") if v.strip()]
    return ", ".join(dict.fromkeys(items))


def year_of(iso_date):
    return iso_date[:4] if iso_date else ""


def month_page(iso_date):
    if not iso_date:
        return ""
    y, m = iso_date[:4], int(iso_date[5:7])
    return f"{y} · {m:02d} {_MONTH_NAMES[m - 1]}"


def clean_names(value):
    if pd.isna(value) or str(value).strip() == "":
        return ""
    names = [re.sub(r"\s+", " ", n).strip() for n in str(value).split(",")]
    return ", ".join(dict.fromkeys(n for n in names if n))


def link_people(out):
    authors = {n.strip() for v in out["Author"] for n in str(v).split(",") if n.strip()}
    keep = lambda v: ", ".join(n.strip() for n in str(v).split(",") if n.strip() and n.strip() not in authors)
    out["Contributors"] = out["Contributors (Manual)"].apply(keep)
    out["Audio Narrator"] = out["Audio Narrator (Manual)"].apply(keep)
    return out
