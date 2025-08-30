import requests
import pyperclip
import datetime
import tkinter as tk
from tkinter import messagebox

FAVORITES_FILE = "favorites.txt"
QUOTE_OF_THE_DAY_FILE = "quote-of-the-day.txt"

# Logic Functions
def fetch_quote():
    try:
        response = requests.get("https://zenquotes.io/api/random")
        data = response.json()
        quote = data[0]["q"]
        author = data[0]["a"]
        return f'{quote}\n— {author}'
    except Exception as e:
        return f"Error fetching quote: {e}"

def fetch_advice():
    try:
        response = requests.get("https://api.adviceslip.com/advice")
        data = response.json()
        advice = data["slip"]["advice"]
        return advice
    except Exception as e:
        return f"Error fetching advice: {e}"

def save_favorite(text):
    with open(FAVORITES_FILE, "a", encoding="utf-8") as f:
        f.write(text + "\n")
    messagebox.showinfo("Saved", "Saved to favorites!")

def copy_to_clipboard(text):
    pyperclip.copy(text)
    messagebox.showinfo("Copied", "Copied to clipboard!")

def write_quote_of_the_day(text):
    with open(QUOTE_OF_THE_DAY_FILE, "w", encoding="utf-8") as f:
        f.write(text)
    messagebox.showinfo("Written", f'Quote of the day written to "{QUOTE_OF_THE_DAY_FILE}"')

