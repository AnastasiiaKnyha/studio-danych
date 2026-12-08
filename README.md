# Studio jakości i wizualizacji danych

Projekt 2 z przedmiotu Programowanie V, Politechnika Opolska.
Autorka Anastasiia Knyha, nr albumu 106230.

## Cel

Aplikacja prowadzi użytkownika od wczytania pliku CSV przez profil i czyszczenie danych aż do wykresów i zapisu wyników. Każda operacja jest zapisana w dzienniku zmian, więc widać, co i ile rekordów zmieniło się w danych. Dane surowe nigdy się nie zmieniają i w każdej chwili można do nich wrócić.

Projekt był robiony w czterech etapach.

| Etap | Zakres | Stan |
|---|---|---|
| Lab 6 | wczytywanie, profil, reguły jakości, czyszczenie, raport przed i po | gotowe |
| Lab 7 | wykresy w Matplotlib i Seaborn, korelacja | gotowe |
| Lab 8 | okno w Tkinter, wczytanie, profil i wybór parametrów | gotowe |
| Lab 9 | wykres w oknie, zapis CSV, raportu i wykresów, testy, dokumentacja | gotowe |

## Wymagania

- Python 3.10 lub nowszy z Tkinter
- biblioteki pandas, matplotlib, seaborn i pytest, są w pliku requirements.txt

Na macOS z Pythonem z Homebrew Tkinter instaluje się osobno poleceniem `brew install python-tk`.

## Instalacja

