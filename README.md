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
- Handles audiobooks separately. Narrators go to **Audio Narrator**, page count goes to **Hours (Audio)**
- Parses StoryGraph contributor roles. Narrators split out, editors skipped, others go to **Contributors**
- Maps reading date ranges to **Starting Date** and **Date Finished** (StoryGraph only)
- Maps shelves/tags to **Tags**, detects `fiction`/`non-fiction` for the **Type** field (Goodreads only)
- Fills the Author, Contributors, Audio Narrator and Series Title relations by name, so Notion links existing pages and creates new ones on merge. The same values are also kept in `(Manual)` text columns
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

- Tags are imported as text in `Tags (Manual)` so you can sort them into Genre, Sub-Genre and Topic yourself.
- Year and Month link by name too. Years and months that do not exist yet are created during the merge.
- Merging in Notion matches on Title, so existing entries won't be duplicated.
- StoryGraph exports don't include page counts, publication dates, or series info, those fields will be empty.
