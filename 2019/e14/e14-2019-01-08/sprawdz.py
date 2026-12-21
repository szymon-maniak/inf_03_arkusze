"""Sprawdzarka e14-2019-01-08."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-01-08", baza="sklep", import_sql="baza.sql")

S = "hurtownia.php"
CSS = "styl2.css"

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel do bazy sklep udokumentowany zrzutem import.png (cały ekran z paskiem zadań)")

kryterium("R.1.2", "Plik kwerendy.txt z zapytaniami SQL (4 zapytania)", kwerendy_istnieja(4))

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa, dostepnosc, cena podzespołów producenta ADATA (1 rekord: AHD650...)",
    zapytanie(
        1,
        wierszy=1,
        kolumn=3,
        nazwy_kolumn=["nazwa", "dostepnosc", "cena"],
        warunek_wierszy=lambda w: str(w[0][0]).startswith("AHD650"),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: id i opis niedostępnych podzespołów firmy Intel lub AMD (1 rekord o id 3)",
    zapytanie(
        2,
        wierszy=1,
        kolumn=2,
        nazwy_kolumn=["id", "opis"],
        warunek_wierszy=lambda w: int(w[0][0]) == 3,
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: opis, cena (podzespoly) i nazwa producenta (relacja) – 12 rekordów",
    zapytanie(3, wierszy=12, kolumn=3, nazwy_kolumn=["opis", "cena", "nazwa"]),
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
    obraz("sprzet.png", szerokosc=283, wysokosc=300, tolerancja=5, przezroczyste=True, format="PNG"),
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
    "Blok formularza: h1 'Dystrybucja sprzętu komputerowego'; blok główny: h2 'Podzespoły wybranego producenta'; stopka: h4 'Zapraszamy od poniedziałku do soboty w godzinach ...' i akapit z PESEL",
    wszystkie(
        html_tekst(b_form, "h1", "Dystrybucja sprzętu komputerowego"),
        html_tekst(b_glowny, "h2", "Podzespoły wybranego producenta"),
        html_tekst(b_stopka, "h4", "Zapraszamy od poniedziałku do soboty w godzinach"),
        html_tekst(b_stopka, "p", "Stronę wykonał:"),
    ),
)

kryterium("R.2.6", "Godziny zapisane z indeksem górnym <sup> (7<sup>30</sup>-16<sup>30</sup>)", html_element(b_stopka, "h4 sup", min_ile=1))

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
        html_element(b_lista, "ul ol li", dokladnie=9),
        html_tekst(b_lista, "ol li", ["Intel", "AMD", "Motorola", "Corsair", "ADATA", "WD", "Kingstone", "Patriot", "Asus"]),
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
        html_tekst(b_stopka, "a[href*='adata.pl']", "ADATA"),
        html_tekst(b_stopka, "a[href*='patriot.pl']", "Patriot"),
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

kryterium("R.5.5", "Po wczytaniu strony komunikat 'Wybierz producenta'", html_tekst(strona, None, "Wybierz producenta"))

kryterium("R.5.6", "Wyświetlanie rekordów zaimplementowano w oparciu o pętlę", kod_php(S, r"\b(while|for|foreach)\b\s*\("))

_G1 = blok(s_post, zawiera_selektor="h2")
_G7 = blok(s_post2, zawiera_selektor="h2")

kryterium(
    "R.5.7",
    "Rekordy zgodne z wartością pola (1 – Intel, 7 – Kingstone) w formacie '<nazwa> CENA: <cena>'",
    wszystkie(
        html_element(_G1, "p", dokladnie=3),
        html_tekst(_G1, "p", "Core i5-7640X CENA: 1000", dokladnie=False),
        nie_(html_tekst(_G1, "p", "Savage"), "dla producenta 1 wyświetlono produkty innego producenta"),
        html_element(_G7, "p", dokladnie=2),
        html_tekst(_G7, "p", "Savage CENA: 535"),
        nie_(html_tekst(_G7, "p", "Core i5"), "dla producenta 7 wyświetlono procesory Intel"),
        kod_php(S, r"SELECT\s+.+\s+FROM\s+`?podzespoly`?\s+WHERE\s+.*producenci_id"),
    ),
)

kryterium(
    "R.5.8",
    "DOSTĘPNY / NIEDOSTĘPNY dopisane zależnie od dostępności produktu",
    wszystkie(
        html_tekst(_G1, "p", "Core i5-7640X CENA: 1000 DOSTĘPNY", dokladnie=True),
        html_tekst(_G1, "p", "Core i3-6300 CENA: 575 DOSTĘPNY", dokladnie=True),
        html_tekst(_G1, "p", "Core i7-6700K CENA: 1400 NIEDOSTĘPNY", dokladnie=True),
        html_tekst(_G7, "p", "Savage CENA: 535 DOSTĘPNY", dokladnie=True),
        html_tekst(_G7, "p", "Savage CENA: 150 NIEDOSTĘPNY", dokladnie=True),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
