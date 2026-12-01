import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from studio.charts import build_figure, columns_for_chart, save_figure
from studio.errors import DataError
from studio.gui.widgets import set_choices
from studio.session import DataSession

# name in the window and the kind used by build_figure
CHART_NAMES = {
    "histogram": "histogram",
    "punktowy": "scatter",
    "pudełkowy": "box",
    "słupkowy": "bar",
}
NO_GROUP = "(bez grup)"


class ChartTab(ttk.Frame):
    # choice of chart kind and columns that fit it

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, padding=10)
        self.session: DataSession | None = None
        # the chart that is shown now and its canvas in the window
        self.figure: Figure | None = None
        self.canvas: FigureCanvasTkAgg | None = None

        form = ttk.Frame(self)
        form.pack(fill="x")

        ttk.Label(form, text="Rodzaj wykresu").grid(row=0, column=0, sticky="w")
        self.kind_box = ttk.Combobox(form, values=list(CHART_NAMES), state="readonly", width=12)
        self.kind_box.set("histogram")
        self.kind_box.grid(row=0, column=1, sticky="w", padx=5, pady=3)
        self.kind_box.bind("<<ComboboxSelected>>", lambda event: self.update_columns())

        ttk.Label(form, text="Kolumna").grid(row=0, column=2, sticky="w")
        self.x_box = ttk.Combobox(form, state="readonly", width=24)
        self.x_box.grid(row=0, column=3, sticky="w", padx=5, pady=3)

        self.y_label = tk.StringVar(value="Druga kolumna")
        ttk.Label(form, textvariable=self.y_label).grid(row=0, column=4, sticky="w")
        self.y_box = ttk.Combobox(form, state="disabled", width=24)
        self.y_box.grid(row=0, column=5, sticky="w", padx=5, pady=3)

        # with this option the lists show every column, wrong ones are blocked with a message
        self.all_columns = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            form, text="Pokaż wszystkie kolumny", variable=self.all_columns, command=self.update_columns
        ).grid(row=1, column=0, columnspan=3, sticky="w", pady=3)

        buttons = ttk.Frame(self)
        buttons.pack(fill="x", pady=8)
        ttk.Button(buttons, text="Rysuj wykres", command=self.draw).pack(side="left")
        self.save_button = ttk.Button(buttons, text="Zapisz wykres", command=self.choose_save_path, state="disabled")
        self.save_button.pack(side="left", padx=8)

        self.result = tk.StringVar(value="Wybierz rodzaj wykresu i kolumny.")
        ttk.Label(self, textvariable=self.result).pack(anchor="w")

        # place for the chart in the window
        self.chart_area = ttk.LabelFrame(self, text="Wykres", padding=10)
        self.chart_area.pack(fill="both", expand=True, pady=(8, 0))
        self.placeholder = ttk.Label(self.chart_area, text="Tutaj pojawi się wykres.")
        self.placeholder.pack()

        self.update_columns()

    def refresh(self, session: DataSession | None) -> None:
        self.session = session
        self.update_columns()
        # an old chart would show data that is no longer current
        if self.figure is not None:
            self.clear_chart()
            self.result.set("Dane się zmieniły. Narysuj wykres jeszcze raz.")

    def chart_kind(self) -> str:
        return CHART_NAMES[self.kind_box.get()]

    def update_columns(self) -> None:
        kind = self.chart_kind()
        if self.session is None:
            first, second = [], []
        elif self.all_columns.get():
            every = [str(column) for column in self.session.current.columns]
            first = every
            second = every if kind in ("scatter", "box") else []
        else:
            first, second = columns_for_chart(self.session.current, kind)

        set_choices(self.x_box, first)

        if kind == "scatter":
            self.y_label.set("Oś Y")
            set_choices(self.y_box, second)
            self.y_box.configure(state="readonly")
        elif kind == "box":
            self.y_label.set("Grupy")
            set_choices(self.y_box, [NO_GROUP] + second)
            self.y_box.configure(state="readonly")
        else:
            self.y_label.set("Druga kolumna")
            set_choices(self.y_box, [])
            self.y_box.configure(state="disabled")

    def second_column(self) -> str | None:
        value = self.y_box.get()
        if value in ("", NO_GROUP):
            return None
        return value

    def draw(self) -> None:
        if self.session is None:
            messagebox.showinfo("Brak danych", "Najpierw wczytaj plik CSV.")
            return
        if self.x_box.get() == "":
            messagebox.showwarning("Brak kolumny", "Żadna kolumna nie pasuje do tego wykresu. Wybierz inny rodzaj wykresu.")
            return
        try:
            fig = build_figure(self.session.current, self.chart_kind(), self.x_box.get(), self.second_column())
        except DataError as error:
            messagebox.showwarning("Wykres zablokowany", str(error))
            return
        self.show_figure(fig)
        self.result.set(f"Wykres gotowy: {fig.axes[0].get_title()}")

    def show_figure(self, fig: Figure) -> None:
        # the previous canvas is removed first, so only one chart is in the window
        self.clear_chart()
        self.placeholder.pack_forget()
        self.canvas = FigureCanvasTkAgg(fig, master=self.chart_area)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.figure = fig
        self.save_button.configure(state="normal")

    def clear_chart(self) -> None:
        if self.canvas is not None:
            self.canvas.get_tk_widget().destroy()
        self.canvas = None
        self.figure = None
        self.save_button.configure(state="disabled")
        self.placeholder.pack()

    def choose_save_path(self) -> None:
        path = filedialog.asksaveasfilename(
            title="Zapisz wykres",
            defaultextension=".png",
            initialfile="wykres.png",
            filetypes=[("Obraz PNG", "*.png"), ("Dokument PDF", "*.pdf"), ("Grafika SVG", "*.svg")],
        )
        if path:
            self.export_chart(Path(path))

    def export_chart(self, path: Path) -> bool:
        if self.figure is None:
            messagebox.showinfo("Brak wykresu", "Najpierw narysuj wykres.")
            return False
        try:
            save_figure(self.figure, path)
        except DataError as error:
            messagebox.showerror("Nie udało się zapisać wykresu", str(error))
            return False
        messagebox.showinfo("Zapisano", f"Wykres zapisano w pliku {path.name}.")
        return True