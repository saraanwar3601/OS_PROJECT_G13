"""
/****************************************************************
 Class ModulePage  (ABSTRACT, subclass of BasePage)
 Implemented by: All members (shared UI)
 Purpose : The common layout of the 4 module screens:
             1. Score card  - HealthModule.calculate_score() + describe()
             2. Form card   - Add X | Update X | Delete X | Clear Form
                              (X = Meal / Log / Workout / Friend, the same
                               words as the class diagram methods
                               add_meal(), modify_meal(), delete_meal() ...)
             3. Find bar    - find_X(int) by ID or find_X(str) by text
                              (the OVERLOADED find method)
             4. Records table (click a row to edit it)
             5. Tools card  - module-specific SRS features
           Subclasses override the abstract hooks below
           (template-method pattern + polymorphism).
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
import tkinter as tk
from abc import abstractmethod
from tkinter import ttk

from youthvital.gui import widgets
from youthvital.gui.base_page import BasePage
from youthvital.gui.theme import COLORS, MODULE_COLORS, font
from youthvital.utils import today_str


class ModulePage(BasePage):
    MODULE_KEY = ""
    SUBTITLE = ""
    FORM_TITLE = ""
    RECORD = "Entry"            # Meal / Log / Workout / Friend
    FIND_HINT = "ID or text"

    def __init__(self, parent, app):
        self._module = app.dashboard.get_module(self.MODULE_KEY)
        self._colors = MODULE_COLORS[self.MODULE_KEY]
        self._vars = {}
        self._selected_id = None
        self._filter = None                     # list of records from a str find, or None
        super().__init__(parent, app)

    # ---------------------------------------------------------------- layout
    def build(self):
        self.make_header(self._module.name, self.SUBTITLE, back_to="dashboard", accent=self._colors["main"])
        self._scroll = widgets.ScrollableFrame(self)
        self._scroll.pack(fill="both", expand=True)
        body = self._scroll.inner

        # 1. score card
        card = widgets.RoundedCard(body, color=self._colors["light"], padding=16)
        card.pack(fill="x", padx=16, pady=(6, 10))
        row = tk.Frame(card.inner, bg=self._colors["light"])
        row.pack(fill="x")
        self._ring = widgets.ProgressRing(row, size=108, thickness=11, color=self._colors["main"], track="white",
                                          bg=self._colors["light"], sub_text="score")
        self._ring.pack(side="left")
        info = tk.Frame(row, bg=self._colors["light"])
        info.pack(side="left", fill="both", expand=True, padx=(14, 0))
        self._status = tk.Label(info, bg=self._colors["light"], fg=self._colors["main"], font=font(14, "bold"), anchor="w")
        self._status.pack(fill="x")
        self._summary = tk.Label(info, bg=self._colors["light"], fg=COLORS["text"], font=font(9), anchor="w",
                                 justify="left", wraplength=230)
        self._summary.pack(fill="x", pady=(2, 6))
        self._advice = tk.Label(info, bg=self._colors["light"], fg=COLORS["muted"], font=font(9), anchor="w",
                                justify="left", wraplength=230)
        self._advice.pack(fill="x")
        tk.Label(card.inner, text=f"Developed by {self._module.developer} ({self._module.matric})",
                 bg=self._colors["light"], fg=COLORS["muted"], font=font(8), anchor="w").pack(fill="x", pady=(8, 0))

        # optional card above the form (Social uses it for the check-in)
        self.build_top(body)

        # 2. form card
        form_card = widgets.RoundedCard(body, padding=16)
        form_card.pack(fill="x", padx=16, pady=(0, 10))
        self.section_title(form_card.inner, self.FORM_TITLE,
                           f"Fill in the form and press Add {self.RECORD}. To change or remove one, click it in the table first.")
        form = tk.Frame(form_card.inner, bg=COLORS["card"])
        form.pack(fill="x")
        form.columnconfigure(0, weight=1, uniform="f")
        form.columnconfigure(1, weight=1, uniform="f")
        self.build_form(form)
        actions = tk.Frame(form_card.inner, bg=COLORS["card"])
        actions.pack(fill="x", pady=(12, 0))
        actions.columnconfigure(0, weight=1, uniform="a")
        actions.columnconfigure(1, weight=1, uniform="a")
        specs = [(f"Add {self.RECORD}", self.on_add, self._colors["main"], COLORS["dark"], "white"),
                 (f"Update {self.RECORD}", self.on_update, COLORS["dark"], COLORS["primary"], "white"),
                 (f"Delete {self.RECORD}", self.on_delete, COLORS["danger_light"], COLORS["danger"], COLORS["danger"]),
                 ("Clear Form", self.on_clear, COLORS["line"], "#D8D3E6", COLORS["text"])]
        for i, (label, cmd, bg, hover, fg) in enumerate(specs):
            widgets.RoundedButton(actions, label, cmd, bg=bg, hover=hover, fg=fg, height=36, radius=18,
                                  font_size=9, width=60).grid(row=i // 2, column=i % 2, sticky="ew", padx=2, pady=2)
        self._feedback = tk.Label(form_card.inner, text="", bg=COLORS["card"], fg=COLORS["success"],
                                  font=font(9, "bold"), anchor="w")
        self._feedback.pack(fill="x", pady=(6, 0))

        # 3 + 4. find bar and table
        table_card = widgets.RoundedCard(body, padding=16)
        table_card.pack(fill="x", padx=16, pady=(0, 10))
        self.section_title(table_card.inner, f"Your {self.RECORD.lower()}s",
                           f"Find by number (ID) or by text ({self.FIND_HINT}).")
        find_row = tk.Frame(table_card.inner, bg=COLORS["card"])
        find_row.pack(fill="x", pady=(0, 8))
        self._find_var = tk.StringVar()
        entry = widgets.styled_entry(find_row, self._find_var, width=12)
        entry.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 6))
        entry.bind("<Return>", lambda e: self.on_find())
        widgets.RoundedButton(find_row, f"Find {self.RECORD}", self.on_find, bg=self._colors["main"],
                              hover=COLORS["dark"], height=32, radius=16, font_size=9, width=110).pack(side="left")
        widgets.RoundedButton(find_row, "Show All", self.on_show_all, bg=COLORS["line"], fg=COLORS["text"],
                              hover="#D8D3E6", height=32, radius=16, font_size=9, width=80).pack(side="left", padx=(6, 0))
        columns = self.get_columns()
        self._tree = ttk.Treeview(table_card.inner, columns=[c[0] for c in columns], show="headings", height=6,
                                  selectmode="browse")
        for key, heading, width in columns:
            self._tree.heading(key, text=heading)
            self._tree.column(key, width=width, minwidth=30, anchor="w", stretch=True)
        self._tree.tag_configure("warn", foreground=COLORS["danger"])
        self._tree.pack(fill="x")
        self._tree.bind("<<TreeviewSelect>>", self.on_select)

        # 5. tools
        tools = widgets.RoundedCard(body, padding=16)
        tools.pack(fill="x", padx=16, pady=(0, 18))
        self.build_tools(tools.inner)

    # ---------------------------------------------------------------- helpers for subclasses
    def add_field(self, parent, row, col, label, key, kind="entry", values=None, default="", span=1, low=0, high=100):
        var = tk.StringVar(value=str(default))
        self._vars[key] = var
        cell = tk.Frame(parent, bg=parent.cget("bg"))
        cell.grid(row=row, column=col, columnspan=span, sticky="ew", padx=3, pady=3)
        widgets.field_label(cell, label).pack(fill="x")
        if kind == "combo":
            widget = widgets.styled_combo(cell, var, values)
            widget.pack(fill="x", pady=(2, 0), ipady=2)
        elif kind == "spin":
            widget = widgets.styled_spin(cell, var, low, high)
            widget.pack(fill="x", pady=(2, 0), ipady=2)
        else:
            widget = widgets.styled_entry(cell, var, width=10)
            widget.pack(fill="x", pady=(2, 0), ipady=5)
        return widget

    def set_values(self, **values):
        for key, value in values.items():
            if key in self._vars:
                self._vars[key].set("" if value is None else str(value))

    def get_values(self):
        return {key: var.get().strip() for key, var in self._vars.items()}

    def tool_label(self, parent, text="", bold=False, color=None, size=9):
        lbl = tk.Label(parent, text=text, bg=parent.cget("bg"), fg=color or COLORS["text"],
                       font=font(size, "bold" if bold else "normal"), anchor="w", justify="left", wraplength=380)
        lbl.pack(fill="x")
        return lbl

    def small_button(self, parent, text, command, width=130):
        btn = widgets.RoundedButton(parent, text, command, bg=self._colors["main"], hover=COLORS["dark"],
                                    height=32, radius=16, font_size=9, width=width)
        btn.pack(side="left", padx=(0, 6))
        return btn

    def spacer(self, parent, h=10):
        tk.Frame(parent, height=h, bg=parent.cget("bg")).pack()

    def flash(self, text, color=None):
        self._feedback.configure(text=text, fg=color or COLORS["success"])
        self.after(3500, lambda: self._feedback.winfo_exists() and self._feedback.configure(text=""))

    # ---------------------------------------------------------------- commands (same on every module page)
    def on_add(self):
        try:
            record = self.add_record(self.read_form())
        except (ValueError, KeyError, TypeError) as error:
            self.warn(str(error).strip("'\""))
            return
        self.on_clear()
        self.refresh()
        self.flash(f"✓ {self.RECORD} {self.record_id(record)} added")

    def on_update(self):
        if self._selected_id is None:
            self.warn(f"Select a {self.RECORD.lower()} in the table first, then press Update {self.RECORD}.",
                      f"No {self.RECORD.lower()} selected")
            return
        try:
            self.modify_record(self._selected_id, self.read_form())
        except (ValueError, KeyError, TypeError) as error:
            self.warn(str(error).strip("'\""))
            return
        rid = self._selected_id
        self.on_clear()
        self.refresh()
        self.flash(f"✓ {self.RECORD} {rid} updated")

    def on_delete(self):
        if self._selected_id is None:
            self.warn(f"Select a {self.RECORD.lower()} in the table first, then press Delete {self.RECORD}.",
                      f"No {self.RECORD.lower()} selected")
            return
        if not self.confirm(f"Delete {self.RECORD.lower()} {self._selected_id}? This cannot be undone."):
            return
        rid = self._selected_id
        self.delete_record(rid)
        self.on_clear()
        self.refresh()
        self.flash(f"✓ {self.RECORD} {rid} deleted")

    def on_clear(self):
        self._selected_id = None
        if self._tree.selection():
            self._tree.selection_remove(self._tree.selection())
        self.clear_form()
        self._feedback.configure(text="")

    def on_select(self, _event=None):
        sel = self._tree.selection()
        if not sel:
            return
        record = self.record_by_iid(sel[0])
        if record is not None:
            self._selected_id = self.record_id(record)
            self.fill_form(record)
            self._feedback.configure(text=f"Editing {self.RECORD.lower()} {self._selected_id} - press Update or Delete",
                                     fg=COLORS["primary"])

    def on_find(self):
        """Uses the OVERLOADED find method: int -> one record by ID, str -> list of matches."""
        query = self._find_var.get().strip()
        if not query:
            self.warn(f"Type an ID number or some text to find a {self.RECORD.lower()}.")
            return
        if query.isdigit():
            record = self.find_record(int(query))
            if record is None:
                self.warn(f"{self.RECORD} {query} was not found.", "Not found")
                return
            self._filter = None
            self.refresh()
            self._tree.selection_set(self.iid_of(record))
            self._tree.see(self.iid_of(record))
            self.on_select()
        else:
            self._filter = self.find_record(query)
            self.refresh()
            self.flash(f"{len(self._filter)} {self.RECORD.lower()}(s) match '{query}'", COLORS["primary"])

    def on_show_all(self):
        self._filter = None
        self._find_var.set("")
        self.refresh()

    def select_record(self, rid):
        """Select a row programmatically (used by the screenshot/test tool)."""
        record = self.find_record(rid)
        self._tree.selection_set(self.iid_of(record))
        self.on_select()

    def iid_of(self, record):
        return str(self.record_id(record))

    def record_by_iid(self, iid):
        key = int(iid) if iid.isdigit() else iid
        return self.find_record(key)

    # ---------------------------------------------------------------- refresh
    def refresh(self):
        score = self._module.calculate_score()
        self._ring.set_value(round(score))
        self._status.configure(text=self.status_text(score))
        self._summary.configure(text=self._module.summary())
        self._advice.configure(text=self._module.advice())
        self._tree.delete(*self._tree.get_children())
        records = self._filter if self._filter is not None else self.all_records()
        for r in records:
            self._tree.insert("", "end", iid=self.iid_of(r), values=self.record_row(r), tags=self.record_tags(r))
        self.refresh_tools()

    def status_text(self, score):
        day = self._module.score_day()
        return f"{self._module.status_label(score)} · {'Today' if day == today_str() else day}"

    def record_tags(self, record):
        return ()

    def build_top(self, body):
        """Optional extra card above the form (override if needed)."""

    # ---------------------------------------------------------------- abstract hooks
    @abstractmethod
    def build_form(self, form): ...

    @abstractmethod
    def read_form(self): ...

    @abstractmethod
    def fill_form(self, record): ...

    @abstractmethod
    def clear_form(self): ...

    @abstractmethod
    def get_columns(self): ...

    @abstractmethod
    def all_records(self): ...

    @abstractmethod
    def record_id(self, record): ...

    @abstractmethod
    def record_row(self, record): ...

    @abstractmethod
    def add_record(self, data): ...

    @abstractmethod
    def modify_record(self, rid, data): ...

    @abstractmethod
    def delete_record(self, rid): ...

    @abstractmethod
    def find_record(self, query): ...

    @abstractmethod
    def build_tools(self, parent): ...

    def refresh_tools(self):
        """Update the tools card (optional override)."""
