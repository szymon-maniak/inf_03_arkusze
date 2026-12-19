import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2023-01-04", baza="biuro", import_sql="egzamin3.sql")

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z egzamin3.sql do bazy biuro udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: id, dataWyjazdu, cel, cena z tabeli wycieczki dla dostępnych wycieczek",
    zapytanie(
        1,
        wierszy=6,
        kolumn=4,
        nazwy_kolumn=["id", "dataWyjazdu", "cel", "cena"],
        warunek_wierszy=lambda w: {r[0] for r in w} == {1, 2, 3, 4, 6, 9},
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: nazwaPliku i podpis z tabeli zdjecia, sortowane malejąco po podpis",
    zapytanie(
        2,
        wierszy=9,
        kolumn=2,
        nazwy_kolumn=["nazwaPliku", "podpis"],
        wszystkie_wiersze=[
            ("2.jpg", "Wenecja"),
            ("4.jpg", "Warszawa"),
            ("6.jpg", "Paryz"),
            ("7.jpg", "Nowy Jork"),
            ("9.jpg", "Moskwa"),
            ("1.jpg", "Londyn"),
            ("5.jpg", "Budapeszt"),
            ("3.jpg", "Berlin"),
            ("8.jpg", "Barcelona"),
        ],
        kolejnosc=True,
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: cel, cena, podpis dla wycieczek o cenie > 1200",
    zapytanie(
        3,
        wierszy=5,
        kolumn=3,
        nazwy_kolumn=["cel", "cena", "podpis"],
        wszystkie_wiersze=[
            ("Francja, Paryz", 1300, "Paryz"),
            ("Francja, Paryz", 1350, "Paryz"),
            ("Hiszpania, Barcelona", 1500, "Barcelona"),
            ("Hiszpania, Barcelona", 1500, "Barcelona"),
            ("Hiszpania, Barcelona", 1400, "Barcelona"),
        ],
        kolejnosc=False,
    ),
)

def _sprawdz_liczba_dni(wiersze):
    nazwy = [r[0].lower() for r in wiersze]
    if "liczbadi" in nazwy or "liczbadni" not in nazwy or "datawyjazdu" not in nazwy:
        return False
    idx_data = nazwy.index("datawyjazdu")
    idx_dni = nazwy.index("liczbadni")
    if idx_dni != idx_data + 1:
        return False
    typ = str(wiersze[idx_dni][1]).lower()
    return "int" in typ and "unsigned" in typ

kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie kolumny liczbaDni (int UNSIGNED) do tabeli wycieczki po dataWyjazdu",
    sql_sprawdz("SHOW COLUMNS FROM wycieczki", warunek_wierszy=_sprawdz_liczba_dni),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("wycieczki.php")

b_baner = blok(s, zawiera_selektor="h1")
b_dane = blok(s, zawiera_tekst="Wycieczki, na które są wolne miejsca")
b_lewy = blok(s, zawiera_tekst="Bestselery")
b_srodkowy = blok(s, zawiera_tekst="Nasze zdjęcia")
b_prawy = blok(s, zawiera_tekst="Skontaktuj się")
b_stopka = blok(s, selektor="footer")

kryterium("R.2.1", "Witrynę zapisano w pliku wycieczki.php", plik_istnieje("wycieczki.php"))

kryterium("R.2.2", "HTML5, kodowanie polskich znaków, język polski", html5(s))

kryterium("R.2.3", "Tytuł strony: Wycieczki po Europie", html_tytul(s, "Wycieczki po Europie"))

kryterium(
    "R.2.4",
    "Podział strony na bloki: baner, dane, lewy, środkowy, prawy i stopka",
    wszystkie(
        html_element(b_baner, "h1"),
        html_element(b_dane, "h3"),
        html_element(b_lewy, "h2"),
        html_element(b_srodkowy, "h2"),
        html_element(b_prawy, "h2"),
        html_element(b_stopka, "p"),
    ),
)

kryterium(
    "R.2.5",
    "Nagłówki h1/h3/h2 w odpowiednich blokach oraz przynajmniej jeden paragraf",
    wszystkie(
        html_tekst(b_baner, "h1", "BIURO TURYSTYCZNE"),
        html_tekst(b_dane, "h3", "Wycieczki, na które są wolne miejsca"),
        ktorykolwiek(
            html_tekst(b_lewy, "h2", "Bestselery"),
            html_tekst(b_srodkowy, "h2", "Nasze zdjęcia"),
            html_tekst(b_prawy, "h2", "Skontaktuj się"),
        ),
        html_element(s, "p", min_ile=1),
    ),
)

kryterium(
    "R.2.6",
    "W bloku z danymi lista punktowana <ul>, <li>",
    wszystkie(
        html_element(b_dane, "ul"),
        html_element(b_dane, "ul li", min_ile=1),
    ),
)

kryterium(
    "R.2.7",
    "W bloku lewym tabela 2×3 (<table>, <tr>, <td>)",
    html_tabela(b_lewy, wierszy=3, kolumn=2, wymagaj_td=True),
)

kryterium(
    "R.2.8",
    "W bloku środkowym przynajmniej jeden obraz",
    html_element(b_srodkowy, "img", min_ile=1),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'napisz do nas' do mailto:turysta@wycieczki.pl",
    html_link(s, tekst="napisz do nas", href="mailto:turysta@wycieczki.pl"),
)

kryterium(
    "R.3.3",
    "Zewnętrzny arkusz styl4.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl4.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślne formatowanie (*): krój czcionki Helvetica",
    css("styl4.css", "*", "font-family", "Helvetica"),
)

kryterium(
    "R.4.2",
    "Tło: #B3BC6D (baner, stopka), #FFFFCE (dane, środkowy), #E6EE9C (lewy, prawy)",
    wszystkie(
        css_dla("styl4.css", b_baner, "background-color", "#B3BC6D"),
        css_dla("styl4.css", b_stopka, "background-color", "#B3BC6D"),
        css_dla("styl4.css", b_dane, "background-color", "#FFFFCE"),
        css_dla("styl4.css", b_srodkowy, "background-color", "#FFFFCE"),
        css_dla("styl4.css", b_lewy, "background-color", "#E6EE9C"),
        css_dla("styl4.css", b_prawy, "background-color", "#E6EE9C"),
    ),
)

kryterium(
    "R.4.3",
    "Kolor czcionki: biały (baner, stopka) oraz Olive (blok z danymi)",
    wszystkie(
        css_dla("styl4.css", b_baner, "color", "white"),
        css_dla("styl4.css", b_stopka, "color", "white"),
        css_dla("styl4.css", b_dane, "color", "Olive"),
    ),
)

kryterium(
    "R.4.4",
    "Szerokość: 25% (lewy, prawy), 50% (środkowy), 70% dla selektora table",
    wszystkie(
        css_dla("styl4.css", b_lewy, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_prawy, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_srodkowy, "width", "50%", akceptuj_flex_grid=True),
        css("styl4.css", "table", "width", "70%"),
    ),
)

kryterium(
    "R.4.5",
    "Wysokość: 450px (lewy, środkowy, prawy) oraz 100px dla selektora img",
    wszystkie(
        css_dla("styl4.css", b_lewy, "height", "450px"),
        css_dla("styl4.css", b_srodkowy, "height", "450px"),
        css_dla("styl4.css", b_prawy, "height", "450px"),
        css("styl4.css", "img", "height", "100px"),
    ),
)

kryterium(
    "R.4.6",
    "Padding: 5px (baner, stopka), 7px (img), 10px 150px (dane) oraz margin: auto (table)",
    wszystkie(
        css_dla("styl4.css", b_baner, "padding", "5px"),
        css_dla("styl4.css", b_stopka, "padding", "5px"),
        css("styl4.css", "img", "padding", "7px"),
        ktorykolwiek(
            css_dla("styl4.css", b_dane, "padding", ["10px 150px", "10px 150px 10px 150px"]),
            wszystkie(
                css_dla("styl4.css", b_dane, "padding-top", "10px"),
                css_dla("styl4.css", b_dane, "padding-bottom", "10px"),
                css_dla("styl4.css", b_dane, "padding-left", "150px"),
                css_dla("styl4.css", b_dane, "padding-right", "150px"),
            ),
        ),
        css("styl4.css", "table", "margin", "auto"),
    ),
)

kryterium(
    "R.4.7",
    "Wyrównanie tekstu do środka: baner, stopka, lewy, prawy, selektor h2",
    wszystkie(
        css_dla("styl4.css", b_baner, "text-align", "center"),
        css_dla("styl4.css", b_stopka, "text-align", "center"),
        css_dla("styl4.css", b_lewy, "text-align", "center"),
        css_dla("styl4.css", b_prawy, "text-align", "center"),
        css("styl4.css", "h2", "text-align", "center"),
    ),
)

kryterium(
    "R.4.8",
    "Obramowanie tabeli: 1px solid Olive",
    css("styl4.css", "table", "border", "1px solid Olive"),
)

kryterium(
    "R.4.9",
    "Pseudoelement h2::first-letter: font-size 150%, color Olive",
    wszystkie(
        css("styl4.css", ["h2::first-letter", "h2:first-letter"], "font-size", "150%"),
        css("styl4.css", ["h2::first-letter", "h2:first-letter"], "color", "Olive"),
    ),
)

kryterium(
    "R.4.10",
    "Pseudoklasa img:hover: background-color #B3BC6D",
    css("styl4.css", "img:hover", "background-color", "#B3BC6D"),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Działające połączenie z bazą biuro i brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_polaczenie("wycieczki.php", "biuro"),
    ),
)

