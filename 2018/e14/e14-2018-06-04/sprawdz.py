"""Sprawdzarka e14-2018-06-04."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2018-06-04", baza="baza", import_sql="baza.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Rezultat 1: Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel do bazy danych 'baza' udokumentowany plikiem zad4.jpg (cały ekran)")

kryterium(
    "R.1.2",
    "Zapisano plik tekstowy kwerendy.txt z zapytaniami SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa i miasto z tabeli lokale (Wszystkie Smaki, Zakopane)",
    wszystkie(
        zapytanie(
            1,
            wierszy=1,
            kolumn=2,
            nazwy_kolumn=["nazwa", "miasto"],
            pierwszy_wiersz=("Wszystkie Smaki", "Zakopane"),
        ),
        # w danych z arkusza jest tylko jeden lokal
        zapytanie_jak_wzor(
            1, "SELECT nazwa, miasto FROM lokale", przed="INSERT INTO lokale VALUES (2, 'Bar', 'Opole', 'Krótka', 7)"
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: id, nazwa, cena z tabeli dania dla przekąsek (typ = 3, 5 rekordów)",
    wszystkie(
        zapytanie(
            2,
            wierszy=5,
            kolumn=3,
            nazwy_kolumn=["id", "nazwa", "cena"],
            wszystkie_wiersze=[
                (9, "Owoce morza", 20),
                (10, "Grzybki, warzywka, sos", 15),
                (11, "Orzechy i chipsy", 10),
                (12, "Tatar i jajo", 15),
                (13, "Bukiet warzyw", 10),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT id, nazwa, cena FROM dania WHERE typ = 3",
            przed="UPDATE dania SET typ = 1 WHERE id = 10; UPDATE dania SET typ = 3 WHERE id = 14",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: najniższa cena dania mięsnego (typ = 2) z tabeli dania (wartość 30)",
    wszystkie(
        zapytanie(3, wartosc=30),
        # w danych z arkusza najniższą cenę ma też pierwsze danie mięsne
        zapytanie_jak_wzor(
            3, "SELECT MIN(cena) FROM dania WHERE typ = 2", przed="UPDATE dania SET cena = 28 WHERE id = 7"
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: UPDATE lokale SET numer = 23 WHERE id = 1",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"UPDATE\s+`?lokale`?", r"SET"]),
        sql_sprawdz("SELECT numer FROM lokale WHERE id = 1", wartosc=23),
        # w danych z arkusza jest tylko jeden lokal, więc brak WHERE niczego nie zmienia
        zapytanie_jak_wzor(
            4,
            "UPDATE lokale SET numer = 23 WHERE id = 1",
            przed="INSERT INTO lokale VALUES (2, 'Wszystkie Smaki', 'Zakopane', 'Orkana', 1)",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Rezultat 2: Witryna internetowa
# ---------------------------------------------------------------------------

s = pobierz_php("kulinaria.php")

b_baner = blok(s, zawiera_selektor="h2")
b_lewy = blok(s, zawiera_selektor="img[src='menu.jpg']")
b_srodkowy = blok(s, zawiera_tekst="Przekąski")
b_prawy = blok(s, zawiera_tekst="Napoje")
b_stopka = blok(s, zawiera_tekst="Stronę internetową opracował")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 5 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Witryna zapisana w pliku kulinaria.php z kodowaniem polskich znaków",
    wszystkie(
        plik_istnieje("kulinaria.php"),
        html5(s, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False),
    ),
)

kryterium(
    "R.2.2",
    "Tytuł strony: 'Restauracja Kulinaria.pl'",
    html_tytul(s, "Restauracja Kulinaria.pl"),
)

_ok_bloki, _pow_bloki = _rozne_bloki(b_baner, b_lewy, b_srodkowy, b_prawy, b_stopka)
if _ok_bloki:
    recznie(
        "R.2.3",
        "Podział na 5 bloków sekcji (baner, lewy, środkowy, prawy, stopka) i układ zgodny z obrazem 2 w arkuszu",
    )
else:
    kryterium(
        "R.2.3",
        "Podział na 5 bloków sekcji (baner, lewy, środkowy, prawy, stopka) i układ zgodny z obrazem 2 w arkuszu",
        (False, _pow_bloki),
    )

kryterium(
    "R.2.4",
    "Baner: h2 'Restauracja Kulinaria.pl Zaprasza!' oraz min. jeden h3: 'Przekąski' (środkowy) lub 'Napoje' (prawy)",
    wszystkie(
        html_tekst(b_baner, "h2", "Restauracja Kulinaria.pl Zaprasza!"),
        ktorykolwiek(
            html_tekst(b_srodkowy, "h3", "Przekąski"),
            html_tekst(b_prawy, "h3", "Napoje"),
        ),
    ),
)

kryterium(
    "R.2.5",
    "W panelu lewym umieszczono obraz menu.jpg",
    html_atrybut(b_lewy, "img", "src", "menu.jpg"),
)

kryterium(
    "R.2.6",
    "Obraz ma tekst alternatywny 'Pyszne spaghetti'",
    html_atrybut(b_lewy, "img", "alt", "Pyszne spaghetti", tolerancyjnie=True),
)

kryterium(
    "R.2.7",
    "W panelu lewym odsyłacz do menu.jpg z tekstem 'Pobierz obraz'",
    html_link(b_lewy, href="menu.jpg", tekst="Pobierz obraz", wzgledna=True),
)


def _sprawdz_stopke():
    """Czy tekst zaraz po "Stronę internetową opracował:" (numer zdającego, a nie dowolne słowo stopki) jest pochylony?"""
    ok, powod = html_podpis(b_stopka, None, "Stronę internetową opracował:")
    if not ok:
        return False, powod
    etykieta, przed = re.sub(r"\W", "", normalizuj_tekst("Stronę internetową opracował:")), ""
    for tekst in b_stopka.tag.find_all(string=True):
        nowy = przed + re.sub(r"\W", "", normalizuj_tekst(tekst))
        if etykieta in nowy and not nowy.endswith(etykieta):
            for el in tekst.parents:
                if el.name in ("i", "em") or css_dla("styl4.css", ElementRef(b_stopka.strona, el), "font-style", "italic")[0]:
                    return True, ""
            return False, "numer zdającego w stopce nie jest pochylony"
        przed = nowy
    return False, "w stopce brak numeru zdającego"


kryterium(
    "R.2.8",
    "Stopka: 'Stronę internetową opracował: ' + pochylony numer PESEL",
    _sprawdz_stopke(),
)

kryterium(
    "R.2.9",
    "W panelu lewym paragraf o treści 'Dania mięsne zamówisz już od'",
    html_tekst(b_lewy, "p", "Dania mięsne zamówisz już od"),
)

kryterium(
    "R.2.10",
    "Obraz menu.jpg przeskalowany do 400x253 px (±5 px)",
    obraz("menu.jpg", szerokosc=400, wysokosc=253, tolerancja=5, format="JPG"),
)

# ---------------------------------------------------------------------------
# R.3 Rezultat 3: Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.3.1",
    "Styl CSS w pliku styl4.css, jedyne źródło formatowania",
    html_arkusz_css(s, "styl4.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

kryterium(
    "R.3.2",
    "Kolory tła: lewy i stopka rgb(255,218,65)/#FFDA41/#FFBA41, środkowy #FFE264, prawy #FFE98F",
    wszystkie(
        css_dla("styl4.css", b_lewy, "background-color", ("rgb(255, 218, 65)", "#FFDA41", "#FFBA41")),
        css_dla("styl4.css", b_stopka, "background-color", ("rgb(255, 218, 65)", "#FFDA41", "#FFBA41")),
        css_dla("styl4.css", b_srodkowy, "background-color", "#FFE264"),
        css_dla("styl4.css", b_prawy, "background-color", "#FFE98F"),
    ),
)

_url_menu = ('url("menu.jpg")', "url('menu.jpg')", "url(menu.jpg)", 'url("./menu.jpg")', "url('./menu.jpg')", "url(./menu.jpg)")

kryterium(
    "R.3.3",
    "Dla banera ustawiono jako tło obraz menu.jpg",
    ktorykolwiek(
        css_dla("styl4.css", b_baner, "background-image", _url_menu),
        css_dla("styl4.css", b_baner, "background", _url_menu),
    ),
)

kryterium(
    "R.3.4",
    "Wyrównanie tekstu do środka dla wszystkich paneli (lewy, środkowy, prawy)",
    wszystkie(
        css_dla("styl4.css", b_lewy, "text-align", "center"),
        css_dla("styl4.css", b_srodkowy, "text-align", "center"),
        css_dla("styl4.css", b_prawy, "text-align", "center"),
    ),
)

kryterium(
    "R.3.5",
    "Niebieski kolor czcionki dla banera i stopki",
    wszystkie(
        css_dla("styl4.css", b_baner, "color", "blue"),
        css_dla("styl4.css", b_stopka, "color", "blue"),
    ),
)

kryterium(
    "R.3.6",
    "Wysokość: baner 200px, panele lewy, środkowy i prawy 400px",
    wszystkie(
        css_dla("styl4.css", b_baner, "height", "200px"),
        css_dla("styl4.css", b_lewy, "height", "400px"),
        css_dla("styl4.css", b_srodkowy, "height", "400px"),
        css_dla("styl4.css", b_prawy, "height", "400px"),
    ),
)

kryterium(
    "R.3.7",
    "Szerokość: panel lewy 40%, środkowy i prawy 30%",
    wszystkie(
        css_dla("styl4.css", b_lewy, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_srodkowy, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_prawy, "width", "30%", akceptuj_flex_grid=True),
    ),
)

_ZIELONE = (
    "green", "darkgreen", "forestgreen", "limegreen", "lime", "seagreen",
    "mediumseagreen", "yellowgreen", "springgreen", "mediumspringgreen",
    "lightgreen", "palegreen", "olivedrab", "darkolivegreen", "darkseagreen",
    "lawngreen", "chartreuse", "greenyellow",
)

kryterium(
    "R.3.8",
    "Kolor czcionki odsyłacza (a) zielony (dowolny odcień)",
    ktorykolwiek(
        css("styl4.css", ("a", "a:link"), "color", _ZIELONE),
        css_dla("styl4.css", b_lewy, "color", _ZIELONE, selektor_html="a"),
    ),
)

kryterium(
    "R.3.9",
    "Rozmiar czcionki dla paragrafu (p): 130%",
    css("styl4.css", "p", "font-size", "130%"),
)

# ---------------------------------------------------------------------------
# R.4 Rezultat 4: Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Skrypt napisano w języku PHP i działa bez błędów",
    wszystkie(
        kod_php("kulinaria.php", r";"),
        php_ok(s),
    ),
)

kryterium(
    "R.4.2",
    "Skrypt łączy się z serwerem bazy danych na localhost, użytkownik root, bez hasła",
    wszystkie(
        kod_php("kulinaria.php", r"(mysqli_connect|new\s+mysqli|new\s+PDO)\s*\("),
        kod_php("kulinaria.php", r"""['"]localhost['"]|['"]127\.0\.0\.1['"]|host\s*=\s*localhost"""),
        kod_php("kulinaria.php", r"""['"]root['"]"""),
    ),
)

