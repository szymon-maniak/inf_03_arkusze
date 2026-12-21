"""Sprawdzarka e14-2019-01-10."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-01-10", baza="baza", import_sql="baza2.sql", uzytkownicy=["JanKowalski"])

S = "index.php"
CSS = "styl4.css"

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel do bazy baza udokumentowany zrzutem import.png (cały ekran z paskiem zadań)")

kryterium("R.1.2", "Plik kwerendy.txt z zapytaniami SQL (4 zapytania)", kwerendy_istnieja(4))

kryterium(
    "R.1.3",
    "Zapytanie 1: id, gatunek, wystepowanie dla zwierząt wszystkożernych (2 rekordy o id 3 i 5)",
    zapytanie(
        1,
        wierszy=2,
        kolumn=3,
        nazwy_kolumn=["id", "gatunek", "wystepowanie"],
        warunek_wierszy=lambda w: {int(r[0]) for r in w} == {3, 5},
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: gatunek i rodzaj odżywiania (relacja) – 9 rekordów",
    zapytanie(
        2,
        wierszy=9,
        kolumn=2,
        nazwy_kolumn=["gatunek", "rodzaj"],
        zawiera_wiersz=[("Sum pospolity", "drapieznik"), ("Wrona siwa", "wszystkozerny")],
    ),
)

kryterium("R.1.5", "Zapytanie 3: liczba drapieżników (wartość 5)", zapytanie(3, wartosc=5))

kryterium(
    "R.1.6",
    "Zapytanie 4: utworzenie użytkownika JanKowalski z hasłem J4nKow",
    wszystkie(zapytanie(4, sql_zawiera=[r"CREATE\s+USER", r"JanKowalski", r"J4nKow"]), sql_uzytkownik("JanKowalski")),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

strona = pobierz_php(S)
s1 = wyslij_formularz(S, ["1"])
s4 = wyslij_formularz(S, ["4"])

b_baner = blok(strona, zawiera_selektor="h2")
b_form = blok(strona, zawiera_selektor="select")
b_lewy = blok(strona, zawiera_selektor="ul")
b_prawy = blok(strona, zawiera_selektor="img[src='drapieznik.jpg']")
b_stopka = blok(strona, zawiera_tekst="Poczytaj o zwierzętach")


def _srodkowy(s, lewy, prawy):
    if lewy.tag is None:
        return ElementRef(lewy.strona, None, "blok główny środkowy")
    nast = lewy.tag.find_next_sibling()
    if nast is None or (prawy.tag is not None and nast is prawy.tag):
        return ElementRef(lewy.strona, None, "blok główny środkowy (brak między lewym a prawym)")
    return ElementRef(lewy.strona, nast, "blok główny środkowy")


b_srodkowy = _srodkowy(strona, b_lewy, b_prawy)


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 6 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Witryna w pliku index.php z kodowaniem polskich znaków",
    wszystkie(plik_istnieje(S), html5(strona, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False)),
)

kryterium("R.2.2", "Tytuł strony: 'Odżywianie zwierząt'", html_tytul(strona, "Odżywianie zwierząt"))

_ok_b, _pow_b = _rozne_bloki(b_baner, b_form, b_lewy, b_srodkowy, b_prawy, b_stopka)
_opis_23 = "Podział na bloki: baner, formularz, trzy bloki główne (lewy, środkowy, prawy), stopka (znaczniki sekcji)"
if _ok_b:
    recznie("R.2.3", _opis_23)
else:
    kryterium("R.2.3", _opis_23, (False, _pow_b))

kryterium(
    "R.2.4",
    "Baner: h2 'DRAPIEŻNIKI I INNE'; formularz: h3 'Wybierz styl życia:'; blok główny lewy: h3 'Lista zwierząt'",
    wszystkie(
        html_tekst(b_baner, "h2", "DRAPIEŻNIKI I INNE"),
        html_tekst(b_form, "h3", "Wybierz styl życia:"),
        html_tekst(b_lewy, "h3", "Lista zwierząt"),
    ),
)

kryterium("R.2.5", "Blok główny lewy: lista punktowana (ul, li)", html_element(b_lewy, "ul li", min_ile=1))


def _przycisk():
    if b_form.tag is None:
        return False, "nie znaleziono bloku formularza"
    for el in b_form.tag.select("button, input[type='submit'], input[type='button']"):
        et = el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(et) == normalizuj_tekst("Zobacz"):
            return True, ""
    return False, "brak przycisku 'Zobacz'"


kryterium(
    "R.2.6",
    "Blok formularza: formularz z listą rozwijalną (jednokrotnego wyboru) i przyciskiem 'Zobacz'",
    wszystkie(html_element(b_form, "form select:not([multiple])", dokladnie=1), _przycisk()),
)

kryterium(
    "R.2.7",
    "Blok główny prawy: obraz drapieznik.jpg z alt 'Wilki'",
    wszystkie(html_atrybut(b_prawy, "img", "src", "drapieznik.jpg"), html_atrybut(b_prawy, "img", "alt", "Wilki")),
)

kryterium("R.2.8", "Stopka: 'autor strony:' + numer PESEL", html_tekst(b_stopka, None, "autor strony:"))

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium("R.3.2", "Dane z formularza przesyłane metodą POST", html_formularz(b_form, metoda="post"))

kryterium(
    "R.3.3",
    "Lista zawiera: Drapieżniki, Roślinożerne, Padlinożerne, Wszystkożerne; przycisk typu submit",
    wszystkie(
        html_element(b_form, "select option", dokladnie=4),
        html_tekst(b_form, "select option", ["Drapieżniki", "Roślinożerne", "Padlinożerne", "Wszystkożerne"]),
        html_element(b_form, "input[type='submit'], button[type='submit'], button:not([type])", min_ile=1),
    ),
)

kryterium(
    "R.3.4",
    "Stopka: odnośnik 'Poczytaj o zwierzętach na Wikipedii' do pl.wikipedia.org",
    html_tekst(b_stopka, "a[href*='pl.wikipedia.org']", "Poczytaj o zwierzętach na Wikipedii"),
)

kryterium("R.3.5", "Odnośnik otwierany w osobnym oknie (target=_blank)", html_atrybut(b_stopka, "a[href*='pl.wikipedia.org']", "target", "_blank"))

kryterium(
    "R.3.6",
    "Połączenie z arkuszem styl4.css, formatowanie jedynie z CSS",
    html_arkusz_css(strona, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

GLOWNE = (b_lewy, b_srodkowy, b_prawy)

kryterium("R.4.1", "Domyślny (*) krój czcionki Helvetica", css(CSS, "*", "font-family", "Helvetica"))

kryterium(
    "R.4.2",
    "Tło: baner i stopka DarkCyan, formularz LightSeaGreen, trzy bloki główne Teal",
    wszystkie(
        css_dla(CSS, b_baner, "background-color", "darkcyan"),
        css_dla(CSS, b_stopka, "background-color", "darkcyan"),
        css_dla(CSS, b_form, "background-color", "lightseagreen"),
        *[css_dla(CSS, b, "background-color", "teal") for b in GLOWNE],
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki: baner, blok główny lewy i środkowy, stopka",
    wszystkie(*[css_dla(CSS, b, "color", "white") for b in (b_baner, b_lewy, b_srodkowy, b_stopka)]),
)

kryterium("R.4.4", "Wysokość trzech bloków głównych 350px", wszystkie(*[css_dla(CSS, b, "height", "350px") for b in GLOWNE]))

kryterium(
    "R.4.5",
    "Szerokość: blok główny lewy i środkowy 25%, prawy 50%",
    wszystkie(
        css_dla(CSS, b_lewy, "width", "25%", akceptuj_flex_grid=True),
        css_dla(CSS, b_srodkowy, "width", "25%", akceptuj_flex_grid=True),
        css_dla(CSS, b_prawy, "width", "50%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka: baner, formularz, blok główny lewy i środkowy",
    wszystkie(*[css_dla(CSS, b, "text-align", "center") for b in (b_baner, b_form, b_lewy, b_srodkowy)]),
)

kryterium(
    "R.4.7",
    "Padding: baner 20px, formularz 60px, stopka 40px",
    wszystkie(
        css_dla(CSS, b_baner, "padding", "20px"),
        css_dla(CSS, b_form, "padding", "60px"),
        css_dla(CSS, b_stopka, "padding", "40px"),
    ),
)

kryterium(
    "R.4.8",
    "Lista punktowana: obramowanie 4px linią kropkowaną rgb(127, 255, 212)",
    css_dla(CSS, b_lewy, "border", "4px dotted rgb(127, 255, 212)", selektor_html="ul"),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt PHP działa bez błędów PHP (także po wysłaniu formularza)",
    wszystkie(plik_istnieje(S), php_ok(strona), php_ok(s1), php_ok(s4), kod_php(S, r";")),
)

kryterium("R.5.2", "Połączenie z serwerem bazy danych i wybór bazy baza", php_polaczenie(S, "baza"))

kryterium("R.5.3", "Zamknięcie połączenia z bazą po wykonaniu operacji", php_zamkniecie(S))

kryterium(
    "R.5.4",
    "Skrypt 1: wysyła do bazy zapytanie 2 (zwierzęta z rodzajem odżywiania – relacja)",
    kod_php(S, r"SELECT\s+.+\s+FROM\s+`?zwierzeta`?\s+(JOIN\s+`?odzywianie`?|,\s*`?odzywianie`?)"),
)

_RODZAJE = [
    ("Sum pospolity", "drapieznik"),
    ("Jesiotr zachodni", "drapieznik"),
    ("Wrona siwa", "wszystkozerny"),
    ("Puszczyk zwyczajny", "drapieznik"),
    ("Sroka zwyczajna", "wszystkozerny"),
    ("Wilk szary", "drapieznik"),
    ("Hiena brunatna", "padlinozerny"),
    ("Sarna europejska", "roslinozerny"),
    ("Dingo australijski", "drapieznik"),
]

kryterium(
    "R.5.5",
    "Skrypt 1: w elementach listy punktowanej rekordy '<gatunek> -> <rodzaj odżywiania>' (dane z bazy)",
    wszystkie(
        html_element(b_lewy, "ul li", dokladnie=9),
        *[html_tekst(b_lewy, "ul li", f"{g} -> {r}", dokladnie=True) for g, r in _RODZAJE],
    ),
)

kryterium(
    "R.5.6",
    "Skrypt 2: zmodyfikowane zapytanie 1 – warunek zgodny z wyborem w liście (1 – drapieżniki, 4 – wszystkożerne)",
    wszystkie(
        kod_php(S, r"\$_POST\s*\["),
        kod_php(S, r"SELECT\s+.+\s+FROM\s+`?zwierzeta`?\s+WHERE\s+.*odzywianie_id"),
        html_tekst(s1, None, ["1. Sum pospolity, Eurazja", "9. Dingo australijski, Australia"]),
        nie_(html_tekst(s1, None, "3. Wrona siwa"), "dla wyboru 1 (drapieżniki) wyświetlono wszystkożerne zwierzęta"),
        html_tekst(s4, None, ["3. Wrona siwa, Europa", "5. Sroka zwyczajna, Eurazja"]),
        nie_(html_tekst(s4, None, "1. Sum pospolity, Eurazja"), "dla wyboru 4 (wszystkożerne) wyświetlono drapieżniki"),
    ),
)

kryterium(
    "R.5.7",
    "Skrypt 2: nagłówek h3 zależny od wyboru (1 – Drapieżniki, 4 – Wszystkożerne)",
    wszystkie(
        html_tekst(s1, "h3", "Drapieżniki", dokladnie=True),
        html_tekst(s4, "h3", "Wszystkożerne", dokladnie=True),
        nie_(html_tekst(strona, "h3", "Drapieżniki", dokladnie=True), "nagłówek 'Drapieżniki' wyświetlany także bez wyboru z listy"),
    ),
)


def _osobne_wiersze(s, fragment):
    wezel = s.soup.find(string=re.compile(re.escape(fragment)))
    if wezel is None:
        return False, f"nie znaleziono tekstu {fragment!r}"
    rodzic = wezel.parent
    if rodzic.name in ("p", "li", "div", "tr", "td") and not rodzic.find("br"):
        return True, ""
    if rodzic.find("br") or wezel.find_next_sibling("br") is not None or wezel.find_previous_sibling("br") is not None:
        return True, ""
    return False, "rekordy nie są wypisane w osobnych wierszach (brak <br>, <p>, <li>...)"


kryterium(
    "R.5.8",
    "Skrypt 2: rekordy w kolejnych wierszach w formacie '<id>. <gatunek>, <występowanie>' (dane z bazy)",
    wszystkie(
        html_tekst(blok(s1, zawiera_tekst="1. Sum pospolity, Eurazja"), None, ["1. Sum pospolity, Eurazja", "2. Jesiotr zachodni, Europa", "4. Puszczyk zwyczajny, Eurazja", "6. Wilk szary, Europa, Ameryka"]),
        _osobne_wiersze(s1, "1. Sum pospolity, Eurazja"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
