"""Sprawdzarka e14-2019-06-02."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-06-02", baza="sklep", import_sql="sklep.sql", bez_komentarzy=True)

S = "index.php"
CSS = "styl.css"

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

# Zmienione dane: na danych z arkusza np. cena = 12.4 zamiast nazwa = 'cyrkiel' daje ten sam wynik
NOWE = """INSERT INTO towary VALUES (11, 'Klej testowy', 12.4, 1, 3), (12, 'Blok testowy', 3.3, 1, 1);
    UPDATE towary SET cena = 13.7 WHERE nazwa = 'Cyrkiel'; UPDATE towary SET promocja = 1 WHERE id = 1"""

recznie("R.1.1", "Import tabel z sklep.sql do bazy sklep udokumentowany zrzutem import.jpg")

kryterium("R.1.2", "Plik kwerendy.txt z zapytaniami SQL (4 zapytania)", kwerendy_istnieja(4))

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa i cena czterech pierwszych rekordów tabeli towary",
    wszystkie(
        zapytanie(
            1,
            wierszy=4,
            kolumn=2,
            nazwy_kolumn=["nazwa", "cena"],
            wszystkie_wiersze=[("Zeszyt 60 kartek", 4.5), ("Zeszyt 32 kartki", 1.2), ("Cyrkiel", 12.4), ("Linijka 30 cm", 7.2)],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(1, "SELECT nazwa, cena FROM towary WHERE id >= 1 AND id <= 4", przed=NOWE),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: cena produktu cyrkiel (12.4)",
    wszystkie(
        zapytanie(2, wierszy=1, kolumn=1, wartosc=12.4),
        zapytanie_jak_wzor(2, "SELECT cena FROM towary WHERE nazwa = 'cyrkiel'", przed=NOWE),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa wszystkich produktów (10 nazw)",
    wszystkie(
        zapytanie(3, wierszy=10, kolumn=1, nazwy_kolumn=["nazwa"]),
        zapytanie_jak_wzor(3, "SELECT nazwa FROM towary", przed=NOWE),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: promocja i liczba towarów (0 - 6, 1 - 4)",
    wszystkie(
        zapytanie(4, wierszy=2, kolumn=2, zawiera_wiersz=[(0, 6), (1, 4)]),
        zapytanie_jak_wzor(4, "SELECT promocja, COUNT(nazwa) FROM towary GROUP BY promocja", przed=NOWE),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

strona = pobierz_php(S)
s_cyrkiel = wyslij_formularz(S, ["Cyrkiel", "3"])
s_linijka = wyslij_formularz(S, ["Linijka 50 cm", "2"])

# Strony na zmienionych cenach, więc wyniki muszą pochodzić z bazy
NOWE_CENY = {
    "Zeszyt 60 kartek": 3.1, "Zeszyt 32 kartki": 4.3, "Cyrkiel": 12.7, "Linijka 30 cm": 6.1, "Ekierka": 5.9, "Linijka 50 cm": 8.3,
}
_stare_ceny = sql_wiersze("SELECT nazwa, cena FROM towary")
for _nazwa, _cena in NOWE_CENY.items():
    wykonaj_sql(f"UPDATE towary SET cena = {_cena} WHERE nazwa = '{_nazwa}'")
s_nowe = pobierz_php(S)
S_CENY = {nazwa: wyslij_formularz(S, [nazwa, "1"]) for nazwa in NOWE_CENY}
S_KWOTY = {nazwa: wyslij_formularz(S, [nazwa, "3"]) for nazwa in NOWE_CENY}
for _nazwa, _cena in _stare_ceny:
    wykonaj_sql(f"UPDATE towary SET cena = {_cena} WHERE nazwa = '{_nazwa}'")

b_baner = blok(strona, zawiera_selektor="h1")
b_lewy = blok(strona, zawiera_selektor="table")
b_srodkowy = blok(strona, zawiera_selektor="select")
b_prawy = blok(strona, zawiera_selektor="img")
b_stopka = blok(strona, zawiera_selektor="h4")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 5 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Obraz zakupy2.png: 200 x 180px (±5px), PNG z zachowaniem przezroczystości",
    obraz("zakupy2.png", szerokosc=200, wysokosc=180, tolerancja=5, przezroczyste=True, format="PNG"),
)

kryterium(
    "R.2.2",
    "Witryna w pliku index.php z kodowaniem polskich znaków",
    wszystkie(plik_istnieje(S), html5(strona, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False)),
)

kryterium("R.2.3", "Tytuł strony: 'Hurtownia papiernicza'", html_tytul(strona, "Hurtownia papiernicza"))

_ok_b, _pow_b = _rozne_bloki(b_baner, b_lewy, b_srodkowy, b_prawy, b_stopka)
_opis_24 = "Podział na bloki: baner, panele lewy, środkowy, prawy, stopka (znaczniki sekcji)"
if _ok_b:
    recznie("R.2.4", _opis_24)
else:
    kryterium("R.2.4", _opis_24, (False, _pow_b))

kryterium(
    "R.2.5",
    "Nagłówki: baner h1 'W naszej hurtowni kupisz najtaniej', lewy h3 'Ceny wybranych artykułów w hurtowni:', środkowy h3 'Ile będą kosztować Twoje zakupy?', prawy h3 'Kontakt', stopka h4 'Witrynę wykonał' + PESEL",
    wszystkie(
        html_tekst(b_baner, "h1", "W naszej hurtowni kupisz najtaniej"),
        html_tekst(b_lewy, "h3", "Ceny wybranych artykułów w hurtowni:"),
        html_tekst(b_srodkowy, "h3", "Ile będą kosztować Twoje zakupy?"),
        html_tekst(b_prawy, "h3", "Kontakt"),
        html_podpis(b_stopka, "h4", "Witrynę wykonał"),
    ),
)

kryterium(
    "R.2.6",
    "Blok lewy: tabela z nazwami i cenami produktów (table, tr, td)",
    wszystkie(html_tabela(b_lewy, "table", wierszy=4, kolumn=2, wymagaj_td=True)),
)

_ARTYKULY = ["Zeszyt 60 kartek", "Zeszyt 32 kartki", "Cyrkiel", "Linijka 30 cm", "Ekierka", "Linijka 50 cm"]

kryterium(
    "R.2.7",
    "Blok środkowy: lista rozwijalna (select, option) z nazwami produktów",
    html_wartosci(b_srodkowy, "select option", _ARTYKULY, kolejnosc=False),
)


def _przycisk():
    if b_srodkowy.tag is None:
        return False, "nie znaleziono bloku środkowego"
    for el in b_srodkowy.tag.select("button, input[type='submit'], input[type='button']"):
        et = el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(et) == normalizuj_tekst("OBLICZ"):
            return True, ""
    return False, "brak przycisku 'OBLICZ'"


kryterium(
    "R.2.8",
    "Blok środkowy: pole edycyjne typu number z wartością początkową 1 oraz przycisk OBLICZ",
    wszystkie(html_atrybut(b_srodkowy, "input[type='number']", "value", "1"), _przycisk()),
)

kryterium(
    "R.2.9",
    "Blok prawy: przeskalowany obraz png z alt 'hurtownia'",
    wszystkie(html_atrybut(b_prawy, "img", "src", "zakupy2.png"), html_atrybut(b_prawy, "img", "alt", "hurtownia")),
)


def _akapit_kontakt():
    if b_prawy.tag is None:
        return False, "nie znaleziono bloku prawego"
    # numer telefonu w arkuszu to 111222333, a w zasadach oceniania 123123123
    wzorce = [r"telefon ?:?", r"(111222333|123123123),?", r"e-?mail ?:?", r"hurt@wp\.pl"]
    for p in b_prawy.tag.find_all("p"):
        if "hurt@wp.pl" not in p.get_text():
            continue
        html = re.sub(r"<br\b[^>]*>", "\n", re.sub(r"\s+", " ", str(p)), flags=re.I)
        wiersze = [normalizuj_tekst(w) for w in re.sub(r"<[^>]+>", "", html).split("\n")]
        if len(wiersze) != 4:
            return False, f"akapit z kontaktem powinien być podzielony na cztery wiersze (3 x <br>), jest wierszy: {len(wiersze)}"
        for wiersz, wzorzec in zip(wiersze, wzorce):
            if not re.fullmatch(wzorzec, wiersz):
                return False, f"wiersze akapitu to {wiersze}, oczekiwano: telefon: / 111222333 / e-mail: / hurt@wp.pl"
        return True, ""
    return False, "w bloku prawym brak akapitu z tekstem 'telefon: 111222333 e-mail: hurt@wp.pl'"


kryterium("R.2.10", "Blok prawy: akapit 'telefon: 111222333 e-mail: hurt@wp.pl' podzielony na cztery wiersze", _akapit_kontakt())

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium("R.3.2", "Dane z formularza przesyłane metodą POST", html_formularz(b_srodkowy, metoda="post"))

kryterium(
    "R.3.3",
    "Przycisk w formularzu jest typu submit",
    html_element(b_srodkowy, "input[type='submit'], button[type='submit'], button:not([type])", min_ile=1),
)

kryterium(
    "R.3.4",
    "Napis hurt@wp.pl jest odsyłaczem pocztowym (mailto:hurt@wp.pl)",
    html_tekst(b_prawy, "a[href='mailto:hurt@wp.pl']", "hurt@wp.pl"),
)

kryterium(
    "R.3.5",
    "Połączenie z arkuszem styl.css, formatowanie jedynie z CSS",
    html_arkusz_css(strona, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

_ZOLTE = ("yellow", "gold", "lightyellow", "lemonchiffon", "khaki", "palegoldenrod", "goldenrod", "#FFFF00", "#FFD700")

kryterium(
    "R.4.1",
    "Tło: baner i stopka #62AFFF, panel lewy i prawy #44D6E8",
    wszystkie(
        css_dla(CSS, b_baner, "background-color", "#62AFFF"),
        css_dla(CSS, b_stopka, "background-color", "#62AFFF"),
        css_dla(CSS, b_lewy, "background-color", "#44D6E8"),
        css_dla(CSS, b_prawy, "background-color", "#44D6E8"),
    ),
)

kryterium(
    "R.4.2",
    "Wysokość: baner 80px, stopka 50px, panele lewy, prawy i środkowy 450px",
    wszystkie(
        css_dla(CSS, b_baner, "height", "80px"),
        css_dla(CSS, b_stopka, "height", "50px"),
        *[css_dla(CSS, b, "height", "450px") for b in (b_lewy, b_srodkowy, b_prawy)],
    ),
)

kryterium(
    "R.4.3",
    "Wyrównanie tekstu do środka: baner, panel środkowy, panel prawy, stopka, komórki tabeli",
    wszystkie(
        *[css_dla(CSS, b, "text-align", "center") for b in (b_baner, b_srodkowy, b_prawy, b_stopka)],
        css_dla(CSS, b_lewy, "text-align", "center", selektor_html="td"),
    ),
)

kryterium(
    "R.4.4",
    "Szerokość: panel lewy i prawy 30%, środkowy 40%",
    wszystkie(
        css_dla(CSS, b_lewy, "width", "30%", akceptuj_flex_grid=True),
        css_dla(CSS, b_prawy, "width", "30%", akceptuj_flex_grid=True),
        css_dla(CSS, b_srodkowy, "width", "40%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.5",
    "Rozmiar czcionki 120%: baner, panel lewy i prawy oraz komórki tabeli",
    wszystkie(
        *[css_dla(CSS, b, "font-size", "120%") for b in (b_baner, b_lewy, b_prawy)],
        css_dla(CSS, b_lewy, "font-size", "120%", selektor_html="td"),
    ),
)

kryterium("R.4.6", "Padding komórek tabeli 20px", css_dla(CSS, b_lewy, "padding", "20px", selektor_html="td"))

kryterium(
    "R.4.7",
    "Wyłącznie margines górny: pole edycyjne 10px, obraz i nagłówek h3 100px; wyłącznie margines lewy tabeli 50px",
    wszystkie(
        css_jedynie(CSS, b_srodkowy, "margin", {"top": "10px"}, "input[type='number']"),
        css_jedynie(CSS, b_prawy, "margin", {"top": "100px"}, "img"),
        *[css_jedynie(CSS, b, "margin", {"top": "100px"}, "h3") for b in (b_lewy, b_srodkowy, b_prawy)],
        css_jedynie(CSS, b_lewy, "margin", {"left": "50px"}, "table"),
    ),
)

kryterium(
    "R.4.8",
    "Obramowanie komórek tabeli: linia pojedyncza (border-collapse), ciągła, żółta, 1px",
    wszystkie(
        css_dla(CSS, b_lewy, "border-collapse", "collapse", selektor_html="table"),
        ktorykolwiek(
            css_dla(CSS, b_lewy, "border", [f"1px solid {k}" for k in _ZOLTE], selektor_html="td"),
            wszystkie(
                css_dla(CSS, b_lewy, "border-width", "1px", selektor_html="td"),
                css_dla(CSS, b_lewy, "border-style", "solid", selektor_html="td"),
                css_dla(CSS, b_lewy, "border-color", _ZOLTE, selektor_html="td"),
            ),
        ),
    ),
)

kryterium(
    "R.4.9",
    "Po najechaniu na wiersz tabeli (tr:hover) kolor tekstu zmienia się na żółty",
    ktorykolwiek(css(CSS, "tr:hover", "color", _ZOLTE), css(CSS, "table tr:hover", "color", _ZOLTE)),
)

kryterium(
    "R.4.10",
    "Obraz: oblewanie tekstem z prawej strony (float: left)",
    css_dla(CSS, b_prawy, "float", "left", selektor_html="img"),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt PHP w pliku index.php działa bez błędów PHP (także po wysłaniu formularza)",
    wszystkie(plik_istnieje(S), php_ok(strona), php_ok(s_cyrkiel), php_ok(s_linijka), kod_php(S, r";")),
)

kryterium("R.5.2", "Połączenie z serwerem (localhost, root, bez hasła, baza sklep)", php_polaczenie(S, "sklep", wymagaj_localhost_root=True))

kryterium("R.5.3", "Zamknięcie połączenia z serwerem bazy danych", php_zamkniecie(S))


def _tabela_z_cenami(s, ceny):
    """Czy w kolejnych wierszach tabeli jest nazwa i jej cena (symbol waluty nie jest wymagany)?"""
    wiersze = [(nazwa, re.compile(rf"^{str(cena).replace('.', '[.,]')}0?\s*(zł|zl|PLN)?\.?$", re.I)) for nazwa, cena in ceny]
    return html_wiersze_tabeli(blok(s, zawiera_selektor="table"), wiersze, kolejnosc=False)


kryterium(
    "R.5.4",
    "Skrypt 1: wysyła do bazy zapytanie 1 (nazwa i cena czterech pierwszych rekordów)",
    _tabela_z_cenami(s_nowe, list(NOWE_CENY.items())[:4]),
)

kryterium(
    "R.5.5",
    "Skrypt 1: wyświetla dane (Zeszyt 60 kartek - 4.5, Zeszyt 32 kartki - 1.2, Cyrkiel - 12.4, Linijka 30 cm - 7.2)",
    _tabela_z_cenami(strona, [("Zeszyt 60 kartek", 4.5), ("Zeszyt 32 kartki", 1.2), ("Cyrkiel", 12.4), ("Linijka 30 cm", 7.2)]),
)

kryterium(
    "R.5.6",
    "Skrypt 1: dane w komórkach tabeli (4 wiersze, 2 kolumny)",
    html_tabela(b_lewy, "table", wierszy=4, kolumn=2, wymagaj_td=True),
)


def _kwota(s, kwota):
    """Czy poniżej formularza jest dokładnie ta kwota (kropka lub przecinek)?"""
    wzorzec = f"{kwota:.1f}".replace(".", "[.,]")
    ok, _ = html_tekst_po(blok(s, zawiera_selektor="form"), "form", re.compile(rf"(?<![\d.,]){wzorzec}0?(?!\d)"))
    return ok, f"poniżej formularza brak kwoty {kwota:.1f}"


kryterium(
    "R.5.7",
    "Skrypt 2: zapytanie 2 zmodyfikowane – nazwa produktu zgodna z wyborem z listy",
    wszystkie(kod_php(S, r"\$_POST\s*\["), *[_kwota(S_CENY[nazwa], cena) for nazwa, cena in NOWE_CENY.items()]),
)

kryterium(
    "R.5.8",
    "Skrypt 2: wyświetla poniżej formularza kwotę = cena * ilość (Cyrkiel x3 = 37.2, Linijka 50 cm x2 = 16.4)",
    wszystkie(
        _kwota(s_cyrkiel, 37.2),
        _kwota(s_linijka, 16.4),
        *[_kwota(S_KWOTY[nazwa], cena * 3) for nazwa, cena in NOWE_CENY.items()],
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