kryterium(
    "R.4.3",
    "Skrypt wybiera bazę danych o nazwie 'baza'",
    php_polaczenie("kulinaria.php", "baza"),
)

kryterium(
    "R.4.4",
    "Po wykonaniu operacji na bazie zastosowano funkcję zamknięcia połączenia",
    php_zamkniecie("kulinaria.php"),
)

kryterium(
    "R.4.5",
    "Wyświetlanie rekordów przynajmniej jednego skryptu zaimplementowano w oparciu o pętlę",
    kod_php("kulinaria.php", r"\b(while|for|foreach)\s*\("),
)


# Ta sama strona po zmianie danych: dania i najniższa cena mają pochodzić z bazy
wykonaj_sql(
    "UPDATE dania SET cena = 28 WHERE id = 7; UPDATE dania SET typ = 4 WHERE id = 13; "
    "UPDATE dania SET typ = 3, cena = 17 WHERE id = 14"
)
s2 = pobierz_php("kulinaria.php")
wykonaj_sql(
    "UPDATE dania SET cena = 30 WHERE id = 7; UPDATE dania SET typ = 3 WHERE id = 13; "
    "UPDATE dania SET typ = 4, cena = 3 WHERE id = 14"
)

PRZEKASKI = [
    (9, "Owoce morza", 20), (10, "Grzybki, warzywka, sos", 15), (11, "Orzechy i chipsy", 10),
    (12, "Tatar i jajo", 15), (13, "Bukiet warzyw", 10),
]
PRZEKASKI2 = PRZEKASKI[:4] + [(14, "Sok porzeczkowy", 17)]
NAPOJE = [(14, "Sok porzeczkowy", 3), (15, "Cola", 3), (16, "Woda", 2)]
NAPOJE2 = [(13, "Bukiet warzyw", 10)] + NAPOJE[1:]


