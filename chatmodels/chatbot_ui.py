import os
import threading
import time
import math
from dotenv import load_dotenv
load_dotenv()

import tkinter as tk
from tkinter import font as tkfont
from langchain_mistralai import ChatMistralAI
from langchain_core.messages import SystemMessage, AIMessage, HumanMessage

# ── Model ─────────────────────────────────────────────────────────────────────
model = ChatMistralAI(model="mistral-small-2506", temperature=0.5)
messages = [SystemMessage(content="You are a logical AI")]

# ── Palette ───────────────────────────────────────────────────────────────────
C = {
    "bg":        "#0d0d1a",
    "panel":     "#11111f",
    "surface":   "#16162a",
    "border":    "#1e1e35",
    "violet":    "#7c3aed",
    "violet_lo": "#2d1b69",
    "violet_hi": "#a78bfa",
    "teal":      "#2dd4bf",
    "text":      "#e2e8f0",
    "muted":     "#64748b",
    "dim":       "#334155",
    "user_bg":   "#1a1040",
    "bot_bg":    "#0f1a2e",
    "error":     "#ef4444",
    "white":     "#ffffff",
}

FONT_UI   = ("Segoe UI",    11)
FONT_BOLD = ("Segoe UI",    11, "bold")
FONT_SM   = ("Segoe UI",     9)
FONT_MSG  = ("Segoe UI",    11)
FONT_TITLE= ("Segoe UI",    16, "bold")
FONT_MONO = ("Consolas",    10)

# ── Root window ───────────────────────────────────────────────────────────────
root = tk.Tk()
root.title("ψ  Neural")
root.geometry("920x640")
root.configure(bg=C["bg"])
root.resizable(True, True)

try:
    root.iconbitmap("")
except Exception:
    pass

# ── Layout: left sidebar + right main ────────────────────────────────────────
sidebar = tk.Frame(root, bg=C["panel"], width=210)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

main = tk.Frame(root, bg=C["bg"])
main.pack(side="left", fill="both", expand=True)

# ── Sidebar: logo ─────────────────────────────────────────────────────────────
logo_frame = tk.Frame(sidebar, bg=C["panel"], pady=22)
logo_frame.pack(fill="x")

logo_canvas = tk.Canvas(logo_frame, width=44, height=44,
                         bg=C["panel"], highlightthickness=0)
logo_canvas.pack(pady=(0, 6))

def draw_logo(c):
    c.delete("all")
    c.create_oval(2, 2, 42, 42, fill=C["violet_lo"], outline=C["violet"], width=1.5)
    c.create_text(22, 22, text="ψ", fill=C["violet_hi"],
                  font=("Segoe UI", 18, "bold"))

draw_logo(logo_canvas)

tk.Label(sidebar, text="Neural", bg=C["panel"], fg=C["text"],
         font=("Segoe UI", 13, "bold")).pack()
tk.Label(sidebar, text="logical · precise · fast", bg=C["panel"],
         fg=C["muted"], font=FONT_SM).pack(pady=(2, 0))

tk.Frame(sidebar, bg=C["border"], height=1).pack(fill="x", pady=16, padx=14)

# ── Sidebar: conversation list ────────────────────────────────────────────────
tk.Label(sidebar, text="HISTORY", bg=C["panel"], fg=C["dim"],
         font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=16, pady=(0, 6))

history_frame = tk.Frame(sidebar, bg=C["panel"])
history_frame.pack(fill="both", expand=True, padx=8)

history_items = []

def add_history_item(text):
    short = text[:26] + "…" if len(text) > 26 else text
    item = tk.Label(history_frame, text=f"  {short}", bg=C["panel"],
                    fg=C["muted"], font=FONT_SM, anchor="w",
                    wraplength=180, justify="left", cursor="hand2",
                    pady=5, padx=4)
    item.pack(fill="x", pady=1)
    item.bind("<Enter>", lambda e: item.config(bg=C["surface"], fg=C["text"]))
    item.bind("<Leave>", lambda e: item.config(bg=C["panel"], fg=C["muted"]))
    history_items.append(item)

# ── Sidebar: bottom clear button ──────────────────────────────────────────────
tk.Frame(sidebar, bg=C["border"], height=1).pack(fill="x", padx=14, pady=10)

def clear_chat():
    global messages
    messages = [SystemMessage(content="You are a logical AI")]
    chat_display.configure(state="normal")
    chat_display.delete("1.0", tk.END)
    chat_display.configure(state="disabled")
    for w in history_items:
        w.destroy()
    history_items.clear()
    show_welcome()

