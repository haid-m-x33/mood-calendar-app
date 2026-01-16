import json
import os
import calendar
from datetime import date
import tkinter as tk
from tkinter import ttk

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(APP_DIR, "mood_data.json")

BABY_BLUE = "#BFE7FF"
BABY_BLUE_DARK = "#A3D8FF"
BABY_BLUE_SELECTED = "#7CC7FF"

PARTS_OF_DAY = [
    "morning (6:00 - 11:00)",
    "early day (11:00 - 14:00)",
    "day (14:00 - 17:00)",
    "evening (17:00 - 21:00)",
    "night (21:00 - 6:00)",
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

        self.part_var = tk.StringVar(value=PARTS_OF_DAY[0])
        self.mood_var = tk.StringVar(value=MOODS[0])

        self._build_ui()
        self._draw_calendar()
        self._update_day_summary()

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

        tk.Label(
            controls,
            text="Part of day:",
            bg=BABY_BLUE,
            font=("Segoe UI", 10, "bold"),
        ).grid(row=1, column=0, sticky="w", pady=4)

        part_menu = ttk.Combobox(
            controls,
            textvariable=self.part_var,
            values=PARTS_OF_DAY,
            state="readonly",
            width=25,
        )
        part_menu.grid(row=1, column=1, sticky="w")

        tk.Label(
            controls,
            text="Mood:",
            bg=BABY_BLUE,
            font=("Segoe UI", 10, "bold"),
        ).grid(row=2, column=0, sticky="w", pady=4)

        mood_menu = ttk.Combobox(
            controls,
            textvariable=self.mood_var,
            values=MOODS,
            state="readonly",
            width=25,
        )
        mood_menu.grid(row=2, column=1, sticky="w")

        save_button = tk.Button(
            controls,
            text="Save mood",
            command=self._save_mood,
            bg=BABY_BLUE_DARK,
            relief="flat",
            width=12,
        )
        save_button.grid(row=3, column=0, columnspan=2, pady=8, sticky="w")

        self.summary_label = tk.Label(
            controls,
            text="",
            bg=BABY_BLUE,
            font=("Segoe UI", 9),
            justify="left",
        )
        self.summary_label.grid(row=4, column=0, columnspan=2, sticky="w")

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
                    command=lambda d=day_num: self._select_day(d),
                )
                btn.grid(row=row_index, column=col_index, padx=2, pady=2)

        self._update_selected_label()

    def _select_day(self, day_num):
        self.selected_day = day_num
        self._draw_calendar()
        self._update_day_summary()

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

    def _save_mood(self):
        selected = date(self.current_date.year, self.current_date.month, self.selected_day)
        date_key = selected.isoformat()
        part = self.part_var.get()
        mood = self.mood_var.get()

        if date_key not in self.data:
            self.data[date_key] = {}
        self.data[date_key][part] = mood

        save_data(self.data)
        self._update_day_summary()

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
