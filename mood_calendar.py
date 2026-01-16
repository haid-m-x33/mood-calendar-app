import json
import os
import calendar
import urllib.request
from datetime import date
import tkinter as tk

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(APP_DIR, "mood_data.json")

BABY_BLUE = "#BFE7FF"
BABY_BLUE_DARK = "#A3D8FF"
BABY_BLUE_SELECTED = "#7CC7FF"

ICON_SIZE = 32
ICON_DIR = os.path.join(APP_DIR, "icons")
EMOJI_FONT_MEDIUM = ("Segoe UI", 10)

ICON_MAP = {
    "🌅": "1f305",
    "🌤️": "1f324",
    "☀️": "2600",
    "🌆": "1f306",
    "🌙": "1f319",
    "😞": "1f61e",
    "😢": "1f622",
    "😠": "1f620",
    "😡": "1f621",
    "😰": "1f630",
    "😐": "1f610",
    "😌": "1f60c",
    "🕊️": "1f54a",
    "🤩": "1f929",
    "🙂": "1f642",
    "😄": "1f604",
    "😃": "1f603",
    "😶": "1f636",
}

PARTS_OF_DAY = [
    "🌅 morning (6:00 - 11:00)",
    "🌤️ early day (11:00 - 14:00)",
    "☀️ day (14:00 - 17:00)",
    "🌆 evening (17:00 - 21:00)",
    "🌙 night (21:00 - 6:00)",
]

MOODS = [
    "😞 depressed",
    "😢 sad",
    "😠 irritable",
    "😡 angry",
    "😰 anxious",
    "😐 neutral",
    "😌 calm",
    "🕊️ peacefull",
    "🤩 excited",
    "🙂 positive",
    "😄 humoruous",
    "😃 happy",
    "😶 empty",
]


def load_data():
    if not os.path.exists(DATA_PATH):
        return {}
    with open(DATA_PATH, "r", encoding="utf-8") as handle:
        return json.load(handle)


def save_data(data):
    with open(DATA_PATH, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)


class MoodCalendarApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mood Calendar")
        self.configure(bg=BABY_BLUE)

        self.data = load_data()
        self.current_date = date.today()
        self.selected_day = self.current_date.day

        self.part_var = tk.StringVar(value="")
        self.mood_var = tk.StringVar(value="")
        self.detail_window = None
        self.part_buttons = {}
        self.mood_buttons = {}
        self.icon_images = {}
        self.mood_icon_labels = {}
        self.icon_refs = []

        self._ensure_icons()
        self._build_ui()
        self._draw_calendar()
        self._update_day_summary()

    def _ensure_icons(self):
        os.makedirs(ICON_DIR, exist_ok=True)
        for emoji, code in ICON_MAP.items():
            filename = f"{code}.png"
            path = os.path.join(ICON_DIR, filename)
            if not os.path.exists(path):
                url = (
                    "https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/"
                    f"{code}.png"
                )
                try:
                    urllib.request.urlretrieve(url, path)
                except Exception:
                    continue

    def _build_ui(self):
        header = tk.Frame(self, bg=BABY_BLUE)
        header.pack(padx=10, pady=10, fill="x")

        self.month_label = tk.Label(
            header,
            text="",
            font=("Segoe UI", 16, "bold"),
            bg=BABY_BLUE,
        )
        self.month_label.pack(side="left")

        nav_frame = tk.Frame(header, bg=BABY_BLUE)
        nav_frame.pack(side="right")

        prev_btn = tk.Button(
            nav_frame,
            text="◀",
            command=self._prev_month,
            bg=BABY_BLUE_DARK,
            relief="flat",
            width=3,
        )
        prev_btn.pack(side="left", padx=4)

        next_btn = tk.Button(
            nav_frame,
            text="▶",
            command=self._next_month,
            bg=BABY_BLUE_DARK,
            relief="flat",
            width=3,
        )
        next_btn.pack(side="left", padx=4)

        self.calendar_frame = tk.Frame(self, bg=BABY_BLUE)
        self.calendar_frame.pack(padx=10, pady=5)

        day_names = tk.Frame(self.calendar_frame, bg=BABY_BLUE)
        day_names.grid(row=0, column=0, columnspan=7)
        for idx, name in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]):
            tk.Label(
                self.calendar_frame,
                text=name,
                bg=BABY_BLUE,
                font=("Segoe UI", 10, "bold"),
                width=5,
            ).grid(row=1, column=idx, padx=2, pady=2)

        controls = tk.Frame(self, bg=BABY_BLUE)
        controls.pack(padx=10, pady=10, fill="x")

        tk.Label(
            controls,
            text="Selected day:",
            bg=BABY_BLUE,
            font=("Segoe UI", 10, "bold"),
        ).grid(row=0, column=0, sticky="w")

        self.selected_day_label = tk.Label(
            controls,
            text="",
            bg=BABY_BLUE,
            font=("Segoe UI", 10),
        )
        self.selected_day_label.grid(row=0, column=1, sticky="w", padx=(6, 0))

        self.summary_label = tk.Label(
            controls,
            text="",
            bg=BABY_BLUE,
            font=("Segoe UI", 9),
            justify="left",
        )
        self.summary_label.grid(row=1, column=0, columnspan=2, sticky="w", pady=(6, 0))

        controls.columnconfigure(1, weight=1)

    def _draw_calendar(self):
        for widget in self.calendar_frame.winfo_children():
            if isinstance(widget, tk.Button):
                widget.destroy()

        month_name = self.current_date.strftime("%B %Y")
        self.month_label.config(text=month_name)

        month_days = calendar.monthcalendar(self.current_date.year, self.current_date.month)
        for row_index, week in enumerate(month_days, start=2):
            for col_index, day_num in enumerate(week):
                if day_num == 0:
                    tk.Label(
                        self.calendar_frame,
                        text="",
                        bg=BABY_BLUE,
                        width=5,
                    ).grid(row=row_index, column=col_index, padx=2, pady=2)
                    continue

                is_selected = day_num == self.selected_day
                btn = tk.Button(
                    self.calendar_frame,
                    text=str(day_num),
                    width=5,
                    bg=BABY_BLUE_SELECTED if is_selected else BABY_BLUE_DARK,
                    relief="flat",
                    command=lambda d=day_num: self._open_detail_window(d),
                )
                btn.grid(row=row_index, column=col_index, padx=2, pady=2)

        self._update_selected_label()

    def _open_detail_window(self, day_num):
        self.selected_day = day_num
        self._draw_calendar()
        self._update_day_summary()
        self._show_day_detail()

    def _update_selected_label(self):
        selected = date(self.current_date.year, self.current_date.month, self.selected_day)
        self.selected_day_label.config(text=selected.isoformat())

    def _prev_month(self):
        year = self.current_date.year
        month = self.current_date.month - 1
        if month == 0:
            month = 12
            year -= 1
        self.current_date = date(year, month, 1)
        self.selected_day = 1
        self._draw_calendar()
        self._update_day_summary()

    def _next_month(self):
        year = self.current_date.year
        month = self.current_date.month + 1
        if month == 13:
            month = 1
            year += 1
        self.current_date = date(year, month, 1)
        self.selected_day = 1
        self._draw_calendar()
        self._update_day_summary()

    def _show_day_detail(self):
        if self.detail_window and self.detail_window.winfo_exists():
            self.detail_window.destroy()

        self.detail_window = tk.Toplevel(self)
        self.detail_window.title("Select Mood")
        self.detail_window.configure(bg=BABY_BLUE)

        selected = date(self.current_date.year, self.current_date.month, self.selected_day)
        tk.Label(
            self.detail_window,
            text=selected.strftime("%B %d, %Y"),
            bg=BABY_BLUE,
            font=("Segoe UI", 12, "bold"),
        ).pack(padx=12, pady=(12, 6), anchor="w")

        tk.Label(
            self.detail_window,
            text="Part of day",
            bg=BABY_BLUE,
            font=("Segoe UI", 10, "bold"),
        ).pack(padx=12, anchor="w")

        parts_frame = tk.Frame(self.detail_window, bg=BABY_BLUE)
        parts_frame.pack(padx=12, pady=(4, 10), anchor="w")

        self.part_buttons = {}
        for idx, part in enumerate(PARTS_OF_DAY):
            emoji = part.split()[0]
            image = self._get_icon_image(emoji)
            if image is None:
                btn = tk.Button(
                    parts_frame,
                    text=emoji,
                    font=EMOJI_FONT_MEDIUM,
                    width=3,
                    bg=BABY_BLUE_DARK,
                    relief="flat",
                    command=lambda p=part: self._select_part(p),
                )
            else:
                btn = tk.Button(
                    parts_frame,
                    image=image,
                    width=ICON_SIZE + 6,
                    height=ICON_SIZE + 6,
                    bg=BABY_BLUE_DARK,
                    relief="flat",
                    command=lambda p=part: self._select_part(p),
                )
                self.icon_refs.append(image)

            btn.grid(row=0, column=idx, padx=4)
            btn.bind("<Enter>", lambda event, text=part: self._update_part_hint(text))
            btn.bind("<Leave>", lambda event: self._update_part_hint(""))
            self.part_buttons[part] = btn

        self.part_hint = tk.Label(
            self.detail_window,
            text="",
            bg=BABY_BLUE,
            font=("Segoe UI", 9),
        )
        self.part_hint.pack(padx=12, anchor="w")

        tk.Label(
            self.detail_window,
            text="Mood",
            bg=BABY_BLUE,
            font=("Segoe UI", 10, "bold"),
        ).pack(padx=12, pady=(10, 0), anchor="w")

        moods_frame = tk.Frame(self.detail_window, bg=BABY_BLUE)
        moods_frame.pack(padx=12, pady=(4, 10), anchor="w")

        self.mood_buttons = {}
        self.mood_icon_labels = {}
        for index, mood in enumerate(MOODS):
            emoji = mood.split()[0]
            image = self._get_icon_image(emoji)
            button_frame = tk.Frame(moods_frame, bg=BABY_BLUE_DARK, highlightthickness=0)

            if image is None:
                icon = tk.Label(button_frame, text=emoji, font=EMOJI_FONT_MEDIUM, bg=BABY_BLUE_DARK)
            else:
                icon = tk.Label(button_frame, image=image, bg=BABY_BLUE_DARK)
                self.icon_refs.append(image)
            icon.pack(side="left", padx=(4, 6), pady=4)

            text_label = tk.Label(
                button_frame,
                text=" ".join(mood.split()[1:]),
                font=("Segoe UI", 10),
                bg=BABY_BLUE_DARK,
            )
            text_label.pack(side="left", padx=(0, 6))

            button_frame.grid(row=index // 3, column=index % 3, padx=4, pady=4, sticky="w")
            button_frame.bind("<Button-1>", lambda event, m=mood: self._select_mood(m))
            icon.bind("<Button-1>", lambda event, m=mood: self._select_mood(m))
            text_label.bind("<Button-1>", lambda event, m=mood: self._select_mood(m))

            self.mood_buttons[mood] = button_frame
            self.mood_icon_labels[mood] = (icon, text_label)

        action_frame = tk.Frame(self.detail_window, bg=BABY_BLUE)
        action_frame.pack(padx=12, pady=(0, 12), anchor="w")

        save_button = tk.Button(
            action_frame,
            text="Save mood",
            command=self._save_mood,
            bg=BABY_BLUE_SELECTED,
            relief="flat",
            width=12,
        )
        save_button.pack(side="left")

        self.detail_status = tk.Label(
            action_frame,
            text="",
            bg=BABY_BLUE,
            font=("Segoe UI", 9),
        )
        self.detail_status.pack(side="left", padx=8)

        self._sync_detail_state()

    def _get_icon_image(self, emoji):
        if emoji in self.icon_images:
            return self.icon_images[emoji]

        code = ICON_MAP.get(emoji)
        if not code:
            return None

        path = os.path.join(ICON_DIR, f"{code}.png")
        if not os.path.exists(path):
            return None

        image = tk.PhotoImage(file=path)
        if image.width() > ICON_SIZE:
            scale = max(1, image.width() // ICON_SIZE)
            image = image.subsample(scale)

        self.icon_images[emoji] = image
        return image

    def _update_part_hint(self, text):
        if hasattr(self, "part_hint") and self.part_hint.winfo_exists():
            self.part_hint.config(text=text)

    def _select_part(self, part):
        self.part_var.set(part)
        for key, button in self.part_buttons.items():
            button.config(bg=BABY_BLUE_SELECTED if key == part else BABY_BLUE_DARK)
        if self.detail_status.winfo_exists():
            self.detail_status.config(text="")

    def _select_mood(self, mood):
        self.mood_var.set(mood)
        for key, frame in self.mood_buttons.items():
            background = BABY_BLUE_SELECTED if key == mood else BABY_BLUE_DARK
            frame.config(bg=background)
            icon, text_label = self.mood_icon_labels[key]
            icon.config(bg=background)
            text_label.config(bg=background)
        if self.detail_status.winfo_exists():
            self.detail_status.config(text="")

    def _sync_detail_state(self):
        selected = date(self.current_date.year, self.current_date.month, self.selected_day)
        date_key = selected.isoformat()
        entries = self.data.get(date_key, {})

        for part, mood in entries.items():
            if part in self.part_buttons:
                self.part_var.set(part)
                break

        for saved_mood in MOODS:
            if saved_mood in entries.values():
                self.mood_var.set(saved_mood)
                break

        if self.part_var.get():
            self._select_part(self.part_var.get())
        if self.mood_var.get():
            self._select_mood(self.mood_var.get())

    def _save_mood(self):
        if not self.part_var.get() or not self.mood_var.get():
            if self.detail_status.winfo_exists():
                self.detail_status.config(text="Select a part of day and mood")
            return

        selected = date(self.current_date.year, self.current_date.month, self.selected_day)
        date_key = selected.isoformat()
        part = self.part_var.get()
        mood = self.mood_var.get()

        if date_key not in self.data:
            self.data[date_key] = {}
        self.data[date_key][part] = mood

        save_data(self.data)
        self._update_day_summary()
        if self.detail_status.winfo_exists():
            self.detail_status.config(text="Saved")

    def _update_day_summary(self):
        selected = date(self.current_date.year, self.current_date.month, self.selected_day)
        date_key = selected.isoformat()
        entries = self.data.get(date_key, {})

        if not entries:
            summary = "No moods saved for this day yet."
        else:
            lines = ["Saved moods:"]
            for part in PARTS_OF_DAY:
                mood = entries.get(part)
                if mood:
                    lines.append(f"- {part}: {mood}")
            summary = "\n".join(lines)

        self.summary_label.config(text=summary)


if __name__ == "__main__":
    app = MoodCalendarApp()
    app.mainloop()
