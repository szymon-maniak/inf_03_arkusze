"""Sprawdzarka e14-2020-06-01.

Tabele w bazie malarz tworzy zdający – sprawdzarka odtwarza bazę z wyeksportowanego pliku malarz.sql (rozwiązanie).
"""

import re
import sys
from pathlib import Path

from bs4 import NavigableString

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2020-06-01", baza="malarz", import_sql="malarz.sql", bez_komentarzy=True)

CSS = "styl.css"
STRONY = ("index.html", "mieszamy.html", "cena.html")
C = "cena.html"


def _kt(f, strony=STRONY):
    """Kryterium spełnione na przynajmniej jednej ze stron."""
    return ktorykolwiek(*[f(s) for s in strony])


# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

_PK_MALOWANIE = (
    "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.STATISTICS WHERE TABLE_SCHEMA = DATABASE() "
    "AND TABLE_NAME = 'malowanie' AND INDEX_NAME = 'PRIMARY' ORDER BY SEQ_IN_INDEX"
)

kryterium(
    "R.1.1",
    "Baza malarz z tabelami farby (klucz podstawowy id_farby) i malowanie (klucz podstawowy id_pomieszczenia + id_sciany)",
    wszystkie(
        sql_tabela_istnieje("farby", klucz_glowny="id_farby"),
        sql_tabela_istnieje("malowanie"),
        sql_sprawdz(
            _PK_MALOWANIE,
            wierszy=2,
            warunek_wierszy=lambda w: ({str(r[0]).lower() for r in w} == {"id_pomieszczenia", "id_sciany"}, "klucz podstawowy malowanie powinien składać się z id_pomieszczenia i id_sciany"),
        ),
    ),
)

kryterium(
    "R.1.2",
    "Tabela farby: pole kolor (typ tekstowy), pola cena i pojemnosc (typ całkowity)",
    sql_tabela_istnieje("farby", kolumny={"kolor": "tekst", "cena": "int", "pojemnosc": "int"}),
)

kryterium(
    "R.1.3",
    "Tabela malowanie: pola liczba_puszek i id_farby (typ całkowity)",
    sql_tabela_istnieje("malowanie", kolumny={"liczba_puszek": "int", "id_farby": "int", "id_pomieszczenia": "int", "id_sciany": "int"}),
)

kryterium(
    "R.1.4",
    "Tabela farby: 7 rekordów zgodnych z tabelą 1 arkusza",
    sql_sprawdz(
        "SELECT id_farby, kolor, cena, pojemnosc FROM farby",
        wierszy=7,
        zawiera_wiersz=[
            (1, "biały", 20, 5),
            (2, "czerwony", 30, 3),
            (3, "niebieski", 35, 3),
            (4, "żółty", 22, 4),
            (5, "zielony", 30, 4),
            (6, "czarny", 50, 2),
            (7, "fioletowy", 64, 3),
        ],
    ),
)

kryterium(
    "R.1.5",
    "Tabela malowanie: 13 rekordów zaimportowanych z pliku malowanie.txt",
    sql_sprawdz(
        "SELECT id_pomieszczenia, id_sciany, id_farby, liczba_puszek FROM malowanie",
        wszystkie_wiersze=[
            (1, 1, 1, 3), (1, 2, 3, 2), (1, 3, 1, 3), (1, 4, 1, 2), (2, 1, 7, 4), (2, 2, 6, 3), (2, 3, 5, 5),
            (2, 4, 3, 2), (3, 1, 5, 2), (3, 2, 2, 2), (4, 4, 5, 2), (5, 1, 2, 2), (5, 2, 6, 4),
        ],
        kolejnosc=False,
    ),
)

kryterium("R.1.6", "Plik kwerendy.txt z zapytaniami SQL (3 zapytania)", kwerendy_istnieja(3))

# Dodatkowe dane: zapytania mają działać dla dowolnych danych, a nie tylko dla cen i identyfikatorów z arkusza
NOWE = """INSERT INTO farby (id_farby, kolor, cena, pojemnosc) VALUES (20, 'niebieski', 41, 2), (21, 'szary', 35, 5);
    INSERT INTO malowanie (id_pomieszczenia, id_sciany, id_farby, liczba_puszek) VALUES (3, 3, 4, 1), (3, 4, 21, 2), (6, 1, 2, 1)"""

kryterium(
    "R.1.7",
    "Zapytanie 1: cena niebieskiej puszki farby (35)",
    wszystkie(
        zapytanie(1, wierszy=1, kolumn=1, wartosc=35),
        zapytanie_jak_wzor(1, "SELECT cena FROM farby WHERE kolor = 'niebieski'", przed=NOWE),
    ),
)


