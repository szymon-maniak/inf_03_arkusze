import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2021-01-05", baza="egzamin", import_sql="egzamin.sql")

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z egzamin.sql do bazy egzamin udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: czas, kierunek, nr_rejsu, status_lotu z tabeli przyloty sortowane rosnąco wg czasu (8 rekordów)",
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
)

kryterium(
    "R.1.4",
    "Zapytanie 2: zliczenie przylotów w godzinach 10:00 – 10:59 (wynik 7)",
    zapytanie(2, wartosc=7),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: nr_rejsu (przyloty) i typ (samoloty) dla kierunku Warszawa (W63454, Boening 737)",
    zapytanie(
        3,
        wierszy=1,
        kolumn=2,
        nazwy_kolumn=["nr_rejsu", "typ"],
        pierwszy_wiersz=("W63454", "Boening 737"),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: aktualizacja status_lotu na 'opoznienie 20 min' w tabeli odloty dla nr_rejsu='LX5673'",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SELECT status_lotu FROM odloty WHERE nr_rejsu='LX5673'",
            wartosc="opoznienie 20 min",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

wlacz_sesje()
s = pobierz_php("lotnisko.php")     # pierwsze wejście (bez ciasteczka)
s2 = pobierz_php("lotnisko.php")    # drugie wejście (z ciasteczkiem)

b_baner1 = blok(s, zawiera_selektor="img[src='zad5.png']")
b_baner2 = blok(s, zawiera_tekst="Przyloty")
b_baner3 = blok(s, zawiera_tekst="przydatne linki")
b_glowny = blok(s, zawiera_selektor="table")
b_stopka1 = blok(s, zawiera_tekst="ciasteczek")
b_stopka2 = blok(s, zawiera_tekst="Autor:")
b_stopka1_druga = blok(s2, zawiera_tekst="Witaj ponownie")
b_kontener = rodzic(b_baner1, "kontener całej strony")

kryterium(
    "R.2.1",
    "Plik zad5.png przeskalowany z zachowaniem proporcji: wysokość 200 px, szerokość 305 px (±5 px), przezroczystość",
    wszystkie(
        obraz("zad5.png", wysokosc=200, tolerancja=0, przezroczyste=True, format="PNG"),
        obraz("zad5.png", szerokosc=305, tolerancja=5),
    ),
)

kryterium(
    "R.2.2",
    "Plik lotnisko.php z właściwym standardem kodowania polskich znaków",
    wszystkie(plik_istnieje("lotnisko.php"), html5(s, wymagaj_lang=False)),
)

kryterium("R.2.3", "Tytuł strony: Port Lotniczy", html_tytul(s, "Port Lotniczy"))


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.4",
    "Podział strony na bloki (znaczniki sekcji): trzy bloki banera, blok główny, dwa bloki stopki",
    wszystkie(
        _rozne_bloki(b_baner1, b_baner2, b_baner3, b_glowny, b_stopka1, b_stopka2),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=6),
    ),
)

kryterium(
    "R.2.5",
    "Baner 2: h1 'Przyloty'; baner 3: h3 'przydatne linki'; stopka 1: paragraf <p>",
    wszystkie(
        html_tekst(b_baner2, "h1", "Przyloty"),
        html_tekst(b_baner3, "h3", "przydatne linki"),
        html_element(b_stopka1, "p", min_ile=1),
    ),
)

kryterium(
    "R.2.6",
    "W pierwszym bloku banera obraz zad5.png z tekstem alternatywnym 'logo lotnisko'",
    wszystkie(
        html_atrybut(b_baner1, "img", "src", "zad5.png"),
        html_atrybut(b_baner1, "img[src='zad5.png']", "alt", "logo lotnisko"),
    ),
)

kryterium(
    "R.2.7",
    "W bloku głównym tabela o 4 kolumnach (<table>, <tr>, <td>)",
    html_tabela(b_glowny, min_wierszy=2, kolumn=4, wymagaj_td=True),
)

