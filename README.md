# book-export-to-notion

Convert your Goodreads or StoryGraph reading history into a CSV that merges directly into your Notion book library template.

## Notion Template

This tool is designed to work with the **[Library Template](#)** soon available on the Notion template gallery. *(Link coming soon)*

## Supported sources

| Source | Status |
|---|---|
| Goodreads | ✅ Supported |
| StoryGraph | ✅ Supported |
| Fable | 🚧 Coming soon |

## What it does

- Maps as many fields as possible from your export to the Notion template
- Splits titles into **Title** and **Sub-Title** on `:`
- Detects **series notation** like `(Series Name #2)` and extracts series name and position (Goodreads only)
- Handles audiobooks separately — narrators go to **Audio Narrator**, page count goes to **Hours (Audio)**
- Parses StoryGraph contributor roles — narrators split out, editors skipped, others go to **Contributors**
- Maps reading date ranges to **Starting Date** and **Date Finished** (StoryGraph only)
- Maps shelves/tags to **Tags**, detects `fiction`/`non-fiction` for the **Type** field (Goodreads only)
- Relation fields (Author, Contributors, Tags etc.) are output with a `(Manual)` suffix so your data is preserved even before relations are linked
- Maps statuses to the template's options: TBR, In progress, Paused, Finished and DNF
- Cleans StoryGraph moods, pace and content warnings so they match the template's options
- Writes dates as `YYYY-MM-DD` so Notion never mixes up day and month
- Adds **Year** and **Month** columns (for example `2026` and `2026 · 12 December`) from the finish date so books can link to the timeline

## Requirements

- Python 3.8+
- pandas

```
pip install pandas
```

## Usage

1. Export your library:
   - **Goodreads:** My Books → Import/Export → Export Library
   - **StoryGraph:** Profile → Import/Export → Export your data
2. Run the app:

```
python main.py
```

3. Select your source (Goodreads or StoryGraph), pick your export CSV, and click **Convert**
4. `library_merge_file.csv` is saved in the same folder as your export file
5. In Notion, open your Bookshelf database → **···** → **Merge with CSV** and select the file

## Notes

- Relation fields (Author, Tags, etc.) are imported with a `(Manual)` suffix. You can link them to the proper relations manually afterwards.
- Merging in Notion matches on Title, so existing entries won't be duplicated.
- StoryGraph exports don't include page counts, publication dates, or series info — those fields will be empty.
