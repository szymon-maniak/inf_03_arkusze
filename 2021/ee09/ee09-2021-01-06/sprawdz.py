import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2021-01-06", baza="egzamin", import_sql="egzamin.sql")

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
    "Zapytanie 1: id, nr_rejsu, czas, kierunek, status_lotu z tabeli odloty sortowane malejąco wg czasu (10 rekordów)",
    zapytanie(
        1,
        wierszy=10,
        kolumn=5,
        nazwy_kolumn=["id", "nr_rejsu", "czas", "kierunek", "status_lotu"],
        warunek_wierszy=lambda w: (
            [int(r[0]) for r in w] == [9, 8, 7, 6, 5, 4, 10, 3, 1, 2],
            f"kolejność id: {[r[0] for r in w]}",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: najwcześniejszy czas odlotu z przedziału 10:10 – 10:19 (10:13:00)",
    zapytanie(2, wartosc="10:13:00"),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: nr_rejsu (odloty) i linie (samoloty) dla kierunku Malta (LX5673, SWISS)",
    zapytanie(
        3,
        wierszy=1,
        kolumn=2,
        nazwy_kolumn=["nr_rejsu", "linie"],
        pierwszy_wiersz=("LX5673", "SWISS"),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: aktualizacja status_lotu na 'planowy' w tabeli przyloty dla nr_rejsu='LH9829'",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SELECT status_lotu FROM przyloty WHERE nr_rejsu='LH9829'",
            wartosc="planowy",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

wlacz_sesje()
s = pobierz_php("airport.php")     # pierwsze wejście (bez ciasteczka)
s2 = pobierz_php("airport.php")    # drugie wejście (z ciasteczkiem)

b_baner1 = blok(s, zawiera_tekst="Odloty z lotniska")
b_baner2 = blok(s, zawiera_selektor="img[src='zad6.png']")
b_glowny = blok(s, zawiera_selektor="table")
b_stopka1 = blok(s, zawiera_selektor="a[href]")
b_stopka2 = blok(s, zawiera_tekst="Dzień dobry")
b_stopka3 = blok(s, zawiera_tekst="Autor:")
b_stopka2_druga = blok(s2, zawiera_tekst="Miło nam")
b_kontener = rodzic(b_baner1, "kontener całej strony")

kryterium(
    "R.2.1",
    "Plik zad6.png przeskalowany z zachowaniem proporcji: wysokość 150 px, szerokość 371 px (±5 px), przezroczystość",
    wszystkie(
        obraz("zad6.png", wysokosc=150, tolerancja=0, przezroczyste=True, format="PNG"),
        obraz("zad6.png", szerokosc=371, tolerancja=5),
    ),
)

kryterium(
    "R.2.2",
    "Plik airport.php z właściwym standardem kodowania polskich znaków",
    wszystkie(plik_istnieje("airport.php"), html5(s, wymagaj_lang=False)),
)

kryterium("R.2.3", "Tytuł strony: Odloty samolotów", html_tytul(s, "Odloty samolotów"))


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.4",
    "Podział strony na bloki (znaczniki sekcji): dwa bloki banera, blok główny, trzy bloki stopki",
    wszystkie(
        _rozne_bloki(b_baner1, b_baner2, b_glowny, b_stopka1, b_stopka2, b_stopka3),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=6),
    ),
)

kryterium(
    "R.2.5",
    "Baner 1: h2 'Odloty z lotniska'; główny: h4 'tabela odlotów'; stopka 2: paragraf <p>",
    wszystkie(
        html_tekst(b_baner1, "h2", "Odloty z lotniska"),
        html_tekst(b_glowny, "h4", "tabela odlotów"),
        html_element(b_stopka2, "p", min_ile=1),
    ),
)

kryterium(
    "R.2.6",
    "W drugim bloku banera obraz zad6.png z tekstem alternatywnym 'logotyp'",
    wszystkie(
        html_atrybut(b_baner2, "img", "src", "zad6.png"),
        html_atrybut(b_baner2, "img[src='zad6.png']", "alt", "logotyp"),
    ),
)

kryterium(
    "R.2.7",
    "W bloku głównym tabela o 5 kolumnach (<table>, <tr>, <td>)",
    html_tabela(b_glowny, min_wierszy=2, kolumn=5, wymagaj_td=True),
)

kryterium(
    "R.2.8",
    "Pierwszy wiersz tabeli jest wierszem nagłówkowym z 5 komórkami (<th> lub <thead><td>)",
    ktorykolwiek(
        html_element(b_glowny, "table tr:first-of-type th", dokladnie=5),
        html_element(b_glowny, "table thead tr td", dokladnie=5),
    ),
)

kryterium(
    "R.2.9",
    "W drugim bloku stopki 'Dzień dobry!...' pochylone lub 'Miło nam...' pogrubione",
    ktorykolwiek(
        html_element(b_stopka2, "i, em"),
        css_dla("styl6.css", b_stopka2, "font-style", "italic", selektor_html="p"),
        html_element(b_stopka2_druga, "b, strong"),
        css_dla("styl6.css", b_stopka2_druga, "font-weight", "bold", selektor_html="p"),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik prowadzi do pliku ze zrzutem ekranu (np. kw1.jpg)",
    html_element(s, "a[href$='.jpg'], a[href$='.jpeg'], a[href$='.png'], a[href$='.JPG'], a[href$='.PNG']"),
)

kryterium(
    "R.3.3",
    "Odnośnik otwiera się w nowym oknie / karcie przeglądarki (target='_blank')",
    html_atrybut(b_stopka1, "a", "target", "_blank"),
)

kryterium(
    "R.3.4",
    "Zewnętrzny arkusz styl6.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl6.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Krój czcionki Arial dla body lub kontenera całej strony",
    ktorykolwiek(
        css("styl6.css", ["body", "html", "*"], "font-family", "Arial"),
        css_dla("styl6.css", b_kontener, "font-family", "Arial"),
    ),
)

kryterium(
    "R.4.2",
    "Tło rgb(244, 164, 96) (body lub kontener) oraz rgb(128, 0, 0) (blok główny)",
    wszystkie(
        ktorykolwiek(
            css("styl6.css", ["body", "html"], "background-color", "rgb(244, 164, 96)"),
            css_dla("styl6.css", b_kontener, "background-color", "rgb(244, 164, 96)"),
        ),
        css_dla("styl6.css", b_glowny, "background-color", "rgb(128, 0, 0)"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla body lub kontenera całej strony",
    ktorykolwiek(
        css("styl6.css", ["body", "html", "*"], "color", "white"),
        css_dla("styl6.css", b_kontener, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość obu bloków banera: 150px",
    wszystkie(
        css_dla("styl6.css", b_baner1, "height", "150px"),
        css_dla("styl6.css", b_baner2, "height", "150px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: baner 1 = 75%, baner 2 = 25%, stopka 1 i 3 = 20%, stopka 2 = 60%, tabela = 100%",
    wszystkie(
        css_dla("styl6.css", b_baner1, "width", "75%", akceptuj_flex_grid=True),
        css_dla("styl6.css", b_baner2, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl6.css", b_stopka1, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl6.css", b_stopka2, "width", "60%", akceptuj_flex_grid=True),
        css_dla("styl6.css", b_stopka3, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl6.css", b_glowny, "width", "100%", selektor_html="table"),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla pierwszego bloku banera i drugiego bloku stopki",
    wszystkie(
        css_dla("styl6.css", b_baner1, "text-align", "center"),
        css_dla("styl6.css", b_stopka2, "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Padding: 50px (główny), 5px (td lub th), jedynie padding-top 90px (stopka 1 i 3)",
    wszystkie(
        css_dla("styl6.css", b_glowny, "padding", "50px"),
        ktorykolwiek(
            css("styl6.css", "td", "padding", "5px"),
            css("styl6.css", "th", "padding", "5px"),
        ),
        css_dla("styl6.css", b_stopka1, "padding-top", "90px"),
        css_dla("styl6.css", b_stopka3, "padding-top", "90px"),
        nie_(css_dla("styl6.css", b_stopka1, "padding-left", "90px"), "stopka 1 ma mieć wyłącznie padding-top 90px"),
        nie_(css_dla("styl6.css", b_stopka3, "padding-left", "90px"), "stopka 3 ma mieć wyłącznie padding-top 90px"),
    ),
)

kryterium(
    "R.4.8",
    "Obramowanie: p = 2px dotted rgb(169, 169, 169); td/th = 1px solid rgb(192, 192, 192); table border-collapse: collapse",
    wszystkie(
        css("styl6.css", "p", "border", "2px dotted rgb(169, 169, 169)"),
        ktorykolwiek(
            css("styl6.css", "td", "border", "1px solid rgb(192, 192, 192)"),
            css("styl6.css", "th", "border", "1px solid rgb(192, 192, 192)"),
        ),
        css_dla("styl6.css", b_glowny, "border-collapse", "collapse", selektor_html="table"),
    ),
)

kryterium(
    "R.4.9",
    "Po najechaniu kursorem (:hover) na paragraf kolor tła zmienia się na rgb(169, 169, 169)",
    css("styl6.css", "p:hover", "background-color", "rgb(169, 169, 169)"),
)

kryterium(
    "R.4.10",
    "Rozmiar czcionki 200% (baner 1), 150% (p) oraz text-transform: uppercase (blok główny)",
    wszystkie(
        css_dla("styl6.css", b_baner1, "font-size", "200%"),
        css("styl6.css", "p", "font-size", "150%"),
        css_dla("styl6.css", b_glowny, "text-transform", "uppercase"),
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
        kod_php("airport.php", r"\S+"),
    ),
)

kryterium(
    "R.5.2",
    "Skrypt 1 łączy się z serwerem bazy danych i wybiera bazę egzamin",
    php_polaczenie("airport.php", "egzamin"),
)

kryterium("R.5.3", "Zamknięcie połączenia z bazą danych", php_zamkniecie("airport.php"))

kryterium(
    "R.5.4",
    "Skrypt 1 wysyła do bazy zapytanie 1",
    kod_php("airport.php", r"SELECT.+id.+nr_rejsu.+czas.+kierunek.+status_lotu.+FROM\s+`?odloty`?"),
)

kryterium(
    "R.5.5",
    "Skrypt 1 wyświetla dane z bazy w kolejnych wierszach tabeli (10 wierszy danych)",
    wszystkie(
        html_tabela(b_glowny, wierszy=11, kolumn=5, wymagaj_td=True),
        html_tekst(b_glowny, "table td", ["LH9331", "10:22:00", "Monachium", "FR1327", "09:10:00", "ALICANTE"]),
    ),
)

kryterium(
    "R.5.6",
    "Skrypt 2 wykorzystuje ciasteczka: setcookie, isset oraz $_COOKIE",
    wszystkie(
        kod_php("airport.php", r"\bsetcookie\s*\("),
        kod_php("airport.php", r"\bisset\s*\("),
        kod_php("airport.php", r"\$_COOKIE\s*\["),
    ),
)

kryterium(
    "R.5.7",
    "Zakładane ciasteczko ma czas trwania 1 godzina od utworzenia (time() + 3600 lub równoważne)",
    kod_php("airport.php", r"setcookie\s*\([^;]*time\s*\(\s*\)\s*\+\s*(?:3600|60\s*\*\s*60|1\s*\*\s*3600)"),
)

kryterium(
    "R.5.8",
    "Pierwsze wejście: 'Dzień dobry! Sprawdź regulamin naszej strony'; kolejne: 'Miło nam, że nas znowu odwiedziłeś'",
    wszystkie(
        html_tekst(b_stopka2, "p", "Dzień dobry! Sprawdź regulamin naszej strony"),
        ktorykolwiek(
            html_tekst(b_stopka2_druga, "p", "Miło nam, że nas znowu odwiedziłeś"),
            html_tekst(b_stopka2_druga, "p", "Miło nam że nas znowu odwiedziłeś"),
        ),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