kryterium(
    "R.5.2",
    "Zamknięcie połączenia z bazą danych",
    php_zamkniecie("wycieczki.php"),
)

kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 1 lub skrypt 2 wysyła zapytanie 2",
    ktorykolwiek(
        kod_php(
            "wycieczki.php",
            r"SELECT\s+`?id`?\s*,\s*`?dataWyjazdu`?\s*,\s*`?cel`?\s*,\s*`?cena`?\s+FROM\s+`?wycieczki`?\s+WHERE\s+`?dostepna`?\s*=\s*(?:TRUE|1|'1')",
        ),
        kod_php(
            "wycieczki.php",
            r"SELECT\s+`?nazwaPliku`?\s*,\s*`?podpis`?\s+FROM\s+`?zdjecia`?\s+ORDER\s+BY\s+`?podpis`?\s+DESC",
        ),
    ),
)

kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla wiersze w formacie '<id>. dnia <dataWyjazdu> jedziemy do <cel>, cena: <cena>'",
    wszystkie(
        html_element(b_dane, "ul li", dokladnie=6),
        html_tekst(b_dane, "ul", "1. dnia 2019-09-08 jedziemy do Wlochy, Wenecja, cena: 1200"),
        html_tekst(b_dane, "ul", "2. dnia 2019-09-14 jedziemy do Wlochy, Wenecja, cena: 1200"),
        html_tekst(b_dane, "ul", "3. dnia 2019-08-14 jedziemy do Polska, Warszawa, cena: 640"),
        html_tekst(b_dane, "ul", "4. dnia 2019-08-14 jedziemy do Francja, Paryz, cena: 1300"),
        html_tekst(b_dane, "ul", "6. dnia 2019-09-14 jedziemy do Francja, Paryz, cena: 1200"),
        html_tekst(b_dane, "ul", "9. dnia 2019-09-14 jedziemy do Hiszpania, Barcelona, cena: 1400"),
    ),
)

kryterium(
    "R.5.5",
    "Skrypt 2 wyświetla 9 obrazów (src=nazwaPliku, alt=podpis)",
    wszystkie(
        html_element(b_srodkowy, "img", dokladnie=9),
        html_atrybut(b_srodkowy, "img[src='2.jpg']", "alt", "Wenecja"),
        html_atrybut(b_srodkowy, "img[src='4.jpg']", "alt", "Warszawa"),
        html_atrybut(b_srodkowy, "img[src='6.jpg']", "alt", "Paryz"),
        html_atrybut(b_srodkowy, "img[src='7.jpg']", "alt", "Nowy Jork"),
        html_atrybut(b_srodkowy, "img[src='9.jpg']", "alt", "Moskwa"),
        html_atrybut(b_srodkowy, "img[src='1.jpg']", "alt", "Londyn"),
        html_atrybut(b_srodkowy, "img[src='5.jpg']", "alt", "Budapeszt"),
        html_atrybut(b_srodkowy, "img[src='3.jpg']", "alt", "Berlin"),
        html_atrybut(b_srodkowy, "img[src='8.jpg']", "alt", "Barcelona"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