def _cena_litra(w):
    oczek = {"biały": 4, "czerwony": 10, "niebieski": 11.67, "żółty": 5.5, "zielony": 7.5, "czarny": 25, "fioletowy": 21.33}
    wyn = {str(r[0]): float(r[1]) for r in w}
    for k, v in oczek.items():
        if k not in wyn or abs(wyn[k] - v) > 0.1:
            return False, f"cena litra dla koloru {k!r} to {wyn.get(k)}, oczekiwano ok. {v}"
    return True, ""


kryterium(
    "R.1.8",
    "Zapytanie 2: kolor i cena jednego litra farby (cena/pojemnosc) – 7 wierszy",
    zapytanie(2, wierszy=7, kolumn=2, warunek_wierszy=_cena_litra),
)

kryterium(
    "R.1.9",
    "Zapytanie 3: nazwy kolorów farb dla pomieszczenia 3 (zielony, czerwony)",
    wszystkie(
        zapytanie(3, wierszy=2, kolumn=1, warunek_wierszy=lambda w: {str(r[0]) for r in w} == {"zielony", "czerwony"}),
        zapytanie_jak_wzor(
            3,
            "SELECT kolor FROM malowanie JOIN farby ON malowanie.id_farby = farby.id_farby WHERE id_pomieszczenia = 3",
            przed=NOWE,
        ),
    ),
)

_eksport = eksport_sql("malarz.sql", tabele=["farby", "malowanie"])
if _eksport[0]:
    recznie("R.1.10", "Baza wyeksportowana do pliku malarz.sql (tabele farby i malowanie); czas generowania w nagłówku zgodny z datą i godziną egzaminu")
else:
    kryterium("R.1.10", "Baza wyeksportowana do pliku malarz.sql (tabele farby i malowanie)", _eksport)

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------


def _bloki(s):
    return {
        "baner": blok(s, zawiera_selektor="h1"),
        "lewy": blok(s, zawiera_tekst="Mieszamy czy wyceniamy"),
        "prawy": {
            "index.html": blok(s, zawiera_selektor="img"),
            "mieszamy.html": blok(s, zawiera_tekst="Strona w trakcie budowy"),
            "cena.html": blok(s, zawiera_selektor="input"),
        }[s],
        "stopka": blok(s, zawiera_tekst="Stronę opracował"),
    }


B = {s: _bloki(s) for s in STRONY}
BI = B["index.html"]
BC = B["cena.html"]


def _rozne(b):
    tagi = [b[k].tag for k in ("baner", "lewy", "prawy", "stopka")]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 4 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium("R.2.1", "Obraz obraz.jpg przeskalowany do 200 x 200px (±2px)", obraz("obraz.jpg", szerokosc=200, wysokosc=200, tolerancja=2))

kryterium(
    "R.2.2",
    "Pliki index.html, mieszamy.html, cena.html; kodowanie polskich znaków przynajmniej na jednej stronie",
    wszystkie(pliki_istnieja(*STRONY), _kt(lambda s: html5(s, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False))),
)

kryterium("R.2.3", "Przynajmniej jedna strona z tytułem 'malarz'", _kt(lambda s: html_tytul(s, "malarz")))

_wyn = [_rozne(B[s]) for s in STRONY]
_opis_24 = "Podział na bloki: baner, obok siebie panel lewy i prawy, stopka (znaczniki sekcji)"
if any(w[0] for w in _wyn):
    recznie("R.2.4", _opis_24)
else:
    kryterium("R.2.4", _opis_24, (False, _wyn[0][1]))

kryterium(
    "R.2.5",
    "Przynajmniej jeden paragraf; nagłówki: h1 'Koszty farby' w banerze, h3 'Mieszamy czy wyceniamy?' w bloku lewym, h3 'Obliczanie na podstawie powierzchni zapotrzebowania na farbę' w bloku prawym cena.html",
    wszystkie(
        _kt(lambda s: html_element(s, "p", min_ile=1)),
        _kt(lambda s: html_tekst(B[s]["baner"], "h1", "Koszty farby")),
        _kt(lambda s: html_tekst(B[s]["lewy"], "h3", "Mieszamy czy wyceniamy?")),
        html_tekst(BC["prawy"], "h3", ["podstawie powierzchni zapotrzebowania na farbę"]),
        html_tekst(BC["prawy"], "h3", "Obliczanie na podstawie powierzchni zapotrzebowania na farbę"),
    ),
)

