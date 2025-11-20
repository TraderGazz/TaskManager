# main.py
import tkinter as tk
from tkinter import ttk, messagebox, Text, END
import os
import sys
import os
print("🔥 Путь к базе:", os.path.abspath("tasks.db"))


from database import (
    init_db,
    get_tasks,
    add_task,
    update_status,
    delete_task,
    move_done_to_archive,
    get_archive,
    delete_archive_item,
    clear_archive,
)


def resource_path(relative):
    """Поддержка PyInstaller для ресурсов (иконка и т.п.)."""
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative)
    return os.path.join(os.path.abspath("."), relative)


# ---------- ТЕМЫ В СТИЛЕ GLASS / MODERN ----------

THEMES = {
    "dark": {
        "bg": "#090a10",
        "bg_alt": "#10121a",
        "card_bg": "#171925",
        "card_hover": "#222538",
        "card_border": "#2f3348",
        "fg": "#f4f4ff",
        "muted": "#9fa3ba",
        "accent": "#5b8cff",
        "accent_soft": "#303858",
        "danger": "#ff4b5c",
        "partial": "#ffc857",
        "done": "#4caf50",
        "placeholder_fg": "#5b6075",
        "search_bg": "#11131d",
        "tab_bg": "#141721",
    },
    "light": {
        "bg": "#edf1fb",
        "bg_alt": "#dde3f5",
        "card_bg": "#ffffff",
        "card_hover": "#f1f4ff",
        "card_border": "#cfd6f0",
        "fg": "#1c1e2b",
        "muted": "#6b7280",
        "accent": "#2563eb",
        "accent_soft": "#c7d2fe",
        "danger": "#e11d48",
        "partial": "#fbbf24",
        "done": "#22c55e",
        "placeholder_fg": "#9ca3af",
        "search_bg": "#e0e5f5",
        "tab_bg": "#d4ddf7",
    },
}


# ---------- КАРТОЧКА ЗАДАЧИ ----------

