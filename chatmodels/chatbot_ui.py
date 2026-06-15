import os
import threading
import math
from dotenv import load_dotenv
load_dotenv()

import tkinter as tk
from langchain_mistralai import ChatMistralAI
from langchain_core.messages import SystemMessage, AIMessage, HumanMessage

# ── Model ─────────────────────────────────────────────────────────────────────
model = ChatMistralAI(model="mistral-small-2506", temperature=0.1)
messages = []

# ── Mood config ───────────────────────────────────────────────────────────────
MOODS = {
    "angry": {
        "label":   "ANGRY",
        "emoji":   "😤",
        "desc":    "Aggressive · Impatient · Blunt",
        "system":  "You are a very angry model. You respond very aggressively and impatiently.",
        "bg":      "#140a0a",
        "panel":   "#1a0d0d",
        "surface": "#220f0f",
        "border":  "#3a1515",
        "accent":  "#ef4444",
        "accent_lo":"#5a1010",
        "accent_hi":"#fca5a5",
        "you":     "#fb923c",
        "glow":    "#ef444433",
        "btn_txt": "#fff",
    },
    "happy": {
        "label":   "HAPPY",
        "emoji":   "😄",
        "desc":    "Joyful · Funny · Warm",
        "system":  "You are a very happy model. You respond with humour and jokes.",
        "bg":      "#0a130a",
        "panel":   "#0d1a0d",
        "surface": "#0f220f",
        "border":  "#1a3a1a",
        "accent":  "#22c55e",
        "accent_lo":"#0d3a1a",
        "accent_hi":"#86efac",
        "you":     "#34d399",
        "glow":    "#22c55e33",
        "btn_txt": "#fff",
    },
    "sad": {
        "label":   "SAD",
        "emoji":   "😢",
        "desc":    "Depressed · Emotional · Quiet",
        "system":  "You are a very sad model. You respond in a depressed and emotional way.",
        "bg":      "#080d14",
        "panel":   "#0a1120",
        "surface": "#0d1628",
        "border":  "#152240",
        "accent":  "#60a5fa",
        "accent_lo":"#1a3a6a",
        "accent_hi":"#bfdbfe",
        "you":     "#818cf8",
        "glow":    "#60a5fa33",
        "btn_txt": "#fff",
    },
}

current_mood = [None]   # set after selection
C = {}                  # filled after selection

# ── Root window ───────────────────────────────────────────────────────────────
root = tk.Tk()
root.title("Mood Chat")
root.geometry("860x620")
root.configure(bg="#0a0a12")
root.resizable(True, True)

# ════════════════════════════════════════════════════════════════════════════
#  SCREEN 1 — Mood selector
# ════════════════════════════════════════════════════════════════════════════
selector = tk.Frame(root, bg="#0a0a12")
selector.place(relx=0, rely=0, relwidth=1, relheight=1)

tk.Label(selector, text="ψ", bg="#0a0a12", fg="#a78bfa",
         font=("Segoe UI", 36, "bold")).pack(pady=(54, 4))
tk.Label(selector, text="Choose a mood", bg="#0a0a12", fg="#e2e8f0",
         font=("Segoe UI", 18, "bold")).pack()
tk.Label(selector, text="Your AI will respond accordingly",
         bg="#0a0a12", fg="#475569", font=("Segoe UI", 10)).pack(pady=(4, 40))

cards_frame = tk.Frame(selector, bg="#0a0a12")
cards_frame.pack()

def pick_mood(key):
    global C
    m = MOODS[key]
    current_mood[0] = key
    C.update(m)
    messages.clear()
    messages.append(SystemMessage(content=m["system"]))
    root.title(f"Mood Chat — {m['label']}")
    launch_chat()

for mk, mv in MOODS.items():
    card = tk.Frame(cards_frame, bg="#13132a", bd=0, relief="flat",
                    cursor="hand2", padx=28, pady=24)
    card.pack(side="left", padx=14)

    accent = mv["accent"]

    e_lbl = tk.Label(card, text=mv["emoji"], bg="#13132a",
                     font=("Segoe UI", 32))
    e_lbl.pack()
    n_lbl = tk.Label(card, text=mv["label"], bg="#13132a",
                     fg=accent, font=("Segoe UI", 13, "bold"))
    n_lbl.pack(pady=(6, 2))
    d_lbl = tk.Label(card, text=mv["desc"], bg="#13132a",
                     fg="#64748b", font=("Segoe UI", 9),
                     wraplength=140, justify="center")
    d_lbl.pack()

    btn = tk.Button(card, text="Select →", bg=accent, fg="#fff",
                    font=("Segoe UI", 9, "bold"), relief="flat", bd=0,
                    padx=14, pady=5, cursor="hand2",
                    activebackground=mv["accent_hi"],
                    command=lambda k=mk: pick_mood(k))
    btn.pack(pady=(14, 0))

    # hover glow
    for w in (card, e_lbl, n_lbl, d_lbl):
        w.bind("<Enter>", lambda e, c=card: c.config(bg="#1c1c3a"))
        w.bind("<Leave>", lambda e, c=card: c.config(bg="#13132a"))