clear_btn = tk.Button(sidebar, text="✦  New conversation",
                       bg=C["panel"], fg=C["muted"],
                       font=FONT_SM, relief="flat", bd=0,
                       cursor="hand2", pady=8,
                       activebackground=C["surface"],
                       activeforeground=C["text"],
                       command=clear_chat)
clear_btn.pack(fill="x", padx=8, pady=(0, 14))
clear_btn.bind("<Enter>", lambda e: clear_btn.config(fg=C["violet_hi"]))
clear_btn.bind("<Leave>", lambda e: clear_btn.config(fg=C["muted"]))

# ── Vertical divider ──────────────────────────────────────────────────────────
tk.Frame(root, bg=C["border"], width=1).place(x=210, y=0, relheight=1)

# ── Main: chat display ────────────────────────────────────────────────────────
chat_display = tk.Text(
    main,
    wrap=tk.WORD,
    state="disabled",
    bg=C["bg"],
    fg=C["text"],
    font=FONT_MSG,
    relief="flat",
    bd=0,
    padx=30,
    pady=20,
    cursor="arrow",
    spacing1=2,
    spacing3=2,
    insertbackground=C["violet"],
    selectbackground=C["violet_lo"],
)
chat_display.pack(fill="both", expand=True)

sb = tk.Scrollbar(main, command=chat_display.yview,
                   bg=C["bg"], troughcolor=C["bg"],
                   activebackground=C["dim"], relief="flat", bd=0, width=6)
chat_display.configure(yscrollcommand=sb.set)

chat_display.tag_config("you_label",  foreground=C["teal"],     font=("Segoe UI", 9, "bold"))
chat_display.tag_config("ai_label",   foreground=C["violet_hi"],font=("Segoe UI", 9, "bold"))
chat_display.tag_config("user_msg",   foreground=C["white"],     font=FONT_MSG,  lmargin1=0,  lmargin2=0)
chat_display.tag_config("bot_msg",    foreground=C["text"],      font=FONT_MSG,  lmargin1=0,  lmargin2=0)
chat_display.tag_config("thinking",   foreground=C["muted"],     font=("Segoe UI", 10, "italic"))
chat_display.tag_config("spacer",     font=("Segoe UI", 4))
chat_display.tag_config("error_msg",  foreground=C["error"],     font=FONT_SM)
chat_display.tag_config("welcome",    foreground=C["muted"],     font=FONT_SM,   justify="center")
chat_display.tag_config("big",        foreground=C["violet_hi"], font=("Segoe UI", 22, "bold"), justify="center")
chat_display.tag_config("rule",       foreground=C["border"])

def append(text, tag="bot_msg"):
    chat_display.configure(state="normal")
    chat_display.insert(tk.END, text, tag)
    chat_display.configure(state="disabled")
    chat_display.see(tk.END)

def show_welcome():
    append("\n\n", "spacer")
    append("  ψ  \n", "big")
    append("\nAsk anything. Think together.\n", "welcome")
    append("Type 0 and press Enter to quit.\n\n", "welcome")

# ── Animated dots for thinking ────────────────────────────────────────────────
thinking_active = False
thinking_index  = None   # char index where dots start

def start_thinking():
    global thinking_active, thinking_index
    thinking_active = True
    chat_display.configure(state="normal")
    chat_display.insert(tk.END, "\n", "spacer")
    chat_display.insert(tk.END, "AI  ", "ai_label")
    chat_display.insert(tk.END, "·  ·  ·\n", "thinking")
    chat_display.configure(state="disabled")
    chat_display.see(tk.END)

    dot_chars = ["·  ·  ·", "· ·  · ", "·  · · ", "  · · ·"]
    frame = [0]
    def animate():
        if not thinking_active:
            return
        chat_display.configure(state="normal")
        end   = chat_display.index(tk.END)
        start = f"{float(end) - 1.0:.1f} linestart"
        # find and replace the dot pattern
        idx = chat_display.search("·", "1.0", stopindex=tk.END)
        if idx:
            line_s = f"{idx.split('.')[0]}.0"
            line_e = f"{idx.split('.')[0]}.end"
            line_txt = chat_display.get(line_s, line_e)
            if "·" in line_txt:
                chat_display.delete(line_s, line_e)
                chat_display.insert(line_s, dot_chars[frame[0] % len(dot_chars)], "thinking")
        frame[0] += 1
        chat_display.configure(state="disabled")
        if thinking_active:
            root.after(380, animate)
    root.after(380, animate)

