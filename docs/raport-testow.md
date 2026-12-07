# Raport testów

Anastasiia Knyha, nr albumu 106230

Projekt Studio jakości i wizualizacji danych ma 70 testów automatycznych w pytest. Wszystkie przechodzą. Testy uruchamia się poleceniem `pytest -v` z głównego folderu projektu.

Testy działają na małych tabelach i plikach z folderu samples, w których znam każdy problem. Dzięki temu wiem dokładnie, jaki wynik jest poprawny.

## Minimalna macierz testów

| Przypadek | Oczekiwany rezultat | Dowód | Wynik |
|---|---|---|---|
| CSV z przecinkiem i średnikiem | dane wczytują się do poprawnej liczby kolumn | pliki samples/przecinek.csv i samples/srednik.csv, test test_comma_and_semicolon_give_the_same_columns | zaliczony |
| braki liczbowe i tekstowe | wybrana strategia działa, a raport podaje liczbę zmian | testy test_fill_missing_with_median_changes_only_that_column, test_fill_text_with_mode, test_drop_missing_removes_records, raport wyniki/braki/raport.txt | zaliczony |
| duplikaty | usuwane są tylko pełne duplikaty | test test_only_full_duplicates_are_removed z kontrolowaną parą rekordów | zaliczony |
| wartość poza zakresem | reguła wykrywa rekord i nie zmienia danych bez decyzji użytkownika | testy test_checks_do_not_change_data i test_check_does_not_change_data, przycisk Sprawdź bez zmian w oknie | zaliczony |
| stała lub nienumeryczna kolumna | niepoprawny wykres jest blokowany z komunikatem | testy test_constant_column_is_blocked, test_histogram_of_text_column_is_blocked, test_text_column_chart_is_blocked, pokaz w oknie z plikiem samples/stala.csv | zaliczony |
| eksport | CSV można ponownie wczytać, a PNG, PDF i SVG otworzyć | testy test_saved_csv_can_be_read_again, test_saved_charts_can_be_opened, test_exported_csv_can_be_loaded_again, pliki w wyniki/aplikacja | zaliczony |

## Pliki z testami

| Plik | Liczba testów | Co sprawdza |
|---|---|---|
| tests/test_loading.py | 4 | przecinek i średnik, wadliwy wiersz, brak pliku, plik z samym nagłówkiem |
| tests/test_cleaning.py | 11 | duplikaty, braki, zakresy, wartości odstające, tekst w kolumnie liczbowej, brak zmian w innych kolumnach |
| tests/test_session.py | 5 | dziennik zmian, powrót do danych surowych, dane surowe bez zmian, sprawdzanie bez zmian, powtarzalność |
| tests/test_charts.py | 16 | tytuły i opisy osi, blokowanie złych kolumn, korelacja, funkcja build_figure, zapis wykresu |
| tests/test_operations.py | 11 | odczyt liczb z pól okna, listy kolumn dla operacji i wykresów, sprawdzenie i wykonanie operacji |
| tests/test_gui.py | 16 | błędny plik, odświeżanie list, blokada wykresu, powrót do danych surowych, wykres w oknie, usuwanie poprzedniego wykresu, zapis CSV, raportu i wykresu z okna, błąd zapisu |
| tests/test_export.py | 7 | ponowne wczytanie zapisanego CSV, format PNG, PDF i SVG, puste dane, złe rozszerzenie, błąd zapisu, raport zmian |

## Jak testuję okno

Okno jest tworzone w teście, ale nie pokazuje się na ekranie. Komunikaty nie otwierają się, tylko trafiają do listy, a test sprawdza ich treść. Testy wybierają wartości na listach i wywołują te same metody, które wywołują przyciski. Zapis plików w oknie jest oddzielony od okna wyboru pliku, więc test może podać ścieżkę do folderu tymczasowego.

## Obsługa błędów

| Scenariusz | Co robi program | Test |
|---|---|---|
| błędny plik | komunikat o wadliwym wierszu, poprzednie dane zostają | test_wrong_file_does_not_close_app, test_wrong_file_keeps_previous_data |
| puste dane | komunikat, że plik jest pusty albo ma tylko nagłówek, pustych danych nie da się zapisać | test_file_with_only_header, test_empty_data_is_not_saved |
| zły typ kolumny | wykres jest blokowany z komunikatem | test_histogram_of_text_column_is_blocked, test_median_on_text_column_is_refused |
| brak wyboru | komunikat, żeby wybrać kolumnę albo najpierw wczytać plik | test_operation_without_column_is_refused, test_buttons_without_file_show_message, test_save_without_chart_shows_message |
| błąd zapisu | komunikat, żeby sprawdzić folder i prawo zapisu, aplikacja działa dalej | test_write_error_has_clear_message, test_chart_write_error_has_clear_message, test_write_error_does_not_close_app |
| niepoprawne parametry reguły | komunikat, że pole musi być liczbą albo że zakres jest zły | test_parse_number_refuses_text, test_factor_must_be_positive, test_wrong_range_from_fields_is_refused |

## Testy ręczne w oknie

| Co sprawdzam | Wynik |
|---|---|
| wczytanie dane/housing.csv, podgląd i profil | 20640 rekordów, 10 kolumn, 207 braków w total_bedrooms |
| uzupełnienie braków medianą i oznaczenie wartości odstających w median_income | 207 i 681 zmienionych rekordów w dzienniku |
| nowa kolumna median_income_outlier na liście do wykresu słupkowego | pojawia się po operacji |
| histogram dla ocean_proximity z opcją Pokaż wszystkie kolumny | wykres zablokowany z komunikatem |
| wykres punktowy i pudełkowy w oknie | wykres jest w oknie, poprzedni znika |
| zapis CSV, raportu zmian i wykresu do PNG, PDF i SVG | pliki zapisane w wyniki/aplikacja, CSV wczytuje się ponownie, wykresy się otwierają |
| wczytanie samples/zly_wiersz.csv | komunikat, aplikacja działa dalej |