"""Sprawdzarka e14-2019-06-04."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-06-04", baza="biblioteka", import_sql="biblioteka.sql", plik_kwerend="zapytania.txt", bez_komentarzy=True)

S = "biblioteka.php"
CSS = "style.css"

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

# Dodatkowe dane: na danych z arkusza np. ksiazki.id IN (25, 26) zamiast nazwisko = 'Fredro' daje ten sam wynik
NOWE = """INSERT INTO autorzy VALUES (20, 'Adam', 'Testowy');
    INSERT INTO czytelnicy VALUES (20, 'Ewa', 'Testowa', ''), (21, 'Piotr', 'Testowy', '');
    INSERT INTO ksiazki VALUES (40, 1, 'Komedia testowa', 7, 1), (41, 2, 'Dramat testowy', 20, 1), (42, 3, 'Liryka testowa', 1, 1)"""

recznie("R.1.1", "Import tabel z biblioteka.sql do bazy biblioteka udokumentowany zrzutem dane.jpg")

kryterium("R.1.2", "Plik zapytania.txt z zapytaniami SQL (4 zapytania)", kwerendy_istnieja(4))

kryterium(
    "R.1.3",
    "Zapytanie 1: wstawienie do tabeli czytelnicy rekordu (Anna, Michalak, an05mi)",
    wszystkie(
        zapytanie(1, sql_zawiera=r"INSERT\s+INTO\s+`?czytelnicy`?"),
        sql_sprawdz(
            "SELECT imie, nazwisko, kod FROM czytelnicy WHERE imie = 'Anna' AND nazwisko = 'Michalak'",
            wierszy=1,
            zawiera_wiersz=("Anna", "Michalak", "an05mi"),
            dokladnie=True,
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: imie i nazwisko wszystkich czytelników",
    wszystkie(
        zapytanie(2, kolumn=2, nazwy_kolumn=["imie", "nazwisko"], min_wierszy=10),
        zapytanie_jak_wzor(2, "SELECT imie, nazwisko FROM czytelnicy", przed=NOWE),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: tytuły utworów Fredry (Zemsta, Pan Jowialski)",
    wszystkie(
        zapytanie(
            3,
            wierszy=2,
            kolumn=1,
            nazwy_kolumn=["tytul"],
            warunek_wierszy=lambda w: {str(r[0]) for r in w} == {"Zemsta", "Pan Jowialski"},
        ),
        zapytanie_jak_wzor(3, "SELECT tytul FROM ksiazki WHERE id_autor = 7", przed=NOWE),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: nazwisko autora i liczba tytułów (Brzechwa 2, Chmielewska 2, Fredro 2, Gombrowicz 3, Kasprowicz 2, Kruczkowski 2, Sienkiewicz 3, Tuwim 3, Witkiewicz 2)",
    wszystkie(
        zapytanie(
            4,
            wierszy=9,
            kolumn=2,
            zawiera_wiersz=[
                ("Brzechwa", 2),
                ("Chmielewska", 2),
                ("Fredro", 2),
                ("Gombrowicz", 3),
                ("Kasprowicz", 2),
                ("Kruczkowski", 2),
                ("Sienkiewicz", 3),
                ("Tuwim", 3),
                ("Witkiewicz", 2),
            ],
        ),
        zapytanie_jak_wzor(
            4,
            "SELECT nazwisko, COUNT(tytul) FROM autorzy JOIN ksiazki ON ksiazki.id_autor = autorzy.id GROUP BY nazwisko",
            przed=NOWE,
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

strona = pobierz_php(S)
CZYTELNICY = [f"{imie} {nazwisko}" for imie, nazwisko in sql_wiersze("SELECT imie, nazwisko FROM czytelnicy")]

# Strona z dodatkowymi czytelnikami, więc lista musi pochodzić z bazy
NOWI = ["Ewa Testowa", "Piotr Testowy"]
wykonaj_sql("INSERT INTO czytelnicy VALUES (20, 'Ewa', 'Testowa', ''), (21, 'Piotr', 'Testowy', '')")
s_nowe = pobierz_php(S)
wykonaj_sql("DELETE FROM czytelnicy WHERE id IN (20, 21)")

_id_przed = sql_wiersze("SELECT MAX(id) FROM czytelnicy")[0][0]
s_post = wyslij_formularz(S, ["Ewelina", "Zawadzka", "1987"])
s_post_2 = wyslij_formularz(S, ["Olaf", "Bielski", "2005"])
DODANI = sql_wiersze(f"SELECT imie, nazwisko, kod FROM czytelnicy WHERE id > {int(_id_przed)} ORDER BY id")

b_baner = blok(strona, zawiera_selektor="h2", indeks=0)
b_lewy = blok(strona, zawiera_selektor="form")
b_srodkowy = blok(strona, zawiera_selektor="img")
b_prawy = blok(strona, zawiera_selektor="ul")
b_stopka = blok(strona, zawiera_tekst="Projekt witryny")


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

kryterium("R.2.2", "Tytuł strony: 'Biblioteka publiczna'", html_tytul(strona, "Biblioteka publiczna"))

_ok_b, _pow_b = _rozne_bloki(b_baner, b_lewy, b_srodkowy, b_prawy, b_stopka)
_opis_23 = "Podział na bloki: baner, panele lewy, środkowy, prawy, stopka (znaczniki sekcji)"
if _ok_b:
    recznie("R.2.3", _opis_23)
else:
    kryterium("R.2.3", _opis_23, (False, _pow_b))

kryterium(
    "R.2.4",
    "Nagłówki: baner h2 'Miejska Biblioteka Publiczna w Książkowicach', lewy h2 'Dodaj czytelnika', środkowy h4 'ul. Czytelnicza 25 12-120 Książkowice tel.: 123123123 e-mail: biuro@bib.pl', prawy h3 'Nasi czytelnicy'",
    wszystkie(
        html_tekst(b_baner, "h2", "Miejska Biblioteka Publiczna w Książkowicach"),
        html_tekst(b_lewy, "h2", "Dodaj czytelnika"),
        html_tekst(b_srodkowy, "h4", ["ul. Czytelnicza 25", "12-120 Książkowice", "tel.: 123123123", "e-mail: biuro@bib.pl"]),
        html_tekst(b_prawy, "h3", "Nasi czytelnicy"),
    ),
)

kryterium(
    "R.2.5",
    "Blok lewy: dwa pola tekstowe, jedno pole numeryczne i przycisk",
    wszystkie(
        html_element(b_lewy, "input[type='text']", dokladnie=2),
        html_element(b_lewy, "input[type='number']", dokladnie=1),
        html_element(b_lewy, "input[type='submit'], input[type='button'], button", min_ile=1),
    ),
)

kryterium(
    "R.2.6",
    "Blok środkowy: obraz biblioteka.png z alt 'biblioteka'",
    wszystkie(html_atrybut(b_srodkowy, "img", "src", "biblioteka.png"), html_atrybut(b_srodkowy, "img", "alt", "biblioteka")),
)

kryterium(
    "R.2.7",
    "Blok prawy: lista punktowana z imionami i nazwiskami czytelników (ul, li)",
    html_wartosci(b_prawy, "ul li", CZYTELNICY, kolejnosc=False),
)

kryterium("R.2.8", "Stopka: akapit 'Projekt witryny:' + numer PESEL", html_podpis(b_stopka, "p", "Projekt witryny:"))

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium("R.3.2", "Dane z formularza przesyłane metodą POST", html_formularz(b_lewy, metoda="post"))

kryterium(
    "R.3.3",
    "Przycisk formularza jest typu submit",
    html_element(b_lewy, "input[type='submit'], button[type='submit'], button:not([type])", min_ile=1),
)

kryterium(
    "R.3.4",
    "Napis biuro@bib.pl jest odsyłaczem pocztowym",
    html_tekst(b_srodkowy, "a[href='mailto:biuro@bib.pl']", "biuro@bib.pl"),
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
    "Tło: baner i stopka #D47958, panel lewy i prawy #AA593B, panel środkowy #E5998B",
    wszystkie(
        css_dla(CSS, b_baner, "background-color", "#D47958"),
        css_dla(CSS, b_stopka, "background-color", "#D47958"),
        css_dla(CSS, b_lewy, "background-color", "#AA593B"),
        css_dla(CSS, b_prawy, "background-color", "#AA593B"),
        css_dla(CSS, b_srodkowy, "background-color", "#E5998B"),
    ),
)

kryterium(
    "R.4.2",
    "Wysokość: baner i stopka 50px, panele lewy, środkowy i prawy 450px",
    wszystkie(
        css_dla(CSS, b_baner, "height", "50px"),
        css_dla(CSS, b_stopka, "height", "50px"),
        *[css_dla(CSS, b, "height", "450px") for b in (b_lewy, b_srodkowy, b_prawy)],
    ),
)

kryterium(
    "R.4.3",
    "Szerokość: panel środkowy i prawy 30%, lewy 40%",
    wszystkie(
        css_dla(CSS, b_lewy, "width", "40%", akceptuj_flex_grid=True),
        css_dla(CSS, b_srodkowy, "width", "30%", akceptuj_flex_grid=True),
        css_dla(CSS, b_prawy, "width", "30%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.4",
    "Wyrównanie tekstu: nagłówki h2, h3 do środka, stopka do prawej",
    wszystkie(
        *[css_dla(CSS, b, "text-align", "center", selektor_html="h2") for b in (b_baner, b_lewy)],
        css_dla(CSS, b_prawy, "text-align", "center", selektor_html="h3"),
        css_dla(CSS, b_stopka, "text-align", "right"),
    ),
)

kryterium(
    "R.4.5",
    "Margines zewnętrzny górny: obraz 100px, nagłówek h4 200px",
    wszystkie(
        css_dla(CSS, b_srodkowy, "margin-top", "100px", selektor_html="img"),
        css_dla(CSS, b_srodkowy, "margin-top", "200px", selektor_html="h4"),
    ),
)

kryterium(
    "R.4.6",
    "Margines zewnętrzny lewy: nagłówek h4 i lista punktowana 100px, formularz 120px",
    wszystkie(
        css_dla(CSS, b_srodkowy, "margin-left", "100px", selektor_html="h4"),
        css_dla(CSS, b_prawy, "margin-left", "100px", selektor_html="ul"),
        css_dla(CSS, b_lewy, "margin-left", "120px", selektor_html="form"),
    ),
)

kryterium("R.4.7", "Styl punktora listy punktowanej: okrąg (circle)", css_dla(CSS, b_prawy, "list-style-type", "circle", selektor_html="ul"))

kryterium("R.4.8", "Oblewanie obrazu tekstem z prawej strony (float: left)", css_dla(CSS, b_srodkowy, "float", "left", selektor_html="img"))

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


def _napis(imie, nazwisko):
    return re.compile(rf"Czytelnik\W*({imie}\W+)?{nazwisko}\W+({imie}\W+)?zosta[łl]a? dodan[ya] do bazy danych", re.I)


kryterium(
    "R.5.4",
    "Skrypt 1: wyświetla napis 'Czytelnik: <nazwisko> został dodany do bazy danych'",
    wszystkie(
        kod_php(S, r"\$_POST\s*\["),
        html_tekst(s_post, None, _napis("Ewelina", "Zawadzka")),
        html_tekst(s_post_2, None, _napis("Olaf", "Bielski")),
        nie_(html_tekst(strona, None, "dodany do bazy danych"), "napis jest wyświetlany także bez wysłania formularza"),
    ),
)


def _dodane_rekordy():
    rekordy = [tuple(str(w) for w in r) for r in DODANI]
    oczekiwane = [("Ewelina", "Zawadzka", "ew87za"), ("Olaf", "Bielski", "ol05bi")]
    return rekordy == oczekiwane, f"po wysłaniu formularza dodano rekordy {rekordy}, oczekiwano {oczekiwane}"


kryterium(
    "R.5.5",
    "Skrypt 1: kod czytelnika (2 litery imienia, 2 ostatnie cyfry roku, 2 litery nazwiska, małe litery) – ew87za, ol05bi; rekord dodany do bazy",
    _dodane_rekordy(),
)

kryterium(
    "R.5.6",
    "Skrypt 2: wyświetla imiona i nazwiska wszystkich czytelników (zapytanie 2)",
    html_wartosci(blok(s_nowe, zawiera_selektor="ul"), "li", [*CZYTELNICY, *NOWI], kolejnosc=False),
)

kryterium("R.5.7", "Skrypt 2: imiona i nazwiska czytelników w liście punktowanej", html_element(b_prawy, "ul > li", min_ile=10))

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
