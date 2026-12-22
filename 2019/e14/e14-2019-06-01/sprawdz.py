"""Sprawdzarka e14-2019-06-01."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-06-01", baza="sklep", import_sql="sklep.sql", bez_komentarzy=True)

S = "index.php"
CSS = "styl.css"

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

# Zmienione dane: na danych z arkusza np. id > 6 zamiast promocja = 1 daje ten sam wynik
NOWE = """INSERT INTO towary VALUES (11, 'Klej testowy', 8.5, 0, 3), (12, 'Blok testowy', 7.1, 1, 3), (13, 'Nozyczki testowe', 2.5, 0, 1);
    UPDATE towary SET promocja = 0 WHERE id = 7; UPDATE towary SET promocja = 1 WHERE id = 3; UPDATE towary SET cena = 3.7 WHERE id = 8"""

recznie("R.1.1", "Import tabel z sklep.sql do bazy sklep udokumentowany zrzutem baza.jpg")

kryterium("R.1.2", "Plik kwerendy.txt z zapytaniami SQL (4 zapytania)", kwerendy_istnieja(4))

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa produktów objętych promocją (Gumka do mazania, Cienkopis, Pisaki 60 szt., Markery 4 szt.)",
    wszystkie(
        zapytanie(
            1,
            wierszy=4,
            kolumn=1,
            nazwy_kolumn=["nazwa"],
            warunek_wierszy=lambda w: {str(r[0]) for r in w} == {"Gumka do mazania", "Cienkopis", "Pisaki 60 szt.", "Markery 4 szt."},
        ),
        zapytanie_jak_wzor(1, "SELECT nazwa FROM towary WHERE promocja = 1", przed=NOWE),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: cena produktu cienkopis (2.5)",
    wszystkie(
        zapytanie(2, wierszy=1, kolumn=1, wartosc=2.5),
        zapytanie_jak_wzor(2, "SELECT cena FROM towary WHERE nazwa = 'cienkopis'", przed=NOWE),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa dostawcy i liczba towarów (Art. szkolne - 4, Papiernictwo - 4, Wszystko dla ucznia - 2)",
    wszystkie(
        zapytanie(
            3,
            wierszy=3,
            kolumn=2,
            zawiera_wiersz=[("Art. szkolne", 4), ("Papiernictwo", 4), ("Wszystko dla ucznia", 2)],
        ),
        zapytanie_jak_wzor(
            3,
            "SELECT dostawcy.nazwa, COUNT(towary.nazwa) FROM dostawcy JOIN towary ON dostawcy.id = towary.idDostawcy GROUP BY dostawcy.nazwa",
            przed=NOWE,
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie do tabeli dostawcy pola e_mail typu TEXT",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"ALTER\s+TABLE\s+`?dostawcy`?", r"\be_mail\b"]),
        sql_sprawdz(
            "SELECT DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'dostawcy' AND COLUMN_NAME = 'e_mail'",
            wierszy=1,
            wartosc="text",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

strona = pobierz_php(S)
PROMOCJA = ["Gumka do mazania", "Cienkopis", "Pisaki 60 szt.", "Markery 4 szt."]
S_CENY = {nazwa: wyslij_formularz(S, [nazwa]) for nazwa in PROMOCJA}

# Strony na zmienionych danych, więc wyniki muszą pochodzić z bazy
wykonaj_sql("INSERT INTO towary VALUES (20, 'Blok testowy', 7.1, 1, 3), (21, 'Klej testowy', 8.5, 0, 3)")
s_nowe = pobierz_php(S)
wykonaj_sql("DELETE FROM towary WHERE id >= 20")
NOWE_CENY = {"Gumka do mazania": 3.33, "Cienkopis": 10.01, "Pisaki 60 szt.": 4.99, "Markery 4 szt.": 7.15}
_stare_ceny = sql_wiersze("SELECT nazwa, cena FROM towary")
for _nazwa, _cena in NOWE_CENY.items():
    wykonaj_sql(f"UPDATE towary SET cena = {_cena} WHERE nazwa = '{_nazwa}'")
S_NOWE_CENY = {nazwa: wyslij_formularz(S, [nazwa]) for nazwa in PROMOCJA}
for _nazwa, _cena in _stare_ceny:
    wykonaj_sql(f"UPDATE towary SET cena = {_cena} WHERE nazwa = '{_nazwa}'")

b_baner = blok(strona, zawiera_selektor="h1")
b_lewy = blok(strona, zawiera_selektor="ul")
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
    "Obraz promocja2.png: 200 x 180px (±5px), PNG z zachowaniem przezroczystości",
    obraz("promocja2.png", szerokosc=200, wysokosc=180, tolerancja=5, przezroczyste=True, format="PNG"),
)

kryterium(
    "R.2.2",
    "Witryna w pliku index.php z kodowaniem polskich znaków",
    wszystkie(plik_istnieje(S), html5(strona, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False)),
)

kryterium("R.2.3", "Tytuł strony: 'Sklep papierniczy'", html_tytul(strona, "Sklep papierniczy"))

_ok_b, _pow_b = _rozne_bloki(b_baner, b_lewy, b_srodkowy, b_prawy, b_stopka)
_opis_24 = "Podział na bloki: baner, panele lewy, środkowy, prawy, stopka (znaczniki sekcji)"
if _ok_b:
    recznie("R.2.4", _opis_24)
else:
    kryterium("R.2.4", _opis_24, (False, _pow_b))

kryterium(
    "R.2.5",
    "Nagłówki: baner h1 'W naszym sklepie internetowym kupisz najtaniej', lewy h3 'Promocja 15% obejmuje artykuły:', środkowy h3 'Cena wybranego artykułu w promocji', prawy h3 'Kontakt', stopka h4 'Autor strony' + PESEL",
    wszystkie(
        html_tekst(b_baner, "h1", "W naszym sklepie internetowym kupisz najtaniej"),
        html_tekst(b_lewy, "h3", "Promocja 15% obejmuje artykuły:"),
        html_tekst(b_srodkowy, "h3", "Cena wybranego artykułu w promocji"),
        html_tekst(b_prawy, "h3", "Kontakt"),
        html_podpis(b_stopka, "h4", "Autor strony"),
    ),
)

kryterium("R.2.6", "Blok lewy: lista punktowana z nazwami artykułów (ul, li)", html_wartosci(b_lewy, "ul li", PROMOCJA, kolejnosc=False))

kryterium(
    "R.2.7",
    "Blok środkowy: lista rozwijalna (select, option) z artykułami w promocji",
    html_wartosci(b_srodkowy, "select option", PROMOCJA, kolejnosc=False),
)


def _przycisk():
    if b_srodkowy.tag is None:
        return False, "nie znaleziono bloku środkowego"
    for el in b_srodkowy.tag.select("button, input[type='submit'], input[type='button']"):
        et = el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(et) == normalizuj_tekst("WYBIERZ"):
            return True, ""
    return False, "brak przycisku 'WYBIERZ'"


kryterium("R.2.8", "Blok środkowy: przycisk WYBIERZ", _przycisk())


def _akapit_kontakt():
    if b_prawy.tag is None:
        return False, "nie znaleziono bloku prawego"
    for p in b_prawy.tag.find_all("p"):
        txt = normalizuj_tekst(p.get_text(" ", strip=True))
        if "123123123" in txt and "bok@sklep.pl" in txt:
            br = p.find_all("br")
            if len(br) != 1:
                return False, f"akapit z kontaktem powinien być podzielony na dwa wiersze jednym <br> (jest <br>: {len(br)})"
            przed = normalizuj_tekst("".join(reversed([t for t in br[0].find_all_previous(string=True) if p in t.parents])))
            if not re.fullmatch(r"telefon ?:? ?123123123,?", przed):
                return False, f"w pierwszym wierszu akapitu powinno być tylko 'telefon: 123123123', jest {przed!r}"
            if not re.fullmatch(r"telefon ?:? ?123123123,? ?e-?mail ?:? ?bok@sklep\.pl", txt):
                return False, f"treść akapitu to {txt!r}, oczekiwano 'telefon: 123123123 e-mail: bok@sklep.pl'"
            return True, ""
    return False, "w bloku prawym brak akapitu z tekstem 'telefon: 123123123 e-mail: bok@sklep.pl'"


kryterium("R.2.9", "Blok prawy: akapit 'telefon: 123123123 e-mail: bok@sklep.pl' podzielony na dwa wiersze", _akapit_kontakt())

kryterium(
    "R.2.10",
    "Blok prawy: przeskalowany obraz png z alt 'promocja'",
    wszystkie(
        html_atrybut(b_prawy, "img", "src", "promocja2.png"),
        html_atrybut(b_prawy, "img", "alt", "promocja"),
    ),
)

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
    "Napis bok@sklep.pl jest odsyłaczem pocztowym (mailto:bok@sklep.pl)",
    html_tekst(b_prawy, "a[href='mailto:bok@sklep.pl']", "bok@sklep.pl"),
)

kryterium(
    "R.3.5",
    "Połączenie z arkuszem styl.css, formatowanie jedynie z CSS",
    html_arkusz_css(strona, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Tło: baner i stopka #E8C84E, panel lewy i prawy #FFB544",
    wszystkie(
        css_dla(CSS, b_baner, "background-color", "#E8C84E"),
        css_dla(CSS, b_stopka, "background-color", "#E8C84E"),
        css_dla(CSS, b_lewy, "background-color", "#FFB544"),
        css_dla(CSS, b_prawy, "background-color", "#FFB544"),
    ),
)

kryterium(
    "R.4.2",
    "Wysokość: baner i stopka 50px, panele lewy, prawy i środkowy 500px",
    wszystkie(
        css_dla(CSS, b_baner, "height", "50px"),
        css_dla(CSS, b_stopka, "height", "50px"),
        *[css_dla(CSS, b, "height", "500px") for b in (b_lewy, b_srodkowy, b_prawy)],
    ),
)

kryterium(
    "R.4.3",
    "Wyrównanie tekstu: baner, panel środkowy i prawy do środka, stopka do prawej",
    wszystkie(
        *[css_dla(CSS, b, "text-align", "center") for b in (b_baner, b_srodkowy, b_prawy)],
        css_dla(CSS, b_stopka, "text-align", "right"),
    ),
)

kryterium(
    "R.4.4",
    "Szerokość: panel lewy 40%, środkowy i prawy 30%",
    wszystkie(
        css_dla(CSS, b_lewy, "width", "40%", akceptuj_flex_grid=True),
        css_dla(CSS, b_srodkowy, "width", "30%", akceptuj_flex_grid=True),
        css_dla(CSS, b_prawy, "width", "30%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.5",
    "Rozmiar czcionki 130%: baner, panel lewy i prawy",
    wszystkie(*[css_dla(CSS, b, "font-size", "130%") for b in (b_baner, b_lewy, b_prawy)]),
)

kryterium(
    "R.4.6",
    "Padding stopki 10px (wszystkie strony); wyłącznie padding górny 30px dla elementów listy",
    wszystkie(
        css_dla(CSS, b_stopka, "padding", "10px"),
        ktorykolwiek(
            css_jedynie(CSS, b_lewy, "padding", {"top": "30px"}, "ul li", wszystkie=True),
            css_jedynie(CSS, b_lewy, "padding", {"top": "30px"}, "ul"),
        ),
        *[
            nie_(css_dla(CSS, b_lewy, f"padding-{bok}", "30px", selektor_html=el), f"padding 30px elementów listy ({el}) ustawiono nie tylko od góry")
            for el in ("ul", "li")
            for bok in ("right", "bottom", "left")
        ],
    ),
)

kryterium(
    "R.4.7",
    "Wyłącznie margines górny 50px dla obrazu i nagłówka h3; wyłącznie margines dolny 100px dla formularza",
    wszystkie(
        css_jedynie(CSS, b_prawy, "margin", {"top": "50px"}, "img"),
        *[css_jedynie(CSS, b, "margin", {"top": "50px"}, "h3") for b in (b_lewy, b_srodkowy, b_prawy)],
        css_jedynie(CSS, b_srodkowy, "margin", {"bottom": "100px"}, "form"),
    ),
)

kryterium(
    "R.4.8",
    "Kolor tła listy lub elementów listy #FFAA00",
    ktorykolwiek(
        css_dla(CSS, b_lewy, "background-color", "#FFAA00", selektor_html="li"),
        css_dla(CSS, b_lewy, "background-color", "#FFAA00", selektor_html="ul"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt PHP w pliku index.php działa bez błędów PHP (także po wysłaniu formularza)",
    wszystkie(plik_istnieje(S), php_ok(strona), *[php_ok(s) for s in S_CENY.values()], kod_php(S, r";")),
)

kryterium("R.5.2", "Połączenie z serwerem (localhost, root, bez hasła, baza sklep)", php_polaczenie(S, "sklep", wymagaj_localhost_root=True))

kryterium("R.5.3", "Zamknięcie połączenia z serwerem bazy danych", php_zamkniecie(S))

kryterium(
    "R.5.4",
    "Skrypt 1: wysyła do bazy zapytanie 1 (produkty objęte promocją)",
    html_wartosci(blok(s_nowe, zawiera_selektor="ul"), "li", [*PROMOCJA, "Blok testowy"], kolejnosc=False),
)

kryterium(
    "R.5.5",
    "Skrypt 1: wyświetla 4 nazwy produktów (Gumka do mazania, Cienkopis, Pisaki 60 szt., Markery 4 szt.)",
    html_wartosci(b_lewy, "li", PROMOCJA, kolejnosc=False),
)

kryterium("R.5.6", "Nazwy towarów w liście punktowanej (ul > li)", html_element(b_lewy, "ul > li", dokladnie=4))


def _cena(s, cena):
    """Czy pod formularzem jest dokładnie ta cena (kropka lub przecinek, bez dalszych cyfr)?"""
    zl, gr = f"{cena:.2f}".split(".")
    ok, _ = html_tekst(blok(s, zawiera_selektor="select"), None, re.compile(rf"(?<![\d.,]){zl}[.,]{gr}(?!\d)"))
    return ok, f"w bloku środkowym brak ceny {zl}.{gr}"


def _wlasciwa_cena(nazwa):
    """Czy dla wybranego produktu jest cena policzona z jego ceny w bazie (z zaokrągleniem lub bez)?"""
    cena = f"{int(NOWE_CENY[nazwa] * 0.85 * 10) / 10}".replace(".", "[.,]")
    ok, _ = html_tekst(blok(S_NOWE_CENY[nazwa], zawiera_selektor="select"), None, re.compile(rf"(?<![\d.,]){cena}"))
    return ok, f"dla wyboru {nazwa!r} nie wyświetlono ceny tego produktu z bazy"


kryterium(
    "R.5.7",
    "Skrypt 2: zapytanie 2 zmodyfikowane – nazwa produktu zgodna z wyborem z listy",
    wszystkie(kod_php(S, r"\$_POST\s*\["), *[_wlasciwa_cena(nazwa) for nazwa in PROMOCJA]),
)

kryterium(
    "R.5.8",
    "Skrypt 2: cena w promocji (85% ceny) zaokrąglona do dwóch miejsc po przecinku (Cienkopis 2.13, Pisaki 46.75)",
    wszystkie(
        _cena(S_CENY["Cienkopis"], 2.13),
        _cena(S_CENY["Pisaki 60 szt."], 46.75),
        *[_cena(S_NOWE_CENY[nazwa], cena * 0.85) for nazwa, cena in NOWE_CENY.items()],
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
