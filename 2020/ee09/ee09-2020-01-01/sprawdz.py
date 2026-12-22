import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2020-01-01", baza="wedkowanie", import_sql="baza.sql", bez_komentarzy=True)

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
    "Zapytanie 1: id, nazwa, wystepowanie z tabeli ryby dla styl_zycia = 2 (3 rekordy: Karp, Leszcz, Lin)",
    wszystkie(
        zapytanie(
            1,
            wierszy=3,
            kolumn=3,
            nazwy_kolumn=["id", "nazwa", "wystepowanie"],
            wszystkie_wiersze=[
                (2, "Karp", "stawy, jeziora"),
                (7, "Leszcz", "jeziora"),
                (8, "Lin", "jeziora"),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            1,
            "SELECT id, nazwa, wystepowanie FROM ryby WHERE styl_zycia = 2",
            przed="UPDATE ryby SET styl_zycia = 2 WHERE id = 5; UPDATE ryby SET styl_zycia = 1 WHERE id = 8",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: akwen i wojewodztwo z tabeli lowisko dla rodzaj = 2 lub 3 (4 rekordy)",
    wszystkie(
        zapytanie(
            2,
            wierszy=4,
            kolumn=2,
            nazwy_kolumn=["akwen", "wojewodztwo"],
            wszystkie_wiersze=[
                ("Zbiornik Bukowka", "Dolnoslaskie"),
                ("Jeziorko Bartbetowskie", "Warminsko-Mazurskie"),
                ("Warta-Obrzycko", "Wielkopolskie"),
                ("Przemsza k. Okradzinowa", "Slaskie"),
            ],
            kolejnosc=False,
        ),
        # łowisko morskie (rodzaj 1), którego nie ma w danych z arkusza
        zapytanie_jak_wzor(
            2,
            "SELECT akwen, wojewodztwo FROM lowisko WHERE rodzaj = 2 OR rodzaj = 3",
            przed="UPDATE lowisko SET rodzaj = 1 WHERE id = 2; UPDATE lowisko SET rodzaj = 2 WHERE id = 5",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa z tabeli ryby dla ryb bez okresu ochronnego (od_miesiaca = 0) z użyciem relacji (5 rekordów)",
    wszystkie(
        zapytanie(
            3,
            wierszy=5,
            kolumn=1,
            nazwy_kolumn=["nazwa"],
            wszystkie_wiersze=[
                ("Karp",),
                ("Okon",),
                ("Dorsz",),
                ("Leszcz",),
                ("Lin",),
            ],
            kolejnosc=False,
            sql_zawiera=[r"ryby", r"okres_ochronny", r"ryby_id"],
        ),
        # w danych z arkusza okres_ochronny.id = Ryby_id, więc zła relacja daje ten sam wynik
        zapytanie_jak_wzor(
            3,
            "SELECT nazwa FROM ryby JOIN okres_ochronny ON ryby.id = okres_ochronny.Ryby_id WHERE od_miesiaca = 0",
            przed="UPDATE okres_ochronny SET Ryby_id = 9 - Ryby_id",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: utworzenie tabeli wedkarze (id int UNSIGNED NOT NULL, imie tekst, nazwisko tekst, punkty int)",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?`?wedkarze`?"]),
        sql_tabela_istnieje(
            "wedkarze",
            kolumny={"id": "int", "imie": "tekst", "nazwisko": "tekst", "punkty": "int"},
        ),
        sql_sprawdz(
            "SHOW COLUMNS FROM wedkarze WHERE Field = 'id'",
            warunek_wierszy=lambda w: (
                bool(w)
                and "unsigned" in str(w[0][1]).lower()
                and str(w[0][2]).upper() == "NO",
                "kolumna id nie ma UNSIGNED i/lub NOT NULL",
            ),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("wedkowanie.php")

b_baner = blok(s, zawiera_tekst="Wędkuj z nami!")
b_lewy = blok(s, zawiera_selektor="img[src='ryba2.jpg']")
b_prawy = blok(s, zawiera_tekst="Ryby spokojnego żeru")
b_stopka = blok(s, zawiera_tekst="Stronę wykonał")
b_kontener = rodzic(b_baner, "kontener całej strony")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


def _wiersze_w_osobnych_liniach(*oczekiwane):
    """Czy każdy wiersz jest osobną linią bloku prawego (podział na linie jak w przeglądarce: <br>, akapity...)?"""
    if b_prawy.tag is None:
        return False, "brak bloku prawego"
    kod = re.sub(r"\s+", " ", str(b_prawy.tag))
    kod = re.sub(r"<br[^>]*>|</?(?:p|div|ol|ul|li|table|tr|h\d|section|article)\b[^>]*>", "\n", kod)
    linie = [normalizuj_tekst(re.sub(r"<[^>]+>", "", linia)) for linia in kod.split("\n")]
    brak = [w for w in oczekiwane if normalizuj_tekst(w) not in linie]
    return not brak, f"brak osobnej linii {brak[0]!r}" if brak else ""


kryterium(
    "R.2.1",
    "Plik ryba2.jpg przeskalowany z zachowaniem proporcji: szerokość 500 px, wysokość 375 px (±5 px)",
    wszystkie(
        obraz("ryba2.jpg", szerokosc=500, tolerancja=0),
        obraz("ryba2.jpg", wysokosc=375, tolerancja=5),
    ),
)

kryterium(
    "R.2.2",
    "Plik wedkowanie.php z właściwym standardem kodowania polskich znaków",
    wszystkie(plik_istnieje("wedkowanie.php"), html5(s, wymagaj_lang=False)),
)

kryterium("R.2.3", "Tytuł strony: Klub wędkowania", html_tytul(s, "Klub wędkowania"))

kryterium(
    "R.2.4",
    "Podział strony na bloki (znaczniki sekcji): baner, lewy, prawy, stopka",
    wszystkie(
        _rozne_bloki(b_baner, b_lewy, b_prawy, b_stopka),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=4),
    ),
)

kryterium(
    "R.2.5",
    "h2 'Wędkuj z nami!' (baner), h3 'Ryby spokojnego żeru (białe)' (prawy), paragraf z numerem PESEL w stopce",
    wszystkie(
        html_tekst(b_baner, "h2", "Wędkuj z nami!"),
        html_tekst(b_prawy, "h3", "Ryby spokojnego żeru (białe)"),
        html_podpis(b_stopka, "p", "Stronę wykonał:"),
    ),
)

kryterium(
    "R.2.6",
    "W bloku prawym lista numerowana <ol>, <li> z dwoma elementami",
    wszystkie(
        html_element(b_prawy, "ol", min_ile=1),
        html_element(b_prawy, "ol li", min_ile=2),
    ),
)

kryterium(
    "R.2.7",
    "W bloku lewym obraz ryba2.jpg z tekstem alternatywnym 'Szczupak'",
    wszystkie(
        html_atrybut(b_lewy, "img", "src", "ryba2.jpg"),
        html_atrybut(b_lewy, "img[src='ryba2.jpg']", "alt", "Szczupak"),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Strona po uruchomieniu w przeglądarce ma układ w pełni zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'Odwiedź także' otwiera stronę wedkuje.pl",
    html_link_zewnetrzny(b_prawy, ["wedkuje.pl", "www.wedkuje.pl"], "Odwiedź także"),
)

kryterium(
    "R.3.3",
    "Odnośnik 'Polski Związek Wędkarski' otwiera stronę www.pzw.org.pl",
    html_link_zewnetrzny(b_prawy, "www.pzw.org.pl", "Polski Związek Wędkarski"),
)

kryterium(
    "R.3.4",
    "Przynajmniej jedna strona otwiera się w osobnym oknie lub karcie (target='_blank')",
    html_atrybut(b_prawy, "a", "target", "_blank"),
)

kryterium(
    "R.3.5",
    "Połączenie z zewnętrznym arkuszem styl2.css jako jedynym źródłem formatowania",
    html_arkusz_css(s, "styl2.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Garamond",
    ktorykolwiek(
        css("styl2.css", ["*", "body", "html"], "font-family", "Garamond"),
        css_dla("styl2.css", b_kontener, "font-family", "Garamond"),
    ),
)

kryterium(
    "R.4.2",
    "Kolor tła #3CB371 dla banera i stopki oraz #FAEBD7 dla bloku lewego i prawego",
    wszystkie(
        css_dla("styl2.css", b_baner, "background-color", "#3CB371"),
        css_dla("styl2.css", b_stopka, "background-color", "#3CB371"),
        css_dla("styl2.css", b_lewy, "background-color", "#FAEBD7"),
        css_dla("styl2.css", b_prawy, "background-color", "#FAEBD7"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera i stopki",
    wszystkie(
        css_dla("styl2.css", b_baner, "color", "white"),
        css_dla("styl2.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość bloku lewego i prawego: 450px",
    wszystkie(
        css_dla("styl2.css", b_lewy, "height", "450px"),
        css_dla("styl2.css", b_prawy, "height", "450px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość bloku lewego 55% oraz bloku prawego 45%",
    wszystkie(
        css_dla("styl2.css", b_lewy, "width", "55%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_prawy, "width", "45%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla banera i stopki",
    wszystkie(
        css_dla("styl2.css", b_baner, "text-align", "center"),
        css_dla("styl2.css", b_stopka, "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Marginesy wewnętrzne (padding) dla banera i stopki: 10px",
    wszystkie(
        css_dla("styl2.css", b_baner, "padding", "10px"),
        css_dla("styl2.css", b_stopka, "padding", "10px"),
    ),
)

kryterium(
    "R.4.8",
    "Rozmiar czcionki dla banera i stopki: 130%",
    wszystkie(
        css_dla("styl2.css", b_baner, "font-size", "130%"),
        css_dla("styl2.css", b_stopka, "font-size", "130%"),
    ),
)

kryterium(
    "R.4.9",
    "Styl obrazu: padding 3px, margin 15px",
    wszystkie(
        css_dla("styl2.css", b_lewy, "padding", "3px", selektor_html="img"),
        css_dla("styl2.css", b_lewy, "margin", "15px", selektor_html="img"),
    ),
)

kryterium(
    "R.4.10",
    "Styl obrazu: obramowanie 2px dashed #3CB371",
    css_dla("styl2.css", b_lewy, "border", "2px dashed #3CB371", selektor_html="img"),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt napisano w języku PHP i działa bez błędów/ostrzeżeń",
    wszystkie(
        php_ok(s),
        kod_php("wedkowanie.php", r"\S+"),
    ),
)

kryterium(
    "R.5.2",
    "Połączenie z serwerem bazy danych i wybór bazy wedkowanie",
    php_polaczenie("wedkowanie.php", "wedkowanie"),
)

kryterium(
    "R.5.3",
    "Po wykonaniu operacji na bazie zastosowano funkcję zamknięcia bazy",
    php_zamkniecie("wedkowanie.php"),
)

kryterium(
    "R.5.4",
    "Skrypt wysyła do bazy danych zapytanie 1",
    kod_php("wedkowanie.php", r"SELECT.+id.+nazwa.+wystepowanie.+FROM\s+`?ryby`?.+styl_zycia\s*=\s*2"),
)

kryterium(
    "R.5.5",
    "Wyświetlenie rekordów zaimplementowano w oparciu o pętlę",
    kod_php("wedkowanie.php", r"\b(?:while|for|foreach)\s*\("),
)

kryterium(
    "R.5.6",
    "Skrypt wyświetla każdy wiersz w osobnej linii wg wzoru: '<id>. <nazwa>, występuje w: <wystepowanie>'",
    _wiersze_w_osobnych_liniach(
        "2. Karp, występuje w: stawy, jeziora",
        "7. Leszcz, występuje w: jeziora",
        "8. Lin, występuje w: jeziora",
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