kryterium(
    "R.2.6",
    "index.html, blok prawy: obraz obraz.jpg z alt 'abstrakcja'",
    html_znacznik(BI["prawy"], "img", {"src": "obraz.jpg", "alt": "abstrakcja"}),
)


PRZYCISKI = "button, input[type='button'], input[type='submit']"


def _przycisk_policz():
    if BC["prawy"].tag is None:
        return False, "nie znaleziono bloku prawego cena.html"
    for el in BC["prawy"].tag.select(PRZYCISKI):
        et = el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(et) == normalizuj_tekst("Policz"):
            return True, ""
    return False, "brak przycisku 'Policz'"


kryterium(
    "R.2.7",
    "cena.html, blok prawy: pole edycyjne oraz przycisk 'Policz'",
    wszystkie(html_element(BC["prawy"], "input[type='number'], input[type='text'], input:not([type])", min_ile=1), _przycisk_policz()),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 1 w arkuszu")

kryterium("R.3.2", "Odsyłacz 'Koszty farby' prowadzi do index.html (ścieżka względna)", _kt(lambda s: html_link(s, href="index.html", tekst="Koszty farby", wzgledna=True)))
kryterium("R.3.3", "Odsyłacz 'Mieszamy' prowadzi do mieszamy.html (ścieżka względna)", _kt(lambda s: html_link(s, href="mieszamy.html", tekst="Mieszamy", wzgledna=True)))
kryterium("R.3.4", "Odsyłacz 'Wyceniamy' prowadzi do cena.html (ścieżka względna)", _kt(lambda s: html_link(s, href="cena.html", tekst="Wyceniamy", wzgledna=True)))

kryterium(
    "R.3.5",
    "Wybranie przycisku uruchamia funkcję ze skryptu",
    wszystkie(js_funkcja(C), html_zdarzenie(C, PRZYCISKI, "onclick", istnieje_funkcja=True)),
)

kryterium(
    "R.3.6",
    "Przynajmniej jedna strona z połączeniem z arkuszem styl.css, formatowanie jedynie z CSS",
    _kt(lambda s: html_arkusz_css(s, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True)),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

_ZOLTE = ("yellow", "gold", "lightyellow", "lemonchiffon", "khaki", "palegoldenrod", "goldenrod", "#FFFF00", "#FFD700")

kryterium(
    "R.4.1",
    "Tło: baner #829EB9, panel lewy #B3C6D9, panel prawy #E0E9F1, stopka żółta",
    wszystkie(
        css_dla(CSS, BI["baner"], "background-color", "#829EB9"),
        css_dla(CSS, BI["lewy"], "background-color", "#B3C6D9"),
        css_dla(CSS, BI["prawy"], "background-color", "#E0E9F1"),
        css_dla(CSS, BI["stopka"], "background-color", _ZOLTE),
    ),
)

kryterium(
    "R.4.2",
    "Wysokość: baner 80px, oba panele 500px, stopka 50px",
    wszystkie(
        css_dla(CSS, BI["baner"], "height", "80px"),
        css_dla(CSS, BI["lewy"], "height", "500px"),
        css_dla(CSS, BI["prawy"], "height", "500px"),
        css_dla(CSS, BI["stopka"], "height", "50px"),
    ),
)

kryterium(
    "R.4.3",
    "Wyrównanie tekstu do środka dla wszystkich bloków",
    wszystkie(*[css_dla(CSS, BI[k], "text-align", "center") for k in ("baner", "lewy", "prawy", "stopka")]),
)

kryterium(
    "R.4.4",
    "Szerokość: panel lewy 25%, panel prawy 75%",
    wszystkie(css_dla(CSS, BI["lewy"], "width", "25%", akceptuj_flex_grid=True), css_dla(CSS, BI["prawy"], "width", "75%", akceptuj_flex_grid=True)),
)

kryterium(
    "R.4.5",
    "Krój czcionki Arial dla banera i stopki",
    wszystkie(css_dla(CSS, BI["baner"], "font-family", "Arial"), css_dla(CSS, BI["stopka"], "font-family", "Arial")),
)

kryterium(
    "R.4.6",
    "Rozmiar czcionki 20px dla bloku prawego i lewego",
    wszystkie(css_dla(CSS, BI["lewy"], "font-size", "20px"), css_dla(CSS, BI["prawy"], "font-size", "20px")),
)

kryterium(
    "R.4.7",
    "Padding (tylko górny): baner 10px, panel lewy i prawy 100px",
    wszystkie(
        css_jedynie(CSS, BI["baner"], "padding", {"top": "10px"}),
        css_jedynie(CSS, BI["lewy"], "padding", {"top": "100px"}),
        css_jedynie(CSS, BI["prawy"], "padding", {"top": "100px"}),
    ),
)

kryterium(
    "R.4.8",
    "Selektor obrazu: margines zewnętrzny 30px, margines wewnętrzny 10px",
    wszystkie(css(CSS, "img", "margin", "30px"), css(CSS, "img", "padding", "10px")),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt (JavaScript, cena.html)
# ---------------------------------------------------------------------------

kryterium("R.5.1", "Skrypt napisano w języku JavaScript", wszystkie(html_skrypt(C), js_istnieje(C), js_funkcja(C)))

kryterium("R.5.2", "Skrypt pobiera z pola edycyjnego wielkość powierzchni (.value)", js_zawiera(C, r"\.value\b", regex=True))

# Strona po wpisaniu powierzchni i wciśnięciu przycisku; oczekiwana liczba puszek to powierzchnia / 4 w górę
PUSZKI = {40: 10, 8: 2, 6: 2, 4.1: 2, 0.5: 1}
WYNIKI = {
    m2: uruchom_js(C, [("wpisz", "input[type='number'], input[type='text'], input:not([type])", m2), ("klik", PRZYCISKI)])
    for m2 in PUSZKI
}


def _liczby(strona):
    """Liczby w tekście strony i w komunikatach (bez kodu skryptu)."""
    teksty = [t for t in strona.soup.find_all(string=True) if type(t) is NavigableString and t.parent.name not in ("script", "style")]
    return [float(x.replace(",", ".")) for x in re.findall(r"\d+(?:[.,]\d+)?", " ".join([*teksty, *strona.alerty]))]


def _liczba_puszek(m2):
    """Liczba wypisana przez skrypt, czyli ta, której nie było na stronie przed wciśnięciem przycisku (albo None)."""
    przed = _liczby(BC["prawy"].strona) if BC["prawy"].tag is not None else []
    for x in _liczby(WYNIKI[m2]):
        if x not in przed:
            return x
        przed.remove(x)
    return None


def _obliczenia(powierzchnie, dopuszczalna_roznica):
    for m2 in powierzchnie:
        if WYNIKI[m2].blad:
            return False, WYNIKI[m2].blad
        ile = _liczba_puszek(m2)
        if ile is None:
            return False, f"dla {m2} m2 skrypt nie wyświetlił liczby puszek"
        if abs(ile - PUSZKI[m2]) > dopuszczalna_roznica:
            return False, f"dla {m2} m2 skrypt obliczył {ile:g}, oczekiwano {PUSZKI[m2]}"
    return True, ""


kryterium(
    "R.5.3",
    "Skrypt oblicza minimalną liczbę puszek (1 litr = 1 puszka, 1 litr na 4 m2)",
    _obliczenia((40, 8), 1),  # samo zaokrąglenie ocenia R.5.4
)

kryterium("R.5.4", "Liczba puszek zaokrąglana zawsze w górę (np. 6 i 8 m2 – 2 puszki)", _obliczenia(PUSZKI, 0))


def _tekst_pod_przyciskiem(m2):
    """Czy pod przyciskiem jest tekst z arkusza zakończony obliczoną liczbą?"""
    strona = WYNIKI[m2]
    if strona.blad:
        return False, strona.blad
    if strona.wyslano:
        return False, "przycisk wysyła formularz, więc strona się przeładowuje i wynik znika"
    ile = _liczba_puszek(m2)
    if ile is None:
        return False, f"dla {m2} m2 skrypt nie wyświetlił liczby puszek"
    tekst = r"\W+".join("Liczba jednolitrowych puszek farby potrzebnych do pomalowania wynosi".split())
    ok, _ = html_tekst_po(strona, PRZYCISKI, re.compile(rf"{tekst}\W*{ile:g}(?![\d.,]*\d)", re.I))
    return ok, f"pod przyciskiem brak tekstu 'Liczba jednolitrowych puszek farby potrzebnych do pomalowania wynosi: {ile:g}'"


kryterium(
    "R.5.5",
    "Pod przyciskiem tekst: 'Liczba jednolitrowych puszek farby potrzebnych do pomalowania wynosi: <wynik>'",
    wszystkie(*[_tekst_pod_przyciskiem(m2) for m2 in (40, 6)]),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
