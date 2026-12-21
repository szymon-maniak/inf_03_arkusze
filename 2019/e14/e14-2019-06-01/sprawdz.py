"""Sprawdzarka e14-2019-06-01."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-06-01", baza="sklep", import_sql="sklep.sql")

S = "index.php"
CSS = "styl.css"

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z sklep.sql do bazy sklep udokumentowany zrzutem baza.jpg")

kryterium("R.1.2", "Plik kwerendy.txt z zapytaniami SQL (4 zapytania)", kwerendy_istnieja(4))

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa produktów objętych promocją (Gumka do mazania, Cienkopis, Pisaki 60 szt., Markery 4 szt.)",
    zapytanie(
        1,
        wierszy=4,
        kolumn=1,
        nazwy_kolumn=["nazwa"],
        warunek_wierszy=lambda w: {str(r[0]) for r in w} == {"Gumka do mazania", "Cienkopis", "Pisaki 60 szt.", "Markery 4 szt."},
    ),
)

kryterium("R.1.4", "Zapytanie 2: cena produktu cienkopis (2.5)", zapytanie(2, wierszy=1, kolumn=1, wartosc=2.5))

kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa dostawcy i liczba towarów (Art. szkolne - 4, Papiernictwo - 4, Wszystko dla ucznia - 2)",
    zapytanie(
        3,
        wierszy=3,
        kolumn=2,
        zawiera_wiersz=[("Art. szkolne", 4), ("Papiernictwo", 4), ("Wszystko dla ucznia", 2)],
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
s_cienkopis = wyslij_formularz(S, ["Cienkopis"])
s_pisaki = wyslij_formularz(S, ["Pisaki 60 szt."])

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
        html_tekst(b_stopka, "h4", "Autor strony"),
    ),
)

kryterium(
    "R.2.6",
    "Blok lewy: lista punktowana z nazwami artykułów (ul, li)",
    wszystkie(
        html_element(b_lewy, "ul li", dokladnie=4),
        html_tekst(b_lewy, "ul li", ["Gumka do mazania", "Cienkopis", "Pisaki 60 szt.", "Markery 4 szt."]),
    ),
)

kryterium(
    "R.2.7",
    "Blok środkowy: lista rozwijalna (select, option) z artykułami w promocji",
    wszystkie(
        html_element(b_srodkowy, "select option", dokladnie=4),
        html_tekst(b_srodkowy, "select option", ["Gumka do mazania", "Cienkopis", "Pisaki 60 szt.", "Markery 4 szt."]),
    ),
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
            if len(p.find_all("br")) != 1:
                return False, f"akapit z kontaktem powinien być podzielony na dwa wiersze jednym <br> (jest <br>: {len(p.find_all('br'))})"
            if "telefon" not in txt or "e-mail" not in txt:
                return False, "w akapicie brak napisów 'telefon:' lub 'e-mail:'"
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
            css_dla(CSS, b_lewy, "padding-top", "30px", selektor_html="li"),
            css_dla(CSS, b_lewy, "padding-top", "30px", selektor_html="ul"),
        ),
        nie_(
            ktorykolwiek(
                css_dla(CSS, b_lewy, "padding-left", "30px", selektor_html="li"),
                css_dla(CSS, b_lewy, "padding-bottom", "30px", selektor_html="li"),
            ),
            "padding 30px ustawiono nie tylko od góry dla elementów listy",
        ),
    ),
)

kryterium(
    "R.4.7",
    "Wyłącznie margines górny 50px dla obrazu i nagłówka h3; wyłącznie margines dolny 100px dla formularza",
    wszystkie(
        css_dla(CSS, b_prawy, "margin-top", "50px", selektor_html="img"),
        css_dla(CSS, b_lewy, "margin-top", "50px", selektor_html="h3"),
        nie_(css_dla(CSS, b_prawy, "margin-left", "50px", selektor_html="img"), "margines 50px ustawiono nie tylko od góry dla obrazu"),
        css_dla(CSS, b_srodkowy, "margin-bottom", "100px", selektor_html="form"),
        nie_(css_dla(CSS, b_srodkowy, "margin-top", "100px", selektor_html="form"), "margines 100px ustawiono nie tylko od dołu dla formularza"),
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
    wszystkie(plik_istnieje(S), php_ok(strona), php_ok(s_cienkopis), php_ok(s_pisaki), kod_php(S, r";")),
)

kryterium("R.5.2", "Połączenie z serwerem (localhost, root, bez hasła, baza sklep)", php_polaczenie(S, "sklep", wymagaj_localhost_root=True))

kryterium("R.5.3", "Zamknięcie połączenia z serwerem bazy danych", php_zamkniecie(S))

kryterium("R.5.4", "Skrypt 1: wysyła do bazy zapytanie 1 (produkty objęte promocją)", kod_php(S, r"SELECT\s+.*nazwa.*FROM\s+`?towary`?\s+WHERE\s+.*promocja"))

kryterium(
    "R.5.5",
    "Skrypt 1: wyświetla 4 nazwy produktów (Gumka do mazania, Cienkopis, Pisaki 60 szt., Markery 4 szt.)",
    wszystkie(
        html_tekst(b_lewy, "li", ["Gumka do mazania", "Cienkopis", "Pisaki 60 szt.", "Markery 4 szt."]),
        html_element(b_lewy, "li", dokladnie=4),
    ),
)

kryterium("R.5.6", "Nazwy towarów w liście punktowanej (ul > li)", html_element(b_lewy, "ul > li", dokladnie=4))

kryterium(
    "R.5.7",
    "Skrypt 2: zapytanie 2 zmodyfikowane – nazwa produktu zgodna z wyborem z listy",
    wszystkie(
        kod_php(S, r"\$_POST\s*\["),
        kod_php(S, r"SELECT\s+.*cena.*FROM\s+`?towary`?\s+WHERE\s+.*nazwa"),
    ),
)

kryterium(
    "R.5.8",
    "Skrypt 2: cena w promocji (85% ceny) zaokrąglona do dwóch miejsc po przecinku (Cienkopis 2.13, Pisaki 46.75)",
    wszystkie(
        html_tekst(blok(s_cienkopis, zawiera_selektor="select"), None, "2.13"),
        html_tekst(blok(s_pisaki, zawiera_selektor="select"), None, "46.75"),
        nie_(html_tekst(blok(s_pisaki, zawiera_selektor="select"), None, "2.13"), "dla wyboru 'Pisaki 60 szt.' wyświetlono cenę cienkopisu"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
