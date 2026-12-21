"""Sprawdzarka e14-2019-06-02."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-06-02", baza="sklep", import_sql="sklep.sql")

S = "index.php"
CSS = "styl.css"

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z sklep.sql do bazy sklep udokumentowany zrzutem import.jpg")

kryterium("R.1.2", "Plik kwerendy.txt z zapytaniami SQL (4 zapytania)", kwerendy_istnieja(4))

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa i cena czterech pierwszych rekordów tabeli towary",
    zapytanie(
        1,
        wierszy=4,
        kolumn=2,
        nazwy_kolumn=["nazwa", "cena"],
        wszystkie_wiersze=[("Zeszyt 60 kartek", 4.5), ("Zeszyt 32 kartki", 1.2), ("Cyrkiel", 12.4), ("Linijka 30 cm", 7.2)],
        kolejnosc=False,
    ),
)

kryterium("R.1.4", "Zapytanie 2: cena produktu cyrkiel (12.4)", zapytanie(2, wierszy=1, kolumn=1, wartosc=12.4))

kryterium("R.1.5", "Zapytanie 3: nazwa wszystkich produktów (10 nazw)", zapytanie(3, wierszy=10, kolumn=1, nazwy_kolumn=["nazwa"]))

kryterium(
    "R.1.6",
    "Zapytanie 4: promocja i liczba towarów (0 - 6, 1 - 4)",
    zapytanie(4, wierszy=2, kolumn=2, zawiera_wiersz=[(0, 6), (1, 4)]),
)

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

strona = pobierz_php(S)
s_cyrkiel = wyslij_formularz(S, {"artykul": "Cyrkiel", "liczba": "3"})
s_linijka = wyslij_formularz(S, {"artykul": "Linijka 50 cm", "liczba": "2"})

b_baner = blok(strona, zawiera_selektor="h1")
b_lewy = blok(strona, zawiera_selektor="table")
b_srodkowy = blok(strona, zawiera_selektor="select")
b_prawy = blok(strona, zawiera_selektor="img")
b_stopka = blok(strona, zawiera_selektor="h4")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 5 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Obraz zakupy2.png: 200 x 180px (±5px), PNG z zachowaniem przezroczystości",
    obraz("zakupy2.png", szerokosc=200, wysokosc=180, tolerancja=5, przezroczyste=True, format="PNG"),
)

kryterium(
    "R.2.2",
    "Witryna w pliku index.php z kodowaniem polskich znaków",
    wszystkie(plik_istnieje(S), html5(strona, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False)),
)

kryterium("R.2.3", "Tytuł strony: 'Hurtownia papiernicza'", html_tytul(strona, "Hurtownia papiernicza"))

_ok_b, _pow_b = _rozne_bloki(b_baner, b_lewy, b_srodkowy, b_prawy, b_stopka)
_opis_24 = "Podział na bloki: baner, panele lewy, środkowy, prawy, stopka (znaczniki sekcji)"
if _ok_b:
    recznie("R.2.4", _opis_24)
else:
    kryterium("R.2.4", _opis_24, (False, _pow_b))

kryterium(
    "R.2.5",
    "Nagłówki: baner h1 'W naszej hurtowni kupisz najtaniej', lewy h3 'Ceny wybranych artykułów w hurtowni:', środkowy h3 'Ile będą kosztować Twoje zakupy?', prawy h3 'Kontakt', stopka h4 'Witrynę wykonał' + PESEL",
    wszystkie(
        html_tekst(b_baner, "h1", "W naszej hurtowni kupisz najtaniej"),
        html_tekst(b_lewy, "h3", "Ceny wybranych artykułów w hurtowni:"),
        html_tekst(b_srodkowy, "h3", "Ile będą kosztować Twoje zakupy?"),
        html_tekst(b_prawy, "h3", "Kontakt"),
        html_tekst(b_stopka, "h4", "Witrynę wykonał"),
    ),
)

kryterium(
    "R.2.6",
    "Blok lewy: tabela z nazwami i cenami produktów (table, tr, td)",
    wszystkie(html_tabela(b_lewy, "table", wierszy=4, kolumn=2, wymagaj_td=True)),
)

_ARTYKULY = ["Zeszyt 60 kartek", "Zeszyt 32 kartki", "Cyrkiel", "Linijka 30 cm", "Ekierka", "Linijka 50 cm"]

kryterium(
    "R.2.7",
    "Blok środkowy: lista rozwijalna (select, option) z nazwami produktów",
    wszystkie(
        html_element(b_srodkowy, "select option", dokladnie=6),
        html_tekst(b_srodkowy, "select option", _ARTYKULY),
    ),
)


def _przycisk():
    if b_srodkowy.tag is None:
        return False, "nie znaleziono bloku środkowego"
    for el in b_srodkowy.tag.select("button, input[type='submit'], input[type='button']"):
        et = el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(et) == normalizuj_tekst("OBLICZ"):
            return True, ""
    return False, "brak przycisku 'OBLICZ'"


kryterium(
    "R.2.8",
    "Blok środkowy: pole edycyjne typu number z wartością początkową 1 oraz przycisk OBLICZ",
    wszystkie(html_atrybut(b_srodkowy, "input[type='number']", "value", "1"), _przycisk()),
)

kryterium(
    "R.2.9",
    "Blok prawy: przeskalowany obraz png z alt 'hurtownia'",
    wszystkie(html_atrybut(b_prawy, "img", "src", "zakupy2.png"), html_atrybut(b_prawy, "img", "alt", "hurtownia")),
)


def _akapit_kontakt():
    if b_prawy.tag is None:
        return False, "nie znaleziono bloku prawego"
    for p in b_prawy.tag.find_all("p"):
        txt = normalizuj_tekst(p.get_text(" ", strip=True))
        if ("111222333" in txt or "123123123" in txt) and "hurt@wp.pl" in txt:
            if len(p.find_all("br")) != 3:
                return False, f"akapit z kontaktem powinien być podzielony na cztery wiersze (3 x <br>), jest <br>: {len(p.find_all('br'))}"
            if "telefon" not in txt or "e-mail" not in txt:
                return False, "w akapicie brak napisów 'telefon:' lub 'e-mail:'"
            return True, ""
    return False, "w bloku prawym brak akapitu z tekstem 'telefon: 111222333 e-mail: hurt@wp.pl'"


kryterium("R.2.10", "Blok prawy: akapit 'telefon: 111222333 e-mail: hurt@wp.pl' podzielony na cztery wiersze", _akapit_kontakt())

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium("R.3.2", "Dane z formularza przesyłane metodą POST", html_formularz(b_srodkowy, metoda="post"))

kryterium(
    "R.3.3",
    "Przycisk w formularzu jest typu submit",
    html_element(b_srodkowy, "input[type='submit'], button[type='submit'], button:not([type])", min_ile=1),
)

kryterium(
    "R.3.4",
    "Napis hurt@wp.pl jest odsyłaczem pocztowym (mailto:hurt@wp.pl)",
    html_tekst(b_prawy, "a[href='mailto:hurt@wp.pl']", "hurt@wp.pl"),
)

kryterium(
    "R.3.5",
    "Połączenie z arkuszem styl.css, formatowanie jedynie z CSS",
    html_arkusz_css(strona, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

_ZOLTE = ("yellow", "gold", "lightyellow", "lemonchiffon", "khaki", "palegoldenrod", "goldenrod", "#FFFF00", "#FFD700")

kryterium(
    "R.4.1",
    "Tło: baner i stopka #62AFFF, panel lewy i prawy #44D6E8",
    wszystkie(
        css_dla(CSS, b_baner, "background-color", "#62AFFF"),
        css_dla(CSS, b_stopka, "background-color", "#62AFFF"),
        css_dla(CSS, b_lewy, "background-color", "#44D6E8"),
        css_dla(CSS, b_prawy, "background-color", "#44D6E8"),
    ),
)

kryterium(
    "R.4.2",
    "Wysokość: baner 80px, stopka 50px, panele lewy, prawy i środkowy 450px",
    wszystkie(
        css_dla(CSS, b_baner, "height", "80px"),
        css_dla(CSS, b_stopka, "height", "50px"),
        *[css_dla(CSS, b, "height", "450px") for b in (b_lewy, b_srodkowy, b_prawy)],
    ),
)

kryterium(
    "R.4.3",
    "Wyrównanie tekstu do środka: baner, panel środkowy, panel prawy, stopka, komórki tabeli",
    wszystkie(
        *[css_dla(CSS, b, "text-align", "center") for b in (b_baner, b_srodkowy, b_prawy, b_stopka)],
        css_dla(CSS, b_lewy, "text-align", "center", selektor_html="td"),
    ),
)

kryterium(
    "R.4.4",
    "Szerokość: panel lewy i prawy 30%, środkowy 40%",
    wszystkie(
        css_dla(CSS, b_lewy, "width", "30%", akceptuj_flex_grid=True),
        css_dla(CSS, b_prawy, "width", "30%", akceptuj_flex_grid=True),
        css_dla(CSS, b_srodkowy, "width", "40%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.5",
    "Rozmiar czcionki 120%: baner, panel lewy i prawy oraz komórki tabeli",
    wszystkie(
        *[css_dla(CSS, b, "font-size", "120%") for b in (b_baner, b_lewy, b_prawy)],
        css_dla(CSS, b_lewy, "font-size", "120%", selektor_html="td"),
    ),
)

kryterium("R.4.6", "Padding komórek tabeli 20px", css_dla(CSS, b_lewy, "padding", "20px", selektor_html="td"))

kryterium(
    "R.4.7",
    "Wyłącznie margines górny: pole edycyjne 10px, obraz i nagłówek h3 100px; wyłącznie margines lewy tabeli 50px",
    wszystkie(
        css_dla(CSS, b_srodkowy, "margin-top", "10px", selektor_html="input[type='number']"),
        nie_(css_dla(CSS, b_srodkowy, "margin-bottom", "10px", selektor_html="input[type='number']"), "margines pola edycyjnego ustawiono nie tylko od góry"),
        css_dla(CSS, b_prawy, "margin-top", "100px", selektor_html="img"),
        css_dla(CSS, b_prawy, "margin-top", "100px", selektor_html="h3"),
        nie_(css_dla(CSS, b_prawy, "margin-left", "100px", selektor_html="img"), "margines obrazu ustawiono nie tylko od góry"),
        css_dla(CSS, b_lewy, "margin-left", "50px", selektor_html="table"),
        nie_(css_dla(CSS, b_lewy, "margin-top", "50px", selektor_html="table"), "margines tabeli ustawiono nie tylko od lewej"),
    ),
)

kryterium(
    "R.4.8",
    "Obramowanie komórek tabeli: linia ciągła żółta 1px",
    ktorykolwiek(
        css_dla(CSS, b_lewy, "border", [f"1px solid {k}" for k in _ZOLTE], selektor_html="td"),
        wszystkie(
            css_dla(CSS, b_lewy, "border-width", "1px", selektor_html="td"),
            css_dla(CSS, b_lewy, "border-style", "solid", selektor_html="td"),
            css_dla(CSS, b_lewy, "border-color", _ZOLTE, selektor_html="td"),
        ),
    ),
)

kryterium(
    "R.4.9",
    "Po najechaniu na wiersz tabeli (tr:hover) kolor tekstu zmienia się na żółty",
    ktorykolwiek(css(CSS, "tr:hover", "color", _ZOLTE), css(CSS, "table tr:hover", "color", _ZOLTE)),
)

kryterium(
    "R.4.10",
    "Obraz: oblewanie tekstem z prawej strony (float: left)",
    css_dla(CSS, b_prawy, "float", "left", selektor_html="img"),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt PHP w pliku index.php działa bez błędów PHP (także po wysłaniu formularza)",
    wszystkie(plik_istnieje(S), php_ok(strona), php_ok(s_cyrkiel), php_ok(s_linijka), kod_php(S, r";")),
)

kryterium("R.5.2", "Połączenie z serwerem (localhost, root, bez hasła, baza sklep)", php_polaczenie(S, "sklep", wymagaj_localhost_root=True))

kryterium("R.5.3", "Zamknięcie połączenia z serwerem bazy danych", php_zamkniecie(S))

kryterium(
    "R.5.4",
    "Skrypt 1: wysyła do bazy zapytanie 1 (nazwa i cena czterech pierwszych rekordów)",
    kod_php(S, r"SELECT\s+.*nazwa.*cena.*FROM\s+`?towary`?"),
)

kryterium(
    "R.5.5",
    "Skrypt 1: wyświetla dane (Zeszyt 60 kartek - 4.5, Zeszyt 32 kartki - 1.2, Cyrkiel - 12.4, Linijka 30 cm - 7.2)",
    html_tekst(b_lewy, "td", ["Zeszyt 60 kartek", "4.5", "Zeszyt 32 kartki", "1.2", "Cyrkiel", "12.4", "Linijka 30 cm", "7.2"]),
)

kryterium(
    "R.5.6",
    "Skrypt 1: dane w komórkach tabeli (4 wiersze, 2 kolumny)",
    html_tabela(b_lewy, "table", wierszy=4, kolumn=2, wymagaj_td=True),
)

kryterium(
    "R.5.7",
    "Skrypt 2: zapytanie 2 zmodyfikowane – nazwa produktu zgodna z wyborem z listy",
    wszystkie(
        kod_php(S, r"\$_POST\s*\["),
        kod_php(S, r"SELECT\s+.*cena.*FROM\s+`?towary`?\s+WHERE\s+.*nazwa"),
    ),
)

kryterium(
    "R.5.8",
    "Skrypt 2: wyświetla poniżej formularza kwotę = cena * ilość (Cyrkiel x3 = 37.2, Linijka 50 cm x2 = 16.4)",
    wszystkie(
        html_kolejnosc(s_cyrkiel, ["form", "section p"]),
        html_tekst(blok(s_cyrkiel, zawiera_selektor="select"), "p", "37.2"),
        html_tekst(blok(s_linijka, zawiera_selektor="select"), "p", "16.4"),
        nie_(html_tekst(blok(s_linijka, zawiera_selektor="select"), "p", "37.2"), "dla innego wyboru wyświetlono kwotę dla Cyrkla"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
