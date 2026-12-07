import tkinter as tk
from pathlib import Path

import pytest

from studio.gui.app import App

SAMPLES = Path(__file__).parent.parent / "samples"


@pytest.fixture
def app():
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("brak ekranu do uruchomienia okna")
    # the window is not shown during tests
    root.withdraw()
    window = App(root)
    yield window
    root.destroy()


@pytest.fixture
def messages(monkeypatch):
    # messages are saved in a list instead of opening a window
    shown = []
    for name in ("showerror", "showwarning", "showinfo"):
        monkeypatch.setattr(f"tkinter.messagebox.{name}", lambda title, text: shown.append(text))
    return shown


def values(box) -> list[str]:
    return list(box.cget("values"))


def test_wrong_file_does_not_close_app(app, messages):
    assert app.load_file(SAMPLES / "zly_wiersz.csv") is False
    assert app.session is None
    assert "wadliwy wiersz" in messages[0]
    assert app.root.winfo_exists()


def test_wrong_file_keeps_previous_data(app, messages):
    app.load_file(SAMPLES / "braki.csv")
    app.load_file(SAMPLES / "nie_ma_takiego.csv")
    assert app.source.name == "braki.csv"
    assert len(app.session.current) == 9


def test_lists_refresh_after_loading_other_file(app):
    app.load_file(SAMPLES / "braki.csv")
    assert values(app.chart_tab.x_box) == ["wiek", "dochod"]
    app.load_file(SAMPLES / "stala.csv")
    # rok has only one value, so it is not on the list
    assert values(app.chart_tab.x_box) == ["wiek", "dochod"]
    assert "rok" not in values(app.chart_tab.x_box)
    assert "Plik: stala.csv" in app.status.get()


def test_new_column_appears_after_operation(app):
    app.load_file(SAMPLES / "braki.csv")
    app.cleaning_tab.operation_box.set("Oznacz wartości odstające")
    app.cleaning_tab.update_fields()
    app.cleaning_tab.column_box.set("dochod")
    app.cleaning_tab.run()
    app.chart_tab.kind_box.set("słupkowy")
    app.chart_tab.update_columns()
    assert "dochod_outlier" in values(app.chart_tab.x_box)


def test_column_list_follows_operation(app):
    app.load_file(SAMPLES / "braki.csv")
    app.cleaning_tab.operation_box.set("Uzupełnij braki")
    app.cleaning_tab.update_fields()
    assert values(app.cleaning_tab.column_box) == ["wiek", "kategoria"]


def test_reset_brings_back_raw_data(app):
    app.load_file(SAMPLES / "braki.csv")
    app.cleaning_tab.run()
    assert len(app.session.current) == 8
    app.reset()
    assert len(app.session.current) == 9


def test_text_column_chart_is_blocked(app, messages):
    app.load_file(SAMPLES / "braki.csv")
    app.chart_tab.all_columns.set(True)
    app.chart_tab.update_columns()
    app.chart_tab.x_box.set("miasto")
    app.chart_tab.draw()
    assert "nie jest liczbowa" in messages[0]


def test_buttons_without_file_show_message(app, messages):
    app.cleaning_tab.run()
    app.chart_tab.draw()
    assert messages == ["Najpierw wczytaj plik CSV.", "Najpierw wczytaj plik CSV."]



def draw_histogram(app) -> None:
    app.load_file(SAMPLES / "braki.csv")
    app.chart_tab.kind_box.set("histogram")
    app.chart_tab.update_columns()
    app.chart_tab.x_box.set("wiek")
    app.chart_tab.draw()


def test_chart_is_embedded_in_window(app):
    draw_histogram(app)
    assert app.chart_tab.canvas is not None
    assert app.chart_tab.canvas.get_tk_widget().winfo_exists()


def test_previous_chart_is_removed(app):
    draw_histogram(app)
    old_widget = app.chart_tab.canvas.get_tk_widget()
    app.chart_tab.draw()
    assert not old_widget.winfo_exists()
    assert app.chart_tab.canvas.get_tk_widget().winfo_exists()


def test_chart_is_cleared_after_data_change(app):
    draw_histogram(app)
    app.cleaning_tab.run()
    assert app.chart_tab.canvas is None
    assert "Narysuj wykres jeszcze raz" in app.chart_tab.result.get()


def test_export_chart_png_and_svg(app, messages, tmp_path):
    draw_histogram(app)
    assert app.chart_tab.export_chart(tmp_path / "wykres.png") is True
    assert app.chart_tab.export_chart(tmp_path / "wykres.svg") is True
    assert (tmp_path / "wykres.png").stat().st_size > 0
    assert (tmp_path / "wykres.svg").stat().st_size > 0


def test_save_without_chart_shows_message(app, messages, tmp_path):
    app.load_file(SAMPLES / "braki.csv")
    assert app.chart_tab.export_chart(tmp_path / "wykres.png") is False
    assert messages == ["Najpierw narysuj wykres."]


def test_exported_csv_can_be_loaded_again(app, messages, tmp_path):
    app.load_file(SAMPLES / "braki.csv")
    app.cleaning_tab.run()
    path = tmp_path / "cleaned.csv"
    assert app.export_csv(path) is True
    assert app.load_file(path) is True
    assert len(app.session.current) == 8


def test_write_error_does_not_close_app(app, messages, tmp_path):
    app.load_file(SAMPLES / "braki.csv")
    assert app.export_csv(tmp_path / "nie_ma_folderu" / "cleaned.csv") is False
    assert "Nie udało się zapisać" in messages[0]
    assert app.root.winfo_exists()


def test_export_report_from_window(app, messages, tmp_path):
    app.load_file(SAMPLES / "braki.csv")
    app.cleaning_tab.run()
    path = tmp_path / "raport_zmian.txt"
    assert app.export_report(path) is True
    assert "WYKONANE OPERACJE" in path.read_text(encoding="utf-8")