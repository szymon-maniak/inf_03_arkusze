"""Sprawdzarka e14-2019-06-03."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-06-03", baza="biblioteka", import_sql="biblioteka.sql", plik_kwerend="zapytania.txt", bez_komentarzy=True)

S = "biblioteka.php"
CSS = "style.css"

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

# Dodatkowe dane: na danych z arkusza np. ksiazki.id IN (12, 17) zamiast id_czytelnik = 3 daje ten sam wynik
NOWE = """INSERT INTO autorzy VALUES (20, 'Adam', 'Testowy');
    INSERT INTO ksiazki VALUES (40, 1, 'Epika testowa', 8, 1), (41, 3, 'Liryka testowa', 1, 1);
    INSERT INTO wypozyczenia VALUES (20, 3, 41, '2018-02-01', '2018-02-10'), (21, 4, 40, '2018-02-01', '2018-02-10'),
        (22, 2, 12, '2018-02-01', '2018-02-10')"""

recznie("R.1.1", "Import tabel z biblioteka.sql do bazy biblioteka udokumentowany zrzutem import.jpg")

kryterium("R.1.2", "Plik zapytania.txt z zapytaniami SQL (4 zapytania)", kwerendy_istnieja(4))

kryterium(
    "R.1.3",
    "Zapytanie 1: imie i nazwisko wszystkich autorów (10 rekordów)",
    wszystkie(
        zapytanie(1, wierszy=10, kolumn=2, nazwy_kolumn=["imie", "nazwisko"]),
        zapytanie_jak_wzor(1, "SELECT imie, nazwisko FROM autorzy", przed=NOWE),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: wstawienie do tabeli czytelnicy rekordu Anna, Michalak, ANMI05",
    wszystkie(
        zapytanie(2, sql_zawiera=[r"INSERT\s+INTO\s+`?czytelnicy`?", r"Anna", r"Michalak", r"ANMI05"]),
        sql_sprawdz("SELECT imie, nazwisko, kod FROM czytelnicy WHERE kod = 'ANMI05'", wierszy=1, zawiera_wiersz=("Anna", "Michalak", "ANMI05"), dokladnie=True),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: tytuły 10 utworów z kategorii epika",
    wszystkie(
        zapytanie(
            3,
            wierszy=10,
            kolumn=1,
            nazwy_kolumn=["tytul"],
            warunek_wierszy=lambda w: {str(r[0]).replace("-", "") for r in w}
            == {"Kosmos", "Ferdydurke", "Transatlantyk", "Pech", "Lesio", "Quo vadis", "Potop", "Ogniem i mieczem", "Panny roztropne", "Zamek z piasku"},
        ),
        zapytanie_jak_wzor(3, "SELECT tytul FROM ksiazki WHERE id_kategoria = 1", przed=NOWE),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: tytuły utworów wypożyczonych przez czytelnika o id 3 (Rzepka, Kosmos)",
    wszystkie(
        zapytanie(
            4,
            wierszy=2,
            kolumn=1,
            nazwy_kolumn=["tytul"],
            warunek_wierszy=lambda w: {str(r[0]) for r in w} == {"Rzepka", "Kosmos"},
        ),
        zapytanie_jak_wzor(
            4,
            "SELECT tytul FROM ksiazki JOIN wypozyczenia ON ksiazki.id = wypozyczenia.id_ksiazka WHERE id_czytelnik = 3",
            przed=NOWE,
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

strona = pobierz_php(S)
AUTORZY = [f"{imie} {nazwisko}" for imie, nazwisko in sql_wiersze("SELECT imie, nazwisko FROM autorzy")]

# Strona z dodatkowym autorem, więc lista musi pochodzić z bazy
wykonaj_sql("INSERT INTO autorzy VALUES (20, 'Adam', 'Testowy')")
s_nowe = pobierz_php(S)
wykonaj_sql("DELETE FROM autorzy WHERE id = 20")

_id_przed = sql_wiersze("SELECT MAX(id) FROM czytelnicy")[0][0]
s_post = wyslij_formularz(S, ["Ewelina", "Zawadzka", "1987"])
s_post_2 = wyslij_formularz(S, ["Olaf", "Bielski", "2005"])
NOWI = sql_wiersze(f"SELECT imie, nazwisko, kod FROM czytelnicy WHERE id > {int(_id_przed)} ORDER BY id")

b_baner = blok(strona, zawiera_selektor="h2")
b_lewy = blok(strona, zawiera_selektor="ul")
b_srodkowy = blok(strona, zawiera_selektor="form")
b_prawy = blok(strona, zawiera_selektor="img")
b_stopka = blok(strona, zawiera_tekst="Projekt strony")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 5 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Witryna w pliku biblioteka.php z kodowaniem polskich znaków",
    wszystkie(plik_istnieje(S), html5(strona, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False)),
)

kryterium("R.2.2", "Tytuł strony: 'Biblioteka miejska'", html_tytul(strona, "Biblioteka miejska"))

_ok_b, _pow_b = _rozne_bloki(b_baner, b_lewy, b_srodkowy, b_prawy, b_stopka)
_opis_23 = "Podział na bloki: baner, panele lewy, środkowy, prawy, stopka (znaczniki sekcji)"
if _ok_b:
    recznie("R.2.3", _opis_23)
else:
    kryterium("R.2.3", _opis_23, (False, _pow_b))

kryterium(
    "R.2.4",
    "Nagłówki: baner h2 'Miejska Biblioteka Publiczna w Książkowicach', lewy h3 'W naszych zbiorach znajdziesz dzieła następujących autorów:', środkowy h3 'Dodaj nowego czytelnika', prawy h4 'ul. Czytelnicza 25 12-120 Książkowice tel.: 123123123 e-mail: biuro@biblioteka.pl'",
    wszystkie(
        html_tekst(b_baner, "h2", "Miejska Biblioteka Publiczna w Książkowicach"),
        html_tekst(b_lewy, "h3", "W naszych zbiorach znajdziesz dzieła następujących autorów:"),
        html_tekst(b_srodkowy, "h3", "Dodaj nowego czytelnika"),
        html_tekst(b_prawy, "h4", ["ul. Czytelnicza 25", "12-120 Książkowice", "tel.: 123123123", "e-mail: biuro@biblioteka.pl"]),
    ),
)

kryterium(
    "R.2.5",
    "Blok lewy: lista punktowana z imionami i nazwiskami autorów (ul, li)",
    html_wartosci(b_lewy, "ul li", AUTORZY, kolejnosc=False),
)

kryterium(
    "R.2.6",
    "Blok środkowy: dwa pola tekstowe, jedno pole numeryczne i przycisk",
    wszystkie(
        html_element(b_srodkowy, "input[type='text']", dokladnie=2),
        html_element(b_srodkowy, "input[type='number']", dokladnie=1),
        html_element(b_srodkowy, "input[type='submit'], input[type='button'], button", min_ile=1),
    ),
)

kryterium(
    "R.2.7",
    "Blok prawy: obraz biblioteka.png z alt 'książki'",
    wszystkie(html_atrybut(b_prawy, "img", "src", "biblioteka.png"), html_atrybut(b_prawy, "img", "alt", "książki")),
)

kryterium("R.2.8", "Stopka: akapit 'Projekt strony:' + numer PESEL", html_podpis(b_stopka, "p", "Projekt strony:"))

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium("R.3.2", "Dane z formularza przesyłane metodą POST", html_formularz(b_srodkowy, metoda="post"))

kryterium(
    "R.3.3",
    "Przycisk na formularzu jest typu submit",
    html_element(b_srodkowy, "input[type='submit'], button[type='submit'], button:not([type])", min_ile=1),
)

kryterium(
    "R.3.4",
    "Napis biuro@biblioteka.pl jest odsyłaczem pocztowym",
    html_tekst(b_prawy, "a[href='mailto:biuro@biblioteka.pl']", "biuro@biblioteka.pl"),
)

kryterium(
    "R.3.5",
    "Połączenie z arkuszem style.css, formatowanie jedynie z CSS",
    html_arkusz_css(strona, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Tło: baner i stopka #18FFA4, panel lewy i prawy #AEFFCF, panel środkowy #DDFFCD",
    wszystkie(
        css_dla(CSS, b_baner, "background-color", "#18FFA4"),
        css_dla(CSS, b_stopka, "background-color", "#18FFA4"),
        css_dla(CSS, b_lewy, "background-color", "#AEFFCF"),
        css_dla(CSS, b_prawy, "background-color", "#AEFFCF"),
        css_dla(CSS, b_srodkowy, "background-color", "#DDFFCD"),
    ),
)

kryterium(
    "R.4.2",
    "Wysokość: baner i stopka 50px, panele lewy, prawy i środkowy 550px",
    wszystkie(
        css_dla(CSS, b_baner, "height", "50px"),
        css_dla(CSS, b_stopka, "height", "50px"),
        *[css_dla(CSS, b, "height", "550px") for b in (b_lewy, b_srodkowy, b_prawy)],
    ),
)

kryterium(
    "R.4.3",
    "Szerokość: panel lewy i prawy 30%, środkowy 40%",
    wszystkie(
        css_dla(CSS, b_lewy, "width", "30%", akceptuj_flex_grid=True),
        css_dla(CSS, b_prawy, "width", "30%", akceptuj_flex_grid=True),
        css_dla(CSS, b_srodkowy, "width", "40%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.4",
    "Wyrównanie tekstu do środka: nagłówki h2, h3 i stopka",
    wszystkie(
        css_dla(CSS, b_baner, "text-align", "center", selektor_html="h2"),
        *[css_dla(CSS, b, "text-align", "center", selektor_html="h3") for b in (b_lewy, b_srodkowy)],
        css_dla(CSS, b_stopka, "text-align", "center"),
    ),
)

kryterium("R.4.5", "Wszystkie marginesy zewnętrzne obrazu 100px", css_dla(CSS, b_prawy, "margin", "100px", selektor_html="img"))

kryterium(
    "R.4.6",
    "Wyłącznie margines lewy: nagłówek h4 i lista punktowana 100px, formularz 150px",
    wszystkie(
        css_jedynie(CSS, b_prawy, "margin", {"left": "100px"}, "h4"),
        css_jedynie(CSS, b_lewy, "margin", {"left": "100px"}, "ul"),
        css_jedynie(CSS, b_srodkowy, "margin", {"left": "150px"}, "form"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt PHP w pliku biblioteka.php działa bez błędów PHP (także po wysłaniu formularza)",
    wszystkie(plik_istnieje(S), php_ok(strona), php_ok(s_post), php_ok(s_post_2), kod_php(S, r";")),
)

kryterium("R.5.2", "Połączenie z serwerem (localhost, root, bez hasła, baza biblioteka)", php_polaczenie(S, "biblioteka", wymagaj_localhost_root=True))

kryterium("R.5.3", "Zamknięcie połączenia z serwerem bazy danych", php_zamkniecie(S))

kryterium(
    "R.5.4",
    "Skrypt 1: wyświetla imiona i nazwiska wszystkich autorów (zapytanie 1)",
    html_wartosci(blok(s_nowe, zawiera_selektor="ul"), "li", [*AUTORZY, "Adam Testowy"], kolejnosc=False),
)

kryterium("R.5.5", "Skrypt 1: imiona i nazwiska autorów w liście punktowanej", html_element(b_lewy, "ul > li", dokladnie=10))


def _napis(imie, nazwisko):
    return re.compile(rf"Czytelnik\W*(({imie}|{nazwisko})\W+)+zosta[łl]a? dodan[ya] do bazy danych", re.I)


kryterium(
    "R.5.6",
    "Skrypt 2: wyświetla napis 'Czytelnik ... został dodany do bazy danych' (imię i/lub nazwisko z formularza)",
    wszystkie(
        kod_php(S, r"\$_POST\s*\["),
        html_tekst(s_post, None, _napis("Ewelina", "Zawadzka")),
        html_tekst(s_post_2, None, _napis("Olaf", "Bielski")),
        nie_(html_tekst(strona, None, "dodany do bazy danych"), "napis jest wyświetlany także bez wysłania formularza"),
    ),
)

_DANE = [("Ewelina", "Zawadzka", "EWZA87"), ("Olaf", "Bielski", "OLBI05")]


def _kody():
    kody = [str(kod) for _, _, kod in NOWI]
    return kody == [kod for _, _, kod in _DANE], f"kody dodanych czytelników to {kody}, oczekiwano {[kod for _, _, kod in _DANE]}"


def _nowe_rekordy():
    if len(NOWI) != len(_DANE):
        return False, f"po dwukrotnym wysłaniu formularza przybyło rekordów: {len(NOWI)}, oczekiwano 2"
    for rekord, dane in zip(NOWI, _DANE):
        if sum(str(a) == b for a, b in zip(rekord, dane)) < 2:
            return False, f"dodano rekord {rekord}, oczekiwano {dane}"
    return True, ""


kryterium(
    "R.5.7",
    "Skrypt 2: generuje kod czytelnika (2 litery imienia, 2 litery nazwiska, 2 cyfry roku urodzenia, wielkie litery) – EWZA87, OLBI05",
    _kody(),
)

kryterium(
    "R.5.8",
    "Skrypt 2: dodaje do tabeli czytelnicy nowy rekord (min. dwa z: imię, nazwisko, kod)",
    _nowe_rekordy(),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
