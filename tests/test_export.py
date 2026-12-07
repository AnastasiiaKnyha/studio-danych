from pathlib import Path

import pandas as pd
import pytest

from studio.charts import histogram_figure, save_figure
from studio.errors import DataError
from studio.export import save_csv, save_text
from studio.loading import load_csv
from studio.report import build_report
from studio.session import DataSession

SAMPLES = Path(__file__).parent.parent / "samples"


def small_frame() -> pd.DataFrame:
    # a number with a missing value, polish text and a true or false column
    return pd.DataFrame({
        "wiek": [34.0, None, 45.0, 51.0],
        "miasto": ["Opole", "Łódź", "Kraków", "Gdańsk"],
        "odstajacy": [False, True, False, False],
    })


def test_saved_csv_can_be_read_again(tmp_path):
    frame = small_frame()
    path = tmp_path / "cleaned.csv"
    save_csv(frame, path)
    again = load_csv(path)
    pd.testing.assert_frame_equal(again, frame)


def test_csv_needs_csv_extension(tmp_path):
    with pytest.raises(DataError, match="rozszerzenie .csv"):
        save_csv(small_frame(), tmp_path / "cleaned.xlsx")


def test_empty_data_is_not_saved(tmp_path):
    with pytest.raises(DataError, match="Brak rekordów"):
        save_csv(small_frame().head(0), tmp_path / "cleaned.csv")


def test_write_error_has_clear_message(tmp_path):
    # the folder does not exist, so the file can not be written
    with pytest.raises(DataError, match="Nie udało się zapisać"):
        save_csv(small_frame(), tmp_path / "nie_ma_folderu" / "cleaned.csv")


def test_saved_charts_can_be_opened(tmp_path):
    fig = histogram_figure(small_frame(), "wiek")
    save_figure(fig, tmp_path / "wykres.png")
    save_figure(fig, tmp_path / "wykres.pdf")
    save_figure(fig, tmp_path / "wykres.svg")
    # every format starts with its own signature
    assert (tmp_path / "wykres.png").read_bytes().startswith(b"\x89PNG")
    assert (tmp_path / "wykres.pdf").read_bytes().startswith(b"%PDF")
    assert "<svg" in (tmp_path / "wykres.svg").read_text(encoding="utf-8")


def test_chart_write_error_has_clear_message(tmp_path):
    fig = histogram_figure(small_frame(), "wiek")
    with pytest.raises(DataError, match="Nie udało się zapisać"):
        save_figure(fig, tmp_path / "nie_ma_folderu" / "wykres.png")


def test_report_from_window_lists_operations(tmp_path):
    session = DataSession.from_csv(SAMPLES / "braki.csv")
    session.remove_duplicates()
    text = build_report(session, SAMPLES / "braki.csv")
    assert "Reguły zostały wybrane w oknie aplikacji" in text
    assert "Usunięcie pełnych duplikatów" in text

    path = tmp_path / "raport_zmian.txt"
    save_text(text, path)
    assert path.read_text(encoding="utf-8") == text