def _ma_dania(b, dania):
    """Czy paragrafy panelu to dokładnie te dania: w każdym id, nazwa i cena?"""
    wzorce = [re.compile(rf"\b{id_}\b\W*{re.escape(nazwa)}\D*\b{cena}\b", re.I) for id_, nazwa, cena in dania]
    return html_wartosci(b, "p", wzorce, kolejnosc=False)


kryterium(
    "R.4.6",
    "Skrypt 1 wyświetla w panelu lewym minimalną cenę dania mięsnego (30)",
    wszystkie(
        php_ok(s),
        html_tekst(b_lewy, None, re.compile(r"\b30\b")),
        # po zmianie ceny jednego dania najniższa to 28
        html_tekst(blok(s2, zawiera_selektor="img[src='menu.jpg']"), None, re.compile(r"\b28\b")),
    ),
)

kryterium(
    "R.4.7",
    "Skrypt 2 wyświetla w panelu środkowym 5 przekąsek (id, nazwa, cena) w osobnych paragrafach",
    wszystkie(php_ok(s), _ma_dania(b_srodkowy, PRZEKASKI), _ma_dania(blok(s2, zawiera_tekst="Przekąski"), PRZEKASKI2)),
)

kryterium(
    "R.4.8",
    "Skrypt 3 wyświetla w panelu prawym 3 napoje (id, nazwa, cena) w osobnych paragrafach",
    wszystkie(php_ok(s), _ma_dania(b_prawy, NAPOJE), _ma_dania(blok(s2, zawiera_tekst="Napoje"), NAPOJE2)),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
