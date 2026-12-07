import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from studio.errors import DataError
from studio.export import save_csv, save_text
from studio.gui.chart_tab import ChartTab
from studio.gui.cleaning_tab import CleaningTab
from studio.gui.data_tab import DataTab
from studio.gui.profile_tab import ProfileTab
from studio.report import build_report
from studio.session import DataSession


class App:
    # main window, it keeps the session and refreshes all tabs after every change

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.session: DataSession | None = None
        self.source: Path | None = None

        root.title("Studio jakości danych")
        root.geometry("1100x800")
        # an unexpected error is shown in a window and the app keeps working
        root.report_callback_exception = self.show_unexpected_error

        toolbar = ttk.Frame(root, padding=(10, 8))
        toolbar.pack(fill="x")
        ttk.Button(toolbar, text="Wczytaj CSV", command=self.choose_file).pack(side="left")
        ttk.Button(toolbar, text="Przywróć dane surowe", command=self.reset).pack(side="left", padx=8)
        ttk.Button(toolbar, text="Zapisz CSV", command=self.choose_csv_path).pack(side="left")
        ttk.Button(toolbar, text="Zapisz raport zmian", command=self.choose_report_path).pack(side="left", padx=8)

        notebook = ttk.Notebook(root)
        notebook.pack(fill="both", expand=True, padx=10)
        self.data_tab = DataTab(notebook)
        self.profile_tab = ProfileTab(notebook)
        self.cleaning_tab = CleaningTab(notebook, self.refresh)
        self.chart_tab = ChartTab(notebook)
        notebook.add(self.data_tab, text="Dane")
        notebook.add(self.profile_tab, text="Profil")
        notebook.add(self.cleaning_tab, text="Czyszczenie")
        notebook.add(self.chart_tab, text="Wykresy")

        self.status = tk.StringVar(value="Wczytaj plik CSV, żeby zacząć.")
        ttk.Label(root, textvariable=self.status, relief="sunken", padding=(10, 3)).pack(fill="x", side="bottom")

    def choose_file(self) -> None:
        path = filedialog.askopenfilename(
            title="Wybierz plik CSV",
            filetypes=[("Pliki CSV", "*.csv"), ("Wszystkie pliki", "*.*")],
        )
        # empty text means the user closed the dialog
        if path:
            self.load_file(Path(path))

    def load_file(self, path: Path) -> bool:
        try:
            session = DataSession.from_csv(path)
        except DataError as error:
            # the old data stays, the app does not close
            messagebox.showerror("Nie udało się wczytać pliku", str(error))
            return False
        self.session = session
        self.source = path
        self.refresh()
        return True

    def choose_csv_path(self) -> None:
        path = filedialog.asksaveasfilename(
            title="Zapisz oczyszczone dane",
            defaultextension=".csv",
            initialfile="cleaned.csv",
            filetypes=[("Pliki CSV", "*.csv")],
        )
        if path:
            self.export_csv(Path(path))

    def export_csv(self, path: Path) -> bool:
        if self.session is None:
            messagebox.showinfo("Brak danych", "Najpierw wczytaj plik CSV.")
            return False
        try:
            save_csv(self.session.current, path)
        except DataError as error:
            messagebox.showerror("Nie udało się zapisać danych", str(error))
            return False
        messagebox.showinfo("Zapisano", f"Zapisano {len(self.session.current)} rekordów w pliku {path.name}.")
        return True

    def choose_report_path(self) -> None:
        path = filedialog.asksaveasfilename(
            title="Zapisz raport zmian",
            defaultextension=".txt",
            initialfile="raport_zmian.txt",
            filetypes=[("Plik tekstowy", "*.txt")],
        )
        if path:
            self.export_report(Path(path))

    def export_report(self, path: Path) -> bool:
        if self.session is None or self.source is None:
            messagebox.showinfo("Brak danych", "Najpierw wczytaj plik CSV.")
            return False
        try:
            save_text(build_report(self.session, self.source), path)
        except DataError as error:
            messagebox.showerror("Nie udało się zapisać raportu", str(error))
            return False
        messagebox.showinfo("Zapisano", f"Raport zmian zapisano w pliku {path.name}.")
        return True

    def reset(self) -> None:
        if self.session is None:
            messagebox.showinfo("Brak danych", "Najpierw wczytaj plik CSV.")
            return
        self.session.reset()
        self.refresh()

    def refresh(self) -> None:
        # every tab gets the same session and updates its lists and tables
        for tab in (self.data_tab, self.profile_tab, self.cleaning_tab, self.chart_tab):
            tab.refresh(self.session)
        self.update_status()

    def update_status(self) -> None:
        if self.session is None or self.source is None:
            self.status.set("Wczytaj plik CSV, żeby zacząć.")
            return
        self.status.set(
            f"Plik: {self.source.name}    Rekordy surowe: {len(self.session.raw)}    "
            f"Rekordy bieżące: {len(self.session.current)}    Wpisy w dzienniku: {len(self.session.log)}"
        )

    def show_unexpected_error(self, error_type, error, trace) -> None:
        messagebox.showerror("Nieoczekiwany błąd", f"{error}\nSpróbuj ponownie albo wczytaj plik jeszcze raz.")


def main() -> None:
    root = tk.Tk()
    app = App(root)
    # optional file name, for example python3 app.py dane/housing.csv
    if len(sys.argv) > 1:
        app.load_file(Path(sys.argv[1]))
    root.mainloop()