class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command, bg, fg, hover_bg, font, width=200, height=40, radius=20, **kwargs):
        super().__init__(parent, width=width, height=height, highlightthickness=0, bg=parent["bg"])
        self.command = command
        self.bg = bg
        self.fg = fg
        self.hover_bg = hover_bg
        self.radius = radius
        self.width = width
        self.height = height
        self.font = font
        self.text = text
        self.button = self.create_rounded_rect(2, 2, width-2, height-2, radius, fill=bg, outline=bg)
        self.label = self.create_text(width//2, height//2, text=text, fill=fg, font=font)
        self.bind_events()

    def create_rounded_rect(self, x1, y1, x2, y2, r, **kwargs):
        points = [
            x1+r, y1,
            x2-r, y1,
            x2, y1,
            x2, y1+r,
            x2, y2-r,
            x2, y2,
            x2-r, y2,
            x1+r, y2,
            x1, y2,
            x1, y2-r,
            x1, y1+r,
            x1, y1
        ]
        return self.create_polygon(points, smooth=True, **kwargs)

    def bind_events(self):
        self.tag_bind(self.button, '<Button-1>', lambda e: self.command())
        self.tag_bind(self.label, '<Button-1>', lambda e: self.command())
        self.tag_bind(self.button, '<Enter>', self.on_enter)
        self.tag_bind(self.label, '<Enter>', self.on_enter)
        self.tag_bind(self.button, '<Leave>', self.on_leave)
        self.tag_bind(self.label, '<Leave>', self.on_leave)

    def on_enter(self, event=None):
        self.itemconfig(self.button, fill=self.hover_bg, outline=self.hover_bg)

    def on_leave(self, event=None):
        self.itemconfig(self.button, fill=self.bg, outline=self.bg)

def run_gui():
    CREAMY_PAPER = "#fdf6e3"
    CHARCOAL = "#3e3e3e"
    GOLD_OCHRE = "#b58900"
    BROWN_WOOD = "#8b5e3c"

    BG_COLOR = CREAMY_PAPER
    TITLE_COLOR = BROWN_WOOD
    BTN_COLOR = GOLD_OCHRE
    BTN_TEXT = CREAMY_PAPER
    BTN_HOVER = BROWN_WOOD
    TEXT_FG = CHARCOAL
    FONT = ("Segoe UI", 12)
    TITLE_FONT = ("Segoe UI", 22, "bold")
    QUOTE_FONT = ("Bookman Old Style", 15, "normal")
    AUTHOR_FONT = ("Palatino", 12, "italic")

    root = tk.Tk()
    root.title("Quote & Advice Generator")
    root.geometry("650x470")
    root.configure(bg=BG_COLOR)
    root.resizable(False, False)

    def display_text(text):
        output_text.config(state=tk.NORMAL)
        output_text.delete(1.0, tk.END)
        if '\n— ' in text:
            quote, author = text.split('\n— ', 1)
            output_text.tag_configure("quote", font=QUOTE_FONT, foreground=TEXT_FG, justify="left")
            output_text.tag_configure("author", font=AUTHOR_FONT, foreground=TEXT_FG, justify="right")
            output_text.insert(tk.END, f'{quote}\n', "quote")
            output_text.insert(tk.END, f'— {author}', "author")
            output_text.tag_add("author", f"end-{len(author)+3}c", "end")
            output_text.tag_configure("author", justify="right", rmargin=10)
        else:
            output_text.tag_configure("quote", font=QUOTE_FONT, foreground=TEXT_FG, justify="left")
            output_text.insert(tk.END, text, "quote")
        output_text.config(state=tk.DISABLED)

    def get_quote():
        text = fetch_quote()
        display_text(text)

    def get_advice():
        text = fetch_advice()
        display_text(text)

    def save_current():
        text = output_text.get(1.0, tk.END).strip()
        if text:
            save_favorite(text)
        else:
            messagebox.showwarning("No Text", "Nothing to save.")

    def copy_current():
        text = output_text.get(1.0, tk.END).strip()
        if text:
            copy_to_clipboard(text)
        else:
            messagebox.showwarning("No Text", "Nothing to copy.")

    def write_qotd():
        text = output_text.get(1.0, tk.END).strip()
        if text:
            today = datetime.date.today().isoformat()
            write_quote_of_the_day(f"{today}\n{text}")
        else:
            messagebox.showwarning("No Text", "Nothing to write.")

    def show_favorites():
        output_text.config(state=tk.NORMAL)
        output_text.delete(1.0, tk.END)
        try:
            with open(FAVORITES_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    output_text.insert(tk.END, "No favorites saved yet.")
                else:
                    output_text.insert(tk.END, content)
        except FileNotFoundError:
            output_text.insert(tk.END, "No favorites saved yet.")
        output_text.config(state=tk.DISABLED)

    # Layout
    title = tk.Label(root, text="Quote & Advice Generator", font=TITLE_FONT, fg=TITLE_COLOR, bg=BG_COLOR, bd=0, highlightthickness=0)
    title.pack(pady=(18, 8), ipadx=10, ipady=5)

    btn_frame = tk.Frame(root, bg=BG_COLOR)
    btn_frame.pack(pady=5)

    quote_btn = RoundedButton(
        btn_frame, text="Random Quote", command=get_quote, bg=BTN_COLOR, fg=BTN_TEXT, hover_bg=BTN_HOVER, font=FONT, width=150)
    quote_btn.grid(row=0, column=0, padx=12, pady=5)

    advice_btn = RoundedButton(
        btn_frame, text="Random Advice", command=get_advice, bg=BTN_COLOR, fg=BTN_TEXT, hover_bg=BTN_HOVER, font=FONT, width=150)
    advice_btn.grid(row=0, column=1, padx=12, pady=5)

    favorites_btn = RoundedButton(
        btn_frame, text="★ Show Favorites", command=show_favorites, bg=BTN_COLOR, fg=BTN_TEXT, hover_bg=BTN_HOVER, font=FONT, width=150)
    favorites_btn.grid(row=0, column=2, padx=12, pady=5)

    PAPER_BG = "#f5ecd7"
    output_text = tk.Text(
        root, wrap=tk.WORD, height=8, width=38, state=tk.DISABLED,
        font=QUOTE_FONT, bg=PAPER_BG, fg=TEXT_FG, bd=2, relief=tk.GROOVE,
        padx=8, pady=8, highlightthickness=2, highlightbackground="#e0cfa0", highlightcolor="#e0cfa0"
    )
    output_text.pack(pady=18)

    action_frame = tk.Frame(root, bg=BG_COLOR)
    action_frame.pack(pady=14)

    save_btn = RoundedButton(
        action_frame, text="🗁 Save to Favorites", command=save_current, bg=BTN_COLOR, fg=BTN_TEXT, hover_bg=BTN_HOVER, font=FONT, width=180)
    save_btn.grid(row=0, column=0, padx=12, pady=5)

    copy_btn = RoundedButton(
        action_frame, text="🗒 Copy to Clipboard", command=copy_current, bg=BTN_COLOR, fg=BTN_TEXT, hover_bg=BTN_HOVER, font=FONT, width=180)
    copy_btn.grid(row=0, column=1, padx=12, pady=5)

    qotd_btn = RoundedButton(
        action_frame, text="✎ Quote of the Day", command=write_qotd, bg=BTN_COLOR, fg=BTN_TEXT, hover_bg=BTN_HOVER, font=FONT, width=180)
    qotd_btn.grid(row=0, column=2, padx=12, pady=5)

    root.mainloop()

if __name__ == "__main__":
    run_gui()
