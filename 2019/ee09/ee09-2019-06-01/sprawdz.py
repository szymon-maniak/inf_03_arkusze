import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2019-06-01", baza="wedkowanie", import_sql="baza.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza.sql do bazy wedkowanie udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa i wystepowanie z tabeli ryby dla ryb drapieżnych (styl_zycia = 1, 5 rekordów)",
    zapytanie(
        1,
        wierszy=5,
        kolumn=2,
        nazwy_kolumn=["nazwa", "wystepowanie"],
        wszystkie_wiersze=[
            ("Szczupak", "stawy, rzeki"),
            ("Sandacz", "stawy, jeziora, rzeki"),
            ("Okon", "rzeki"),
            ("Sum", "jeziora, rzeki"),
            ("Dorsz", "morza, oceany"),
        ],
        kolejnosc=False,
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: ryby_id i wymiar_ochronny z tabeli okres_ochronny dla wymiar_ochronny < 50 (5 rekordów)",
    wszystkie(
        zapytanie(
            2,
            wierszy=5,
            kolumn=2,
            nazwy_kolumn=["ryby_id", "wymiar_ochronny"],
            wszystkie_wiersze=[
                (2, 30),
                (4, 15),
                (6, 0),
                (7, 0),
                (8, 25),
            ],
            kolejnosc=False,
        ),
        # w danych z arkusza nie ma wymiarów między 30 a 50
        zapytanie_jak_wzor(
            2,
            "SELECT ryby_id, wymiar_ochronny FROM okres_ochronny WHERE wymiar_ochronny < 50",
            przed="UPDATE okres_ochronny SET wymiar_ochronny = 49 WHERE id = 5",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa, akwen, wojewodztwo dla łowisk będących jeziorami (rodzaj = 2, relacja, 2 rekordy)",
    wszystkie(
        zapytanie(
            3,
            wierszy=2,
            kolumn=3,
            nazwy_kolumn=["nazwa", "akwen", "wojewodztwo"],
            wszystkie_wiersze=[
                ("Sandacz", "Zbiornik Bukowka", "Dolnoslaskie"),
                ("Karp", "Jeziorko Bartbetowskie", "Warminsko-Mazurskie"),
            ],
            kolejnosc=False,
            sql_zawiera=r"\b(?:JOIN|,)\s*`?(?:lowisko|ryby)`?\b",
        ),
        # w danych z arkusza nie ma łowiska z rodzaj = 1 (morze)
        zapytanie_jak_wzor(
            3,
            "SELECT nazwa, akwen, wojewodztwo FROM ryby JOIN lowisko ON ryby.id = lowisko.ryby_id WHERE rodzaj = 2",
            przed="UPDATE lowisko SET rodzaj = 1 WHERE id = 4; UPDATE lowisko SET rodzaj = 2 WHERE id = 6",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie do tabeli ryby kolumny dobowy_limit typu całkowitego",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"ALTER\s+TABLE\s+`?ryby`?\s+ADD\s+(?:COLUMN\s+)?`?dobowy_limit`?"]),
        sql_tabela_istnieje("ryby", kolumny={"dobowy_limit": "int"}),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("wedkuj.php")

b_baner = blok(s, zawiera_tekst="Portal dla wędkarzy")
b_lewy = blok(s, zawiera_tekst="Ryby drapieżne naszych wód")
b_prawy = blok(s, zawiera_selektor="img[src='ryba1.jpg']")
b_stopka = blok(s, zawiera_tekst="Stronę wykonał")
b_kontener = rodzic(b_baner, "kontener całej strony")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Plik ryba1.jpg przeskalowany z zachowaniem proporcji: szerokość 550 px, wysokość 440 px (±5 px)",
    wszystkie(
        obraz("ryba1.jpg", szerokosc=550, tolerancja=0),
        obraz("ryba1.jpg", wysokosc=440, tolerancja=5),
    ),
)

kryterium(
    "R.2.2",
    "Plik wedkuj.php oraz zastosowany standard kodowania polskich znaków",
    wszystkie(plik_istnieje("wedkuj.php"), html5(s, wymagaj_lang=False)),
)

kryterium("R.2.3", "Tytuł strony: Wędkujemy", html_tytul(s, "Wędkujemy"))

kryterium(
    "R.2.4",
    "Podział strony na bloki (znaczniki sekcji): baner, lewy, prawy, stopka",
    wszystkie(
        _rozne_bloki(b_baner, b_lewy, b_prawy, b_stopka),
        html_kolejnosc(s, ["h1", "h2", "img[src='ryba1.jpg']"]),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=4),
    ),
)

kryterium(
    "R.2.5",
    "Baner h1 'Portal dla wędkarzy', lewy h2 'Ryby drapieżne naszych wód', stopka paragraf z PESEL",
    wszystkie(
        html_tekst(b_baner, "h1", "Portal dla wędkarzy"),
        html_tekst(b_lewy, "h2", "Ryby drapieżne naszych wód"),
        html_podpis(b_stopka, "p", "Stronę wykonał:"),
    ),
)

kryterium(
    "R.2.6",
    "W bloku lewym jedna lista punktowana <ul>, <li> generowana kodem PHP",
    wszystkie(
        html_element(b_lewy, "ul", dokladnie=1),
        html_element(b_lewy, "ul li", min_ile=1),
        kod_php("wedkuj.php", r"<li\b"),
    ),
)

kryterium(
    "R.2.7",
    "W bloku prawym obraz ryba1.jpg z tekstem alternatywnym 'Sum'",
    wszystkie(
        html_atrybut(b_prawy, "img", "src", "ryba1.jpg"),
        html_atrybut(b_prawy, "img[src='ryba1.jpg']", "alt", "Sum"),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu strony w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'Pobierz kwerendy' do pliku kwerendy.txt",
    html_link(s, href="kwerendy.txt", tekst="Pobierz kwerendy", wzgledna=True),
)

kryterium(
    "R.3.3",
    "Połączenie z zewnętrznym arkuszem stylów styl_1.css jako jedynym źródłem formatowania",
    html_arkusz_css(s, "styl_1.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Verdana",
    ktorykolwiek(
        css("styl_1.css", ["*", "body", "html"], "font-family", "Verdana"),
        css_dla("styl_1.css", b_kontener, "font-family", "Verdana"),
    ),
)

kryterium(
    "R.4.2",
    "Kolor tła #4682B4 dla banera i stopki oraz #40E0D0 dla panelu lewego i prawego",
    wszystkie(
        css_dla("styl_1.css", b_baner, "background-color", "#4682B4"),
        css_dla("styl_1.css", b_stopka, "background-color", "#4682B4"),
        css_dla("styl_1.css", b_lewy, "background-color", "#40E0D0"),
        css_dla("styl_1.css", b_prawy, "background-color", "#40E0D0"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera i stopki",
    wszystkie(
        css_dla("styl_1.css", b_baner, "color", "white"),
        css_dla("styl_1.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość panelu lewego i prawego na 500px",
    wszystkie(
        css_dla("styl_1.css", b_lewy, "height", "500px"),
        css_dla("styl_1.css", b_prawy, "height", "500px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość bloku lewego na 40% oraz bloku prawego na 60%",
    wszystkie(
        css_dla("styl_1.css", b_lewy, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl_1.css", b_prawy, "width", "60%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla banera i stopki",
    wszystkie(
        css_dla("styl_1.css", b_baner, "text-align", "center"),
        css_dla("styl_1.css", b_stopka, "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Marginesy wewnętrzne (padding) dla banera i stopki na 20px",
    wszystkie(
        css_dla("styl_1.css", b_baner, "padding", "20px"),
        css_dla("styl_1.css", b_stopka, "padding", "20px"),
    ),
)

kryterium(
    "R.4.8",
    "Rozmiar czcionki dla banera i stopki na 120%",
    wszystkie(
        css_dla("styl_1.css", b_baner, "font-size", "120%"),
        css_dla("styl_1.css", b_stopka, "font-size", "120%"),
    ),
)

kryterium(
    "R.4.9",
    "Obraz: padding 5px, margin 10px, border 1px solid #000080",
    wszystkie(
        css_dla("styl_1.css", s, "padding", "5px", selektor_html="img"),
        css_dla("styl_1.css", s, "margin", "10px", selektor_html="img"),
        css_dla("styl_1.css", s, "border", "1px solid #000080", selektor_html="img"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt PHP działa bez błędów i łączy się z bazą wedkowanie",
    wszystkie(
        php_ok(s),
        php_polaczenie("wedkuj.php", "wedkowanie"),
    ),
)

kryterium("R.5.2", "Zamknięcie połączenia z bazą danych", php_zamkniecie("wedkuj.php"))

kryterium(
    "R.5.3",
    "Skrypt wysyła do bazy danych zapytanie 1 z R.1.3",
    kod_php("wedkuj.php", r"SELECT\s+.*nazwa.*wystepowanie.*FROM\s+`?ryby`?.*styl_zycia\s*=\s*['\"]?1['\"]?"),
)

kryterium(
    "R.5.4",
    "Skrypt wyświetla każdy zwrócony wiersz wg wzoru: <nazwa>, występowanie: <wystepowanie>",
    wszystkie(
        html_element(b_lewy, "ul li", dokladnie=5),
        html_tekst(
            b_lewy,
            "ul li",
            [
                "Szczupak, występowanie: stawy, rzeki",
                "Sandacz, występowanie: stawy, jeziora, rzeki",
                "Okon, występowanie: rzeki",
                "Sum, występowanie: jeziora, rzeki",
                "Dorsz, występowanie: morza, oceany",
            ],
        ),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
