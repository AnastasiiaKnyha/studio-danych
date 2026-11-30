import tkinter as tk
from collections.abc import Callable
from tkinter import messagebox, ttk

from studio.errors import DataError
from studio.gui.widgets import DataTable, set_choices
from studio.operations import FILL_STRATEGIES, OPERATIONS, Choice, check_operation, columns_for_operation, run_operation
from studio.session import DataSession


class CleaningTab(ttk.Frame):
    # choice of operation, column and parameters, and the log of changes

    def __init__(self, master: tk.Misc, on_change: Callable[[], None]) -> None:
        super().__init__(master, padding=10)
        # the window gives a function to call after every change of data
        self.on_change = on_change
        self.session: DataSession | None = None

        form = ttk.Frame(self)
        form.pack(fill="x")

        ttk.Label(form, text="Operacja").grid(row=0, column=0, sticky="w")
        self.operation_box = ttk.Combobox(form, values=list(OPERATIONS), state="readonly", width=32)
        self.operation_box.set("Usuń pełne duplikaty")
        self.operation_box.grid(row=0, column=1, sticky="w", padx=5, pady=3)
        self.operation_box.bind("<<ComboboxSelected>>", lambda event: self.update_fields())

        ttk.Label(form, text="Kolumna").grid(row=0, column=2, sticky="w")
        self.column_box = ttk.Combobox(form, state="readonly", width=24)
        self.column_box.grid(row=0, column=3, sticky="w", padx=5, pady=3)

        ttk.Label(form, text="Strategia braków").grid(row=1, column=0, sticky="w")
        self.strategy_box = ttk.Combobox(form, values=FILL_STRATEGIES, state="readonly", width=10)
        self.strategy_box.set("median")
        self.strategy_box.grid(row=1, column=1, sticky="w", padx=5, pady=3)

        ttk.Label(form, text="Zakres min").grid(row=1, column=2, sticky="w")
        self.min_entry = ttk.Entry(form, width=10)
        self.min_entry.grid(row=1, column=3, sticky="w", padx=5, pady=3)

        ttk.Label(form, text="max").grid(row=1, column=4, sticky="w")
        self.max_entry = ttk.Entry(form, width=10)
        self.max_entry.grid(row=1, column=5, sticky="w", padx=5, pady=3)

        ttk.Label(form, text="k dla IQR").grid(row=1, column=6, sticky="w")
        self.factor_entry = ttk.Entry(form, width=6)
        self.factor_entry.insert(0, "1.5")
        self.factor_entry.grid(row=1, column=7, sticky="w", padx=5, pady=3)

        buttons = ttk.Frame(self)
        buttons.pack(fill="x", pady=8)
        self.check_button = ttk.Button(buttons, text="Sprawdź bez zmian", command=self.check)
        self.check_button.pack(side="left")
        ttk.Button(buttons, text="Wykonaj operację", command=self.run).pack(side="left", padx=8)

        self.result = tk.StringVar(value="Wybierz operację i kolumnę.")
        ttk.Label(self, textvariable=self.result).pack(anchor="w", pady=(0, 6))

        ttk.Label(self, text="Dziennik zmian").pack(anchor="w")
        self.log_table = DataTable(self, height=10)
        self.log_table.pack(fill="both", expand=True)

        self.update_fields()

    def refresh(self, session: DataSession | None) -> None:
        self.session = session
        self.update_fields()
        if session is None or not session.log:
            self.log_table.clear()
        else:
            self.log_table.show(session.log_table())

    def update_fields(self) -> None:
        # only fields needed by the chosen operation are active
        kind = OPERATIONS[self.operation_box.get()]
        if self.session is None or kind == "none":
            set_choices(self.column_box, [])
        else:
            set_choices(self.column_box, columns_for_operation(self.session.current, self.operation_box.get()))

        self.column_box.configure(state="disabled" if kind == "none" else "readonly")
        self.strategy_box.configure(state="readonly" if self.operation_box.get() == "Uzupełnij braki" else "disabled")
        for entry in (self.min_entry, self.max_entry):
            entry.configure(state="normal" if kind == "range" else "disabled")
        self.factor_entry.configure(state="normal" if kind == "outlier" else "disabled")
        self.check_button.configure(state="normal" if kind in ("range", "outlier") else "disabled")

        if self.session is not None and kind != "none" and self.column_box.get() == "":
            self.result.set("Żadna kolumna nie pasuje do tej operacji w bieżących danych.")

    def read_choice(self) -> Choice:
        return Choice(
            operation=self.operation_box.get(),
            column=self.column_box.get(),
            strategy=self.strategy_box.get(),
            minimum=self.min_entry.get(),
            maximum=self.max_entry.get(),
            factor=self.factor_entry.get(),
        )

    def check(self) -> None:
        if self.session is None:
            messagebox.showinfo("Brak danych", "Najpierw wczytaj plik CSV.")
            return
        try:
            count = check_operation(self.session, self.read_choice())
        except DataError as error:
            messagebox.showwarning("Nie można sprawdzić", str(error))
            return
        self.result.set(f"Reguła obejmuje {count} rekordów. Dane się nie zmieniły.")

    def run(self) -> None:
        if self.session is None:
            messagebox.showinfo("Brak danych", "Najpierw wczytaj plik CSV.")
            return
        choice = self.read_choice()
        try:
            changed = run_operation(self.session, choice)
        except DataError as error:
            messagebox.showwarning("Nie można wykonać operacji", str(error))
            return
        # the whole window refreshes, because the data has changed
        self.on_change()
        self.result.set(f"{choice.operation}: zmienione rekordy {changed}.")