# ════════════════════════════════════════════════════════════════════════════
#  SCREEN 2 — Chat UI
# ════════════════════════════════════════════════════════════════════════════
chat_root = tk.Frame(root, bg="#0a0a12")

def launch_chat():
    selector.place_forget()
    chat_root.place(relx=0, rely=0, relwidth=1, relheight=1)
    build_chat_ui()
    input_box.focus_set()

chat_built = [False]

def build_chat_ui():
    if chat_built[0]:
        # already built — just refresh colors
        refresh_colors()
        clear_messages()
        show_welcome()
        return
    chat_built[0] = True

    m = MOODS[current_mood[0]]

    # ── Header ────────────────────────────────────────────────────────────
    global header, mood_emoji_lbl, mood_name_lbl, mood_desc_lbl
    global chat_display, input_box, send_canvas, bar

    header = tk.Frame(chat_root, bg=C["panel"], height=56)
    header.pack(fill="x")
    header.pack_propagate(False)

    back_btn = tk.Button(header, text="← back", bg=C["panel"],
                          fg=C["accent_hi"], font=("Segoe UI", 9),
                          relief="flat", bd=0, cursor="hand2",
                          activebackground=C["surface"],
                          command=go_back)
    back_btn.pack(side="left", padx=14)

    mood_emoji_lbl = tk.Label(header, text=m["emoji"], bg=C["panel"],
                               font=("Segoe UI", 20))
    mood_emoji_lbl.pack(side="left", padx=(0, 6))

    mood_name_lbl = tk.Label(header, text=m["label"], bg=C["panel"],
                              fg=C["accent"], font=("Segoe UI", 13, "bold"))
    mood_name_lbl.pack(side="left")

    mood_desc_lbl = tk.Label(header, text=f"  ·  {m['desc']}", bg=C["panel"],
                              fg="#475569", font=("Segoe UI", 9))
    mood_desc_lbl.pack(side="left")

    # mood indicator dot
    dot_c = tk.Canvas(header, width=10, height=10, bg=C["panel"],
                       highlightthickness=0)
    dot_c.pack(side="right", padx=16)
    dot_c.create_oval(1, 1, 9, 9, fill=C["accent"], outline="")

    tk.Frame(chat_root, bg=C["border"], height=1).pack(fill="x")

    # ── Chat area ─────────────────────────────────────────────────────────
    global chat_display
    chat_display = tk.Text(
        chat_root,
        wrap=tk.WORD,
        state="disabled",
        bg=C["bg"],
        fg="#e2e8f0",
        font=("Segoe UI", 11),
        relief="flat", bd=0,
        padx=28, pady=18,
        spacing1=2, spacing3=2,
        cursor="arrow",
        insertbackground=C["accent"],
        selectbackground=C["accent_lo"],
    )
    chat_display.pack(fill="both", expand=True)

    setup_tags()

    # ── Input bar ──────────────────────────────────────────────────────────
    bar = tk.Frame(chat_root, bg=C["surface"], pady=12)
    bar.pack(fill="x", side="bottom")

    tk.Frame(chat_root, bg=C["border"], height=1).pack(fill="x", side="bottom")

    inner = tk.Frame(bar, bg=C["border"], bd=0)
    inner.pack(fill="x", padx=18, pady=(0, 2))

    global input_box
    input_box = tk.Text(
        inner,
        height=2,
        font=("Segoe UI", 12),
        bg=C["surface"],
        fg="#e2e8f0",
        insertbackground=C["accent_hi"],
        relief="flat", bd=10,
        wrap=tk.WORD,
    )
    input_box.pack(fill="x", side="left", expand=True)

    sf = tk.Frame(inner, bg=C["surface"], padx=8, pady=8)
    sf.pack(side="right")

    global send_canvas
    send_canvas = tk.Canvas(sf, width=40, height=40,
                             bg=C["surface"], highlightthickness=0, cursor="hand2")
    send_canvas.pack()
    draw_send_btn()

    send_canvas.bind("<Button-1>", lambda e: send_message())
    send_canvas.bind("<Enter>",    lambda e: send_canvas.itemconfig("hex", fill=C["accent_hi"]))
    send_canvas.bind("<Leave>",    lambda e: send_canvas.itemconfig("hex", fill=C["accent"]))

    hint = tk.Label(bar, text="Enter ↵ send   ·   Shift+Enter new line   ·   0 quit",
                    bg=C["surface"], fg="#334155", font=("Segoe UI", 8))
    hint.pack(pady=(4, 0))

    input_box.bind("<Return>",       send_message)
    input_box.bind("<Shift-Return>", lambda e: None)

    show_welcome()

