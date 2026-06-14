import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import goodreads
import storygraph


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

    try:
        if source_var.get() == "goodreads":
            out = goodreads.convert(path)
        else:
            out = storygraph.convert(path)

        output_path = os.path.join(os.path.dirname(path), "library_merge_file.csv")
        out.to_csv(output_path, index=False, encoding="utf-8-sig")
        messagebox.showinfo("Done", f"{len(out)} books written to:\n{output_path}")
    except Exception as exc:
        messagebox.showerror("Conversion error", str(exc))


root = tk.Tk()
root.title("Book Export → Notion")
root.resizable(False, False)

frame = ttk.Frame(root, padding=16)
frame.grid(sticky="nsew")

ttk.Label(frame, text="Source:").grid(row=0, column=0, sticky="w")
source_var = tk.StringVar(value="goodreads")
ttk.Radiobutton(frame, text="Goodreads", variable=source_var, value="goodreads").grid(
    row=0, column=1, sticky="w"
)
ttk.Radiobutton(frame, text="StoryGraph", variable=source_var, value="storygraph").grid(
    row=0, column=2, sticky="w", padx=(8, 0)
)

ttk.Label(frame, text="Export file:").grid(row=1, column=0, sticky="w", pady=(10, 0))
path_var = tk.StringVar()
ttk.Entry(frame, textvariable=path_var, width=52).grid(
    row=1, column=1, columnspan=2, sticky="ew", pady=(10, 0)
)
ttk.Button(frame, text="Browse…", command=_browse).grid(
    row=1, column=3, padx=(6, 0), pady=(10, 0)
)

ttk.Button(frame, text="Convert", command=_convert).grid(
    row=2, column=0, columnspan=4, pady=(14, 0)
)

root.mainloop()
