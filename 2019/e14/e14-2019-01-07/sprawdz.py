"""Sprawdzarka e14-2019-01-07."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-01-07", baza="sklep", import_sql="baza.sql", bez_komentarzy=True)

S = "sklep.php"
CSS = "styl1.css"

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

# Dodatkowe podzespoły (id, typ, producent, nazwa, opis, dostępność, cena): w danych z arkusza procesory
# to cztery pierwsze rekordy, a dostępne podzespoły kosztują do 380 albo od 535 zł
NOWE = """INSERT INTO podzespoly VALUES
    (20, 1, 9, 'CPU Test', 'Procesor testowy', 1, 400), (21, 2, 1, 'RAM Test', 'RAM testowy', 1, 450),
    (22, 6, 2, 'HDD Test', 'Dysk testowy', 0, 100), (23, 5, 9, 'GPU Test', 'Karta testowa', 1, 399)"""

recznie("R.1.1", "Import tabel do bazy sklep udokumentowany zrzutem import.png (cały ekran z paskiem zadań)")

kryterium("R.1.2", "Plik kwerendy.txt z zapytaniami SQL (4 zapytania)", kwerendy_istnieja(4))

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa, opis, cena procesorów (4 rekordy: Core i5-7640X, Core i3-6300, Core i7-6700K, X6 FX-6350)",
    wszystkie(
        zapytanie(
            1,
            wierszy=4,
            kolumn=3,
            nazwy_kolumn=["nazwa", "opis", "cena"],
            warunek_wierszy=lambda w: {str(r[0]) for r in w} == {"Core i5-7640X", "Core i3-6300", "Core i7-6700K", "X6 FX-6350"},
        ),
        zapytanie_jak_wzor(1, "SELECT nazwa, opis, cena FROM podzespoly WHERE typy_id = 1", przed=NOWE),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: id i nazwa dostępnych podzespołów o cenie poniżej 400 (id 4, 11, 12)",
    wszystkie(
        zapytanie(
            2,
            wierszy=3,
            kolumn=2,
            nazwy_kolumn=["id", "nazwa"],
            warunek_wierszy=lambda w: {int(r[0]) for r in w} == {4, 11, 12},
        ),
        zapytanie_jak_wzor(2, "SELECT id, nazwa FROM podzespoly WHERE dostepnosc = 1 AND cena < 400", przed=NOWE),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa i kategoria (relacja) dla procesorów (4 rekordy kategorii Procesor)",
    wszystkie(
        zapytanie(
            3,
            wierszy=4,
            kolumn=2,
            nazwy_kolumn=["nazwa", "kategoria"],
            warunek_wierszy=lambda w: all(str(r[1]) == "Procesor" for r in w),
        ),
        zapytanie_jak_wzor(
            3,
            "SELECT nazwa, kategoria FROM podzespoly JOIN typy ON podzespoly.typy_id = typy.id WHERE typy_id = 1",
            przed=NOWE,
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie do tabeli typy kolumny opis typu TEXT",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"ALTER\s+TABLE\s+`?typy`?", r"\bopis\b"]),
        sql_sprawdz(
            "SELECT DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'typy' AND COLUMN_NAME = 'opis'",
            wierszy=1,
            wartosc="text",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

strona = pobierz_php(S)
s_post = wyslij_formularz(S, ["1"])
s_post2 = wyslij_formularz(S, ["2"])

b_logo = blok(strona, zawiera_selektor="img")
b_lista = blok(strona, zawiera_selektor="ul")
b_form = blok(strona, zawiera_selektor="form")
b_glowny = blok(strona, zawiera_selektor="h1")
b_stopka = blok(strona, zawiera_tekst="Stronę wykonał")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 5 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Obraz komputer.png: wysokość 270px, szerokość 330px (±5px), zachowana przezroczystość",
    obraz("komputer.png", szerokosc=330, wysokosc=270, tolerancja_szer=5, przezroczyste=True, format="PNG"),
)

kryterium(
    "R.2.2",
    "Witryna w pliku sklep.php z kodowaniem polskich znaków",
    wszystkie(plik_istnieje(S), html5(strona, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False)),
)

kryterium("R.2.3", "Tytuł strony: 'Hurtownia'", html_tytul(strona, "Hurtownia"))

_ok_b, _pow_b = _rozne_bloki(b_logo, b_lista, b_form, b_glowny, b_stopka)
_opis_24 = "Podział na bloki: logo, lista, formularz, blok główny, stopka (znaczniki sekcji)"
if _ok_b:
    recznie("R.2.4", _opis_24)
else:
    kryterium("R.2.4", _opis_24, (False, _pow_b))

kryterium(
    "R.2.5",
    "Blok formularza: h2 'Hurtownia Komputerowa'; blok główny: h1 'Podzespoły we wskazanej kategorii'; stopka: h3 'Hurtownia działa od poniedziałku do soboty w godzinach 700-1600' i paragraf z PESEL",
    wszystkie(
        html_tekst(b_form, "h2", "Hurtownia Komputerowa"),
        html_tekst(b_glowny, "h1", "Podzespoły we wskazanej kategorii"),
        html_tekst(b_stopka, "h3", "Hurtownia działa od poniedziałku do soboty w godzinach"),
        html_tekst(b_stopka, "h3", re.compile(r"godzinach\W*7\W*00\W*16\W*00")),
        html_podpis(b_stopka, "p", "Stronę wykonał:"),
    ),
)

kryterium(
    "R.2.6",
    "Godziny zapisane z indeksem górnym <sup> (7<sup>00</sup>-16<sup>00</sup>)",
    html_tekst(b_stopka, "h3 sup", "00", dokladnie=True, wszystkie=True),
)

kryterium(
    "R.2.7",
    "Blok logo: obraz komputer.png (lub przeskalowany zad1.png) z alt 'hurtownia komputerowa'",
    wszystkie(
        html_atrybut(b_logo, "img", "src", ("komputer.png", "zad1.png")),
        html_atrybut(b_logo, "img", "alt", "hurtownia komputerowa"),
    ),
)


def _lista():
    if b_lista.tag is None:
        return False, "nie znaleziono bloku listy"
    ul = b_lista.tag.find("ul")
    if ul is None:
        return False, "brak listy punktowanej ul"
    elem = ul.find_all("li", recursive=False)
    if len(elem) != 2:
        return False, f"lista punktowana ma {len(elem)} elementów, oczekiwano 2"
    if "sprzet" not in normalizuj_tekst(elem[0].get_text(" ", strip=True)) or "oprogramowanie" not in normalizuj_tekst(elem[1].get_text(" ", strip=True)):
        return False, "elementy listy punktowanej powinny być: 'Sprzęt' i 'Oprogramowanie'"
    ol = elem[0].find("ol")
    if ol is None:
        return False, "element 'Sprzęt' nie zagnieżdża listy numerowanej ol"
    return True, ""


kryterium(
    "R.2.8",
    "Blok listy: lista punktowana 'Sprzęt' (zagnieżdżona lista numerowana z 6 elementami) i 'Oprogramowanie'",
    wszystkie(
        _lista(),
        html_wartosci(b_lista, "ul ol li", ["Procesory", "Pamięci RAM", "Monitory", "Obudowy", "Karty graficzne", "Dyski twarde"]),
    ),
)


def _przycisk_sprawdz():
    if b_form.tag is None:
        return False, "nie znaleziono bloku formularza"
    for el in b_form.tag.select("button, input[type='submit'], input[type='button']"):
        et = el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(et) == normalizuj_tekst("SPRAWDŹ"):
            return True, ""
    return False, "brak przycisku 'SPRAWDŹ'"


kryterium(
    "R.2.9",
    "Blok formularza: formularz z polem wprowadzania danych i przyciskiem SPRAWDŹ",
    wszystkie(html_element(b_form, "form input:not([type='submit']):not([type='button'])", min_ile=1), _przycisk_sprawdz()),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium("R.3.2", "Dane z formularza przesyłane metodą POST", html_formularz(b_form, metoda="post"))

kryterium(
    "R.3.3",
    "Pole do wprowadzania danych typu number oraz przycisk typu submit",
    wszystkie(
        html_element(b_form, "input[type='number']", min_ile=1),
        html_element(b_form, "input[type='submit'], button[type='submit'], button:not([type])", min_ile=1),
    ),
)

kryterium(
    "R.3.4",
    "Odnośnik 'Napisz do nas' prowadzący do mailto:bok@hurtownia.pl",
    html_tekst(b_stopka, "a[href='mailto:bok@hurtownia.pl']", "Napisz do nas"),
)

kryterium(
    "R.3.5",
    "Odnośniki 'Intel' -> http://intel.pl oraz 'AMD' -> http://amd.pl",
    wszystkie(
        html_link_zewnetrzny(b_stopka, "intel.pl", "Intel"),
        html_link_zewnetrzny(b_stopka, "amd.pl", "AMD"),
    ),
)

kryterium(
    "R.3.6",
    "Przynajmniej jeden odnośnik (Intel / AMD) otwiera się w nowym oknie (target=_blank)",
    ktorykolwiek(
        html_atrybut(b_stopka, "a[href*='intel.pl']", "target", "_blank"),
        html_atrybut(b_stopka, "a[href*='amd.pl']", "target", "_blank"),
    ),
)

kryterium(
    "R.3.7",
    "Połączenie z arkuszem styl1.css, formatowanie jedynie z CSS",
    html_arkusz_css(strona, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

_ZIELONE = ("green", "darkgreen", "lime", "limegreen", "forestgreen", "seagreen", "mediumseagreen", "lightgreen", "darkolivegreen", "olive", "olivedrab", "springgreen", "lawngreen", "chartreuse", "yellowgreen", "darkseagreen", "palegreen", "mediumspringgreen", "greenyellow")
_POM = ("orange", "darkorange", "orangered", "coral", "tomato", "#FFA500", "#FF8C00", "#FF7F00", "#FF6600", "#FF9900")

kryterium("R.4.1", "Domyślny (*) krój czcionki Verdana", css(CSS, "*", "font-family", "Verdana"))

kryterium(
    "R.4.2",
    "Tło: trzy bloki górne #FF9F79, blok główny #80CDAC, stopka #188256",
    wszystkie(
        *[css_dla(CSS, b, "background-color", "#FF9F79") for b in (b_logo, b_lista, b_form)],
        css_dla(CSS, b_glowny, "background-color", "#80CDAC"),
        css_dla(CSS, b_stopka, "background-color", "#188256"),
    ),
)

kryterium(
    "R.4.3",
    "Zielony kolor czcionki: blok listy i formularza",
    wszystkie(css_dla(CSS, b_lista, "color", _ZIELONE), css_dla(CSS, b_form, "color", _ZIELONE)),
)

kryterium(
    "R.4.4",
    "Wysokość: trzy górne bloki 270px, główny 400px, stopka 150px",
    wszystkie(
        *[css_dla(CSS, b, "height", "270px") for b in (b_logo, b_lista, b_form)],
        css_dla(CSS, b_glowny, "height", "400px"),
        css_dla(CSS, b_stopka, "height", "150px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: logo 30%, lista i formularz 35%",
    wszystkie(
        css_dla(CSS, b_logo, "width", "30%", akceptuj_flex_grid=True),
        css_dla(CSS, b_lista, "width", "35%", akceptuj_flex_grid=True),
        css_dla(CSS, b_form, "width", "35%", akceptuj_flex_grid=True),
    ),
)

kryterium("R.4.6", "Wyrównanie tekstu do środka dla bloku głównego", css_dla(CSS, b_glowny, "text-align", "center"))

kryterium(
    "R.4.7",
    "Padding: blok główny 30px, stopka 10px",
    wszystkie(css_dla(CSS, b_glowny, "padding", "30px"), css_dla(CSS, b_stopka, "padding", "10px")),
)

_A = ("a", "a:link")


def _styl_a():
    cechy = {
        "tło zielone": css(CSS, _A, "background-color", _ZIELONE)[0],
        "margin 10px": css(CSS, _A, "margin", "10px")[0],
        "padding 10px": css(CSS, _A, "padding", "10px")[0],
        "border-width 2px": ktorykolwiek(css(CSS, _A, "border", "2px"), css(CSS, _A, "border-width", "2px"))[0],
        "border-style solid": ktorykolwiek(css(CSS, _A, "border", "solid"), css(CSS, _A, "border-style", "solid"))[0],
        "border-color pomarańczowy": ktorykolwiek(css(CSS, _A, "border", _POM), css(CSS, _A, "border-color", _POM))[0],
    }
    ile = sum(cechy.values())
    if ile < 4:
        return False, f"w selektorze a / a:link spełniono {ile} z 6 cech (wymagane 4): brak {', '.join(k for k, v in cechy.items() if not v)}"
    return True, ""


kryterium(
    "R.4.8",
    "Odnośnik (a / a:link): zielone tło, margin 10px, padding 10px, obramowanie 2px ciągłe pomarańczowe (min. 4 z 6 cech)",
    _styl_a(),
)

kryterium(
    "R.4.9",
    "Kolor tła odnośnika odwiedzonego (a:visited lub a:active) violet",
    css(CSS, ("a:visited", "a:active"), "background-color", "violet"),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt PHP w pliku sklep.php działa bez błędów PHP (także po wysłaniu formularza)",
    wszystkie(plik_istnieje(S), php_ok(strona), php_ok(s_post), php_ok(s_post2), kod_php(S, r";")),
)

kryterium("R.5.2", "Połączenie z serwerem bazy danych i wybór bazy sklep", php_polaczenie(S, "sklep"))

kryterium("R.5.3", "Zamknięcie połączenia z bazą po wykonaniu operacji", php_zamkniecie(S))

kryterium("R.5.4", "Skrypt pobiera dane z formularza za pomocą tablicy $_POST", kod_php(S, r"\$_POST\s*\["))

kryterium(
    "R.5.5",
    "Po wczytaniu strony komunikat 'Wybierz poprawną kategorię sprzętu'",
    html_tekst(strona, None, "Wybierz poprawną kategorię sprzętu"),
)

kryterium(
    "R.5.6",
    "Wyświetlanie rekordów zaimplementowano w oparciu o pętlę",
    kod_php(S, r"\b(while|for|foreach)\b\s*\("),
)

# Każdy typ podzespołu na danych z dodatkowymi rekordami, więc wyniki muszą pochodzić z bazy
wykonaj_sql(NOWE)
PODZESPOLY = sql_wiersze("SELECT typy_id, nazwa, opis, cena FROM podzespoly")
S_TYPY = {typ: wyslij_formularz(S, [str(typ)]) for typ in (1, 2, 5, 6)}
wykonaj_sql("DELETE FROM podzespoly WHERE id >= 20")


def _podzespoly_typu(typ):
    """Czy dla wpisanego typu są wszystkie jego podzespoły, każdy w osobnym akapicie, i żadnych innych?"""
    b = blok(S_TYPY[typ], zawiera_selektor="h1")
    ok, powod = html_wartosci(
        b, "p", [f"{nazwa} {opis} CENA: {cena:g}" for t, nazwa, opis, cena in PODZESPOLY if t == typ],
        dokladnie=False, tylko_te=False, kolejnosc=False,
    )
    if not ok:
        return False, f"kategoria {typ}: {powod}"
    inne = [opis for t, _, opis, _ in PODZESPOLY if t != typ and html_tekst(b, None, opis)[0]]
    return not inne, f"dla kategorii {typ} wyświetlono podzespół innego typu: {inne[0] if inne else ''}"


kryterium(
    "R.5.7",
    "Rekordy zgodne z wartością pola (1 – procesory, 2 – RAM itd.) w formacie '<nazwa> <opis> CENA: <cena>', każdy w osobnym akapicie",
    wszystkie(
        (bool(PODZESPOLY), "brak danych w tabeli podzespoly"),
        *[_podzespoly_typu(typ) for typ in S_TYPY],
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
