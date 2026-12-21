"""Sprawdzarka e14-2018-06-03."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2018-06-03", baza="baza", import_sql="baza.sql")

# ---------------------------------------------------------------------------
# R.1 Rezultat 1: Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel do bazy danych 'baza' udokumentowany plikiem zad3.jpg (cały ekran)")

kryterium(
    "R.1.2",
    "Zapisano plik tekstowy kwerendy.txt z zapytaniami SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa, miasto, ulica, numer z tabeli lokale (1 rekord)",
    zapytanie(
        1,
        wierszy=1,
        kolumn=4,
        nazwy_kolumn=["nazwa", "miasto", "ulica", "numer"],
        pierwszy_wiersz=("Wszystkie Smaki", "Zakopane", "Orkana", 1),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa i cena z tabeli dania dla dań mięsnych (typ = 2, 5 rekordów)",
    zapytanie(
        2,
        wierszy=5,
        kolumn=2,
        nazwy_kolumn=["nazwa", "cena"],
        wszystkie_wiersze=[
            ("Kaczka i owoc", 30),
            ("Kurczak pieczony", 40),
            ("wieprzowy przysmak", 35),
            ("Mintaj w panierce", 30),
            ("Alle kotlet", 30),
        ],
        kolejnosc=False,
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: średnia cena zup (typ = 1) z tabeli dania (wartość 25.0)",
    zapytanie(3, wartosc=25.0),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: UPDATE pracownicy SET stanowisko = 2 WHERE id = 6",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"UPDATE\s+`?pracownicy`?", r"SET"]),
        sql_sprawdz("SELECT stanowisko FROM pracownicy WHERE id = 6", wartosc=2),
        sql_sprawdz("SELECT COUNT(*) FROM pracownicy WHERE stanowisko = 2", wartosc=3),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Rezultat 2: Witryna internetowa
# ---------------------------------------------------------------------------

s = pobierz_php("smacznie.php")

b_baner = blok(s, zawiera_selektor="h1")
b_lewy = blok(s, zawiera_tekst="Dania mięsne")
b_srodkowy = blok(s, zawiera_tekst="Zupy")
b_prawy = blok(s, zawiera_selektor="ol")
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
    "Witryna zapisana w pliku smacznie.php z kodowaniem polskich znaków",
    wszystkie(
        plik_istnieje("smacznie.php"),
        html5(s, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False),
    ),
)

kryterium(
    "R.2.2",
    "Tytuł strony: 'Bar Smacznie i Miło'",
    html_tytul(s, "Bar Smacznie i Miło"),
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
    "Baner: h1 'Bar Smacznie i Miło już otwarty!' oraz min. jeden h2: 'Dania mięsne' (lewy) lub 'Zupy' (środkowy)",
    wszystkie(
        html_tekst(b_baner, "h1", "Bar Smacznie i Miło już otwarty!"),
        ktorykolwiek(
            html_tekst(b_lewy, "h2", "Dania mięsne"),
            html_tekst(b_srodkowy, "h2", "Zupy"),
        ),
    ),
)

kryterium(
    "R.2.5",
    "W banerze umieszczono przynajmniej jeden obraz menu.jpg",
    html_atrybut(b_baner, "img", "src", "menu.jpg"),
)

kryterium(
    "R.2.6",
    "W panelu prawym lista numerowana ol z 3 elementami (Obiady od 40 zł, Przekąski od 10 zł, Kolacje od 20 zł)",
    wszystkie(
        html_element(b_prawy, "ol li", dokladnie=3),
        ktorykolwiek(html_tekst(b_prawy, "ol li", "Obiady od 40 zł"), html_tekst(b_prawy, "ol li", "Obiady od 40zł")),
        ktorykolwiek(html_tekst(b_prawy, "ol li", "Przekąski od 10 zł"), html_tekst(b_prawy, "ol li", "Przekąski od 10zł")),
        ktorykolwiek(html_tekst(b_prawy, "ol li", "Kolacje od 20 zł"), html_tekst(b_prawy, "ol li", "Kolacje od 20zł")),
    ),
)


def _sprawdz_stopke():
    if b_stopka.tag is None:
        return False, "nie znaleziono stopki"
    txt = b_stopka.tag.get_text(" ", strip=True)
    if normalizuj_tekst("Stronę internetową opracował:") not in normalizuj_tekst(txt):
        return False, f"w stopce brak napisu 'Stronę internetową opracował:' (jest: {txt!r})"
    po = txt.split(":", 1)[1].strip() if ":" in txt else ""
    if not po:
        return False, "w stopce brak numeru PESEL / danych autora"
    ma_pogrub = bool(b_stopka.tag.find(["b", "strong"])) or css_dla("styl3.css", b_stopka, "font-weight", "bold")[0]
    if not ma_pogrub:
        return False, "numer PESEL w stopce nie jest pogrubiony (<b> / <strong> / font-weight: bold)"
    return True, ""


kryterium(
    "R.2.7",
    "Stopka: 'Stronę internetową opracował: ' + pogrubiony numer PESEL",
    _sprawdz_stopke(),
)

kryterium(
    "R.2.8",
    "W panelu prawym paragraf o treści 'Średnia cena naszej zupy to'",
    html_tekst(b_prawy, "p", "Średnia cena naszej zupy to"),
)

kryterium(
    "R.2.9",
    "Obraz menu.jpg przeskalowany do 500x316 px (±5 px)",
    obraz("menu.jpg", szerokosc=500, wysokosc=316, tolerancja=5, format="JPG"),
)

# ---------------------------------------------------------------------------
# R.3 Rezultat 3: Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.3.1",
    "Styl CSS w pliku styl3.css, jedyne źródło formatowania",
    html_arkusz_css(s, "styl3.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

kryterium(
    "R.3.2",
    "Kolory tła: baner #00BE71, lewy #4FCF9B, środkowy #29C385, stopka #007546",
    wszystkie(
        css_dla("styl3.css", b_baner, "background-color", "#00BE71"),
        css_dla("styl3.css", b_lewy, "background-color", "#4FCF9B"),
        css_dla("styl3.css", b_srodkowy, "background-color", "#29C385"),
        css_dla("styl3.css", b_stopka, "background-color", "#007546"),
    ),
)

_url_menu = ('url("menu.jpg")', "url('menu.jpg')", "url(menu.jpg)", 'url("./menu.jpg")', "url('./menu.jpg')", "url(./menu.jpg)")

kryterium(
    "R.3.3",
    "Dla panelu prawego ustawiono jako tło obraz menu.jpg",
    ktorykolwiek(
        css_dla("styl3.css", b_prawy, "background-image", _url_menu),
        css_dla("styl3.css", b_prawy, "background", _url_menu),
    ),
)

kryterium(
    "R.3.4",
    "Wyrównanie tekstu do środka dla banera, panelu lewego i środkowego",
    wszystkie(
        css_dla("styl3.css", b_baner, "text-align", "center"),
        css_dla("styl3.css", b_lewy, "text-align", "center"),
        css_dla("styl3.css", b_srodkowy, "text-align", "center"),
    ),
)

kryterium(
    "R.3.5",
    "Biały kolor czcionki dla banera i stopki",
    wszystkie(
        css_dla("styl3.css", b_baner, "color", "white"),
        css_dla("styl3.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.3.6",
    "Wysokość: baner 100px, panele lewy, środkowy i prawy 600px",
    wszystkie(
        css_dla("styl3.css", b_baner, "height", "100px"),
        css_dla("styl3.css", b_lewy, "height", "600px"),
        css_dla("styl3.css", b_srodkowy, "height", "600px"),
        css_dla("styl3.css", b_prawy, "height", "600px"),
    ),
)

kryterium(
    "R.3.7",
    "Szerokość: panel lewy i środkowy 35%, panel prawy 30%",
    wszystkie(
        css_dla("styl3.css", b_lewy, "width", "35%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_srodkowy, "width", "35%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_prawy, "width", "30%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.3.8",
    "Szerokość obrazu: 100px",
    css_dla("styl3.css", b_baner, "width", "100px", selektor_html="img"),
)

kryterium(
    "R.3.9",
    "Rozmiar czcionki dla paragrafu (p): 150%",
    css("styl3.css", "p", "font-size", "150%"),
)

# ---------------------------------------------------------------------------
# R.4 Rezultat 4: Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Skrypt napisano w języku PHP i działa bez błędów",
    wszystkie(
        kod_php("smacznie.php", r";"),
        php_ok(s),
    ),
)

kryterium(
    "R.4.2",
    "Skrypt łączy się z serwerem bazy danych na localhost, użytkownik root, bez hasła",
    wszystkie(
        kod_php("smacznie.php", r"(mysqli_connect|new\s+mysqli|new\s+PDO)\s*\("),
        kod_php("smacznie.php", r"""['"]localhost['"]|['"]127\.0\.0\.1['"]|host\s*=\s*localhost"""),
        kod_php("smacznie.php", r"""['"]root['"]"""),
    ),
)