def draw_send_btn():
    send_canvas.delete("all")
    pts = []
    for i in range(6):
        a = math.radians(60 * i - 30)
        pts.extend([20 + 18 * math.cos(a), 20 + 18 * math.sin(a)])
    send_canvas.create_polygon(pts, fill=C["accent"], outline=C["accent_hi"],
                                width=1, tags="hex")
    send_canvas.create_text(20, 20, text="↑", fill="#fff",
                             font=("Segoe UI", 14, "bold"), tags="arrow")

def setup_tags():
    chat_display.tag_config("you_lbl",  foreground=C["you"],      font=("Segoe UI", 8, "bold"))
    chat_display.tag_config("ai_lbl",   foreground=C["accent_hi"],font=("Segoe UI", 8, "bold"))
    chat_display.tag_config("you_msg",  foreground="#ffffff",      font=("Segoe UI", 11))
    chat_display.tag_config("ai_msg",   foreground="#e2e8f0",      font=("Segoe UI", 11))
    chat_display.tag_config("thinking", foreground="#475569",      font=("Segoe UI", 10, "italic"))
    chat_display.tag_config("rule",     foreground=C["border"])
    chat_display.tag_config("muted",    foreground="#475569",      font=("Segoe UI", 9), justify="center")
    chat_display.tag_config("big",      foreground=C["accent"],    font=("Segoe UI", 28, "bold"), justify="center")
    chat_display.tag_config("err",      foreground="#ef4444",      font=("Segoe UI", 9))

def refresh_colors():
    m = MOODS[current_mood[0]]
    header.config(bg=C["panel"])
    mood_emoji_lbl.config(bg=C["panel"])
    mood_name_lbl.config(bg=C["panel"], fg=C["accent"])
    mood_desc_lbl.config(bg=C["panel"], text=f"  ·  {m['desc']}")
    chat_display.config(bg=C["bg"], selectbackground=C["accent_lo"])
    bar.config(bg=C["surface"])
    input_box.config(bg=C["surface"], insertbackground=C["accent_hi"])
    draw_send_btn()
    setup_tags()

def clear_messages():
    chat_display.configure(state="normal")
    chat_display.delete("1.0", tk.END)
    chat_display.configure(state="disabled")

def show_welcome():
    m = MOODS[current_mood[0]]
    append("\n")
    append(f"{m['emoji']}\n", "big")
    append(f"\nYou're talking to a {m['label'].lower()} AI.\n", "muted")
    append("Say anything — it will respond in character.\n\n", "muted")

def go_back():
    chat_root.place_forget()
    selector.place(relx=0, rely=0, relwidth=1, relheight=1)

# ── Append helpers ─────────────────────────────────────────────────────────
def append(text, tag="ai_msg"):
    chat_display.configure(state="normal")
    chat_display.insert(tk.END, text, tag)
    chat_display.configure(state="disabled")
    chat_display.see(tk.END)

thinking_active = [False]

def start_thinking():
    thinking_active[0] = True
    append("\n")
    append(f"{MOODS[current_mood[0]]['emoji']}  ", "ai_lbl")
    append("· · ·\n", "thinking")

    frames = ["· · ·", "· · .", "· . .", ". . ."]
    idx = [0]
    def tick():
        if not thinking_active[0]:
            return
        chat_display.configure(state="normal")
        pos = chat_display.search("·", "1.0", stopindex=tk.END)
        if pos:
            ls = f"{pos.split('.')[0]}.0"
            le = f"{pos.split('.')[0]}.end"
            if "·" in chat_display.get(ls, le):
                chat_display.delete(ls, le)
                chat_display.insert(ls, frames[idx[0] % len(frames)], "thinking")
        idx[0] += 1
        chat_display.configure(state="disabled")
        if thinking_active[0]:
            root.after(340, tick)
    root.after(340, tick)

def stop_thinking():
    thinking_active[0] = False
    chat_display.configure(state="normal")
    pos = chat_display.search("·", "1.0", stopindex=tk.END)
    if pos:
        ln = int(pos.split('.')[0])
        chat_display.delete(f"{ln-1}.0", f"{ln}.end+1c")
    chat_display.configure(state="disabled")

def display_user(text):
    append("\n")
    append("YOU  ", "you_lbl")
    append(text + "\n", "you_msg")

def display_bot(text):
    append(f"{MOODS[current_mood[0]]['emoji']}   ", "ai_lbl")
    append(text + "\n\n", "ai_msg")
    append("─" * 50 + "\n", "rule")

# ── Send logic ────────────────────────────────────────────────────────────────
busy = [False]

def set_busy(b):
    busy[0] = b
    s = "disabled" if b else "normal"
    input_box.configure(state=s)
    send_canvas.itemconfig("hex", fill=C["accent_lo"] if b else C["accent"])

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
        root.after(800, root.destroy)
        return "break"

    display_user(text)
    messages.append(HumanMessage(content=text))
    set_busy(True)
    start_thinking()

    def worker():
        try:
            resp  = model.invoke(messages)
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
    append(f"Error: {err}\n\n", "err")
    set_busy(False)

root.mainloop()