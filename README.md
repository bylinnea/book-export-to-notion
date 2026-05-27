# book-export-to-notion

Convert your Goodreads (and soon StoryGraph and Fable) reading history into a CSV that merges directly into your Notion book library template.

## Notion Template

This script is designed to work with the **[Library Template](#)** soon available on the Notion template gallery. *(Link coming soon)*

## What it does

- Maps as many fields as possible from your export to the Notion template
- Splits titles into **Title** and **Sub-Title** on `:`
- Detects **series notation** like `(Series Name #2)` and extracts series name and position
- Handles **audiobooks** separately — narrators go to Audio Narrator, page count goes to Hours
- Maps your personal shelves to **Tags**
- Detects `fiction` / `non-fiction` shelves and maps them to the **Type** field
- Relation fields (Author, Contributors, Tags etc.) are imported as manual text fields so your data is there even if the relations need to be linked manually afterwards

## Supported sources

| Source | Status |
|---|---|
| Goodreads | ✅ Supported |
| StoryGraph | 🚧 Coming soon |
| Fable | 🚧 Coming soon |

## Requirements

- Python 3.8+
- pandas

Install dependencies:

```
pip install pandas
```

## Usage

1. Export your library from Goodreads: **My Books → Import/Export → Export Library**
2. Place the exported CSV in the same folder as `converter.py` and make sure it has the default name `goodreads_library_export.csv`
3. Run the script:

```
py converter.py
```

4. A file called `library_merge_file.csv` will be created in the same folder
5. In Notion, open your Bookshelf database, click **···** → **Merge with CSV** and select the file

## Notes

- Fields that are relations in the Notion template (like Author and Tags) are imported with a `(Manual)` suffix so the data is preserved. You can link them to the proper relations manually afterwards.
- The script will not overwrite existing data in Notion as merging matches on Title.