kryterium(
    "R.4.3",
    "Skrypt wybiera bazę danych o nazwie 'baza'",
    php_polaczenie("smacznie.php", "baza"),
)

kryterium(
    "R.4.4",
    "Po wykonaniu operacji na bazie zastosowano funkcję zamknięcia połączenia",
    php_zamkniecie("smacznie.php"),
)

kryterium(
    "R.4.5",
    "Wyświetlanie rekordów przynajmniej jednego skryptu zaimplementowano w oparciu o pętlę",
    kod_php("smacznie.php", r"\b(while|for|foreach)\s*\("),
)


def _sprawdz_skrypt1():
    if b_lewy.tag is None:
        return False, "nie znaleziono panelu lewego"
    p_list = b_lewy.tag.select("p")
    if len(p_list) != 5:
        return False, f"oczekiwano 5 paragrafów z daniami mięsnymi, znaleziono {len(p_list)}"
    teksty = [normalizuj_tekst(p.get_text(" ", strip=True)) for p in p_list]
    ocz = [
        ("Kaczka i owoc", "30"),
        ("Kurczak pieczony", "40"),
        ("wieprzowy przysmak", "35"),
        ("Mintaj w panierce", "30"),
        ("Alle kotlet", "30"),
    ]
    for nazwa, cena in ocz:
        if not any(normalizuj_tekst(nazwa) in t and cena in t for t in teksty):
            return False, f"brak wpisu '{nazwa} {cena}' w paragrafach panelu lewego"
    return True, ""