```
git clone https://github.com/AnastasiiaKnyha/studio-danych.git
cd studio-danych
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Na Windows środowisko włącza się poleceniem `.venv\Scripts\activate`.

## Uruchomienie

Aplikacja z oknem

```
python3 app.py
```

Można od razu podać plik, na przykład `python3 app.py dane/housing.csv`.

Skrypt czyszczenia bez okna, który tworzy wyniki/cleaned.csv i wyniki/raport.txt

```
python3 run_lab6.py
```

Skrypt, który rysuje wykresy przed i po czyszczeniu do folderu wyniki/wykresy

```
python3 run_lab7.py
```

Testy

```
pytest -v
```

## Jak korzystać z aplikacji

1. Kliknij Wczytaj CSV i wybierz plik. W zakładce Dane widać pierwsze 200 rekordów, a w zakładce Profil cały profil danych.
2. W zakładce Czyszczenie wybierz operację, kolumnę i parametry. Przycisk Sprawdź bez zmian tylko liczy rekordy, które łamią regułę. Dane zmieniają się dopiero po kliknięciu Wykonaj operację.
3. Każda operacja trafia do dziennika zmian z parametrami, czasem i liczbą rekordów przed i po.
4. W zakładce Wykresy wybierz rodzaj wykresu i kolumny, a potem kliknij Rysuj wykres. Wykres pojawia się w oknie. Przycisk Zapisz wykres zapisuje go do PNG, PDF albo SVG.
5. Przycisk Zapisz CSV zapisuje bieżące dane, a Zapisz raport zmian zapisuje raport przed i po z dziennikiem operacji.
6. Przycisk Przywróć dane surowe cofa wszystkie operacje bez ponownego uruchamiania programu.

Na dole okna jest pasek stanu z nazwą pliku, liczbą rekordów surowych i bieżących oraz liczbą wpisów w dzienniku.

## Obsługiwane funkcje

| Obszar | Co robi aplikacja |
|---|---|
| wczytywanie | sama rozpoznaje przecinek i średnik, pokazuje komunikat przy złym kodowaniu, wadliwym wierszu, pustym pliku i pliku z samym nagłówkiem |
| profil | liczba rekordów i kolumn, typy, statystyki opisowe, liczba i procent braków, pełne duplikaty, wartości unikalne |
| reguły jakości | zakres poprawnych wartości dla wybranej kolumny, wartości odstające metodą IQR z wybieranym k |
| czyszczenie | usuwanie pełnych duplikatów, usuwanie rekordów z brakami, uzupełnianie braków medianą, średnią albo dominantą, zamiana tekstu w kolumnie liczbowej na brak, wartości spoza zakresu na brak albo usunięcie rekordu, oznaczanie albo przycinanie wartości odstających |
| ślad zmian | dziennik z parametrami, czasem i liczbą rekordów przed i po, raport zmian do pliku, powrót do danych surowych |
| wykresy | histogram, punktowy, pudełkowy i słupkowy, macierz korelacji, tytuł i opisy osi na każdym wykresie |
| eksport | oczyszczone dane do CSV, raport zmian do TXT, wykres do PNG, PDF i SVG |

## Reguły jakości i wartości odstające

Wartość spoza zakresu to wartość niemożliwa, na przykład wiek 150. Taką komórkę zamieniam na brak, a potem uzupełniam medianą. Dzięki temu jedna zła komórka nie usuwa całego rekordu. Rekord usuwam tylko wtedy, gdy wybiorę to w oknie.

Zakresy dla danych California Housing w skrypcie run_lab6.py

| Kolumna | Min | Max | Dlaczego |
|---|---|---|---|
| longitude | minus 125 | minus 114 | granice Kalifornii |
| latitude | 32 | 42 | granice Kalifornii |
| housing_median_age | 1 | 100 | wiek budynku |
| total_rooms, population, households | 1 | brak | okręg musi mieć co najmniej jeden pokój, mieszkańca i gospodarstwo |
| total_bedrooms | 0 | brak | liczba nie może być ujemna |
| median_income | 0 | brak | dochód nie może być ujemny |
| median_house_value | 0 | 500001 | 500001 to górny limit w danych |

Wartości odstające wykrywam metodą IQR. Wartość jest odstająca, gdy jest mniejsza niż Q1 minus k razy IQR albo większa niż Q3 plus k razy IQR. Domyślnie k wynosi 1,5. Gdy kolumna ma wszędzie tę samą wartość, IQR wynosi 0 i program nie oznacza żadnej wartości.

Wartość odstająca nie zawsze jest błędem, dlatego aplikacja nigdy nie usuwa jej automatycznie.

| Decyzja | Kiedy |
|---|---|
| oznaczam | wartość jest prawdziwa, ale nietypowa, na przykład bardzo zamożny okręg. Program dodaje kolumnę z końcówką _outlier, a dane zostają bez zmian. Tak robię w median_income, total_rooms i population |
| przycinam | gdy kilka skrajnych wartości psuje wykres albo średnią, a chcę zachować rekordy. Wartość zmienia się na granicę IQR |
| usuwam | tylko wartości niemożliwe, czyli spoza zakresu. Do tego służy reguła zakresu, a nie IQR |
| zostawiam | gdy wartość odstająca jest ważną częścią danych i oznaczenie nic nie wnosi |

## Wykresy

| Wykres | Jakie kolumny przyjmuje |
|---|---|
| histogram | jedna kolumna liczbowa |
| punktowy | dwie różne kolumny liczbowe, w tytule jest współczynnik korelacji |
| pudełkowy | kolumna liczbowa i opcjonalnie kolumna z kategoriami jako grupy |
| słupkowy | kolumna z najwyżej 20 kategoriami |

Listy kolumn w oknie zależą od rodzaju wykresu. Program blokuje wykres z komunikatem, gdy kolumna ma zły typ, ma tylko jedną wartość albo ma za dużo kategorii. Kolumny z wartościami True i False są traktowane jak kategorie. Opcja Pokaż wszystkie kolumny pozwala wybrać każdą kolumnę, żeby pokazać, że zły wybór jest blokowany.

## Wnioski z wykresów

- Dochód i wartość domu mają korelację 0,69. W okręgach z wyższym dochodem domy są zwykle droższe. To tylko korelacja, a nie dowód, że dochód powoduje wyższą cenę. Oba mogą zależeć od położenia okręgu.
- Na wykresie punktowym widać poziomą linię przy wartości 500001. To górny limit w danych, a nie prawdziwa cena domów.
- Liczba pokoi, sypialni, mieszkańców i gospodarstw ma korelacje od 0,86 do 0,97. Wszystkie te kolumny rosną razem z wielkością okręgu, więc jedna nie powoduje drugiej.
- Długość i szerokość geograficzna mają korelację minus 0,92. To wynika z kształtu Kalifornii, której wybrzeże biegnie ukośnie.
- Domy w głębi lądu (INLAND) mają medianę wartości około 108500, a przy oceanie około 215000 do 234000. Kategoria ISLAND ma tylko 5 rekordów, więc wniosek dla niej jest niepewny.
- Po uzupełnieniu braków medianą 207 wartości total_bedrooms trafiło do jednego przedziału przy 435. Kształt rozkładu się nie zmienił, ale to jest skutek uboczny imputacji.
- Rozkład dochodu jest prawostronnie skośny. 681 okręgów ma dochód powyżej 8,01 i są oznaczone jako odstające. To prawdziwe zamożne okręgi, dlatego ich nie usuwam.

## Struktura projektu

```
studio-danych/
├── app.py                uruchamia okno
├── run_lab6.py           czyszczenie bez okna i raport przed i po
├── run_lab7.py           wykresy przed i po czyszczeniu
├── requirements.txt
├── pytest.ini
├── studio/
│   ├── errors.py         błąd DataError z komunikatem po polsku
│   ├── loading.py        wczytywanie CSV
│   ├── profile.py        profil danych
│   ├── rules.py          zakresy i IQR, tylko wykrywanie
│   ├── cleaning.py       operacje czyszczenia na kopii danych
│   ├── session.py        sesja z danymi surowymi, bieżącymi i dziennikiem
│   ├── report.py         raport przed i po
│   ├── columns.py        sprawdzanie typów kolumn
│   ├── charts.py         wykresy, każdy zwraca Figure
│   ├── params.py         odczyt liczb z pól okna
│   ├── operations.py     operacje wybierane w oknie
│   ├── export.py         zapis CSV i raportu
│   └── gui/              okno i zakładki
├── samples/              małe pliki testowe
├── dane/housing.csv      dane referencyjne
├── wyniki/               cleaned.csv, raporty i wykresy
├── tests/                testy pytest
└── docs/                 raporty z etapów i raport testów
```

Logika jest w plikach bez Tkinter, a okno tylko wywołuje gotowe funkcje. Sesja należy do obiektu okna i w kodzie nie ma zmiennych globalnych.

## Dane testowe

| Plik | Co zawiera | Oczekiwany wynik |
|---|---|---|
| samples/przecinek.csv | 4 rekordy, separator przecinek | 4 rekordy i 4 kolumny |
| samples/srednik.csv | te same dane, separator średnik | 4 rekordy i te same 4 kolumny |
| samples/zly_wiersz.csv | trzecia linia ma o jedno pole za dużo | komunikat o wadliwym wierszu, aplikacja działa dalej |
| samples/braki.csv | brak liczby, brak tekstu, para duplikatów Lublin, wiek 150, dochód 99000 | usunięty 1 duplikat, wiek 150 wykryty przez regułę 0 do 120, 2 braki wieku uzupełnione medianą 40,5, rekord bez kategorii usunięty, dochód 99000 oznaczony jako odstający |
| samples/stala.csv | kolumna rok ma wszędzie 2026 | rok nie pojawia się na listach do wykresów, a wykres z niego jest blokowany z komunikatem |

## Wyniki

| Plik | Co zawiera |
|---|---|
| wyniki/cleaned.csv | dane referencyjne po czyszczeniu skryptem run_lab6.py |
| wyniki/raport.txt | raport przed i po dla danych referencyjnych |
| wyniki/braki/ | wyniki dla pliku samples/braki.csv |
| wyniki/wykresy/ | 7 wykresów PNG i macierz korelacji w SVG |
| wyniki/aplikacja/ | plik od prowadzącej dane/california_housing_projekt2.csv po czyszczeniu w oknie, raport zmian oraz wykresy w PNG, SVG i PDF |

Plik dane/california_housing_projekt2.csv to dane referencyjne od prowadzącej. Ma 20840 rekordów, 200 pełnych duplikatów, po 120 braków w każdej kolumnie, słowa zamiast liczb w czterech kolumnach oraz wartości niemożliwe, na przykład ujemne liczby i szerokość geograficzną 95.

## Testy

Jest 70 testów automatycznych. Sprawdzają wczytywanie z różnymi separatorami i błędne pliki, wszystkie operacje czyszczenia, to, że operacje nie zmieniają innych kolumn, dziennik zmian i powrót do danych surowych, wykresy, odczyt parametrów z pól okna, samo okno oraz zapis plików. Testy zapisu sprawdzają, że zapisany CSV wczytuje się jeszcze raz z tymi samymi danymi, a pliki PNG, PDF i SVG mają poprawny format.

Testy działają na małych tabelach, w których znam każdy problem. Szczegóły i minimalna macierz testów są w pliku docs/raport-testow.md.

## Znane ograniczenia

- Zakładka Dane pokazuje tylko pierwsze 200 rekordów, żeby okno działało szybko także przy dużych plikach.
- Pliki muszą być zapisane w kodowaniu UTF-8.
- Separator jest rozpoznawany automatycznie, ale działają tylko pliki z jednym separatorem w całym pliku.
- Nie da się cofnąć jednej operacji. Można tylko wrócić do danych surowych i wykonać operacje jeszcze raz.
- Zakresy dla danych referencyjnych są wpisane w skrypcie run_lab6.py. W oknie zakres podaje się ręcznie dla każdej kolumny.
- Wykres słupkowy przyjmuje najwyżej 20 kategorii.
- Testy okna potrzebują ekranu. Bez niego, na przykład na serwerze, są pomijane.

## Historia pracy

Historia jest w commitach repozytorium. Raporty z każdego etapu są w folderze docs.

## Źródła

- pandas.read_csv https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html
- Pandas User Guide https://pandas.pydata.org/docs/user_guide/index.html
- Matplotlib https://matplotlib.org/stable/users/index.html
- Matplotlib Embed in Tk https://matplotlib.org/stable/gallery/user_interfaces/embedding_in_tk_sgskip.html
- Seaborn https://seaborn.pydata.org/tutorial.html
- Tkinter i ttk https://docs.python.org/3/library/tkinter.ttk.html
- tkinter.filedialog https://docs.python.org/3/library/dialog.html
- pytest https://docs.pytest.org/
- Dane California Housing https://github.com/ageron/handson-ml/tree/master/datasets/housing

## Biblioteki i narzędzia AI

Użyłam bibliotek pandas, Matplotlib, Seaborn, Tkinter i pytest.

Korzystałam z pomocy AI (Claude). Claude pomógł mi zrobić plan realizacji każdego etapu i rozpisać zadania. Przygotowywał szkice i szablony funkcji, które potem poprawiałam i dostosowywałam do mojego projektu. Pomagał mi też szukać przyczyn błędów i napisać testy automatyczne.

## Autorka

Anastasiia Knyha, nr albumu 106230