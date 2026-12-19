import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2023-01-01", baza="firma", import_sql="baza.sql")

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza.sql do bazy firma udokumentowany plikiem import.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: imie, nazwisko, adres, miasto, czyRODO, czyBadania dla pracownika o id=2",
    zapytanie(
        1,
        wierszy=1,
        kolumn=6,
        nazwy_kolumn=["imie", "nazwisko", "adres", "miasto", "czyRODO", "czyBadania"],
        zawiera_wiersz=("Anna", "Nowak", "ul. Piekarska 6", "Bytom", 1, 1),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: zliczenie wszystkich rekordów w tabeli pracownicy (9)",
    zapytanie(2, wierszy=1, kolumn=1, wartosc=9),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: id, imie, nazwisko dla pracownika o id=2",
    zapytanie(
        3,
        wierszy=1,
        kolumn=3,
        nazwy_kolumn=["id", "imie", "nazwisko"],
        zawiera_wiersz=(2, "Anna", "Nowak"),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: id pracownika, nazwa i opis stanowiska dla pracownika o id=2",
    zapytanie(
        4,
        wierszy=1,
        kolumn=3,
        nazwy_kolumn=["id", "nazwa", "opis"],
        zawiera_wiersz=(2, "kierownik", "kierownik grupy programistow"),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("index.php")

b_lewy = blok(s, zawiera_tekst="Akta Pracownicze")
b_prawy = blok(s, zawiera_selektor="img[src='2.jpg']")
b_stopka = blok(s, selektor="footer")

kryterium(
    "R.2.1",
    "Plik 2.jpg przeskalowany z zachowaniem proporcji: 400×267 px (±5 px), JPEG",
    obraz("2.jpg", szerokosc=400, wysokosc=267, tolerancja=5, format="JPEG"),
)

kryterium("R.2.2", "Witrynę zapisano w pliku index.php", plik_istnieje("index.php"))

kryterium("R.2.3", "HTML5, kodowanie polskich znaków, język polski", html5(s))

kryterium("R.2.4", "Tytuł strony: Sekretariat", html_tytul(s, "Sekretariat"))

kryterium(
    "R.2.5",
    "Podział strony na bloki: lewy, prawy i stopka ze znacznikami sekcji",
    wszystkie(
        html_element(b_lewy, "h1"),
        html_element(b_prawy, "img"),
        html_element(b_stopka, "ul"),
    ),
)

kryterium(
    "R.2.6",
    "Nagłówki h1, h3 i paragraf w bloku lewym oraz h2, h4, h5 w bloku prawym",
    wszystkie(
        ktorykolwiek(
            html_tekst(b_lewy, "h1", "Akta Pracownicze"),
            html_tekst(b_lewy, "h1", "Liczba zatrudnionych pracowników"),
        ),
        ktorykolwiek(
            html_tekst(b_lewy, "h3", "dane"),
            html_tekst(b_lewy, "h3", "adres"),
            html_tekst(b_lewy, "h3", "Dokumenty pracownika"),
        ),
        html_element(b_lewy, "p", min_ile=1),
        html_element(b_prawy, "h2"),
        html_element(b_prawy, "h4"),
        html_element(b_prawy, "h5"),
    ),
)

kryterium(
    "R.2.7",
    "W stopce lista punktowana <ul> z dwoma elementami <li>",
    wszystkie(
        html_element(b_stopka, "ul"),
        html_element(b_stopka, "ul > li", dokladnie=2),
    ),
)

kryterium(
    "R.2.8",
    "W bloku prawym obraz z tekstem alternatywnym 'pracownik'",
    html_atrybut(b_prawy, "img", "alt", "pracownik"),
)

kryterium(
    "R.2.9",
    "W stopce napis 'Autorem aplikacji jest:'",
    html_tekst(b_stopka, None, "Autorem aplikacji jest:"),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik otwierający / pobierający plik cv.txt",
    html_link(s, href="cv.txt"),
)

kryterium(
    "R.3.3",
    "Zewnętrzny arkusz styl.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Selektor strony (body/html/*): Helvetica, tło #DDD, kolor czcionki #546E7A",
    wszystkie(
        css("styl.css", ["body", "html", "*"], "font-family", "Helvetica"),
        css("styl.css", ["body", "html", "*"], "background-color", "#DDD"),
        css("styl.css", ["body", "html", "*"], "color", "#546E7A"),
    ),
)

kryterium(
    "R.4.2",
    "Tło: white (lewy, prawy), #5C6BC0 (stopka oraz selektor elementu h1)",
    wszystkie(
        css_dla("styl.css", b_lewy, "background-color", "white"),
        css_dla("styl.css", b_prawy, "background-color", "white"),
        css_dla("styl.css", b_stopka, "background-color", "#5C6BC0"),
        css("styl.css", "h1", "background-color", "#5C6BC0"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla stopki oraz h1",
    wszystkie(
        css_dla("styl.css", b_stopka, "color", "white"),
        css("styl.css", "h1", "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość 600px dla bloku lewego i prawego",
    wszystkie(
        css_dla("styl.css", b_lewy, "height", "600px"),
        css_dla("styl.css", b_prawy, "height", "600px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: lewy 50%, prawy 30%",
    wszystkie(
        css_dla("styl.css", b_lewy, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "width", "30%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla selektorów h2 i h4",
    wszystkie(
        css("styl.css", "h2", "text-align", "center"),
        css("styl.css", "h4", "text-align", "center"),
    ),
)

def _sprawdz_r47():
    cechy = [
        ("margin 20px dla lewego", css_dla("styl.css", b_lewy, "margin", "20px")),
        ("margin 20px dla prawego", css_dla("styl.css", b_prawy, "margin", "20px")),
        ("margin 0 dla h1", css("styl.css", "h1", "margin", ["0", "0px"])),
        ("padding 30px dla stopki", css_dla("styl.css", b_stopka, "padding", "30px")),
        ("padding 10px dla h1", css("styl.css", "h1", "padding", "10px")),
        ("padding-left 30px dla h3", css("styl.css", "h3", "padding-left", "30px")),
        ("padding-left 30px dla p", css("styl.css", "p", "padding-left", "30px")),
    ]
    spelnione = sum(1 for _, (ok, _) in cechy if ok)
    if spelnione >= 5:
        return True, ""
    braki = [nazwa for nazwa, (ok, _) in cechy if not ok]
    return False, f"spełniono tylko {spelnione}/7 cech (wymagane min. 5); brak: {', '.join(braki)}"

kryterium(
    "R.4.7",
    "Marginesy (margin 20px lewy/prawy, 0 h1; padding 30px stopka, 10px h1, padding-left 30px h3/p – min. 5 z 7)",
    _sprawdz_r47(),
)

_CIENIE = [
    f"{zero} {zero} 20px{spread} {kol}"
    for zero in ("0", "0px")
    for spread in ("", " 0", " 0px")
    for kol in ("grey", "gray", "dimgray", "dimgrey", "darkgray", "darkgrey", "lightgray", "lightgrey", "silver", "#808080", "#696969", "#a9a9a9", "#d3d3d3", "#ccc", "#cccccc", "#888", "#888888", "#777", "#777777")
]

kryterium(
    "R.4.8",
    "Cień dla bloku lewego i prawego: 0 0 20px <szary>",
    wszystkie(
        css_dla("styl.css", b_lewy, "box-shadow", _CIENIE),
        css_dla("styl.css", b_prawy, "box-shadow", _CIENIE),
    ),
)

kryterium(
    "R.4.9",
    "Selektor elementu img: szerokość 100%",
    css("styl.css", "img", "width", "100%"),
)

kryterium(
    "R.4.10",
    "Selektor h1: grubość czcionki 300",
    css("styl.css", "h1", "font-weight", "300"),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Połączenie z bazą firma i brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_polaczenie("index.php", "firma"),
    ),
)

kryterium("R.5.2", "Zamknięcie połączenia z bazą danych", php_zamkniecie("index.php"))

kryterium(
    "R.5.3",
    "Wysłanie co najmniej jednego z zapytań 1–4 do bazy danych",
    ktorykolwiek(
        kod_php("index.php", r"SELECT\s+.*`?czyRODO`?.*FROM\s+`?pracownicy`?"),
        kod_php("index.php", r"SELECT\s+COUNT\s*\(.*\)\s+FROM\s+`?pracownicy`?"),
        kod_php("index.php", r"SELECT\s+`?id`?\s*,\s*`?imie`?\s*,\s*`?nazwisko`?\s+FROM\s+`?pracownicy`?"),
        kod_php("index.php", r"FROM\s+`?pracownicy`?.*`?stanowiska`?"),
    ),
)

kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla w bloku lewym imię, nazwisko, adres, miasto oraz linie horyzontalne (<hr>)",
    wszystkie(
        html_tekst(b_lewy, None, "Anna"),
        html_tekst(b_lewy, None, "Nowak"),
        html_tekst(b_lewy, None, "ul. Piekarska 6"),
        html_tekst(b_lewy, None, "Bytom"),
        html_element(b_lewy, "hr", min_ile=2),
    ),
)

kryterium(
    "R.5.5",
    "Skrypt 1 sprawdza czyRODO/czyBadania instrukcją warunkową i wyświetla komunikat",
    wszystkie(
        kod_php("index.php", r"\b(?:if|switch)\s*\(|\?.*:"),
        ktorykolwiek(
            html_tekst(b_lewy, "p", "RODO: podpisano"),
            html_tekst(b_lewy, "p", "Badania: aktualne"),
        ),
    ),
)

kryterium(
    "R.5.6",
    "Skrypt 2 wyświetla liczbę pracowników (9)",
    html_tekst(b_lewy, "p", "9"),
)

kryterium(
    "R.5.7",
    "Skrypt 3 ustala nazwę pliku na podstawie id (<id>.jpg) i wyświetla obraz 2.jpg",
    wszystkie(
        kod_php("index.php", r"\.jpg"),
        html_atrybut(b_prawy, "img", "src", "2.jpg"),
    ),
)

kryterium(
    "R.5.8",
    "Skrypt 3 wyświetla imię i nazwisko pracownika w nagłówku h2",
    wszystkie(
        html_tekst(b_prawy, "h2", "Anna"),
        html_tekst(b_prawy, "h2", "Nowak"),
    ),
)

kryterium(
    "R.5.9",
    "Skrypt 3 wyświetla nazwę stanowiska (h4) oraz opis stanowiska (h5)",
    wszystkie(
        html_tekst(b_prawy, "h4", "kierownik"),
        html_tekst(b_prawy, "h5", "kierownik grupy programistow"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