kryterium(
    "R.4.6",
    "Skrypt 1 wyświetla w panelu lewym 5 dań mięsnych (nazwa i cena) w osobnych paragrafach",
    wszystkie(php_ok(s), _sprawdz_skrypt1()),
)


def _sprawdz_skrypt2():
    if b_srodkowy.tag is None:
        return False, "nie znaleziono panelu środkowego"
    p_list = b_srodkowy.tag.select("p")
    if len(p_list) != 3:
        return False, f"oczekiwano 3 paragrafów z zupami, znaleziono {len(p_list)}"
    teksty = [normalizuj_tekst(p.get_text(" ", strip=True)) for p in p_list]
    ocz = [
        ("Gazpacho", "20"),
        ("Krem z warzyw", "25"),
        ("Gulaszowa ostra", "30"),
    ]
    for nazwa, cena in ocz:
        if not any(normalizuj_tekst(nazwa) in t and cena in t for t in teksty):
            return False, f"brak wpisu '{nazwa} {cena}' w paragrafach panelu środkowego"
    return True, ""


kryterium(
    "R.4.7",
    "Skrypt 2 wyświetla w panelu środkowym 3 zupy (nazwa i cena) w osobnych paragrafach",
    wszystkie(php_ok(s), _sprawdz_skrypt2()),
)


def _sprawdz_skrypt3():
    if b_prawy.tag is None:
        return False, "nie znaleziono panelu prawego"
    txt = b_prawy.tag.get_text(" ", strip=True)
    # Usuwamy teksty listy (40, 10, 20), szukamy liczby 25 (np. 25, 25.0, 25.00, 25.0000, 25,00)
    if not re.search(r"\b25(?:[.,]0+)?\b", txt):
        return False, f"w panelu prawym brak średniej ceny zup (25 / 25.0), tekst: {txt!r}"
    return True, ""


kryterium(
    "R.4.8",
    "Skrypt 3 wyświetla w panelu prawym średnią cenę zup (25.0 z dowolnym zaokrągleniem)",
    wszystkie(php_ok(s), _sprawdz_skrypt3()),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