def stop_thinking():
    global thinking_active
    thinking_active = False
    chat_display.configure(state="normal")
    idx = chat_display.search("·", "1.0", stopindex=tk.END)
    if idx:
        line_s = f"{idx.split('.')[0]}.0"
        line_e = f"{idx.split('.')[0]}.end+1c"
        # also remove the AI label line above
        prev = int(idx.split('.')[0]) - 1
        chat_display.delete(f"{prev}.0", line_e)
    chat_display.configure(state="disabled")

# ── Message rendering ─────────────────────────────────────────────────────────
def display_user(text):
    append("\n")
    append("YOU  ", "you_label")
    append(text + "\n", "user_msg")

def display_bot(text):
    append("AI   ", "ai_label")
    append(text + "\n\n", "bot_msg")
    append("─" * 52 + "\n", "rule")

# ── Input bar ─────────────────────────────────────────────────────────────────
bar = tk.Frame(main, bg=C["surface"], pady=14)
bar.pack(fill="x", side="bottom")

inner = tk.Frame(bar, bg=C["border"], bd=0)
inner.pack(fill="x", padx=20, pady=(0, 2))

input_box = tk.Text(
    inner,
    height=2,
    font=("Segoe UI", 12),
    bg=C["surface"],
    fg=C["text"],
    insertbackground=C["violet_hi"],
    relief="flat",
    bd=10,
    wrap=tk.WORD,
)
input_box.pack(fill="x", side="left", expand=True)

send_frame = tk.Frame(inner, bg=C["surface"], padx=8, pady=8)
send_frame.pack(side="right")

def make_hex_button(parent):
    c = tk.Canvas(parent, width=40, height=40, bg=C["surface"], highlightthickness=0, cursor="hand2")
    c.pack()
    pts = []
    cx, cy, r = 20, 20, 18
    for i in range(6):
        angle = math.radians(60 * i - 30)
        pts.extend([cx + r * math.cos(angle), cy + r * math.sin(angle)])
    c.create_polygon(pts, fill=C["violet"], outline=C["violet_hi"], width=1, tags="hex")
    c.create_text(20, 20, text="↑", fill=C["white"], font=("Segoe UI", 14, "bold"), tags="arrow")
    c.bind("<Button-1>", lambda e: send_message())
    c.bind("<Enter>", lambda e: c.itemconfig("hex", fill=C["violet_hi"]))
    c.bind("<Leave>", lambda e: c.itemconfig("hex", fill=C["violet"]))
    return c

send_canvas = make_hex_button(send_frame)

hint = tk.Label(bar, text="Enter ↵  send   ·   Shift+Enter  new line   ·   0  quit",
                bg=C["surface"], fg=C["dim"], font=("Segoe UI", 8))
hint.pack(pady=(4, 0))

# ── Send logic ────────────────────────────────────────────────────────────────
busy = [False]

def set_busy(state):
    busy[0] = state
    input_box.configure(state="disabled" if state else "normal")
    send_canvas.itemconfig("hex", fill=C["dim"] if state else C["violet"])

def send_message(event=None):
    if busy[0]:
        return "break"
    text = input_box.get("1.0", tk.END).strip()
    if not text:
        return "break"
    input_box.delete("1.0", tk.END)

    if text == "0":
        display_user("0")
        append("\nGoodbye.\n", "thinking")
        root.after(900, root.destroy)
        return "break"

    add_history_item(text)
    display_user(text)
    messages.append(HumanMessage(content=text))
    set_busy(True)
    start_thinking()

    def worker():
        try:
            resp = model.invoke(messages)
            reply = resp.content
            messages.append(AIMessage(content=reply))
            root.after(0, lambda: finish(reply))
        except Exception as ex:
            root.after(0, lambda: on_error(str(ex)))

    threading.Thread(target=worker, daemon=True).start()
    return "break"

def finish(reply):
    stop_thinking()
    display_bot(reply)
    set_busy(False)
    input_box.focus_set()

def on_error(err):
    stop_thinking()
    append(f"Connection error: {err}\n\n", "error_msg")
    set_busy(False)

input_box.bind("<Return>",       send_message)
input_box.bind("<Shift-Return>", lambda e: None)
input_box.focus_set()

# ── Boot ──────────────────────────────────────────────────────────────────────
show_welcome()
root.mainloop()