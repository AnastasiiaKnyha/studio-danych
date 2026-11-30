from pathlib import Path

import pytest

from studio.charts import columns_for_chart
from studio.errors import DataError
from studio.operations import Choice, check_operation, columns_for_operation, run_operation
from studio.params import parse_factor, parse_number
from studio.session import DataSession

SAMPLES = Path(__file__).parent.parent / "samples"


def braki_session() -> DataSession:
    return DataSession.from_csv(SAMPLES / "braki.csv")


def test_parse_number_accepts_comma_and_empty():
    assert parse_number("1,5", "min") == 1.5
    assert parse_number("  ", "min") is None


def test_parse_number_refuses_text():
    with pytest.raises(DataError, match="musi być liczbą"):
        parse_number("abc", "min")


def test_factor_must_be_positive():
    with pytest.raises(DataError, match="większą od zera"):
        parse_factor("0")


def test_columns_for_missing_values():
    frame = braki_session().current
    assert columns_for_operation(frame, "Uzupełnij braki") == ["wiek", "kategoria"]


def test_columns_for_range_are_numeric():
    frame = braki_session().current
    assert columns_for_operation(frame, "Usuń rekordy spoza zakresu") == ["wiek", "dochod"]


def test_operation_without_column_is_refused():
    with pytest.raises(DataError, match="Wybierz kolumnę"):
        run_operation(braki_session(), Choice("Uzupełnij braki"))


def test_unknown_operation_is_refused():
    with pytest.raises(DataError, match="Wybierz operację"):
        run_operation(braki_session(), Choice("Coś innego", "wiek"))


def test_check_does_not_change_data():
    session = braki_session()
    count = check_operation(session, Choice("Usuń rekordy spoza zakresu", "wiek", minimum="0", maximum="120"))
    assert count == 1
    assert len(session.current) == 9
    assert session.log == []


def test_run_operation_changes_data_and_log():
    session = braki_session()
    changed = run_operation(session, Choice("Usuń rekordy spoza zakresu", "wiek", minimum="0", maximum="120"))
    assert changed == 1
    assert len(session.current) == 8
    assert len(session.log) == 1


def test_wrong_range_from_fields_is_refused():
    session = braki_session()
    with pytest.raises(DataError, match="większa niż górna"):
        run_operation(session, Choice("Usuń rekordy spoza zakresu", "wiek", minimum="120", maximum="0"))


def test_columns_for_chart_change_with_kind():
    frame = braki_session().current
    assert columns_for_chart(frame, "histogram") == (["wiek", "dochod"], [])
    first, second = columns_for_chart(frame, "box")
    assert "kategoria" in second