"""Sprawdzarka e14-2020-06-03.

Bazę kwiaciarnia tworzy zdający (kreatory phpMyAdmin) – sprawdzarka odtwarza ją z wyeksportowanego pliku kwiaciarnia.sql (rozwiązanie).
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2020-06-03", baza="kwiaciarnia", import_sql="kwiaciarnia.sql", bez_komentarzy=True)

CSS = "styl.css"
STRONY = ("index.html", "znajdz.php")
Z = "znajdz.php"


def _kt(f, strony=STRONY):
    """Kryterium spełnione na przynajmniej jednej ze stron."""
    return ktorykolwiek(*[f(s) for s in strony])


# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

_eksport = eksport_sql("kwiaciarnia.sql", tabele=["kwiaciarnie", "zamowienia"])
if _eksport[0]:
    recznie("R.1.1", "Eksport bazy do pliku kwiaciarnia.sql (tabele kwiaciarnie i zamowienia); czas generowania w nagłówku zgodny z datą i godziną egzaminu")
else:
    kryterium("R.1.1", "Eksport bazy do pliku kwiaciarnia.sql (tabele kwiaciarnie i zamowienia)", _eksport)


def _auto(tabela, kolumna):
    return sql_sprawdz(
        "SELECT COLUMN_KEY, EXTRA FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() "
        f"AND TABLE_NAME = '{tabela}' AND COLUMN_NAME = '{kolumna}'",
        wierszy=1,
        warunek_wierszy=lambda w: (w[0][0] == "PRI" and "auto_increment" in str(w[0][1]).lower(), f"{tabela}.{kolumna} nie jest autoinkrementowanym kluczem podstawowym"),
    )


kryterium(
    "R.1.2",
    "Klucze podstawowe autoinkrementowane: kwiaciarnie.id_kwiaciarni oraz zamowienia.id_zam",
    wszystkie(_auto("kwiaciarnie", "id_kwiaciarni"), _auto("zamowienia", "id_zam")),
)

kryterium(
    "R.1.3",
    "Tabela zamowienia: id_kwiaciarni (całkowity), data (date), kwiaty (tekstowy), cena (liczbowy)",
    wszystkie(
        sql_tabela_istnieje("zamowienia", kolumny={"id_kwiaciarni": "int", "kwiaty": "tekst", "id_zam": "int"}),
        sql_sprawdz(
            "SELECT COLUMN_NAME, DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'zamowienia' "
            "AND ((COLUMN_NAME = 'data' AND DATA_TYPE = 'date') OR (COLUMN_NAME = 'cena' AND DATA_TYPE IN ('int','tinyint','smallint','mediumint','bigint','decimal','float','double','numeric')))",
            wierszy=2,
        ),
    ),
)

kryterium(
    "R.1.4",
    "Tabela kwiaciarnie: pola nazwa, miasto, ulica (typ tekstowy)",
    sql_tabela_istnieje("kwiaciarnie", kolumny={"nazwa": "tekst", "miasto": "tekst", "ulica": "tekst"}),
)

kryterium(
    "R.1.5",
    "Tabele kwiaciarnie i zamowienia wypełnione zgodnie z tabelami 1 i 2 arkusza (w tym wartości tekstowe kwiaty: róża, gerbera, goździk)",
    wszystkie(
        sql_sprawdz(
            "SELECT id_kwiaciarni, nazwa, miasto, ulica FROM kwiaciarnie",
            wierszy=2,
            zawiera_wiersz=[(1, "Astra", "Warszawa", "Sobieskiego"), (2, "Melisa", "Malbork", "Konopnickiej")],
        ),
        sql_sprawdz(
            "SELECT id_zam, id_kwiaciarni, data, cena FROM zamowienia",
            wierszy=6,
            zawiera_wiersz=[
                (1, 1, "2017-01-16", 250),
                (2, 1, "2017-01-10", 120),
                (3, 2, "2017-01-06", 200),
                (4, 2, "2017-01-09", 170),
                (5, 1, "2017-01-07", 125),
                (6, 1, "2017-01-11", 75),
            ],
        ),
        sql_sprawdz(
            "SELECT id_zam, kwiaty FROM zamowienia ORDER BY id_zam",
            wierszy=6,
            warunek_wierszy=lambda w: (
                [str(r[1]) for r in w] == ["róża", "gerbera", "róża", "goździk", "róża", "róża"],
                f"wartości w polu kwiaty różnią się od tabeli 2 arkusza (jest: {[str(r[1]) for r in w]})",
            ),
        ),
    ),
)

kryterium("R.1.6", "Plik kwerendy.txt z zapytaniami SQL (3 zapytania)", kwerendy_istnieja(3))

# Dodatkowe dane: na danych z arkusza także warunek na id, cenę itp. daje dobry wynik
NOWE = """INSERT INTO kwiaciarnie (id_kwiaciarni, nazwa, miasto, ulica) VALUES (10, 'Stokrotka', 'Malbork', 'Kwiatowa'), (11, 'Tulipan', 'Gdynia', 'Ogrodowa');
    INSERT INTO zamowienia (id_zam, id_kwiaciarni, data, kwiaty, cena) VALUES (20, 10, '2017-01-07', 'gerbera', 90), (21, 2, '2017-02-07', 'róża', 125)"""

kryterium(
    "R.1.7",
    "Zapytanie 1: nazwa i ulica kwiaciarni z miasta Malbork (Melisa, Konopnickiej)",
    wszystkie(
        zapytanie(1, wierszy=1, kolumn=2, nazwy_kolumn=["nazwa", "ulica"], zawiera_wiersz=[("Melisa", "Konopnickiej")]),
        zapytanie_jak_wzor(1, "SELECT nazwa, ulica FROM kwiaciarnie WHERE miasto = 'Malbork'", przed=NOWE),
    ),
)

kryterium(
    "R.1.8",
    "Zapytanie 2: id zamówienia z datą 7 stycznia 2017 (5)",
    wszystkie(
        zapytanie(2, wierszy=1, kolumn=1, wartosc=5),
        zapytanie_jak_wzor(2, "SELECT id_zam FROM zamowienia WHERE data = '2017-01-07'", przed=NOWE),
    ),
)

kryterium(
    "R.1.9",
    "Zapytanie 3: id_kwiaciarni i liczba zamówień (1 - 4, 2 - 2)",
    wszystkie(
        zapytanie(3, wierszy=2, kolumn=2, zawiera_wiersz=[(1, 4), (2, 2)]),
        zapytanie_jak_wzor(3, "SELECT id_kwiaciarni, COUNT(*) FROM zamowienia GROUP BY id_kwiaciarni", przed=NOWE),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

s_malbork = wyslij_formularz(Z, ["Malbork"])
s_warszawa = wyslij_formularz(Z, ["Warszawa"])
_STR = {"index.html": "index.html", "znajdz.php": pobierz_php(Z)}


def _bloki(s):
    cel = _STR[s]
    return {
        "baner": blok(cel, zawiera_selektor="h1"),
        "lewy": blok(cel, zawiera_selektor="a[href='znajdz.php']"),
        "prawy": blok(cel, zawiera_selektor="img[src='gerbera.jpg']"),
        "stopka": blok(cel, zawiera_tekst="Stronę opracował"),
    }


B = {s: _bloki(s) for s in STRONY}
BI = B["index.html"]
BZ = B["znajdz.php"]


def _rozne(b):
    tagi = [b[k].tag for k in ("baner", "lewy", "prawy", "stopka")]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 4 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Przynajmniej jeden obraz z roza, gerbera, gozdzik w formacie JPEG, 190 x 190px (±2px)",
    ktorykolwiek(*[obraz(f"{n}.jpg", szerokosc=190, wysokosc=190, tolerancja=2, format="JPEG") for n in ("roza", "gerbera", "gozdzik")]),
)

kryterium(
    "R.2.2",
    "Pliki index.html i znajdz.php; kodowanie polskich znaków przynajmniej na jednej stronie",
    wszystkie(pliki_istnieja(*STRONY), _kt(lambda s: html5(_STR[s], wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False))),
)

kryterium("R.2.3", "Przynajmniej jedna strona z tytułem 'Kwiaty'", _kt(lambda s: html_tytul(_STR[s], "Kwiaty")))

_wyn = [_rozne(B[s]) for s in STRONY]
_opis_24 = "Podział na bloki: baner, panel lewy i prawy, stopka (znaczniki sekcji)"
if any(w[0] for w in _wyn):
    recznie("R.2.4", _opis_24)
else:
    kryterium("R.2.4", _opis_24, (False, _wyn[0][1]))

kryterium(
    "R.2.5",
    "Na jednej stronie: baner h1 'Moje kwiaty', panel lewy h3 'Kwiaty dla Ciebie!', stopka h3 'Stronę opracował <PESEL>', w panelu prawym paragraf",
    _kt(
        lambda s: wszystkie(
            html_tekst(B[s]["baner"], "h1", "Moje kwiaty"),
            html_tekst(B[s]["lewy"], "h3", "Kwiaty dla Ciebie!"),
            html_podpis(B[s]["stopka"], "h3", "Stronę opracował"),
            html_element(B[s]["prawy"], "p", min_ile=1),
        )
    ),
)

kryterium(
    "R.2.6",
    "W bloku lewym obraz gozdzik z alt 'Goździk'",
    _kt(lambda s: wszystkie(html_atrybut(B[s]["lewy"], "img", "src", "gozdzik.jpg"), html_atrybut(B[s]["lewy"], "img[src='gozdzik.jpg']", "alt", "Goździk"))),
)

kryterium(
    "R.2.7",
    "W bloku prawym trzy obrazy kwiatów z alt będącym nazwą kwiatu (Gerbera, Goździk, Róża)",
    _kt(
        lambda s: wszystkie(
            html_element(B[s]["prawy"], "img", dokladnie=3),
            html_atrybut(B[s]["prawy"], "img[src='gerbera.jpg']", "alt", "Gerbera"),
            html_atrybut(B[s]["prawy"], "img[src='gozdzik.jpg']", "alt", "Goździk"),
            html_atrybut(B[s]["prawy"], "img[src='roza.jpg']", "alt", "Róża"),
        )
    ),
)


def _przycisk():
    if BZ["prawy"].tag is None:
        return False, "nie znaleziono bloku prawego"
    for el in BZ["prawy"].tag.select("form button, form input[type='submit'], form input[type='button']"):
        et = el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(et) == normalizuj_tekst("SPRAWDŹ"):
            return True, ""
    return False, "brak przycisku 'SPRAWDŹ'"


kryterium(
    "R.2.8",
    "Strona PHP: formularz z polem edycyjnym i przyciskiem SPRAWDŹ",
    wszystkie(html_element(BZ["prawy"], "form input[type='text'], form input:not([type])", min_ile=1), _przycisk()),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 1 w arkuszu")

kryterium("R.3.2", "Dane z formularza przesyłane metodą POST", html_formularz(BZ["prawy"], metoda="post"))

kryterium(
    "R.3.3",
    "Odnośnik 'Znajdź kwiaciarnię' prowadzi do znajdz.php (ścieżka względna)",
    _kt(lambda s: html_link(B[s]["lewy"], href="znajdz.php", tekst="Znajdź kwiaciarnię", wzgledna=True)),
)

kryterium(
    "R.3.4",
    "Odnośnik 'Rozpoznaj kwiaty' prowadzi do https://www.swiatkwiatow.pl/",
    _kt(lambda s: html_link_zewnetrzny(B[s]["lewy"], "https://www.swiatkwiatow.pl/", "Rozpoznaj kwiaty")),
)

kryterium(
    "R.3.5",
    "Przynajmniej jedna strona z połączeniem z arkuszem styl.css, formatowanie jedynie z CSS",
    _kt(lambda s: html_arkusz_css(_STR[s], CSS, tylko_zewnetrzny=True, sprawdz_selektory=True)),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Styl domyślny (*, body, html): czcionka Times New Roman, wyśrodkowana, kursywa",
    wszystkie(
        css(CSS, ("*", "body", "html"), "font-family", "Times New Roman"),
        css(CSS, ("*", "body", "html"), "text-align", "center"),
        css(CSS, ("*", "body", "html"), "font-style", "italic"),
    ),
)

kryterium(
    "R.4.2",
    "Tło: baner, panel lewy i stopka LightPink, panel prawy czarny",
    wszystkie(
        *[css_dla(CSS, BI[k], "background-color", "lightpink") for k in ("baner", "lewy", "stopka")],
        css_dla(CSS, BI["prawy"], "background-color", "black"),
    ),
)

kryterium(
    "R.4.3",
    "Wysokość: baner 80px, oba panele 500px, stopka 60px",
    wszystkie(
        css_dla(CSS, BI["baner"], "height", "80px"),
        css_dla(CSS, BI["lewy"], "height", "500px"),
        css_dla(CSS, BI["prawy"], "height", "500px"),
        css_dla(CSS, BI["stopka"], "height", "60px"),
    ),
)

kryterium("R.4.4", "Padding (tylko górny) baneru 10px", css_jedynie(CSS, BI["baner"], "padding", {"top": "10px"}))

kryterium(
    "R.4.5",
    "Szerokość: panel lewy 20%, panel prawy 80%",
    wszystkie(css_dla(CSS, BI["lewy"], "width", "20%", akceptuj_flex_grid=True), css_dla(CSS, BI["prawy"], "width", "80%", akceptuj_flex_grid=True)),
)

kryterium(
    "R.4.6",
    "Rozmiar czcionki: panel lewy 20px, prawy 30px",
    wszystkie(css_dla(CSS, BI["lewy"], "font-size", "20px"), css_dla(CSS, BI["prawy"], "font-size", "30px")),
)

kryterium("R.4.7", "Kolor czcionki LightPink dla panelu prawego", css_dla(CSS, BI["prawy"], "color", "lightpink"))

kryterium(
    "R.4.8",
    "Styl wyłącznie dla obrazu z panelu lewego: szerokość i wysokość 180px",
    wszystkie(
        css_tylko_dla(CSS, BI["lewy"], "width", "180px", "img"),
        css_tylko_dla(CSS, BI["lewy"], "height", "180px", "img"),
    ),
)

kryterium(
    "R.4.9",
    "Selektor paragrafu: margines zewnętrzny (tylko górny) 50px",
    wszystkie(
        css(CSS, "p", "margin-top", "50px"),
        css_jedynie(CSS, BI["prawy"], "margin", {"top": "50px"}, "p", inne=("0", "auto")),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium("R.5.1", "Skrypt PHP w pliku znajdz.php działa bez błędów PHP (także po wysłaniu formularza)", wszystkie(plik_istnieje(Z), php_ok(_STR[Z]), php_ok(s_malbork), php_ok(s_warszawa), kod_php(Z, r";")))

kryterium("R.5.2", "Połączenie z serwerem (localhost, root, bez hasła, baza kwiaciarnia)", php_polaczenie(Z, "kwiaciarnia", wymagaj_localhost_root=True))

kryterium(
    "R.5.3",
    "Zamknięcie połączenia z serwerem bazy danych",
    wszystkie(
        php_zamkniecie(Z),
        # po ostatnim zamknięciu połączenia nie ma już zapytań ani odczytu wyników
        kod_php(Z, r"(mysqli_close\s*\(|->\s*close\s*\(|=\s*null\s*;)(?!.*(mysqli_(query|fetch\w*)|->\s*(query|fetch\w*|execute))\s*\()"),
    ),
)

kryterium(
    "R.5.4",
    "Zmodyfikowane zapytanie 1: w miejscu miasta wartość z pola edycyjnego",
    wszystkie(
        kod_php(Z, r"\$_POST\s*\["),
        kod_php(Z, r"SELECT\s+.*nazwa.*ulica.*FROM\s+`?kwiaciarnie`?\s+WHERE\s+.*miasto"),
    ),
)

# Miasto dodane do bazy dopiero teraz, więc wynik nie może być wpisany na stałe w kodzie
s_gdynia = pobierz_php(Z)
if sql_tabela_istnieje("kwiaciarnie", kolumny={"id_kwiaciarni": None, "nazwa": None, "miasto": None, "ulica": None})[0]:
    wykonaj_sql("INSERT INTO kwiaciarnie (id_kwiaciarni, nazwa, miasto, ulica) VALUES (11, 'Tulipan', 'Gdynia', 'Ogrodowa')")
    s_gdynia = wyslij_formularz(Z, ["Gdynia"])
    wykonaj_sql("DELETE FROM kwiaciarnie WHERE id_kwiaciarni = 11")


def _kwiaciarnia(strona, nazwa, ulica):
    """Czy pod przyciskiem SPRAWDŹ jest nazwa i ulica kwiaciarni oddzielone przecinkiem?"""
    ok, _ = html_tekst_po(strona, "form button, form input[type='submit']", re.compile(rf"{nazwa}\s*,\s*{ulica}", re.I))
    return ok, f"pod przyciskiem brak tekstu '{nazwa}, {ulica}'"


kryterium(
    "R.5.5",
    "Skrypt wyświetla pod przyciskiem nazwę i ulicę z bazy oddzielone przecinkiem (Malbork: Melisa, Konopnickiej; Warszawa: Astra, Sobieskiego)",
    wszystkie(
        _kwiaciarnia(s_malbork, "Melisa", "Konopnickiej"),
        nie_(html_tekst(s_malbork, None, "Astra"), "dla Malborka wyświetlono kwiaciarnię z innego miasta"),
        _kwiaciarnia(s_warszawa, "Astra", "Sobieskiego"),
        _kwiaciarnia(s_gdynia, "Tulipan", "Ogrodowa"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