class TaskCard(tk.Frame):
    """Стеклянная карточка одной задачи в одной из трёх колонок."""

    def __init__(self, parent, app, task_row):
        self.app = app
        self.task_id, title, desc, status, created_at = task_row
        self.status = status

        theme = self.app.current_theme_cfg
        super().__init__(
            parent,
            bg=theme["card_bg"],
            bd=0,
            highlightthickness=1,
            highlightbackground=theme["card_border"],
        )

        self.title = title
        self.desc = desc or ""
        self.created_at = created_at or ""

        # --- Содержимое карточки ---
        self.lbl_title = tk.Label(
            self,
            text=title,
            font=("Segoe UI Semibold", 11),
            bg=theme["card_bg"],
            fg=theme["fg"],
            wraplength=260,
            justify="left",
        )
        self.lbl_title.pack(anchor="w", padx=10, pady=(8, 2))

        if self.desc.strip():
            self.lbl_desc = tk.Label(
                self,
                text=self.desc,
                font=("Segoe UI", 9),
                bg=theme["card_bg"],
                fg=theme["muted"],
                wraplength=260,
                justify="left",
            )
            self.lbl_desc.pack(anchor="w", padx=10, pady=(0, 4))
        else:
            self.lbl_desc = None

        bottom = tk.Frame(self, bg=theme["card_bg"])
        bottom.pack(fill="x", padx=8, pady=(0, 6))

        self.lbl_time = tk.Label(
            bottom,
            text=self.created_at,
            font=("Segoe UI", 8),
            bg=theme["card_bg"],
            fg=theme["muted"],
        )
        self.lbl_time.pack(side="left")

        self.lbl_status = tk.Label(
            bottom,
            text=self.status_text(),
            font=("Segoe UI", 8, "bold"),
            bg=theme["card_bg"],
            fg=theme["muted"],
        )
        self.lbl_status.pack(side="right")

        # --- Панель действий ---
        self.actions_frame = tk.Frame(self, bg=theme["card_bg"])
        self.actions_frame.pack(anchor="e", padx=8, pady=(0, 6))

        self.btn_active = tk.Button(
            self.actions_frame,
            text="A",
            width=2,
            command=self.mark_active,
            relief="flat",
            font=("Segoe UI", 9),
        )
        self.btn_partial = tk.Button(
            self.actions_frame,
            text="➖",
            width=2,
            command=self.mark_partial,
            relief="flat",
            font=("Segoe UI", 9),
        )
        self.btn_done = tk.Button(
            self.actions_frame,
            text="✔",
            width=2,
            command=self.mark_done,
            relief="flat",
            font=("Segoe UI", 9),
        )
        self.btn_delete = tk.Button(
            self.actions_frame,
            text="🗑",
            width=2,
            command=self.delete_self,
            relief="flat",
            font=("Segoe UI", 9),
        )

        self.action_buttons = [self.btn_active, self.btn_partial, self.btn_done, self.btn_delete]
        for b in self.action_buttons:
            b.pack(side="left", padx=2)
        self.style_action_buttons()
        self.actions_visible = False
        self.actions_frame.pack_forget()  # скрываем по умолчанию

        # Hover-события
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        for w in (self.lbl_title, self.lbl_desc, self.lbl_time, self.lbl_status):
            if w is not None:
                w.bind("<Enter>", self.on_enter)
                w.bind("<Leave>", self.on_leave)

        self.update_status_style(initial=True)

    # ---------- Помощники ----------

    def status_text(self):
        if self.status == "active":
            return "Активна"
        if self.status == "partial":
            return "Частично"
        if self.status == "done":
            return "Выполнена"
        return self.status

    def style_action_buttons(self):
        theme = self.app.current_theme_cfg
        for b in self.action_buttons:
            b.configure(
                bg=theme["card_bg"],
                fg=theme["fg"],
                activebackground=theme["card_hover"],
                activeforeground=theme["fg"],
                bd=0,
            )
            b.bind("<Enter>", self.btn_hover_in)
            b.bind("<Leave>", self.btn_hover_out)

    def update_status_style(self, initial=False):
        theme = self.app.current_theme_cfg
        base = theme["card_bg"]

        if self.status == "active":
            bg = base
            border = theme["card_border"]
            fg = theme["fg"]
            status_fg = theme["muted"]
        elif self.status == "partial":
            bg = base
            border = theme["partial"]
            fg = theme["fg"]
            status_fg = theme["partial"]
        else:  # done
            bg = base
            border = theme["done"]
            fg = theme["fg"]
            status_fg = theme["done"]

        self.configure(bg=bg, highlightbackground=border)
        self.lbl_title.configure(bg=bg, fg=fg)
        self.lbl_time.configure(bg=bg, fg=theme["muted"])
        self.lbl_status.configure(bg=bg, fg=status_fg, text=self.status_text())
        if self.lbl_desc:
            self.lbl_desc.configure(bg=bg, fg=theme["muted"])
        self.style_action_buttons()

    # ---------- Hover ----------

    def on_enter(self, event=None):
        theme = self.app.current_theme_cfg
        hover_bg = theme["card_hover"]

        for w in (self, self.lbl_title, self.lbl_desc, self.lbl_time, self.lbl_status):
            if w is not None:
                w.configure(bg=hover_bg)

        if not self.actions_visible:
            self.show_actions()

    def on_leave(self, event=None):
        x, y = self.winfo_pointerxy()
        widget = self.winfo_containing(x, y)

        # Если курсор над карточкой или её детьми — не скрываем
        if widget and (widget is self or widget in self.winfo_children()):
            return

        # Если курсор над панелью действий / кнопками — не скрываем
        if widget in self.action_buttons or widget is self.actions_frame:
            return

        self.hide_actions()
        self.update_status_style()

    def show_actions(self):
        self.actions_frame.pack(anchor="e", padx=8, pady=(0, 6))
        self.actions_visible = True

    def hide_actions(self):
        self.actions_frame.pack_forget()
        self.actions_visible = False

    def btn_hover_in(self, event):
        event.widget.configure(font=("Segoe UI", 10, "bold"))

    def btn_hover_out(self, event):
        event.widget.configure(font=("Segoe UI", 9))

    # ---------- Действия ----------

    def mark_active(self):
        self.status = "active"
        update_status(self.task_id, "active")
        self.app.refresh_tasks()

    def mark_partial(self):
        self.status = "partial"
        update_status(self.task_id, "partial")
        self.app.refresh_tasks()

    def mark_done(self):
        self.status = "done"
        update_status(self.task_id, "done")
        self.app.refresh_tasks()

    def delete_self(self):
        if messagebox.askyesno("Удалить задачу", f"Удалить задачу:\n«{self.title}»?"):
            delete_task(self.task_id)
            self.app.refresh_tasks()


