"""Sprawdzarka e14-2018-06-03."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2018-06-03", baza="baza", import_sql="baza.sql", bez_komentarzy=True)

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
    wszystkie(
        zapytanie(
            1,
            wierszy=1,
            kolumn=4,
            nazwy_kolumn=["nazwa", "miasto", "ulica", "numer"],
            pierwszy_wiersz=("Wszystkie Smaki", "Zakopane", "Orkana", 1),
        ),
        # w danych z arkusza jest tylko jeden lokal
        zapytanie_jak_wzor(
            1,
            "SELECT nazwa, miasto, ulica, numer FROM lokale",
            przed="INSERT INTO lokale VALUES (2, 'Bar', 'Opole', 'Krótka', 7)",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa i cena z tabeli dania dla dań mięsnych (typ = 2, 5 rekordów)",
    wszystkie(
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
        zapytanie_jak_wzor(
            2,
            "SELECT nazwa, cena FROM dania WHERE typ = 2",
            przed="UPDATE dania SET typ = 1 WHERE id = 5; UPDATE dania SET typ = 2 WHERE id = 14",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: średnia cena zup (typ = 1) z tabeli dania (wartość 25.0)",
    wszystkie(
        zapytanie(3, wartosc=25.0),
        # 25 to w danych z arkusza także cena jednej z zup
        zapytanie_jak_wzor(
            3, "SELECT AVG(cena) FROM dania WHERE typ = 1", przed="UPDATE dania SET cena = 33 WHERE id = 3"
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: UPDATE pracownicy SET stanowisko = 2 WHERE id = 6",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"UPDATE\s+`?pracownicy`?", r"SET"]),
        sql_sprawdz("SELECT stanowisko FROM pracownicy WHERE id = 6", wartosc=2),
        # w danych z arkusza pracownik o id = 6 jest jedynym barmanem (stanowisko = 4)
        zapytanie_jak_wzor(
            4,
            "UPDATE pracownicy SET stanowisko = 2 WHERE id = 6",
            przed="UPDATE pracownicy SET stanowisko = 4 WHERE id = 5",
        ),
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
        html_wartosci(
            b_prawy,
            "ol li",
            [
                ["Obiady od 40 zł", "Obiady od 40zł"],
                ["Przekąski od 10 zł", "Przekąski od 10zł"],
                ["Kolacje od 20 zł", "Kolacje od 20zł"],
            ],
            dokladnie=False,
        ),
    ),
)


def _sprawdz_stopke():
    """Czy tekst zaraz po "Stronę internetową opracował:" (numer zdającego, a nie dowolne słowo stopki) jest pogrubiony?"""
    ok, powod = html_podpis(b_stopka, None, "Stronę internetową opracował:")
    if not ok:
        return False, powod
    etykieta, przed = re.sub(r"\W", "", normalizuj_tekst("Stronę internetową opracował:")), ""
    for tekst in b_stopka.tag.find_all(string=True):
        nowy = przed + re.sub(r"\W", "", normalizuj_tekst(tekst))
        if etykieta in nowy and not nowy.endswith(etykieta):
            for el in tekst.parents:
                if el.name in ("b", "strong") or css_dla("styl3.css", ElementRef(b_stopka.strona, el), "font-weight", ["bold", "700"])[0]:
                    return True, ""
            return False, "numer zdającego w stopce nie jest pogrubiony"
        przed = nowy
    return False, "w stopce brak numeru zdającego"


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


# Ta sama strona po zmianie danych: dania i średnia mają pochodzić z bazy
wykonaj_sql(
    "UPDATE dania SET typ = 4 WHERE id = 5; UPDATE dania SET typ = 2, cena = 47 WHERE id = 14; "
    "UPDATE dania SET cena = 33 WHERE id = 3"
)
s2 = pobierz_php("smacznie.php")
wykonaj_sql(
    "UPDATE dania SET typ = 2 WHERE id = 5; UPDATE dania SET typ = 4, cena = 3 WHERE id = 14; "
    "UPDATE dania SET cena = 30 WHERE id = 3"
)

MIESNE = [("Kaczka i owoc", 30), ("Kurczak pieczony", 40), ("wieprzowy przysmak", 35), ("Mintaj w panierce", 30), ("Alle kotlet", 30)]
MIESNE2 = [d for d in MIESNE if d[0] != "Kurczak pieczony"] + [("Sok porzeczkowy", 47)]
ZUPY = [("Gazpacho", 20), ("Krem z warzyw", 25), ("Gulaszowa ostra", 30)]
ZUPY2 = ZUPY[:2] + [("Gulaszowa ostra", 33)]


def _ma_dania(b, dania):
    """Czy paragrafy panelu to dokładnie te dania: w każdym nazwa i cena?"""
    wzorce = [re.compile(rf"{re.escape(nazwa)}\D*\b{cena}\b", re.I) for nazwa, cena in dania]
    return html_wartosci(b, "p", wzorce, kolejnosc=False)


kryterium(
    "R.4.6",
    "Skrypt 1 wyświetla w panelu lewym 5 dań mięsnych (nazwa i cena) w osobnych paragrafach",
    wszystkie(php_ok(s), _ma_dania(b_lewy, MIESNE), _ma_dania(blok(s2, zawiera_tekst="Dania mięsne"), MIESNE2)),
)

kryterium(
    "R.4.7",
    "Skrypt 2 wyświetla w panelu środkowym 3 zupy (nazwa i cena) w osobnych paragrafach",
    wszystkie(php_ok(s), _ma_dania(b_srodkowy, ZUPY), _ma_dania(blok(s2, zawiera_tekst="Zupy"), ZUPY2)),
)

kryterium(
    "R.4.8",
    "Skrypt 3 wyświetla w panelu prawym średnią cenę zup (25.0 z dowolnym zaokrągleniem)",
    wszystkie(
        php_ok(s),
        html_tekst(b_prawy, None, re.compile(r"\b25(?:[.,]0+)?\b")),
        # po zmianie ceny jednej zupy średnia to 26
        html_tekst(blok(s2, zawiera_selektor="ol"), None, re.compile(r"\b26(?:[.,]0+)?\b")),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
