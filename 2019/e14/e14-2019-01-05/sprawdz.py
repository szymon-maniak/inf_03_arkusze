"""Sprawdzarka e14-2019-01-05."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-01-05", baza="dane2", import_sql="dane2.sql", bez_komentarzy=True)

S = "grzyby.php"
CSS = "styl5.css"

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

# Dodatkowe grzyby (id, rodzina, potrawa, nazwa, potoczna, jadalny, miesiąc, plik): w danych z arkusza
# jedyny niejadalny ma osobną potrawę, a do sosu są tylko dwa grzyby obok siebie
NOWE_GRZYBY = """INSERT INTO grzyby VALUES
    (20, 2, 1, 'grzyb testowy', 'testowy', 1, 5, 'testowy.jpg'),
    (21, 3, 2, 'muchomor probny', 'probny', 0, 9, 'probny.jpg'),
    (22, 5, 5, 'huba wzorcowa', 'wzorcowa', 1, 9, 'wzorcowa.jpg')"""

recznie("R.1.1", "Import tabel do bazy dane2 udokumentowany zrzutem import.png (cały ekran z paskiem zadań)")

kryterium("R.1.2", "Plik kwerendy.txt z zapytaniami SQL (4 zapytania)", kwerendy_istnieja(4))

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa i potoczna dla grzybów jadalnych (7 rekordów)",
    wszystkie(
        zapytanie(
            1,
            wierszy=7,
            kolumn=2,
            nazwy_kolumn=["nazwa", "potoczna"],
            warunek_wierszy=lambda w: {str(r[1]) for r in w} == {"pieczarka", "kania", "prawdziwek", "podgrzybek", "kurka", "boczniak", "trufla"},
        ),
        zapytanie_jak_wzor(1, "SELECT nazwa, potoczna FROM grzyby WHERE jadalny = 1", przed=NOWE_GRZYBY),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa, potoczna i nazwa rodziny (relacja) dla grzybów do sosu (kurka, boczniak)",
    wszystkie(
        zapytanie(
            2,
            wierszy=2,
            kolumn=3,
            zawiera_wiersz=[("pieprznik jadalny", "kurka", "pieprznikowate"), ("pleurotus", "boczniak", "boczniakowate")],
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT grzyby.nazwa, potoczna, rodzina.nazwa FROM grzyby JOIN rodzina ON grzyby.rodzina_id = rodzina.id "
            "WHERE potrawy_id = 1",
            przed=NOWE_GRZYBY,
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa_pliku i potoczna ze wszystkich grzybów (8 rekordów)",
    wszystkie(
        zapytanie(3, wierszy=8, kolumn=2, nazwy_kolumn=["nazwa_pliku", "potoczna"]),
        zapytanie_jak_wzor(3, "SELECT nazwa_pliku, potoczna FROM grzyby", przed=NOWE_GRZYBY),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie do tabeli rodzina pola opis typu tekstowego",
    wszystkie(zapytanie(4, sql_zawiera=r"ALTER\s+TABLE\s+`?rodzina`?"), sql_tabela_istnieje("rodzina", kolumny={"opis": "tekst"})),
)

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

strona = pobierz_php(S)

# Ta sama strona po dodaniu grzybów do bazy: dane mają pochodzić z zapytań
wykonaj_sql(NOWE_GRZYBY)
s_nowe = pobierz_php(S)
wykonaj_sql("DELETE FROM grzyby WHERE id >= 20")

b_min = blok(strona, zawiera_selektor="img[src='borowik-miniatura.jpg']")
b_tyt = blok(strona, zawiera_selektor="h1")
b_lewy = blok(strona, zawiera_selektor="img[src$='kania.jpg']")
b_prawy = blok(strona, zawiera_selektor="h2")
b_stopka = blok(strona, zawiera_tekst="Autor")
b_lewy_nowe = blok(s_nowe, zawiera_selektor="img[src$='kania.jpg']")
b_prawy_nowe = blok(s_nowe, zawiera_selektor="h2")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 5 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Witryna w pliku grzyby.php z kodowaniem polskich znaków",
    wszystkie(plik_istnieje(S), html5(strona, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False)),
)

kryterium("R.2.2", "Tytuł strony: 'Grzybobranie'", html_tytul(strona, "Grzybobranie"))

_ok_b, _pow_b = _rozne_bloki(b_min, b_tyt, b_lewy, b_prawy, b_stopka)
_opis_23 = "Podział na bloki: miniatury i tytułowy, lewy i prawy, stopka (znaczniki sekcji)"
if _ok_b:
    recznie("R.2.3", _opis_23)
else:
    kryterium("R.2.3", _opis_23, (False, _pow_b))

kryterium(
    "R.2.4",
    "Blok tytułowy: h1 'Idziemy na grzyby!'; blok prawy: h2 ('Grzyby jadalne' / 'Polecamy do sosów'); stopka: paragraf z PESEL",
    wszystkie(
        html_tekst(b_tyt, "h1", "Idziemy na grzyby!"),
        ktorykolwiek(html_tekst(b_prawy, "h2", "Grzyby jadalne"), html_tekst(b_prawy, "h2", "Polecamy do sosów")),
        html_podpis(b_stopka, "p", "Autor:"),
    ),
)

kryterium(
    "R.2.5",
    "Blok prawy: lista numerowana (ol, li)",
    html_element(b_prawy, "ol li", min_ile=1),
)

kryterium(
    "R.2.6",
    "Blok miniatury: obraz borowik-miniatura.jpg z alt 'Grzybobranie'",
    wszystkie(
        html_atrybut(b_min, "img", "src", "borowik-miniatura.jpg"),
        html_atrybut(b_min, "img[src='borowik-miniatura.jpg']", "alt", "Grzybobranie"),
    ),
)

kryterium(
    "R.2.7",
    "Plik borowik-miniatura.jpg: 100px (±2px) szerokości, 75px (±2px) wysokości",
    wszystkie(obraz("borowik-miniatura.jpg", szerokosc=100, wysokosc=75, tolerancja=2), plik_istnieje("borowik.jpg")),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Obraz w bloku miniatury jest odnośnikiem do borowik.jpg",
    html_link(b_min, href="borowik.jpg", wzgledna=True, zawiera_img="borowik-miniatura.jpg"),
)

kryterium(
    "R.3.3",
    "Połączenie z arkuszem styl5.css, formatowanie jedynie z CSS",
    html_arkusz_css(strona, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

_POM = ("orange", "darkorange", "orangered", "coral", "tomato", "#FFA500", "#FF8C00", "#FF7F00", "#FF6600", "#FF9900")

kryterium("R.4.1", "Domyślny (*) krój czcionki Verdana", css(CSS, "*", "font-family", "Verdana"))

kryterium(
    "R.4.2",
    "Tło: oba bloki górne i stopka Sienna, blok lewy i prawy BurlyWood",
    wszystkie(
        *[css_dla(CSS, b, "background-color", "sienna") for b in (b_min, b_tyt, b_stopka)],
        *[css_dla(CSS, b, "background-color", "burlywood") for b in (b_lewy, b_prawy)],
    ),
)

kryterium(
    "R.4.3",
    "Pomarańczowy kolor czcionki: blok tytułowy i stopka",
    wszystkie(css_dla(CSS, b_tyt, "color", _POM), css_dla(CSS, b_stopka, "color", _POM)),
)

kryterium(
    "R.4.4",
    "Wysokość: bloki górne 100px, lewy i prawy 700px",
    wszystkie(
        *[css_dla(CSS, b, "height", "100px") for b in (b_min, b_tyt)],
        *[css_dla(CSS, b, "height", "700px") for b in (b_lewy, b_prawy)],
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: miniatura 20%, tytułowy 80%, lewy 70%, prawy 30%",
    wszystkie(
        css_dla(CSS, b_min, "width", "20%", akceptuj_flex_grid=True),
        css_dla(CSS, b_tyt, "width", "80%", akceptuj_flex_grid=True),
        css_dla(CSS, b_lewy, "width", "70%", akceptuj_flex_grid=True),
        css_dla(CSS, b_prawy, "width", "30%", akceptuj_flex_grid=True),
    ),
)

kryterium("R.4.6", "Wyrównanie tekstu do środka dla stopki", css_dla(CSS, b_stopka, "text-align", "center"))

kryterium(
    "R.4.7",
    "Selektor obrazu: margin 7px, padding 5px",
    wszystkie(css(CSS, "img", "margin", "7px"), css(CSS, "img", "padding", "5px")),
)

kryterium(
    "R.4.8",
    "Selektor obrazu: obramowanie 1px linią ciągłą koloru RosyBrown",
    ktorykolwiek(
        css(CSS, "img", "border", "1px solid rosybrown"),
        wszystkie(
            css(CSS, "img", "border-width", "1px"),
            css(CSS, "img", "border-style", "solid"),
            css(CSS, "img", "border-color", "rosybrown"),
        ),
    ),
)

kryterium(
    "R.4.9",
    "Po najechaniu kursorem na obraz kolor obramowania zmienia się na Maroon (:hover lub skrypt)",
    ktorykolwiek(
        css(CSS, "img:hover", "border-color", "maroon"),
        css(CSS, "img:hover", "border", "1px solid maroon"),
        wszystkie(html_zdarzenie(strona, "img", "onmouseover"), js_zawiera(S, r"maroon", regex=True, bez_wielkosci=True)),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium("R.5.1", "Skrypt w języku PHP działa bez błędów PHP", wszystkie(plik_istnieje(S), php_ok(strona), kod_php(S, r";")))

kryterium("R.5.2", "Połączenie z serwerem bazy danych i wybór bazy dane2", php_polaczenie(S, "dane2"))

kryterium("R.5.3", "Zamknięcie połączenia z bazą po wykonaniu operacji", php_zamkniecie(S))

# (plik, nazwa potoczna) w kolejności z bazy
OBRAZY = [
    ("pieczarka.jpg", "pieczarka"), ("kania.jpg", "kania"), ("borowik.jpg", "prawdziwek"), ("podgrzybek.jpg", "podgrzybek"),
    ("szatan.jpg", "szatan"), ("kurka.jpg", "kurka"), ("boczniak.jpg", "boczniak"), ("trufla.jpg", "trufla"),
]
NOWE_OBRAZY = [("testowy.jpg", "testowy"), ("probny.jpg", "probny"), ("wzorcowa.jpg", "wzorcowa")]


def _pliki(obrazy):
    return [re.compile(rf"(^|/){re.escape(plik)}$") for plik, _ in obrazy]


kryterium(
    "R.5.4",
    "Skrypt 1: obrazy 8 grzybów w kolejności z bazy, nazwy plików pobrane z bazy (zapytanie 3)",
    wszystkie(
        html_wartosci(b_lewy, "img", _pliki(OBRAZY), atrybut="src"),
        html_wartosci(b_lewy_nowe, "img", _pliki(OBRAZY + NOWE_OBRAZY), atrybut="src"),
    ),
)

kryterium(
    "R.5.5",
    "Skrypt 1: każdy obraz ma atrybut title z nazwą potoczną z bazy",
    wszystkie(
        *[html_znacznik(b_lewy, f"img[src$='{plik}']", {"title": nazwa}) for plik, nazwa in OBRAZY],
        *[html_znacznik(b_lewy_nowe, f"img[src$='{plik}']", {"title": nazwa}) for plik, nazwa in NOWE_OBRAZY],
    ),
)

JADALNE = [
    "pieczarka dwuzarodnikowa (pieczarka)", "czubajka kania (kania)", "borowik szlachetny (prawdziwek)", "xerocomus (podgrzybek)",
    "pieprznik jadalny (kurka)", "pleurotus (boczniak)", "trufla letnia (trufla)",
]

kryterium(
    "R.5.6",
    "Skrypt 2: w osobnych akapitach nazwy jadalnych grzybów i w nawiasie nazwa potoczna (pobrane z bazy)",
    wszystkie(
        html_wartosci(b_prawy, "p", JADALNE, dokladnie=False, tylko_te=False, kolejnosc=False),
        nie_(html_tekst(b_prawy, None, "goryczak"), "wypisano grzyb niejadalny (goryczak żółciowy)"),
        html_wartosci(
            b_prawy_nowe, "p", JADALNE + ["grzyb testowy (testowy)", "huba wzorcowa (wzorcowa)"],
            dokladnie=False, tylko_te=False, kolejnosc=False,
        ),
        nie_(html_tekst(b_prawy_nowe, None, "muchomor"), "wypisano dodany do bazy grzyb niejadalny"),
    ),
)

DO_SOSU = ["pieprznik jadalny (kurka), rodzina: pieprznikowate", "pleurotus (boczniak), rodzina: boczniakowate"]

kryterium(
    "R.5.7",
    "Skrypt 3: lista numerowana '<nazwa> (<potoczna>), rodzina: <rodzina>' dla grzybów do sosu (dane z bazy)",
    wszystkie(
        html_wartosci(b_prawy, "ol li", DO_SOSU, kolejnosc=False),
        html_wartosci(b_prawy_nowe, "ol li", DO_SOSU + ["grzyb testowy (testowy), rodzina: borowikowate"], kolejnosc=False),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
