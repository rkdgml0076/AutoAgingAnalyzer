from ui.app import LogAnalyzerApp

app = LogAnalyzerApp()
app.geometry("1100x720")
app.update_idletasks()
app.update()


def text_of(child) -> str:
    kind = child.winfo_class()
    if kind not in ("TCheckbutton", "TLabel", "TButton", "TEntry"):
        return ""
    try:
        return str(child.cget("text"))
    except Exception:
        return ""


def dump(widget, indent: int = 0) -> None:
    for child in widget.winfo_children():
        if child.winfo_manager():
            print(
                " " * indent
                + f"{child.winfo_class():12} {child.winfo_x():4},{child.winfo_y():4} "
                + f"{child.winfo_width():4}x{child.winfo_height():<3} {text_of(child)}"
            )
        dump(child, indent + 2)


dump(app)
print("--- frames ---")
for child in app.winfo_children():
    if child.winfo_class() == "TFrame":
        print(
            "FRAME",
            child.winfo_x(),
            child.winfo_y(),
            child.winfo_width(),
            child.winfo_height(),
            "req",
            child.winfo_reqwidth(),
            child.winfo_reqheight(),
        )
app.destroy()
