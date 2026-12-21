"""Sprawdzarka e14-2019-01-09."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-01-09", baza="baza", import_sql="baza2.sql", uzytkownicy=["KatarzynaNowak"])

S = "index.php"
CSS = "styl3.css"

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel do bazy baza udokumentowany zrzutem import.png (cały ekran z paskiem zadań)")

kryterium("R.1.2", "Plik kwerendy.txt z zapytaniami SQL (4 zapytania)", kwerendy_istnieja(4))

kryterium(
    "R.1.3",
    "Zapytanie 1: gatunek i wystepowanie ryb (2 rekordy: sum, jesiotr)",
    zapytanie(
        1,
        wierszy=2,
        kolumn=2,
        nazwy_kolumn=["gatunek", "wystepowanie"],
        zawiera_wiersz=[("Sum pospolity", "Eurazja"), ("Jesiotr zachodni", "Europa")],
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: id i gatunek ze zwierzeta oraz nazwa gromady (relacja) – 9 rekordów o id 1-9",
    zapytanie(
        2,
        wierszy=9,
        kolumn=3,
        nazwy_kolumn=["id", "gatunek", "nazwa"],
        warunek_wierszy=lambda w: {int(r[0]) for r in w} == set(range(1, 10)),
    ),
)

kryterium("R.1.5", "Zapytanie 3: liczba rekordów dla ssaków (wartość 4)", zapytanie(3, wartosc=4))

kryterium(
    "R.1.6",
    "Zapytanie 4: utworzenie użytkownika KatarzynaNowak z hasłem K4tNow",
    wszystkie(zapytanie(4, sql_zawiera=[r"CREATE\s+USER", r"KatarzynaNowak", r"K4tNow"]), sql_uzytkownik("KatarzynaNowak")),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

strona = pobierz_php(S)
s1 = wyslij_formularz(S, ["1"])
s5 = wyslij_formularz(S, ["5"])

b_baner = blok(strona, zawiera_selektor="h1")
b_form = blok(strona, zawiera_selektor="form")
b_lewy = blok(strona, zawiera_selektor="img[src='zwierzeta.jpg']")
b_prawy = blok(strona, zawiera_tekst="Wszystkie zwierzęta w bazie")
b_stopka = blok(strona, zawiera_tekst="Poznaj inne strony o zwierzętach")


def _srodkowy():
    if b_lewy.tag is None:
        return ElementRef(b_lewy.strona, None, "blok główny środkowy")
    nast = b_lewy.tag.find_next_sibling()
    if nast is None or (b_prawy.tag is not None and nast is b_prawy.tag):
        return ElementRef(b_lewy.strona, None, "blok główny środkowy (brak między lewym a prawym)")
    return ElementRef(b_lewy.strona, nast, "blok główny środkowy")


b_srodkowy = _srodkowy()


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

kryterium("R.2.2", "Tytuł strony: 'Dane o zwierzętach'", html_tytul(strona, "Dane o zwierzętach"))

_ok_b, _pow_b = _rozne_bloki(b_baner, b_form, b_lewy, b_srodkowy, b_prawy, b_stopka)
_opis_23 = "Podział na bloki: baner, formularz, trzy bloki główne (lewy, środkowy, prawy), stopka (znaczniki sekcji)"
if _ok_b:
    recznie("R.2.3", _opis_23)
else:
    kryterium("R.2.3", _opis_23, (False, _pow_b))

kryterium(
    "R.2.4",
    "Baner: h1 'ATLAS ZWIERZĄT'; blok formularza: h2 'Gromady:'; blok główny prawy: h2 'Wszystkie zwierzęta w bazie'",
    wszystkie(
        html_tekst(b_baner, "h1", "ATLAS ZWIERZĄT"),
        html_tekst(b_form, "h2", "Gromady:"),
        html_tekst(b_prawy, "h2", "Wszystkie zwierzęta w bazie"),
    ),
)

kryterium(
    "R.2.5",
    "Blok formularza: lista numerowana ol/li: Ryby, Płazy, Gady, Ptaki, Ssaki",
    wszystkie(
        html_element(b_form, "ol li", dokladnie=5),
        html_tekst(b_form, "ol li", ["Ryby", "Płazy", "Gady", "Ptaki", "Ssaki"]),
    ),
)


def _przycisk():
    if b_form.tag is None:
        return False, "nie znaleziono bloku formularza"
    for el in b_form.tag.select("button, input[type='submit'], input[type='button']"):
        et = el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(et) == normalizuj_tekst("Wyświetl"):
            return True, ""
    return False, "brak przycisku 'Wyświetl'"


kryterium(
    "R.2.6",
    "Blok formularza: formularz z polem do wprowadzania danych i przyciskiem 'Wyświetl'",
    wszystkie(html_element(b_form, "form input:not([type='submit']):not([type='button'])", min_ile=1), _przycisk()),
)

kryterium(
    "R.2.7",
    "Blok główny lewy: obraz zwierzeta.jpg z alt 'dzikie zwierzęta'",
    wszystkie(
        html_atrybut(b_lewy, "img", "src", "zwierzeta.jpg"),
        html_atrybut(b_lewy, "img", "alt", "dzikie zwierzęta"),
    ),
)

kryterium("R.2.8", "Stopka: 'autor Atlasu zwierząt:' + numer PESEL", html_tekst(b_stopka, None, "autor Atlasu zwierząt:"))

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium("R.3.2", "Dane z formularza przesyłane metodą POST", html_formularz(b_form, metoda="post"))

kryterium(
    "R.3.3",
    "Pole formularza typu number oraz przycisk typu submit",
    wszystkie(
        html_element(b_form, "input[type='number']", min_ile=1),
        html_element(b_form, "input[type='submit'], button[type='submit'], button:not([type])", min_ile=1),
    ),
)

kryterium(
    "R.3.4",
    "Stopka: odnośnik 'Poznaj inne strony o zwierzętach' do atlas-zwierzat.pl",
    html_tekst(b_stopka, "a[href*='atlas-zwierzat.pl']", "Poznaj inne strony o zwierzętach"),
)

kryterium("R.3.5", "Strona otwierana w osobnym oknie (target=_blank)", html_atrybut(b_stopka, "a[href*='atlas-zwierzat.pl']", "target", "_blank"))

kryterium(
    "R.3.6",
    "Połączenie z arkuszem styl3.css, formatowanie jedynie z CSS",
    html_arkusz_css(strona, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

GLOWNE = (b_lewy, b_srodkowy, b_prawy)

kryterium("R.4.1", "Domyślny (*) krój czcionki Garamond", css(CSS, "*", "font-family", "Garamond"))

kryterium(
    "R.4.2",
    "Tło: baner i stopka RosyBrown, formularz DarkSalmon, trzy bloki główne LightSalmon",
    wszystkie(
        css_dla(CSS, b_baner, "background-color", "rosybrown"),
        css_dla(CSS, b_stopka, "background-color", "rosybrown"),
        css_dla(CSS, b_form, "background-color", "darksalmon"),
        *[css_dla(CSS, b, "background-color", "lightsalmon") for b in GLOWNE],
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki: baner i stopka",
    wszystkie(css_dla(CSS, b_baner, "color", "white"), css_dla(CSS, b_stopka, "color", "white")),
)

kryterium("R.4.4", "Wysokość trzech bloków głównych 300px", wszystkie(*[css_dla(CSS, b, "height", "300px") for b in GLOWNE]))

kryterium(
    "R.4.5",
    "Szerokość: blok główny lewy i prawy 30%, środkowy 40%",
    wszystkie(
        css_dla(CSS, b_lewy, "width", "30%", akceptuj_flex_grid=True),
        css_dla(CSS, b_prawy, "width", "30%", akceptuj_flex_grid=True),
        css_dla(CSS, b_srodkowy, "width", "40%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka: baner, formularz, stopka",
    wszystkie(*[css_dla(CSS, b, "text-align", "center") for b in (b_baner, b_form, b_stopka)]),
)

kryterium(
    "R.4.7",
    "Padding: baner 10px, formularz 40px, stopka 30px",
    wszystkie(
        css_dla(CSS, b_baner, "padding", "10px"),
        css_dla(CSS, b_form, "padding", "40px"),
        css_dla(CSS, b_stopka, "padding", "30px"),
    ),
)

kryterium(
    "R.4.8",
    "Lista numerowana: obramowanie 2px ciągłe rgb(205, 92, 92), rozmiar czcionki 150%",
    wszystkie(
        css_dla(CSS, b_form, "border", "2px solid rgb(205, 92, 92)", selektor_html="ol"),
        css_dla(CSS, b_form, "font-size", "150%", selektor_html="ol"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt PHP działa bez błędów PHP (także po wysłaniu formularza)",
    wszystkie(plik_istnieje(S), php_ok(strona), php_ok(s1), php_ok(s5), kod_php(S, r";")),
)

kryterium("R.5.2", "Połączenie z serwerem bazy danych i wybór bazy baza", php_polaczenie(S, "baza"))

kryterium("R.5.3", "Zamknięcie połączenia z bazą po wykonaniu operacji", php_zamkniecie(S))

kryterium(
    "R.5.4",
    "Skrypt 1: zapytanie zależne od wartości pola formularza (1 – ryby, 5 – ssaki)",
    wszystkie(
        kod_php(S, r"\$_POST\s*\["),
        kod_php(S, r"SELECT\s+.+\s+FROM\s+`?zwierzeta`?\s+WHERE\s+.*gromady_id"),
        html_tekst(s1, None, "Sum pospolity, Eurazja"),
        nie_(html_tekst(s1, None, "Wilk szary, Europa"), "dla gromady 1 wyświetlono zwierzęta innej gromady (ssaki)"),
        html_tekst(s5, None, ["Wilk szary, Europa, Ameryka", "Dingo australijski, Australia"]),
        nie_(html_tekst(s5, None, "Sum pospolity, Eurazja"), "dla gromady 5 wyświetlono zwierzęta innej gromady (ryby)"),
    ),
)

kryterium(
    "R.5.5",
    "Skrypt 1: nagłówek h2 zależny od wartości pola (1 – RYBY, 5 – SSAKI)",
    wszystkie(
        html_tekst(s1, "h2", "RYBY", dokladnie=True),
        html_tekst(s5, "h2", "SSAKI", dokladnie=True),
        nie_(html_tekst(strona, "h2", "RYBY", dokladnie=True), "nagłówek RYBY wyświetlany także bez wybrania gromady"),
    ),
)


def _osobne_wiersze(s, fragment):
    wezel = s.soup.find(string=re.compile(re.escape(fragment)))
    if wezel is None:
        return False, f"nie znaleziono tekstu {fragment!r}"
    rodzic = wezel.parent
    if rodzic.name in ("p", "li", "div", "tr", "td", "span") and not rodzic.find("br"):
        return True, ""
    if rodzic.find("br") or wezel.find_next_sibling("br") is not None or wezel.find_previous_sibling("br") is not None:
        return True, ""
    return False, "rekordy nie są wypisane w osobnych wierszach (brak <br>, <p>, <li>...)"


kryterium(
    "R.5.6",
    "Skrypt 1: rekordy w osobnych wierszach w formacie '<gatunek>, <występowanie>' (dane z bazy)",
    wszystkie(
        html_tekst(s1, None, ["Sum pospolity, Eurazja", "Jesiotr zachodni, Europa"]),
        _osobne_wiersze(s1, "Sum pospolity, Eurazja"),
    ),
)

kryterium(
    "R.5.7",
    "Skrypt 2: wysyła do bazy zapytanie 2 (zwierzęta z nazwą gromady – relacja)",
    kod_php(S, r"SELECT\s+.+\s+FROM\s+`?zwierzeta`?\s+(JOIN\s+`?gromady`?|,\s*`?gromady`?)"),
)

kryterium(
    "R.5.8",
    "Skrypt 2: rekordy w osobnych wierszach w formacie '<id>. <gatunek>, <nazwa gromady>' (dane z bazy)",
    wszystkie(
        html_tekst(
            blok(strona, zawiera_tekst="Wszystkie zwierzęta w bazie"),
            None,
            ["1. Sum pospolity, ryby", "2. Jesiotr zachodni, ryby", "3. Wrona siwa, ptaki", "6. Wilk szary, ssaki", "9. Dingo australijski, ssaki"],
        ),
        _osobne_wiersze(strona, "1. Sum pospolity, ryby"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