# ---------- ОСНОВНОЕ ПРИЛОЖЕНИЕ ----------

class TaskApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Glass Task Manager")
        self.root.geometry("1080x640")
        self.root.minsize(960, 560)

        # Иконка (если есть icon.png)
        icon_path = resource_path("icon.png")
        if os.path.exists(icon_path):
            try:
                icon = tk.PhotoImage(file=icon_path)
                self.root.iconphoto(True, icon)
            except Exception:
                pass

        self.current_theme_name = "dark"
        self.current_theme_cfg = THEMES[self.current_theme_name]

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self.on_search_change)

        # таймеры автоудаления нам уже не нужны — done не исчезают сами
        self.build_ui()
        self.apply_theme()
        self.refresh_tasks()
        self.refresh_archive()

        # глобальный клик — снятие фокуса с поиска
        self.root.bind_all("<Button-1>", self.on_global_click, add="+")

    # ---------- UI ----------

    def build_ui(self):
        t = self.current_theme_cfg
        self.root.configure(bg=t["bg"])

        # Верхняя панель
        self.top_frame = tk.Frame(self.root, bg=t["bg"])
        self.top_frame.pack(fill="x", pady=(10, 4), padx=16)

        self.lbl_title = tk.Label(
            self.top_frame,
            text="Glass Task Manager",
            font=("Segoe UI Semibold", 18),
            bg=t["bg"],
            fg=t["fg"],
        )
        self.lbl_title.pack(side="left")

        self.lbl_counter = tk.Label(
            self.top_frame,
            text="",
            font=("Segoe UI", 9),
            bg=t["bg"],
            fg=t["muted"],
        )
        self.lbl_counter.pack(side="left", padx=(10, 0), pady=(10, 0))

        # Поиск
        self.search_entry = tk.Entry(
            self.top_frame,
            textvariable=self.search_var,
            font=("Segoe UI", 10),
            relief="flat",
        )
        self.search_entry.pack(side="right", padx=(0, 8), ipady=3, ipadx=6)

        # Кнопка смены темы
        self.btn_theme = tk.Button(
            self.top_frame,
            text="Тема",
            font=("Segoe UI", 9),
            command=self.toggle_theme,
            relief="flat",
            padx=10,
            pady=4,
        )
        self.btn_theme.pack(side="right", padx=(0, 8))

        # Notebook (Задачи / Архив)
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "TNotebook",
            background=t["bg"],
            borderwidth=0,
        )
        style.configure(
            "TNotebook.Tab",
            padding=(10, 5),
            font=("Segoe UI", 10),
        )

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        self.tab_tasks = tk.Frame(self.notebook, bg=t["tab_bg"])
        self.tab_archive = tk.Frame(self.notebook, bg=t["tab_bg"])

        self.notebook.add(self.tab_tasks, text="Задачи")
        self.notebook.add(self.tab_archive, text="Архив")

        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)

        # --- TAB: Задачи (3 колонки) ---
        self.build_tasks_tab()

        # --- TAB: Архив ---
        self.build_archive_tab()

        # Плавающие кнопки: + и 🗑 (очистить выполненные)
        self.btn_add = tk.Button(
            self.root,
            text="+",
            font=("Segoe UI", 19, "bold"),
            command=self.open_add_modal,
            bd=0,
            relief="flat",
            width=3,
            height=1,
        )
        self.btn_add.place(relx=1.0, rely=1.0, x=-30, y=-30, anchor="se")
        self.btn_add.bind("<Enter>", self.on_plus_enter)
        self.btn_add.bind("<Leave>", self.on_plus_leave)

        self.btn_clear_done = tk.Button(
            self.root,
            text="🗑",
            font=("Segoe UI", 16, "bold"),
            command=self.clear_done_tasks,
            bd=0,
            relief="flat",
            width=3,
            height=1,
        )
        self.btn_clear_done.place(relx=1.0, rely=1.0, x=-90, y=-30, anchor="se")

    def build_tasks_tab(self):
        t = self.current_theme_cfg

        self.tasks_main = tk.Frame(self.tab_tasks, bg=t["tab_bg"])
        self.tasks_main.pack(fill="both", expand=True)

        # canvas + scrollbar для задач
        self.tasks_canvas = tk.Canvas(
            self.tasks_main,
            bg=t["tab_bg"],
            highlightthickness=0,
            bd=0,
        )
        self.tasks_scrollbar = ttk.Scrollbar(
            self.tasks_main,
            orient="vertical",
            command=self.tasks_canvas.yview,
        )
        self.tasks_scrollable = tk.Frame(self.tasks_canvas, bg=t["tab_bg"])

        self.tasks_scrollable.bind(
            "<Configure>",
            lambda e: self.tasks_canvas.configure(scrollregion=self.tasks_canvas.bbox("all")),
        )

        self.tasks_canvas.create_window((0, 0), window=self.tasks_scrollable, anchor="nw")
        self.tasks_canvas.configure(yscrollcommand=self.tasks_scrollbar.set)

        self.tasks_canvas.pack(side="left", fill="both", expand=True)
        self.tasks_scrollbar.pack(side="right", fill="y")

        # Три колонки
        self.col_active = tk.Frame(self.tasks_scrollable, bg=t["tab_bg"])
        self.col_partial = tk.Frame(self.tasks_scrollable, bg=t["tab_bg"])
        self.col_done = tk.Frame(self.tasks_scrollable, bg=t["tab_bg"])

        self.col_active.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=8)
        self.col_partial.grid(row=0, column=1, sticky="nsew", padx=8, pady=8)
        self.col_done.grid(row=0, column=2, sticky="nsew", padx=(8, 0), pady=8)

        self.tasks_scrollable.grid_columnconfigure(0, weight=1)
        self.tasks_scrollable.grid_columnconfigure(1, weight=1)
        self.tasks_scrollable.grid_columnconfigure(2, weight=1)

        # заголовки колонок
        self.lbl_active_header = tk.Label(
            self.col_active,
            text="Активные (0)",
            font=("Segoe UI Semibold", 11),
            bg=t["tab_bg"],
            fg=t["fg"],
        )
        self.lbl_partial_header = tk.Label(
            self.col_partial,
            text="Частично (0)",
            font=("Segoe UI Semibold", 11),
            bg=t["tab_bg"],
            fg=t["fg"],
        )
        self.lbl_done_header = tk.Label(
            self.col_done,
            text="Выполненные (0)",
            font=("Segoe UI Semibold", 11),
            bg=t["tab_bg"],
            fg=t["fg"],
        )

        self.lbl_active_header.pack(anchor="n", pady=(4, 4))
        self.lbl_partial_header.pack(anchor="n", pady=(4, 4))
        self.lbl_done_header.pack(anchor="n", pady=(4, 4))

    def build_archive_tab(self):
        t = self.current_theme_cfg

        self.archive_main = tk.Frame(self.tab_archive, bg=t["tab_bg"])
        self.archive_main.pack(fill="both", expand=True)

        # Верхняя панель архива
        top = tk.Frame(self.archive_main, bg=t["tab_bg"])
        top.pack(fill="x", pady=(8, 4), padx=8)

        self.lbl_archive_title = tk.Label(
            top,
            text="Архив задач",
            font=("Segoe UI Semibold", 14),
            bg=t["tab_bg"],
            fg=t["fg"],
        )
        self.lbl_archive_title.pack(side="left")

        self.btn_clear_archive = tk.Button(
            top,
            text="Очистить архив",
            font=("Segoe UI", 9),
            command=self.on_clear_archive,
            relief="flat",
            padx=10,
            pady=2,
        )
        self.btn_clear_archive.pack(side="right")

        # область списка архива
        self.archive_canvas = tk.Canvas(
            self.archive_main,
            bg=t["tab_bg"],
            highlightthickness=0,
            bd=0,
        )
        self.archive_scrollbar = ttk.Scrollbar(
            self.archive_main,
            orient="vertical",
            command=self.archive_canvas.yview,
        )
        self.archive_scrollable = tk.Frame(self.archive_canvas, bg=t["tab_bg"])

        self.archive_scrollable.bind(
            "<Configure>",
            lambda e: self.archive_canvas.configure(scrollregion=self.archive_canvas.bbox("all")),
        )

        self.archive_canvas.create_window((0, 0), window=self.archive_scrollable, anchor="nw")
        self.archive_canvas.configure(yscrollcommand=self.archive_scrollbar.set)

        self.archive_canvas.pack(side="left", fill="both", expand=True)
        self.archive_scrollbar.pack(side="right", fill="y")

    # ---------- ТЕМА ----------

    def apply_theme(self):
        t = self.current_theme_cfg
        bg = t["bg"]

        self.root.configure(bg=bg)
        self.top_frame.configure(bg=bg)
        self.tab_tasks.configure(bg=t["tab_bg"])
        self.tab_archive.configure(bg=t["tab_bg"])
        self.tasks_main.configure(bg=t["tab_bg"])
        self.archive_main.configure(bg=t["tab_bg"])
        self.tasks_canvas.configure(bg=t["tab_bg"])
        self.archive_canvas.configure(bg=t["tab_bg"])
        self.tasks_scrollable.configure(bg=t["tab_bg"])
        self.archive_scrollable.configure(bg=t["tab_bg"])

        self.lbl_title.configure(bg=bg, fg=t["fg"])
        self.lbl_counter.configure(bg=bg, fg=t["muted"])

        self.btn_theme.configure(
            bg=t["accent_soft"],
            fg=t["fg"],
            activebackground=t["accent"],
            activeforeground="#ffffff",
        )

        self.search_entry.configure(
            bg=t["search_bg"],
            fg=t["fg"],
            insertbackground=t["fg"],
        )

        self.lbl_active_header.configure(bg=t["tab_bg"], fg=t["fg"])
        self.lbl_partial_header.configure(bg=t["tab_bg"], fg=t["fg"])
        self.lbl_done_header.configure(bg=t["tab_bg"], fg=t["fg"])

        self.lbl_archive_title.configure(bg=t["tab_bg"], fg=t["fg"])
        self.btn_clear_archive.configure(
            bg=t["accent_soft"],
            fg=t["fg"],
            activebackground=t["accent"],
            activeforeground="#ffffff",
            bd=0,
        )

        self.btn_add.configure(
            bg=t["accent"],
            fg="#ffffff",
            activebackground=t["accent_soft"],
            activeforeground="#ffffff",
        )
        self.btn_clear_done.configure(
            bg=t["danger"],
            fg="#ffffff",
            activebackground="#b91c1c",
            activeforeground="#ffffff",
        )

        # Обновляем содержимое, чтобы карточки тоже перекрасились
        self.refresh_tasks()
        self.refresh_archive()

    def toggle_theme(self):
        self.current_theme_name = "light" if self.current_theme_name == "dark" else "dark"
        self.current_theme_cfg = THEMES[self.current_theme_name]
        self.apply_theme()

    # ---------- ГЛОБАЛЬНЫЕ СОБЫТИЯ ----------

    def on_global_click(self, event):
        # если клик где-то вне поля поиска — снимаем фокус
        if event.widget is self.search_entry:
            return
        self.root.focus()

    def on_search_change(self, *_):
        self.refresh_tasks()

    def on_tab_changed(self, event):
        tab = self.notebook.tab(self.notebook.select(), "text")
        if tab == "Архив":
            # прячем плавающие кнопки на вкладке архива
            self.btn_add.place_forget()
            self.btn_clear_done.place_forget()
        else:
            # показываем снова
            self.btn_add.place(relx=1.0, rely=1.0, x=-30, y=-30, anchor="se")
            self.btn_clear_done.place(relx=1.0, rely=1.0, x=-90, y=-30, anchor="se")

    # ---------- ОБНОВЛЕНИЕ СПИСКА ЗАДАЧ ----------

    def refresh_tasks(self):
        # чистим колонки
        for frame in (self.col_active, self.col_partial, self.col_done):
            for child in frame.winfo_children():
                if isinstance(child, tk.Frame) or isinstance(child, tk.Label):
                    child.destroy()

        t = self.current_theme_cfg
        # заголовки обратно
        self.lbl_active_header = tk.Label(
            self.col_active,
            text="Активные",
            font=("Segoe UI Semibold", 11),
            bg=t["tab_bg"],
            fg=t["fg"],
        )
        self.lbl_partial_header = tk.Label(
            self.col_partial,
            text="Частично",
            font=("Segoe UI Semibold", 11),
            bg=t["tab_bg"],
            fg=t["fg"],
        )
        self.lbl_done_header = tk.Label(
            self.col_done,
            text="Выполненные",
            font=("Segoe UI Semibold", 11),
            bg=t["tab_bg"],
            fg=t["fg"],
        )

        self.lbl_active_header.pack(anchor="n", pady=(4, 4))
        self.lbl_partial_header.pack(anchor="n", pady=(4, 4))
        self.lbl_done_header.pack(anchor="n", pady=(4, 4))

        all_tasks = get_tasks()
        query = self.search_var.get().strip().lower()

        if query:
            tasks = [
                r for r in all_tasks
                if query in (r[1] or "").lower() or query in (r[2] or "").lower()
            ]
        else:
            tasks = all_tasks

        active = [r for r in tasks if r[3] == "active"]
        partial = [r for r in tasks if r[3] == "partial"]
        done = [r for r in tasks if r[3] == "done"]

        self.lbl_active_header.config(text=f"Активные ({len(active)})")
        self.lbl_partial_header.config(text=f"Частично ({len(partial)})")
        self.lbl_done_header.config(text=f"Выполненные ({len(done)})")

        total = len(tasks)
        self.lbl_counter.config(text=f"Всего задач: {total}")

        # добавляем карточки
        def add_cards(column_frame, rows):
            for row in rows:
                card = TaskCard(column_frame, self, row)
                card.pack(fill="x", pady=6, padx=6)

        add_cards(self.col_active, active)
        add_cards(self.col_partial, partial)
        add_cards(self.col_done, done)

        # если вообще нет задач
        # Удаляем старый плейсхолдер, если он есть
        for child in self.tasks_scrollable.grid_slaves(row=1):
            child.destroy()

        # Если задач нет — выводим плейсхолдер
        if total == 0 and not query:
            placeholder = tk.Label(
                self.tasks_scrollable,
                text="Список задач пуст ✨\n\nНажми на +, чтобы добавить первую задачу.",
                font=("Segoe UI", 11),
                bg=t["tab_bg"],
                fg=t["placeholder_fg"],
                justify="center",
            )
            placeholder.grid(row=1, column=0, columnspan=3, pady=40)

    # ---------- АРХИВ ----------

    def refresh_archive(self):
        for child in self.archive_scrollable.winfo_children():
            child.destroy()

        rows = get_archive()
        t = self.current_theme_cfg

        if not rows:
            lbl = tk.Label(
                self.archive_scrollable,
                text="Архив пуст.\n\nЗавершённые задачи будут попадать сюда\nпосле очистки столбца 'Выполненные'.",
                font=("Segoe UI", 11),
                bg=t["tab_bg"],
                fg=t["placeholder_fg"],
                justify="center",
            )
            lbl.pack(expand=True, pady=40)
            return

        for item_id, title, created_at, completed_at in rows:
            frame = tk.Frame(
                self.archive_scrollable,
                bg=t["card_bg"],
                bd=0,
                highlightthickness=1,
                highlightbackground=t["card_border"],
            )
            frame.pack(fill="x", pady=6, padx=8)

            lbl_title = tk.Label(
                frame,
                text=title,
                font=("Segoe UI Semibold", 10),
                bg=t["card_bg"],
                fg=t["fg"],
                wraplength=700,
                justify="left",
            )
            lbl_title.pack(anchor="w", padx=8, pady=(6, 2))

            info_text = f"Создана: {created_at or '-'}   •   Выполнена: {completed_at or '-'}"
            lbl_info = tk.Label(
                frame,
                text=info_text,
                font=("Segoe UI", 8),
                bg=t["card_bg"],
                fg=t["muted"],
            )
            lbl_info.pack(anchor="w", padx=8, pady=(0, 6))

            btn_del = tk.Button(
                frame,
                text="Удалить",
                font=("Segoe UI", 8),
                command=lambda _id=item_id: self.on_delete_archive_item(_id),
                bg=t["danger"],
                fg="#ffffff",
                activebackground="#b91c1c",
                activeforeground="#ffffff",
                relief="flat",
                padx=8,
                pady=2,
            )
            btn_del.pack(anchor="e", padx=8, pady=(0, 6))

    def on_delete_archive_item(self, item_id):
        if messagebox.askyesno("Удалить из архива", "Удалить эту задачу из архива?"):
            delete_archive_item(item_id)
            self.refresh_archive()

    def on_clear_archive(self):
        if not messagebox.askyesno("Очистить архив", "Удалить все задачи из архива без возможности восстановления?"):
            return
        clear_archive()
        self.refresh_archive()

    # ---------- КНОПКИ + и 🗑 ----------

    def open_add_modal(self):
        t = self.current_theme_cfg

        win = tk.Toplevel(self.root)
        win.title("Новая задача")
        win.geometry("420x280")
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()
        win.configure(bg=t["bg_alt"])

        container = tk.Frame(
            win,
            bg=t["card_bg"],
            bd=0,
            highlightthickness=1,
            highlightbackground=t["card_border"],
        )
        container.pack(expand=True, fill="both", padx=16, pady=16)

        lbl1 = tk.Label(
            container,
            text="Название задачи:",
            bg=t["card_bg"],
            fg=t["fg"],
            font=("Segoe UI", 10),
        )
        lbl1.pack(anchor="w", padx=14, pady=(12, 4))
        entry_title = tk.Entry(container, font=("Segoe UI", 11))
        entry_title.pack(fill="x", padx=14)

        lbl2 = tk.Label(
            container,
            text="Описание (необязательно):",
            bg=t["card_bg"],
            fg=t["fg"],
            font=("Segoe UI", 10),
        )
        lbl2.pack(anchor="w", padx=14, pady=(10, 4))
        txt_desc = Text(container, height=5, font=("Segoe UI", 9))
        txt_desc.pack(fill="both", padx=14)

        def submit():
            title = entry_title.get().strip()
            desc = txt_desc.get("1.0", END).strip()
            if not title:
                messagebox.showwarning("Ошибка", "Введите название задачи")
                return
            add_task(title, desc)
            self.refresh_tasks()
            win.destroy()

        btn_ok = tk.Button(
            container,
            text="Добавить",
            command=submit,
            bg=t["accent"],
            fg="#ffffff",
            activebackground=t["accent_soft"],
            activeforeground="#ffffff",
            relief="flat",
            padx=12,
            pady=4,
        )
        btn_ok.pack(pady=12)

    def clear_done_tasks(self):
        if not messagebox.askyesno(
            "Очистить выполненные",
            "Перенести все выполненные задачи в архив?",
        ):
            return
        move_done_to_archive()
        self.refresh_tasks()
        self.refresh_archive()

    # ---------- Hover для кнопок ----------

    def on_plus_enter(self, event):
        self.btn_add.configure(font=("Segoe UI", 21, "bold"))

    def on_plus_leave(self, event):
        self.btn_add.configure(font=("Segoe UI", 19, "bold"))


# ---------- ЗАПУСК ----------

if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = TaskApp(root)
    root.mainloop()
