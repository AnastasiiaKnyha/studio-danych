from pathlib import Path

import pandas as pd

from studio.errors import DataError


def write_error_message(path: Path, error: OSError) -> str:
    reason = error.strerror or str(error)
    return (
        f"Nie udało się zapisać pliku {path.name}. "
        f"Sprawdź, czy folder istnieje i czy masz prawo zapisu. Szczegóły: {reason}"
    )


def save_csv(frame: pd.DataFrame, path: Path) -> None:
    if path.suffix.lower() != ".csv":
        raise DataError("Plik z danymi musi mieć rozszerzenie .csv.")
    if frame.empty:
        raise DataError("Brak rekordów do zapisania. Przywróć dane surowe albo wczytaj inny plik.")
    try:
        # index=False, so the file has only the data columns and can be loaded again
        frame.to_csv(path, index=False, encoding="utf-8")
    except OSError as error:
        raise DataError(write_error_message(path, error))


def save_text(text: str, path: Path) -> None:
    if path.suffix.lower() != ".txt":
        raise DataError("Raport musi mieć rozszerzenie .txt.")
    try:
        path.write_text(text, encoding="utf-8")
    except OSError as error:
        raise DataError(write_error_message(path, error))