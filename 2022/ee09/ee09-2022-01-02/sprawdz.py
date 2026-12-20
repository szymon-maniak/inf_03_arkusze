import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2022-01-02", baza="prognoza", import_sql="baza2.sql")

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza2.sql do bazy prognoza udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: wszystkie pola z tabeli pogoda dla miasta_id=1, rosnąco wg data_prognozy (9 rekordów)",
    zapytanie(
        1,
        wierszy=9,
        kolumn=7,
        warunek_wierszy=lambda w: [int(r[0]) for r in w] == [2, 3, 4, 5, 6, 7, 8, 9, 1],
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: id i data_prognozy z tabeli pogoda dla opady > 30 (id: 1, 7, 8)",
    zapytanie(
        2,
        wierszy=3,
        kolumn=2,
        nazwy_kolumn=["id", "data_prognozy"],
        warunek_wierszy=lambda w: {int(r[0]) for r in w} == {1, 7, 8},
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: data_prognozy, temperatura_noc i nazwa miasta dla temperatura_noc < 6",
    zapytanie(
        3,
        wierszy=3,
        kolumn=3,
        nazwy_kolumn=["data_prognozy", "temperatura_noc", "nazwa"],
        warunek_wierszy=lambda w: {(str(r[0]), int(r[1]), str(r[2])) for r in w}
        == {
            ("2019-05-14", 5, "Wroclaw"),
            ("2019-05-12", 5, "Poznan"),
            ("2019-05-13", 5, "Poznan"),
        },
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie kolumny tekstowej 'wojewodztwo' do tabeli miasta",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SHOW COLUMNS FROM miasta",
            warunek_wierszy=lambda w: any(
                r[0].lower() == "wojewodztwo"
                and any(t in str(r[1]).lower() for t in ("text", "char"))
                for r in w
            ),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("pogoda.php")

b_baner_l = blok(s, zawiera_selektor="img[src='logo.png']")
b_baner_s = blok(s, zawiera_selektor="h1")
b_baner_p = blok(s, zawiera_tekst="maj, 2019")
b_glowny = blok(s, zawiera_selektor="table")
b_lewy = blok(s, zawiera_selektor="img[src='obraz.jpg']")
b_prawy = blok(s, zawiera_tekst="Pobierz kwerendy")
b_stopka = blok(s, selektor="footer")

kryterium(
    "R.2.1",
    "Plik logo.png przeskalowany z zachowaniem proporcji: 84×80 px (±5 px), PNG",
    obraz("logo.png", szerokosc=84, wysokosc=80, tolerancja=5, format="PNG"),
)

kryterium(
    "R.2.2",
    "Plik obraz.jpg przeskalowany z zachowaniem proporcji: 200×200 px (±5 px), JPEG",
    obraz("obraz.jpg", szerokosc=200, wysokosc=200, tolerancja=5, format="JPEG"),
)

kryterium("R.2.3", "Plik logo.png ma przezroczyste tło", obraz("logo.png", przezroczyste=True))

kryterium(
    "R.2.4",
    "Plik pogoda.php z deklaracją kodowania polskich znaków",
    wszystkie(plik_istnieje("pogoda.php"), html5(s, wymagaj_lang=False)),
)

kryterium("R.2.5", "Tytuł strony: Prognoza pogody Wrocław", html_tytul(s, "Prognoza pogody Wrocław"))

kryterium(
    "R.2.6",
    "Podział na 3 bloki banera, blok główny, bloki lewy i prawy oraz stopkę",
    wszystkie(
        html_element(b_baner_l, "img"),
        html_element(b_baner_s, "h1"),
        html_element(b_baner_p, "p"),
        html_element(b_glowny, "table"),
        html_element(b_lewy, "img"),
        html_element(b_prawy, "a"),
        html_element(b_stopka, "p"),
    ),
)

kryterium(
    "R.2.7",
    "Nagłówek h1 'Prognoza dla Wrocławia', paragraf 'maj, 2019 r.' oraz 'Stronę wykonał:' w stopce",
    wszystkie(
        html_tekst(b_baner_s, "h1", "Prognoza dla Wrocławia"),
        html_tekst(b_baner_p, "p", "maj, 2019 r."),
        html_tekst(b_stopka, "p", "Stronę wykonał:"),
    ),
)

kryterium(
    "R.2.8",
    "W bloku głównym tabela o 5 kolumnach (<table>, <tr>, <td>)",
    html_tabela(b_glowny, kolumn=5, wymagaj_td=True),
)

kryterium(
    "R.2.9",
    "Wiersz nagłówkowy tabeli (<tr>, <th>): DATA, TEMPERATURA W NOCY, TEMPERATURA W DZIEŃ, OPADY [mm/h], CIŚNIENIE [hPa]",
    wszystkie(
        html_element(b_glowny, "table th", dokladnie=5),
        html_tekst(b_glowny, "table th", "DATA"),
        html_tekst(b_glowny, "table th", "TEMPERATURA W NOCY"),
        html_tekst(b_glowny, "table th", "TEMPERATURA W DZIEŃ"),
        html_tekst(b_glowny, "table th", "OPADY [mm/h]"),
        html_tekst(b_glowny, "table th", "CIŚNIENIE [hPa]"),
    ),
)

kryterium(
    "R.2.10",
    "Obrazy: logo.png (alt='meteo') w lewym banerze oraz obraz.jpg (alt='Polska, Wrocław') w bloku lewym",
    wszystkie(
        html_atrybut(b_baner_l, "img", "src", "logo.png"),
        html_atrybut(b_baner_l, "img[src='logo.png']", "alt", "meteo"),
        html_atrybut(b_lewy, "img", "src", "obraz.jpg"),
        html_atrybut(b_lewy, "img[src='obraz.jpg']", "alt", "Polska, Wrocław"),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'Pobierz kwerendy' otwierający/pobierający plik kwerendy.txt",
    html_link(b_prawy, tekst="Pobierz kwerendy", href="kwerendy.txt"),
)

kryterium(
    "R.3.3",
    "Zewnętrzny arkusz styl2.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl2.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

_NIEBIESKIE = [
    "blue",
    "darkblue",
    "mediumblue",
    "navy",
    "royalblue",
    "dodgerblue",
    "steelblue",
    "deepskyblue",
    "cornflowerblue",
    "cadetblue",
    "skyblue",
    "lightblue",
    "midnightblue",
    "slateblue",
    "rgb(0, 0, 255)",
    "rgb(70, 130, 180)",
    "#0000ff",
    "#00f",
    "#4682b4",
]
_OBRAM_NIEBIESKIE = [f"1px solid {k}" for k in _NIEBIESKIE]

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Helvetica",
    css("styl2.css", ["*", "body", "html"], "font-family", "Helvetica"),
)

kryterium(
    "R.4.2",
    "Tło: rgb(70, 130, 180) dla banera, lewego i prawego; rgb(224, 255, 255) dla głównego i stopki",
    wszystkie(
        css_dla("styl2.css", b_baner_l, "background-color", "rgb(70, 130, 180)"),
        css_dla("styl2.css", b_baner_s, "background-color", "rgb(70, 130, 180)"),
        css_dla("styl2.css", b_baner_p, "background-color", "rgb(70, 130, 180)"),
        css_dla("styl2.css", b_lewy, "background-color", "rgb(70, 130, 180)"),
        css_dla("styl2.css", b_prawy, "background-color", "rgb(70, 130, 180)"),
        css_dla("styl2.css", b_glowny, "background-color", "rgb(224, 255, 255)"),
        css_dla("styl2.css", b_stopka, "background-color", "rgb(224, 255, 255)"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla wszystkich bloków banera",
    wszystkie(
        css_dla("styl2.css", b_baner_l, "color", "white"),
        css_dla("styl2.css", b_baner_s, "color", "white"),
        css_dla("styl2.css", b_baner_p, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość: 80px dla wszystkich bloków banera oraz 200px dla lewego i prawego",
    wszystkie(
        css_dla("styl2.css", b_baner_l, "height", "80px"),
        css_dla("styl2.css", b_baner_s, "height", "80px"),
        css_dla("styl2.css", b_baner_p, "height", "80px"),
        css_dla("styl2.css", b_lewy, "height", "200px"),
        css_dla("styl2.css", b_prawy, "height", "200px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: baner lewy i prawy 25%; baner środkowy, blok lewy i prawy 50%",
    wszystkie(
        css_dla("styl2.css", b_baner_l, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_baner_p, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_baner_s, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_lewy, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_prawy, "width", "50%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla środkowego banera, bloku lewego i prawego",
    wszystkie(
        css_dla("styl2.css", b_baner_s, "text-align", "center"),
        css_dla("styl2.css", b_lewy, "text-align", "center"),
        css_dla("styl2.css", b_prawy, "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Padding 40px dla bloku głównego",
    css_dla("styl2.css", b_glowny, "padding", "40px"),
)

kryterium(
    "R.4.8",
    "Tabela: width 100%, border-collapse collapse, obramowanie 1px solid niebieskie",
    wszystkie(
        css_dla("styl2.css", b_glowny, "width", "100%", selektor_html="table"),
        css_dla("styl2.css", b_glowny, "border-collapse", "collapse", selektor_html="table"),
        css_dla("styl2.css", b_glowny, "border", _OBRAM_NIEBIESKIE, selektor_html="table"),
    ),
)

kryterium(
    "R.4.9",
    "Komórki danych (td): obramowanie 1px solid niebieskie",
    css_dla("styl2.css", b_glowny, "border", _OBRAM_NIEBIESKIE, selektor_html="td"),
)

kryterium(
    "R.4.10",
    "Nagłówki tabeli (th): niebieskie tło, biały kolor czcionki, obramowanie 1px solid niebieskie",
    wszystkie(
        css_dla("styl2.css", b_glowny, "background-color", _NIEBIESKIE, selektor_html="th"),
        css_dla("styl2.css", b_glowny, "color", "white", selektor_html="th"),
        css_dla("styl2.css", b_glowny, "border", _OBRAM_NIEBIESKIE, selektor_html="th"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Połączenie z bazą prognoza i brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_polaczenie("pogoda.php", "prognoza"),
    ),
)

kryterium("R.5.2", "Zamknięcie połączenia z bazą danych", php_zamkniecie("pogoda.php"))

kryterium(
    "R.5.3",
    "Skrypt wysyła do bazy danych zapytanie 1",
    kod_php(
        "pogoda.php",
        r"SELECT\s+.*FROM\s+`?pogoda`?\s+WHERE\s+`?miasta_id`?\s*(?:=|LIKE)\s*'?1'?\s+ORDER\s+BY\s+`?data_prognozy`?",
    ),
)

kryterium(
    "R.5.4",
    "Skrypt wyświetla 9 rekordów prognozy w osobnych wierszach tabeli w bloku głównym",
    wszystkie(
        html_tabela(b_glowny, wierszy=10, kolumn=5, wymagaj_td=True),
        html_tekst(b_glowny, "table", "2019-05-10"),
        html_tekst(b_glowny, "table", "2019-05-14"),
        html_tekst(b_glowny, "table", "2019-05-31"),
        html_tekst(b_glowny, "table", "1020"),
        html_tekst(b_glowny, "table", "997"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