kryterium(
    "R.2.8",
    "Pierwszy wiersz tabeli jest wierszem nagłówkowym z 4 komórkami (<th> lub <thead><td>)",
    ktorykolwiek(
        html_element(b_glowny, "table tr:first-of-type th", dokladnie=4),
        html_element(b_glowny, "table thead tr td", dokladnie=4),
    ),
)

kryterium(
    "R.2.9",
    "W pierwszym bloku stopki 'Dzień dobry!...' pogrubione lub 'Witaj ponownie...' pochylone",
    ktorykolwiek(
        html_element(b_stopka1, "b, strong"),
        css_dla("styl5.css", b_stopka1, "font-weight", "bold", selektor_html="p"),
        html_element(b_stopka1_druga, "i, em"),
        css_dla("styl5.css", b_stopka1_druga, "font-style", "italic", selektor_html="p"),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik prowadzi do pliku tekstowego z kwerendami (kwerendy.txt)",
    html_link(s, href="kwerendy.txt", wzgledna=True),
)

kryterium(
    "R.3.3",
    "Odnośnik otwiera się w nowym oknie lub karcie (target='_blank')",
    html_atrybut(s, "a[href*='kwerendy.txt']", "target", "_blank"),
)

kryterium(
    "R.3.4",
    "Zewnętrzny arkusz styl5.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl5.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Krój czcionki Garamond dla body lub kontenera całej strony",
    ktorykolwiek(
        css("styl5.css", ["body", "html", "*"], "font-family", "Garamond"),
        css_dla("styl5.css", b_kontener, "font-family", "Garamond"),
    ),
)

kryterium(
    "R.4.2",
    "Tło rgb(30, 144, 255) (body lub kontener) oraz rgb(0, 0, 128) (blok główny)",
    wszystkie(
        ktorykolwiek(
            css("styl5.css", ["body", "html"], "background-color", "rgb(30, 144, 255)"),
            css_dla("styl5.css", b_kontener, "background-color", "rgb(30, 144, 255)"),
        ),
        css_dla("styl5.css", b_glowny, "background-color", "rgb(0, 0, 128)"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla body lub kontenera całej strony",
    ktorykolwiek(
        css("styl5.css", ["body", "html", "*"], "color", "white"),
        css_dla("styl5.css", b_kontener, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość wszystkich trzech bloków banera: 200px",
    wszystkie(
        css_dla("styl5.css", b_baner1, "height", "200px"),
        css_dla("styl5.css", b_baner2, "height", "200px"),
        css_dla("styl5.css", b_baner3, "height", "200px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: baner 1 i 3 = 25%, baner 2 i obie stopki = 50%, tabela = 100%",
    wszystkie(
        css_dla("styl5.css", b_baner1, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_baner3, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_baner2, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_stopka1, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_stopka2, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_glowny, "width", "100%", selektor_html="table"),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka (baner 2, stopka 1) oraz do prawej (stopka 2)",
    wszystkie(
        css_dla("styl5.css", b_baner2, "text-align", "center"),
        css_dla("styl5.css", b_stopka1, "text-align", "center"),
        css_dla("styl5.css", b_stopka2, "text-align", "right"),
    ),
)

kryterium(
    "R.4.7",
    "Padding: 60px (główny), 20px (p), 10px (td lub th), jedynie padding-top 100px (stopka 2)",
    wszystkie(
        css_dla("styl5.css", b_glowny, "padding", "60px"),
        css("styl5.css", "p", "padding", "20px"),
        ktorykolwiek(
            css("styl5.css", "td", "padding", "10px"),
            css("styl5.css", "th", "padding", "10px"),
        ),
        css_dla("styl5.css", b_stopka2, "padding-top", "100px"),
        nie_(css_dla("styl5.css", b_stopka2, "padding-left", "100px"), "stopka 2 ma mieć wyłącznie padding-top 100px"),
    ),
)

kryterium(
    "R.4.8",
    "Obramowanie 1px solid rgb(192, 192, 192) dla p oraz td/th; border-collapse: collapse dla table",
    wszystkie(
        css("styl5.css", "p", "border", "1px solid rgb(192, 192, 192)"),
        ktorykolwiek(
            css("styl5.css", "td", "border", "1px solid rgb(192, 192, 192)"),
            css("styl5.css", "th", "border", "1px solid rgb(192, 192, 192)"),
        ),
        css_dla("styl5.css", b_glowny, "border-collapse", "collapse", selektor_html="table"),
    ),
)

kryterium(
    "R.4.9",
    "Po najechaniu kursorem (:hover) na paragraf kolor tła zmienia się na rgb(192, 192, 192)",
    css("styl5.css", "p:hover", "background-color", "rgb(192, 192, 192)"),
)

kryterium(
    "R.4.10",
    "Rozmiar czcionki 250% (baner 2), 200% (p) oraz text-transform: uppercase (blok główny)",
    wszystkie(
        css_dla("styl5.css", b_baner2, "font-size", "250%"),
        css("styl5.css", "p", "font-size", "200%"),
        css_dla("styl5.css", b_glowny, "text-transform", "uppercase"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt napisano w języku PHP i działa bez błędów/ostrzeżeń",
    wszystkie(
        php_ok(s),
        php_ok(s2),
        kod_php("lotnisko.php", r"\S+"),
    ),
)

kryterium(
    "R.5.2",
    "Skrypt 1 łączy się z serwerem bazy danych i wybiera bazę egzamin",
    php_polaczenie("lotnisko.php", "egzamin"),
)

kryterium("R.5.3", "Zamknięcie połączenia z bazą danych", php_zamkniecie("lotnisko.php"))

kryterium(
    "R.5.4",
    "Skrypt 1 wysyła do bazy zapytanie 1",
    kod_php("lotnisko.php", r"SELECT.+czas.+kierunek.+nr_rejsu.+status_lotu.+FROM\s+`?przyloty`?"),
)

kryterium(
    "R.5.5",
    "Skrypt 1 wyświetla dane z bazy w kolejnych wierszach tabeli (8 wierszy danych)",
    wszystkie(
        html_tabela(b_glowny, wierszy=9, kolumn=4, wymagaj_td=True),
        html_tekst(b_glowny, "table td", ["09:45:00", "Warszawa", "W63454", "wyladowal", "10:33:00", "Zurych", "W68546"]),
    ),
)

kryterium(
    "R.5.6",
    "Skrypt 2 wykorzystuje ciasteczka: setcookie, isset oraz $_COOKIE",
    wszystkie(
        kod_php("lotnisko.php", r"\bsetcookie\s*\("),
        kod_php("lotnisko.php", r"\bisset\s*\("),
        kod_php("lotnisko.php", r"\$_COOKIE\s*\["),
    ),
)

kryterium(
    "R.5.7",
    "Zakładane ciasteczko ma czas trwania 2 godziny od utworzenia (time() + 7200 lub równoważne)",
    kod_php("lotnisko.php", r"setcookie\s*\([^;]*time\s*\(\s*\)\s*\+\s*(?:7200|2\s*\*\s*3600|3600\s*\*\s*2|60\s*\*\s*60\s*\*\s*2|2\s*\*\s*60\s*\*\s*60)"),
)

kryterium(
    "R.5.8",
    "Pierwsze wejście: 'Dzień dobry! Strona lotniska używa ciasteczek'; kolejne: 'Witaj ponownie na stronie lotniska'",
    wszystkie(
        html_tekst(b_stopka1, "p", "Dzień dobry! Strona lotniska używa ciasteczek"),
        html_tekst(b_stopka1_druga, "p", "Witaj ponownie na stronie lotniska"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
