"""Sprawdzarka e14-2019-01-05."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-01-05", baza="dane2", import_sql="dane2.sql")

S = "grzyby.php"
CSS = "styl5.css"

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel do bazy dane2 udokumentowany zrzutem import.png (cały ekran z paskiem zadań)")

kryterium("R.1.2", "Plik kwerendy.txt z zapytaniami SQL (4 zapytania)", kwerendy_istnieja(4))

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa i potoczna dla grzybów jadalnych (7 rekordów)",
    zapytanie(
        1,
        wierszy=7,
        kolumn=2,
        nazwy_kolumn=["nazwa", "potoczna"],
        warunek_wierszy=lambda w: {str(r[1]) for r in w} == {"pieczarka", "kania", "prawdziwek", "podgrzybek", "kurka", "boczniak", "trufla"},
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa, potoczna i nazwa rodziny (relacja) dla grzybów do sosu (kurka, boczniak)",
    zapytanie(
        2,
        wierszy=2,
        kolumn=3,
        zawiera_wiersz=[("pieprznik jadalny", "kurka", "pieprznikowate"), ("pleurotus", "boczniak", "boczniakowate")],
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa_pliku i potoczna ze wszystkich grzybów (8 rekordów)",
    zapytanie(3, wierszy=8, kolumn=2, nazwy_kolumn=["nazwa_pliku", "potoczna"]),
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

b_min = blok(strona, zawiera_selektor="img[src='borowik-miniatura.jpg']")
b_tyt = blok(strona, zawiera_selektor="h1")
b_lewy = blok(strona, zawiera_selektor="img[src$='kania.jpg']")
b_prawy = blok(strona, zawiera_selektor="h2")
b_stopka = blok(strona, zawiera_tekst="Autor")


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
        html_tekst(b_stopka, "p", "Autor:"),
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

_PLIKI = ["pieczarka.jpg", "kania.jpg", "borowik.jpg", "podgrzybek.jpg", "szatan.jpg", "kurka.jpg", "boczniak.jpg", "trufla.jpg"]


def _obrazy_w_kolejnosci():
    if b_lewy.tag is None:
        return False, "nie znaleziono lewego bloku"
    src = [str(i.get("src", "")).split("/")[-1] for i in b_lewy.tag.select("img")]
    if src != _PLIKI:
        return False, f"obrazy w lewym bloku: {src}, oczekiwano {_PLIKI}"
    return True, ""


kryterium(
    "R.5.4",
    "Skrypt 1: obrazy 8 grzybów w kolejności z bazy, nazwy plików pobrane z bazy (zapytanie 3)",
    wszystkie(
        _obrazy_w_kolejnosci(),
        kod_php(S, r"SELECT\s+.*nazwa_pliku.*FROM\s+`?grzyby`?"),
    ),
)

_POTOCZNE = ["pieczarka", "kania", "prawdziwek", "podgrzybek", "szatan", "kurka", "boczniak", "trufla"]


def _tytuly():
    if b_lewy.tag is None:
        return False, "nie znaleziono lewego bloku"
    for plik, pot in zip(_PLIKI, _POTOCZNE):
        im = b_lewy.tag.select_one(f"img[src$='{plik}']")
        if im is None:
            return False, f"brak obrazu {plik}"
        if normalizuj_tekst(str(im.get("title", ""))) != normalizuj_tekst(pot):
            return False, f"obraz {plik} ma title={im.get('title')!r}, oczekiwano {pot!r}"
    return True, ""


kryterium(
    "R.5.5",
    "Skrypt 1: każdy obraz ma atrybut title z nazwą potoczną z bazy",
    wszystkie(_tytuly(), kod_php(S, r"SELECT\s+.*potoczna.*FROM\s+`?grzyby`?")),
)

kryterium(
    "R.5.6",
    "Skrypt 2: w osobnych akapitach nazwy jadalnych grzybów i w nawiasie nazwa potoczna (pobrane z bazy)",
    wszystkie(
        html_tekst(
            b_prawy,
            "p",
            [
                "pieczarka dwuzarodnikowa (pieczarka)",
                "czubajka kania (kania)",
                "borowik szlachetny (prawdziwek)",
                "xerocomus (podgrzybek)",
                "pieprznik jadalny (kurka)",
                "pleurotus (boczniak)",
                "trufla letnia (trufla)",
            ],
        ),
        nie_(html_tekst(b_prawy, "p", "goryczak"), "wypisano grzyb niejadalny (goryczak żółciowy)"),
        kod_php(S, r"SELECT\s+.*FROM\s+`?grzyby`?\s+WHERE\s+.*jadalny"),
    ),
)

kryterium(
    "R.5.7",
    "Skrypt 3: lista numerowana '<nazwa> (<potoczna>), rodzina: <rodzina>' dla grzybów do sosu (dane z bazy)",
    wszystkie(
        html_element(b_prawy, "ol li", dokladnie=2),
        html_tekst(b_prawy, "ol li", ["pieprznik jadalny (kurka), rodzina: pieprznikowate", "pleurotus (boczniak), rodzina: boczniakowate"]),
        kod_php(S, r"SELECT\s+.*FROM\s+`?grzyby`?\s+.*(JOIN\s+`?rodzina`?|,\s*`?rodzina`?)"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
