"""Sprawdzarka e14-2019-01-08."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-01-08", baza="sklep", import_sql="baza.sql", bez_komentarzy=True)

S = "hurtownia.php"
CSS = "styl2.css"

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

# Dodatkowe podzespoły (id, typ, producent, nazwa, opis, dostępność, cena): w danych z arkusza jest tylko
# jeden produkt firmy ADATA, a jedyny niedostępny procesor to też jedyny niedostępny produkt firm Intel i AMD
NOWE = """INSERT INTO podzespoly VALUES
    (20, 1, 5, 'CPU Test', 'Procesor testowy', 0, 300), (21, 5, 9, 'GPU Test', 'Karta testowa', 1, 210),
    (22, 6, 1, 'HDD Test', 'Dysk testowy', 0, 900), (23, 1, 2, 'X8 Test', 'Procesor probny', 0, 350)"""

recznie("R.1.1", "Import tabel do bazy sklep udokumentowany zrzutem import.png (cały ekran z paskiem zadań)")

kryterium("R.1.2", "Plik kwerendy.txt z zapytaniami SQL (4 zapytania)", kwerendy_istnieja(4))

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa, dostepnosc, cena podzespołów producenta ADATA (1 rekord: AHD650...)",
    wszystkie(
        zapytanie(
            1,
            wierszy=1,
            kolumn=3,
            nazwy_kolumn=["nazwa", "dostepnosc", "cena"],
            warunek_wierszy=lambda w: str(w[0][0]).startswith("AHD650"),
        ),
        zapytanie_jak_wzor(1, "SELECT nazwa, dostepnosc, cena FROM podzespoly WHERE producenci_id = 5", przed=NOWE),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: id i opis niedostępnych podzespołów firmy Intel lub AMD (1 rekord o id 3)",
    wszystkie(
        zapytanie(
            2,
            wierszy=1,
            kolumn=2,
            nazwy_kolumn=["id", "opis"],
            warunek_wierszy=lambda w: int(w[0][0]) == 3,
        ),
        zapytanie_jak_wzor(
            2, "SELECT id, opis FROM podzespoly WHERE dostepnosc = 0 AND producenci_id IN (1, 2)", przed=NOWE
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: opis, cena (podzespoly) i nazwa producenta (relacja) – 12 rekordów",
    wszystkie(
        zapytanie(3, wierszy=12, kolumn=3, nazwy_kolumn=["opis", "cena", "nazwa"]),
        zapytanie_jak_wzor(
            3,
            "SELECT podzespoly.opis, cena, producenci.nazwa FROM podzespoly "
            "JOIN producenci ON podzespoly.producenci_id = producenci.id",
            przed=NOWE,
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie do tabeli producenci kolumny priorytet typu całkowitego",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"ALTER\s+TABLE\s+`?producenci`?", r"\bpriorytet\b"]),
        sql_tabela_istnieje("producenci", kolumny={"priorytet": "int"}),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

strona = pobierz_php(S)
s_post = wyslij_formularz(S, ["1"])
s_post2 = wyslij_formularz(S, ["7"])

b_lista = blok(strona, zawiera_selektor="ol")
b_form = blok(strona, zawiera_selektor="form")
b_logo = blok(strona, zawiera_selektor="img")
b_glowny = blok(strona, zawiera_selektor="h2")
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
    "Obraz sprzet.png: wysokość 300px, szerokość 283px (±5px), zachowana przezroczystość",
    obraz("sprzet.png", szerokosc=283, wysokosc=300, tolerancja_szer=5, przezroczyste=True, format="PNG"),
)

kryterium(
    "R.2.2",
    "Witryna w pliku hurtownia.php z kodowaniem polskich znaków",
    wszystkie(plik_istnieje(S), html5(strona, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False)),
)

kryterium("R.2.3", "Tytuł strony: 'Hurtownia komputerowa'", html_tytul(strona, "Hurtownia komputerowa"))

_ok_b, _pow_b = _rozne_bloki(b_lista, b_form, b_logo, b_glowny, b_stopka)
_opis_24 = "Podział na bloki: lista, formularz, logo, blok główny, stopka (znaczniki sekcji)"
if _ok_b:
    recznie("R.2.4", _opis_24)
else:
    kryterium("R.2.4", _opis_24, (False, _pow_b))

kryterium(
    "R.2.5",
    "Blok formularza: h1 'Dystrybucja sprzętu komputerowego'; blok główny: h2 'Podzespoły wybranego producenta'; stopka: h4 'Zapraszamy od poniedziałku do soboty w godzinach 730-1630' i akapit z PESEL",
    wszystkie(
        html_tekst(b_form, "h1", "Dystrybucja sprzętu komputerowego"),
        html_tekst(b_glowny, "h2", "Podzespoły wybranego producenta"),
        html_tekst(b_stopka, "h4", "Zapraszamy od poniedziałku do soboty w godzinach"),
        html_tekst(b_stopka, "h4", re.compile(r"godzinach\W*7\W*30\W*16\W*30")),
        html_podpis(b_stopka, "p", "Stronę wykonał:"),
    ),
)

kryterium("R.2.6", "Godziny zapisane z indeksem górnym <sup> (7<sup>30</sup>-16<sup>30</sup>)", html_tekst(b_stopka, "h4 sup", "30", dokladnie=True, wszystkie=True))

kryterium(
    "R.2.7",
    "Blok logo: obraz sprzet.png (lub przeskalowany zad2.png) z alt 'Sprzedajemy komputery'",
    wszystkie(
        html_atrybut(b_logo, "img", "src", ("sprzet.png", "zad2.png")),
        html_atrybut(b_logo, "img", "alt", "Sprzedajemy komputery"),
    ),
)


def _lista():
    if b_lista.tag is None:
        return False, "nie znaleziono bloku listy"
    ul = b_lista.tag.find("ul")
    if ul is None:
        return False, "brak listy punktowanej ul"
    elem = ul.find_all("li", recursive=False)
    if len(elem) != 1 or "producenci" not in normalizuj_tekst(elem[0].get_text(" ", strip=True)):
        return False, "lista punktowana powinna mieć jeden element 'Producenci'"
    if elem[0].find("ol") is None:
        return False, "element 'Producenci' nie zagnieżdża listy numerowanej ol"
    return True, ""


kryterium(
    "R.2.8",
    "Blok listy: lista punktowana 'Producenci' z zagnieżdżoną listą numerowaną (Intel, AMD, Motorola, Corsair, ADATA, WD, Kingstone, Patriot, Asus)",
    wszystkie(
        _lista(),
        html_wartosci(b_lista, "ul ol li", ["Intel", "AMD", "Motorola", "Corsair", "ADATA", "WD", "Kingstone", "Patriot", "Asus"]),
    ),
)


def _przycisk():
    if b_form.tag is None:
        return False, "nie znaleziono bloku formularza"
    for el in b_form.tag.select("button, input[type='submit'], input[type='button']"):
        et = el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(et) == normalizuj_tekst("WYŚWIETL"):
            return True, ""
    return False, "brak przycisku 'WYŚWIETL'"


kryterium(
    "R.2.9",
    "Blok formularza: formularz z polem wprowadzania danych i przyciskiem WYŚWIETL",
    wszystkie(html_element(b_form, "form input:not([type='submit']):not([type='button'])", min_ile=1), _przycisk()),
)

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

kryterium("R.3.4", "Odnośnik 'Napisz' prowadzący do mailto:biuro@hurt.pl", html_tekst(b_stopka, "a[href='mailto:biuro@hurt.pl']", "Napisz"))

kryterium(
    "R.3.5",
    "Odnośniki 'ADATA' -> http://adata.pl oraz 'Patriot' -> http://patriot.pl",
    wszystkie(
        html_link_zewnetrzny(b_stopka, "adata.pl", "ADATA"),
        html_link_zewnetrzny(b_stopka, "patriot.pl", "Patriot"),
    ),
)

kryterium(
    "R.3.6",
    "Przynajmniej jeden odnośnik (ADATA / Patriot) otwiera się w nowym oknie (target=_blank)",
    ktorykolwiek(
        html_atrybut(b_stopka, "a[href*='adata.pl']", "target", "_blank"),
        html_atrybut(b_stopka, "a[href*='patriot.pl']", "target", "_blank"),
    ),
)

kryterium(
    "R.3.7",
    "Połączenie z arkuszem styl2.css, formatowanie jedynie z CSS",
    html_arkusz_css(strona, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

_NIEB = ("blue", "darkblue", "mediumblue", "navy", "royalblue", "dodgerblue", "deepskyblue", "steelblue", "cornflowerblue", "midnightblue")

kryterium("R.4.1", "Domyślny (*) krój czcionki Helvetica", css(CSS, "*", "font-family", "Helvetica"))

kryterium(
    "R.4.2",
    "Tło: trzy bloki górne #6FACE3, blok główny #4C93D2, stopka #2D77BA",
    wszystkie(
        *[css_dla(CSS, b, "background-color", "#6FACE3") for b in (b_lista, b_form, b_logo)],
        css_dla(CSS, b_glowny, "background-color", "#4C93D2"),
        css_dla(CSS, b_stopka, "background-color", "#2D77BA"),
    ),
)

kryterium(
    "R.4.3",
    "Niebieski kolor czcionki dla bloków górnych, biały dla stopki",
    wszystkie(
        *[css_dla(CSS, b, "color", _NIEB) for b in (b_lista, b_form, b_logo)],
        css_dla(CSS, b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość: trzy górne bloki 300px, główny 350px, stopka 170px",
    wszystkie(
        *[css_dla(CSS, b, "height", "300px") for b in (b_lista, b_form, b_logo)],
        css_dla(CSS, b_glowny, "height", "350px"),
        css_dla(CSS, b_stopka, "height", "170px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: formularz 40%, lista i logo 30%",
    wszystkie(
        css_dla(CSS, b_form, "width", "40%", akceptuj_flex_grid=True),
        css_dla(CSS, b_lista, "width", "30%", akceptuj_flex_grid=True),
        css_dla(CSS, b_logo, "width", "30%", akceptuj_flex_grid=True),
    ),
)

kryterium("R.4.6", "Wyrównanie tekstu do środka dla bloku głównego", css_dla(CSS, b_glowny, "text-align", "center"))

kryterium(
    "R.4.7",
    "Padding: blok główny 20px, stopka 15px",
    wszystkie(css_dla(CSS, b_glowny, "padding", "20px"), css_dla(CSS, b_stopka, "padding", "15px")),
)

_A = ("a", "a:link")

kryterium(
    "R.4.8",
    "Odnośnik (a / a:link): tło LightSkyBlue, margin 5px, padding 10px",
    wszystkie(
        css(CSS, _A, "background-color", "lightskyblue"),
        css(CSS, _A, "margin", "5px"),
        css(CSS, _A, "padding", "10px"),
    ),
)

kryterium(
    "R.4.9",
    "Odnośnik odwiedzony (a:visited lub a:active): tło LightSteelBlue",
    css(CSS, ("a:visited", "a:active"), "background-color", "lightsteelblue"),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt PHP w pliku hurtownia.php działa bez błędów PHP (także po wysłaniu formularza)",
    wszystkie(plik_istnieje(S), php_ok(strona), php_ok(s_post), php_ok(s_post2), kod_php(S, r";")),
)

kryterium("R.5.2", "Połączenie z serwerem bazy danych i wybór bazy sklep", php_polaczenie(S, "sklep"))

kryterium("R.5.3", "Zamknięcie połączenia z bazą po wykonaniu operacji", php_zamkniecie(S))

kryterium("R.5.4", "Skrypt pobiera dane z formularza za pomocą tablicy $_POST", kod_php(S, r"\$_POST\s*\["))

# taki sam napis jest w formularzu, więc komunikat skryptu musi być w bloku głównym
kryterium("R.5.5", "Po wczytaniu strony komunikat 'Wybierz producenta' (w bloku głównym)", html_tekst(b_glowny, None, "Wybierz producenta"))

kryterium("R.5.6", "Wyświetlanie rekordów zaimplementowano w oparciu o pętlę", kod_php(S, r"\b(while|for|foreach)\b\s*\("))

# Każdy producent na danych z dodatkowymi rekordami, więc wyniki muszą pochodzić z bazy
wykonaj_sql(NOWE)
PODZESPOLY = sql_wiersze("SELECT producenci_id, nazwa, cena, dostepnosc FROM podzespoly")
S_PRODUCENCI = {nr: wyslij_formularz(S, [str(nr)]) for nr in (1, 2, 5, 6, 7, 8, 9)}
wykonaj_sql("DELETE FROM podzespoly WHERE id >= 20")


def _podzespoly_producenta(nr, z_dostepnoscia=False):
    """Czy dla wpisanego numeru są wszystkie produkty producenta, każdy w osobnym akapicie, i żadnych innych?"""
    b = blok(S_PRODUCENCI[nr], zawiera_selektor="h2")
    oczekiwane, inne = [], []
    for producent, nazwa, cena, dostepnosc in PODZESPOLY:
        wzor = f"{nazwa} CENA: {cena:g}"
        if producent != nr:
            inne.append(wzor)
        elif z_dostepnoscia:
            oczekiwane.append(f"{wzor} " + ("DOSTĘPNY" if dostepnosc else "NIEDOSTĘPNY"))
        else:
            oczekiwane.append(wzor)
    ok, powod = html_wartosci(b, "p", oczekiwane, dokladnie=z_dostepnoscia, tylko_te=False, kolejnosc=False)
    if not ok:
        return False, f"producent {nr}: {powod}"
    obce = [w for w in inne if html_tekst(b, None, w)[0]]
    return not obce, f"dla producenta {nr} wyświetlono produkt innej firmy: {obce[0] if obce else ''}"


kryterium(
    "R.5.7",
    "Rekordy zgodne z wartością pola (1 – Intel, 2 – AMD itd.) w formacie '<nazwa> CENA: <cena>'",
    wszystkie(
        (bool(PODZESPOLY), "brak danych w tabeli podzespoly"),
        *[_podzespoly_producenta(nr) for nr in S_PRODUCENCI],
    ),
)

kryterium(
    "R.5.8",
    "DOSTĘPNY / NIEDOSTĘPNY dopisane zależnie od dostępności produktu",
    wszystkie(
        (bool(PODZESPOLY), "brak danych w tabeli podzespoly"),
        *[_podzespoly_producenta(nr, z_dostepnoscia=True) for nr in S_PRODUCENCI],
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
