import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import goodreads
import storygraph

PAD = 20
ACCENT = "#4A90D9"


def _browse():
    path = filedialog.askopenfilename(
        title="Select export CSV",
        filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
    )
    if path:
        path_var.set(path)


def _convert():
    path = path_var.get().strip()
    if not path:
        messagebox.showerror("No file selected", "Please select an export CSV file.")
        return
    if not os.path.isfile(path):
        messagebox.showerror("File not found", f"Cannot find:\n{path}")
        return

    status_var.set("Converting…")
    root.update_idletasks()

    try:
        if source_var.get() == "goodreads":
            out = goodreads.convert(path)
        else:
            out = storygraph.convert(path)

        output_path = os.path.join(os.path.dirname(path), "library_merge_file.csv")
        out.to_csv(output_path, index=False, encoding="utf-8-sig")
        status_var.set(f"✓  {len(out)} books written to {os.path.basename(output_path)}")
    except Exception as exc:
        status_var.set("")
        messagebox.showerror("Conversion error", str(exc))


root = tk.Tk()
root.title("Book Export → Notion")
root.resizable(False, False)

style = ttk.Style(root)
style.configure("Header.TLabel", font=("Segoe UI", 14, "bold"))
style.configure("Sub.TLabel", font=("Segoe UI", 9), foreground="#666666")
style.configure("Status.TLabel", font=("Segoe UI", 9), foreground="#2a7a2a")
style.configure("Convert.TButton", font=("Segoe UI", 10, "bold"), padding=(0, 6))

outer = ttk.Frame(root, padding=(PAD, PAD, PAD, PAD))
outer.grid(sticky="nsew")

# Header
ttk.Label(outer, text="Book Export → Notion", style="Header.TLabel").grid(
    row=0, column=0, columnspan=4, sticky="w"
)
ttk.Label(outer, text="Convert a Goodreads or StoryGraph export to a Notion-ready CSV.",
          style="Sub.TLabel").grid(row=1, column=0, columnspan=4, sticky="w", pady=(2, 0))

ttk.Separator(outer, orient="horizontal").grid(
    row=2, column=0, columnspan=4, sticky="ew", pady=(12, 14)
)

# Source
ttk.Label(outer, text="Source").grid(row=3, column=0, sticky="w")
source_var = tk.StringVar(value="goodreads")
ttk.Radiobutton(outer, text="Goodreads", variable=source_var, value="goodreads").grid(
    row=3, column=1, sticky="w", padx=(8, 0)
)
ttk.Radiobutton(outer, text="StoryGraph", variable=source_var, value="storygraph").grid(
    row=3, column=2, sticky="w", padx=(8, 0)
)

# File picker
ttk.Label(outer, text="Export file").grid(row=4, column=0, sticky="w", pady=(12, 0))
path_var = tk.StringVar()
ttk.Entry(outer, textvariable=path_var, width=50).grid(
    row=4, column=1, columnspan=2, sticky="ew", padx=(8, 0), pady=(12, 0)
)
ttk.Button(outer, text="Browse…", command=_browse).grid(
    row=4, column=3, padx=(6, 0), pady=(12, 0)
)

# Convert button
ttk.Button(outer, text="Convert", command=_convert, style="Convert.TButton").grid(
    row=5, column=0, columnspan=4, sticky="ew", pady=(16, 0)
)

# Status line
status_var = tk.StringVar()
ttk.Label(outer, textvariable=status_var, style="Status.TLabel").grid(
    row=6, column=0, columnspan=4, sticky="w", pady=(8, 0)
)

root.mainloop()
