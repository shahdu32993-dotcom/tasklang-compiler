import tkinter as tk
from my_compiler import run_pipeline


# =========================================
# HELPERS
# =========================================

def set_box(box, text):
    box.config(state="normal")
    box.delete("1.0", tk.END)
    box.insert(tk.END, text)
    box.config(state="disabled")


def make_panel(parent, title, color, col):
    frame = tk.Frame(parent, bg="#111827")
    frame.grid(row=0, column=col, sticky="nsew", padx=6, pady=6)

    parent.columnconfigure(col, weight=1)
    parent.rowconfigure(0, weight=1)

    # Panel Title
    tk.Label(
        frame,
        text=title,
        font=("Consolas", 10, "bold"),
        bg="#111827",
        fg="#e5e7eb"
    ).pack(anchor="w", padx=6, pady=(6, 3))

    # Text Area
    box = tk.Text(
        frame,
        font=("Consolas", 10),
        bg="#161625",
        fg=color,
        insertbackground=color,
        relief="flat",
        bd=0,
        highlightthickness=1,
        highlightbackground="#2a2a40",
        state="disabled",
        padx=10,
        pady=10
    )

    box.pack(fill="both", expand=True)

    return box


# =========================================
# RUN BUTTON ACTION
# =========================================

def on_run():
    code = code_input.get("1.0", tk.END)

    results = run_pipeline(code)

    set_box(scanner_box, results["scanner"])
    set_box(parser_box, results["parser"])
    set_box(semantic_box, results["semantic"])

    combined = "── Generated Python Code ──────────────────\n"
    combined += results["codegen"]

    combined += "\n\n── Execution Output ───────────────────────\n"
    combined += results["execution"]

    set_box(output_box, combined)


# =========================================
# GUI
# =========================================

root = tk.Tk()

root.title("TaskLang Compiler")

root.geometry("1500x850")

root.configure(bg="#111827")

root.resizable(True, True)


# =========================================
# HEADER
# =========================================

header = tk.Frame(root, bg="#111827")

header.pack(fill="x", padx=20, pady=(14, 0))


tk.Label(
    header,
    text="TASKLANG",
    font=("Consolas", 28, "bold"),
    bg="#111827",
    fg="#00ffe0"
).pack(side="left")


tk.Label(
    header,
    text="  compiler",
    font=("Consolas", 14),
    bg="#111827",
    fg="#6b7280"
).pack(side="left", pady=(8, 0))


tk.Frame(
    root,
    bg="#00ffe0",
    height=1
).pack(fill="x", padx=20, pady=(6, 0))


# =========================================
# SOURCE CODE LABEL
# =========================================

tk.Label(
    root,
    text="SOURCE CODE",
    font=("Consolas", 10, "bold"),
    bg="#111827",
    fg="#89b4fa"
).pack(anchor="w", padx=20, pady=(12, 4))


# =========================================
# CODE INPUT
# =========================================

code_input = tk.Text(
    root,
    height=9,
    font=("Consolas", 12),
    bg="#161625",
    fg="#e0e0ff",
    insertbackground="#00ffe0",
    selectbackground="#2a2a4a",
    relief="flat",
    bd=0,
    highlightthickness=1,
    highlightbackground="#2a2a40",
    padx=12,
    pady=12
)

code_input.pack(fill="x", padx=20)

code_input.insert(
    tk.END,
    'x = 15 ;\n'
    'y=10;\n'
    '  show_task(x+y) ;\n'
)


# =========================================
# RUN BUTTON
# =========================================

run_btn = tk.Button(
    root,
    text="▶ RUN",
    font=("Consolas", 12, "bold"),
    bg="#00d9c0",
    fg="#111827",
    activebackground="#00bfa6",
    activeforeground="#111827",
    relief="flat",
    bd=0,
    pady=9,
    cursor="hand2",
    command=on_run
)

run_btn.pack(fill="x", padx=20, pady=(10, 0))


# Hover Effect
def on_enter(e):
    run_btn["bg"] = "#00bfa6"


def on_leave(e):
    run_btn["bg"] = "#00d9c0"


run_btn.bind("<Enter>", on_enter)
run_btn.bind("<Leave>", on_leave)


# =========================================
# DIVIDER
# =========================================

tk.Frame(
    root,
    bg="#222233",
    height=1
).pack(fill="x", padx=20, pady=(12, 0))


# =========================================
# PANELS
# =========================================

panels_frame = tk.Frame(root, bg="#111827")

panels_frame.pack(
    fill="both",
    expand=True,
    padx=16,
    pady=(8, 12)
)


scanner_box = make_panel(
    panels_frame,
    "SCANNER OUTPUT",
    "#ff79c6",
    0
)

parser_box = make_panel(
    panels_frame,
    "PARSER OUTPUT",
    "#89dceb",
    1
)

semantic_box = make_panel(
    panels_frame,
    "SEMANTIC OUTPUT",
    "#ffb86c",
    2
)

output_box = make_panel(
    panels_frame,
    "CODE GEN + EXECUTION",
    "#a6e3a1",
    3
)


# =========================================
# START GUI
# =========================================

root.mainloop()