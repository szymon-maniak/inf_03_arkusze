"""Sprawdzarka e14-2019-01-10."""

import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-01-10", baza="baza", import_sql="baza2.sql", uzytkownicy=["JanKowalski"], bez_komentarzy=True)

S = "index.php"
CSS = "styl4.css"

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

# Dodatkowe zwierzęta: na danych z arkusza np. id < 6 zamiast Odzywianie_id = 1 daje ten sam wynik
NOWE = """INSERT INTO zwierzeta VALUES
    (20, 5, 4, 'Dzik testowy', 'Polska', 0, ''), (21, 1, 1, 'Szczupak testowy', 'Azja', 0, ''),
    (22, 4, 3, 'Kondor testowy', 'Ameryka', 1, ''), (23, 5, 2, 'Bizon testowy', 'Kanada', 1, ''),
    (24, 5, 1, 'Lew testowy', 'Afryka', 1, '')"""

recznie("R.1.1", "Import tabel do bazy baza udokumentowany zrzutem import.png (cały ekran z paskiem zadań)")

kryterium("R.1.2", "Plik kwerendy.txt z zapytaniami SQL (4 zapytania)", kwerendy_istnieja(4))

kryterium(
    "R.1.3",
    "Zapytanie 1: id, gatunek, wystepowanie dla zwierząt wszystkożernych (2 rekordy o id 3 i 5)",
    wszystkie(
        zapytanie(
            1,
            wierszy=2,
            kolumn=3,
            nazwy_kolumn=["id", "gatunek", "wystepowanie"],
            warunek_wierszy=lambda w: {int(r[0]) for r in w} == {3, 5},
        ),
        zapytanie_jak_wzor(1, "SELECT id, gatunek, wystepowanie FROM zwierzeta WHERE Odzywianie_id = 4", przed=NOWE),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: gatunek i rodzaj odżywiania (relacja) – 9 rekordów",
    wszystkie(
        zapytanie(
            2,
            wierszy=9,
            kolumn=2,
            nazwy_kolumn=["gatunek", "rodzaj"],
            zawiera_wiersz=[("Sum pospolity", "drapieznik"), ("Wrona siwa", "wszystkozerny")],
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT gatunek, rodzaj FROM zwierzeta JOIN odzywianie ON zwierzeta.Odzywianie_id = odzywianie.id",
            przed=NOWE,
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: liczba drapieżników (wartość 5)",
    wszystkie(
        zapytanie(3, wartosc=5),
        zapytanie_jak_wzor(3, "SELECT COUNT(*) FROM zwierzeta WHERE Odzywianie_id = 1", przed=NOWE),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: utworzenie użytkownika JanKowalski z hasłem J4nKow",
    wszystkie(zapytanie(4, sql_zawiera=r"CREATE\s+USER"), sql_haslo("JanKowalski", "J4nKow")),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

strona = pobierz_php(S)
RODZAJE = {1: "Drapieżniki", 2: "Roślinożerne", 3: "Padlinożerne", 4: "Wszystkożerne"}

# Strony na danych z dodatkowymi zwierzętami, więc wyniki muszą pochodzić z bazy
wykonaj_sql(NOWE)
ZWIERZETA = sql_wiersze(
    "SELECT zwierzeta.id, gatunek, wystepowanie, Odzywianie_id, rodzaj FROM zwierzeta JOIN odzywianie ON Odzywianie_id = odzywianie.id"
)
s_nowe = pobierz_php(S)
S_RODZAJE = {nr: wyslij_formularz(S, [str(nr)]) for nr in RODZAJE}
wykonaj_sql("DELETE FROM zwierzeta WHERE id >= 20")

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

kryterium("R.2.8", "Stopka: 'autor strony:' + numer PESEL", html_podpis(b_stopka, None, "autor strony:"))

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium("R.3.2", "Dane z formularza przesyłane metodą POST", html_formularz(b_form, metoda="post"))

kryterium(
    "R.3.3",
    "Lista zawiera: Drapieżniki, Roślinożerne, Padlinożerne, Wszystkożerne; przycisk typu submit",
    wszystkie(
        html_wartosci(b_form, "select option", list(RODZAJE.values())),
        html_element(b_form, "input[type='submit'], button[type='submit'], button:not([type])", min_ile=1),
    ),
)

kryterium(
    "R.3.4",
    "Stopka: odnośnik 'Poczytaj o zwierzętach na Wikipedii' do pl.wikipedia.org",
    html_link_zewnetrzny(b_stopka, "pl.wikipedia.org", "Poczytaj o zwierzętach na Wikipedii"),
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
    wszystkie(plik_istnieje(S), php_ok(strona), *[php_ok(s) for s in S_RODZAJE.values()], kod_php(S, r";")),
)

kryterium("R.5.2", "Połączenie z serwerem bazy danych i wybór bazy baza", php_polaczenie(S, "baza"))

kryterium("R.5.3", "Zamknięcie połączenia z bazą po wykonaniu operacji", php_zamkniecie(S))

b_lewy_nowe = blok(s_nowe, zawiera_selektor="ul")


def _zapytanie_2():
    """Czy blok lewy pokazuje wszystkie zwierzęta z bazy razem z rodzajem odżywiania?"""
    for _, gatunek, _, _, rodzaj in ZWIERZETA:
        if not html_tekst(b_lewy_nowe, None, re.compile(re.escape(gatunek) + r"\W+" + re.escape(rodzaj), re.I))[0]:
            return False, f"w bloku lewym brak zwierzęcia {gatunek} z rodzajem odżywiania {rodzaj}"
    return bool(ZWIERZETA), "brak danych w tabeli zwierzeta"


kryterium("R.5.4", "Skrypt 1: wysyła do bazy zapytanie 2 (zwierzęta z rodzajem odżywiania – relacja)", _zapytanie_2())

kryterium(
    "R.5.5",
    "Skrypt 1: w elementach listy punktowanej rekordy '<gatunek> -> <rodzaj odżywiania>' (dane z bazy)",
    html_wartosci(b_lewy_nowe, "ul li", [f"{g} -> {rodzaj}" for _, g, _, _, rodzaj in ZWIERZETA], kolejnosc=False),
)


def _wiersze(b):
    """Tekst bloku podzielony tak, jak widać w przeglądarce (nowy wiersz: <br>, akapit, element listy, wiersz tabeli...)."""
    html = re.sub(r"\s+", " ", str(b.tag or ""))
    html = re.sub(r"</?(br|p|li|ol|ul|div|section|article|main|aside|table|tr|h[1-6]|hr)\b[^>]*>", "\n", html, flags=re.I)
    return [normalizuj_tekst(w) for w in BeautifulSoup(html, "html.parser").get_text().split("\n") if w.strip()]


# Wynik skryptu 2: blok główny środkowy po wysłaniu formularza
WYNIK2 = {
    nr: _srodkowy(s, blok(s, zawiera_selektor="ul"), blok(s, zawiera_selektor="img[src='drapieznik.jpg']"))
    for nr, s in S_RODZAJE.items()
}


def _zwierzeta_rodzaju(nr):
    """Czy dla wybranej wartości są wszystkie zwierzęta o tym rodzaju odżywiania i żadnych innych?"""
    for _, gatunek, _, rodzaj, _ in ZWIERZETA:
        jest = html_tekst(WYNIK2[nr], None, gatunek)[0]
        if jest != (rodzaj == nr):
            return False, f"dla wyboru {nr} " + (f"wyświetlono zwierzę innego rodzaju ({gatunek})" if jest else f"brak zwierzęcia {gatunek}")
    return bool(ZWIERZETA), "brak danych w tabeli zwierzeta"


kryterium(
    "R.5.6",
    "Skrypt 2: zmodyfikowane zapytanie 1 – warunek zgodny z wyborem w liście (1 – drapieżniki, 2 – roślinożerne itd.)",
    wszystkie(kod_php(S, r"\$_POST\s*\["), *[_zwierzeta_rodzaju(nr) for nr in RODZAJE]),
)


def _naglowek_rodzaju(nr):
    """Czy z czterech nazw w nagłówkach h3 jest tylko ta właściwa (None = żadna)?"""
    s = S_RODZAJE[nr] if nr else strona
    jest = [nazwa for nazwa in RODZAJE.values() if html_tekst(s, "h3", nazwa, dokladnie=True)[0]]
    oczekiwane = [RODZAJE[nr]] if nr else []
    opis = f"dla wartości {nr}" if nr else "bez wyboru z listy"
    return jest == oczekiwane, f"{opis} nagłówki h3 to {jest}, oczekiwano {oczekiwane}"


kryterium(
    "R.5.7",
    "Skrypt 2: nagłówek h3 zależny od wyboru (1 – Drapieżniki, 2 – Roślinożerne, 3 – Padlinożerne, 4 – Wszystkożerne)",
    wszystkie(*[_naglowek_rodzaju(nr) for nr in (None, *RODZAJE)]),
)


def _w_osobnych_wierszach(b, rekordy):
    wiersze = _wiersze(b)
    brak = [r for r in rekordy if normalizuj_tekst(r) not in wiersze]
    return not brak, f"brak osobnego wiersza {brak[0]!r}" if brak else ""


kryterium(
    "R.5.8",
    "Skrypt 2: rekordy w kolejnych wierszach w formacie '<id>. <gatunek>, <występowanie>' (dane z bazy)",
    wszystkie(*[_w_osobnych_wierszach(WYNIK2[nr], [f"{i}. {g}, {w}" for i, g, w, r, _ in ZWIERZETA if r == nr]) for nr in RODZAJE]),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
