"""Sprawdzarka ee09-2024-01-02.

Brak oficjalnych zasad oceniania – kryteria wynikają z treści arkusza (numeracja A.1, A.2, ...):
A.1 operacje na bazie danych, A.2 zawartość witryny, A.3 działanie witryny, A.4 styl CSS, A.5 skrypty.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2024-01-02", baza="egzamin", import_sql="egzamin.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# A.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("A.1.1", "Import tabel z egzamin.sql do bazy egzamin udokumentowany zrzutem import.png")

kryterium(
    "A.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "A.1.3",
    "Zapytanie 1: czas, kierunek, nr_rejsu, status_lotu z tabeli przyloty posortowane rosnąco wg czasu (8 rekordów)",
    wszystkie(
        zapytanie(
            1,
            wierszy=8,
            kolumn=4,
            nazwy_kolumn=["czas", "kierunek", "nr_rejsu", "status_lotu"],
            warunek_wierszy=lambda w: (
                [str(r[2]) for r in w] == ["W63454", "LX3447", "LX5473", "LX5728", "LH9829", "LH9898", "LH3331", "W68546"]
                and [str(r[1]) for r in w] == ["Warszawa", "Londyn LT", "Malta", "Wieden", "Berlin", "Hamburg", "Monachium", "Zurych"],
                f"kolejność rejsów: {[r[2] for r in w]}",
            ),
        ),
        # w danych z arkusza przyloty są już ułożone według czasu
        zapytanie_jak_wzor(
            1,
            "SELECT czas, kierunek, nr_rejsu, status_lotu FROM przyloty ORDER BY czas",
            przed="UPDATE przyloty SET czas = '10:40:00' WHERE id = 1",
        ),
    ),
)

kryterium(
    "A.1.4",
    "Zapytanie 2: zliczenie przylotów w godzinach 10:00 – 10:59 (wynik 7)",
    wszystkie(
        zapytanie(2, wartosc=7),
        # w danych z arkusza nie ma przylotów po 10:59
        zapytanie_jak_wzor(
            2,
            "SELECT COUNT(*) FROM przyloty WHERE czas >= '10:00:00' AND czas <= '10:59:00'",
            przed="UPDATE przyloty SET czas = '10:00:00' WHERE id = 2; UPDATE przyloty SET czas = '10:59:00' WHERE id = 3; "
            "UPDATE przyloty SET czas = '11:00:00' WHERE id = 4; UPDATE przyloty SET czas = '09:59:00' WHERE id = 5",
        ),
    ),
)

kryterium(
    "A.1.5",
    "Zapytanie 3: nr_rejsu z przyloty i typ z samoloty dla kierunku Warszawa (W63454, Boening 737)",
    zapytanie(
        3,
        wierszy=1,
        kolumn=2,
        nazwy_kolumn=["nr_rejsu", "typ"],
        pierwszy_wiersz=("W63454", "Boening 737"),
    ),
)

kryterium(
    "A.1.6",
    "Zapytanie 4: aktualizacja status_lotu na 'opoznienie 20 min' w tabeli odloty dla nr_rejsu = 'LX5673'",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SELECT status_lotu FROM odloty WHERE nr_rejsu='LX5673'",
            wartosc="opoznienie 20 min",
        ),
        # statusy pozostałych lotów bez zmian
        zapytanie_jak_wzor(4, "UPDATE odloty SET status_lotu = 'opoznienie 20 min' WHERE nr_rejsu = 'LX5673'"),
    ),
)

# ---------------------------------------------------------------------------
# A.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

wlacz_sesje()
s = pobierz_php("lotnisko.php")     # pierwsze wejście (bez ciasteczka)
s2 = pobierz_php("lotnisko.php")    # drugie wejście (z ciasteczkiem)
# w danych z arkusza przyloty są już ułożone według czasu, więc sortowanie widać dopiero po zmianie czasu
wykonaj_sql("UPDATE przyloty SET czas = '10:40:00' WHERE nr_rejsu = 'W63454'")
s_sort = pobierz_php("lotnisko.php")
wykonaj_sql("UPDATE przyloty SET czas = '09:45:00' WHERE nr_rejsu = 'W63454'")

b_baner1 = blok(s, zawiera_selektor="img[src='zad5.png']")
b_baner2 = blok(s, zawiera_tekst="Przyloty")
b_baner3 = blok(s, zawiera_tekst="przydatne linki")
b_glowny = blok(s, zawiera_selektor="table")
b_stopka1 = blok(s, zawiera_tekst="ciasteczek")
b_stopka2 = blok(s, zawiera_tekst="Autor:")
b_stopka1_druga = blok(s2, zawiera_tekst="Witaj ponownie")

kryterium(
    "A.2.1",
    "zad5.png: wysokość dokładnie 200 px, proporcje zachowane (szerokość ok. 305 px ±5), zachowana przezroczystość",
    wszystkie(
        obraz("zad5.png", wysokosc=200, tolerancja=0, przezroczyste=True, format="PNG"),
        obraz("zad5.png", szerokosc=305, tolerancja=5),
    ),
)

kryterium("A.2.2", "Witrynę zapisano w pliku lotnisko.php", plik_istnieje("lotnisko.php"))

kryterium("A.2.3", "Kodowanie polskich znaków, <!DOCTYPE html> i język polski (lang='pl')", html5(s))

kryterium("A.2.4", "Tytuł strony: Port Lotniczy", html_tytul(s, "Port Lotniczy"))


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "A.2.5",
    "Podział strony na bloki (znaczniki sekcji): trzy bloki banera, blok główny, dwa bloki stopki",
    wszystkie(
        _rozne_bloki(b_baner1, b_baner2, b_baner3, b_glowny, b_stopka1, b_stopka2),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=6),
    ),
)

kryterium(
    "A.2.6",
    "Pierwszy blok banera: obraz zad5.png z tekstem alternatywnym 'logo lotnisko'",
    wszystkie(
        html_atrybut(b_baner1, "img", "src", "zad5.png"),
        html_atrybut(b_baner1, "img[src='zad5.png']", "alt", "logo lotnisko"),
    ),
)

kryterium(
    "A.2.7",
    "Drugi blok banera: h1 'Przyloty'; trzeci blok banera: h3 'przydatne linki' i odnośnik 'Pobierz...'",
    wszystkie(
        html_tekst(b_baner2, "h1", "Przyloty"),
        html_tekst(b_baner3, "h3", "przydatne linki"),
        ktorykolwiek(
            html_link(b_baner3, tekst="Pobierz..."),
            html_link(b_baner3, tekst="Pobierz…"),
        ),
    ),
)

kryterium(
    "A.2.8",
    "Blok główny: tabela o 4 kolumnach z nagłówkami 'czas', 'kierunek', 'numer rejsu', 'status'",
    wszystkie(
        html_tabela(b_glowny, min_wierszy=2, kolumn=4, wymagaj_th=True, wymagaj_td=True),
        html_wartosci(b_glowny, "th", ["czas", "kierunek", "numer rejsu", "status"]),
    ),
)

kryterium(
    "A.2.9",
    "Drugi blok stopki: tekst 'Autor: ...' z numerem zdającego",
    html_podpis(b_stopka2, None, "Autor:"),
)

# ---------------------------------------------------------------------------
# A.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("A.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu (trzy banery, blok główny, dwie stopki)")

kryterium(
    "A.3.2",
    "Odnośnik 'Pobierz...' otwiera plik kwerendy.txt w nowym oknie (target='_blank')",
    wszystkie(
        html_link(b_baner3, href="kwerendy.txt", wzgledna=True),
        html_atrybut(b_baner3, "a[href*='kwerendy.txt']", "target", "_blank"),
    ),
)

kryterium(
    "A.3.3",
    "Zewnętrzny arkusz styl5.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl5.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# A.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "A.4.1",
    "Pierwszy i trzeci blok banera: szerokość 25%, wysokość 200 px",
    wszystkie(
        css_dla("styl5.css", b_baner1, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_baner3, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_baner1, "height", "200px"),
        css_dla("styl5.css", b_baner3, "height", "200px"),
    ),
)

kryterium(
    "A.4.2",
    "Drugi blok banera: text-align center, szerokość 50%, wysokość 200 px, font-size 250%",
    wszystkie(
        css_dla("styl5.css", b_baner2, "text-align", "center"),
        css_dla("styl5.css", b_baner2, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_baner2, "height", "200px"),
        css_dla("styl5.css", b_baner2, "font-size", "250%"),
    ),
)

kryterium(
    "A.4.3",
    "Blok główny: tło rgb(0, 0, 128), padding 60 px, text-transform: uppercase",
    wszystkie(
        css_dla("styl5.css", b_glowny, "background-color", "rgb(0, 0, 128)"),
        css_dla("styl5.css", b_glowny, "padding", "60px"),
        css_dla("styl5.css", b_glowny, "text-transform", "uppercase"),
    ),
)

kryterium(
    "A.4.4",
    "Pierwszy blok stopki: text-align center, szerokość 50%",
    wszystkie(
        css_dla("styl5.css", b_stopka1, "text-align", "center"),
        css_dla("styl5.css", b_stopka1, "width", "50%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "A.4.5",
    "Drugi blok stopki: text-align right, szerokość 50%, jedynie padding-top 100 px",
    wszystkie(
        css_dla("styl5.css", b_stopka2, "text-align", "right"),
        css_dla("styl5.css", b_stopka2, "width", "50%", akceptuj_flex_grid=True),
        css_jedynie("styl5.css", b_stopka2, "padding", {"top": "100px"}),
    ),
)

kryterium(
    "A.4.6",
    "Selektor body: krój czcionki Garamond, tło rgb(30, 144, 255), biały kolor czcionki",
    wszystkie(
        css("styl5.css", "body", "font-family", "Garamond"),
        css("styl5.css", "body", "background-color", "rgb(30, 144, 255)"),
        css("styl5.css", "body", "color", "white"),
    ),
)

kryterium(
    "A.4.7",
    "Selektor p: padding 20 px, font-size 200%, border 1px solid rgb(192, 192, 192)",
    wszystkie(
        css("styl5.css", "p", "padding", "20px"),
        css("styl5.css", "p", "font-size", "200%"),
        css("styl5.css", "p", "border", "1px solid rgb(192, 192, 192)"),
    ),
)

kryterium(
    "A.4.8",
    "Najechanie kursorem na paragraf (p:hover): tło rgb(192, 192, 192)",
    css("styl5.css", "p:hover", "background-color", "rgb(192, 192, 192)"),
)

kryterium(
    "A.4.9",
    "Selektor table: szerokość 100%, border-collapse: collapse",
    wszystkie(
        css("styl5.css", "table", "width", "100%"),
        css("styl5.css", "table", "border-collapse", "collapse"),
    ),
)

kryterium(
    "A.4.10",
    "Selektory td i th: border 1px solid rgb(192, 192, 192), padding 10 px",
    wszystkie(
        css("styl5.css", "td", "border", "1px solid rgb(192, 192, 192)"),
        css("styl5.css", "th", "border", "1px solid rgb(192, 192, 192)"),
        css("styl5.css", "td", "padding", "10px"),
        css("styl5.css", "th", "padding", "10px"),
    ),
)

# ---------------------------------------------------------------------------
# A.5 Skrypty
# ---------------------------------------------------------------------------

kryterium(
    "A.5.1",
    "Połączenie z serwerem bazy danych (localhost, root) i wybór bazy egzamin; brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_ok(s2),
        php_polaczenie("lotnisko.php", "egzamin", wymagaj_localhost_root=True),
    ),
)

kryterium("A.5.2", "Po wykonaniu operacji na bazie skrypt zamyka połączenie z serwerem", php_zamkniecie("lotnisko.php"))

# czas, kierunek, numer rejsu i status kolejnych przylotów
PRZYLOTY = [
    ("09:45", "Warszawa", "W63454", "wyladowal"),
    ("10:03", "Londyn LT", "LX3447", "opoznienie 10 min"),
    ("10:06", "Malta", "LX5473", "planowy"),
    ("10:13", "Wieden", "LX5728", ""),
    ("10:16", "Berlin", "LH9829", ""),
    ("10:19", "Hamburg", "LH9898", ""),
    ("10:22", "Monachium", "LH3331", ""),
    ("10:33", "Zurych", "W68546", ""),
]

kryterium(
    "A.5.3",
    "Skrypt 1 wysyła do bazy danych zapytanie 1 (posortowane rosnąco według czasu)",
    wszystkie(
        kod_php("lotnisko.php", r"SELECT.+czas.+kierunek.+nr_rejsu.+status_lotu.+FROM\s+`?przyloty`?"),
        html_wiersze_tabeli(s_sort, [(None, None, w[2], None) for w in [*PRZYLOTY[1:], PRZYLOTY[0]]]),
    ),
)

kryterium(
    "A.5.4",
    "Skrypt 1 wyświetla dane z bazy w kolejnych wierszach tabeli, w odpowiednich komórkach (8 wierszy danych + nagłówek)",
    wszystkie(
        html_tabela(b_glowny, wierszy=9, kolumn=4, wymagaj_td=True),
        html_wiersze_tabeli(b_glowny, [([w[0], f"{w[0]}:00"], *w[1:]) for w in PRZYLOTY]),
    ),
)

kryterium(
    "A.5.5",
    "Skrypt 2 zakłada ciasteczko z czasem trwania 2 godziny od utworzenia (setcookie, time() + 7200)",
    wszystkie(
        kod_php("lotnisko.php", r"\bsetcookie\s*\("),
        kod_php("lotnisko.php", r"\$_COOKIE\s*\["),
        kod_php(
            "lotnisko.php",
            r"setcookie\s*\([^;]*time\s*\(\s*\)\s*\+\s*(?:7200|2\s*\*\s*3600|3600\s*\*\s*2|60\s*\*\s*60\s*\*\s*2|2\s*\*\s*60\s*\*\s*60)",
        ),
    ),
)

kryterium(
    "A.5.6",
    "Skrypt 2: pierwsze wejście wyświetla w paragrafie pogrubiony komunikat 'Dzień dobry! Strona lotniska używa ciasteczek'",
    wszystkie(
        html_tekst(b_stopka1, "p", "Dzień dobry! Strona lotniska używa ciasteczek"),
        ktorykolwiek(
            html_element(b_stopka1, "p b, p strong, b p, strong p"),
            css_dla("styl5.css", b_stopka1, "font-weight", "bold", selektor_html="p"),
        ),
    ),
)

kryterium(
    "A.5.7",
    "Skrypt 2: ponowne wejście wyświetla w paragrafie pochylony komunikat 'Witaj ponownie na stronie lotniska'",
    wszystkie(
        html_tekst(b_stopka1_druga, "p", "Witaj ponownie na stronie lotniska"),
        ktorykolwiek(
            html_element(b_stopka1_druga, "p i, p em, i p, em p"),
            css_dla("styl5.css", b_stopka1_druga, "font-style", "italic", selektor_html="p"),
        ),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
