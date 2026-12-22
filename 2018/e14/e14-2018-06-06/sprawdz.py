"""Sprawdzarka e14-2018-06-06."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2018-06-06", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Rezultat 1: Grafika
# ---------------------------------------------------------------------------

kryterium(
    "R.1.1",
    "Zapisano obraz o nazwie logo w formacie PNG",
    obraz("logo.png", format="PNG"),
)

kryterium(
    "R.1.2",
    "Zdefiniowano tło przezroczyste dla obrazu logo.png",
    obraz("logo.png", przezroczyste=True),
)

recznie("R.1.3", "Na obrazie umieszczono napis pizzeria")
recznie("R.1.4", "Napis zapisano czcionką typu Serif (z szeryfami), kolor wypełnienia czerwony")
recznie("R.1.5", "Na napisie wykonano funkcję dopasowania do ścieżki, napis jest dopasowany do elipsy/krzywej")
recznie("R.1.6", "Obraz pizzy jest widoczny pod napisem")

# ---------------------------------------------------------------------------
# R.2 Rezultat 2: Witryna internetowa
# ---------------------------------------------------------------------------

b_baner = blok("pizzeria.html", zawiera_tekst="Najlepsza pizza w mieście")
b_lewy = blok("pizzeria.html", zawiera_tekst="U nas zamówisz pizzę z dowozem")
b_srodkowy = blok("pizzeria.html", zawiera_tekst="Botaniczna")
b_prawy = blok("pizzeria.html", zawiera_selektor="ol")
b_dolny = blok("pizzeria.html", zawiera_selektor="input[type='number']")
b_stopka = blok("pizzeria.html", zawiera_tekst="Stronę internetową opracował")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 6 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Witryna zapisana w pliku pizzeria.html z kodowaniem polskich znaków",
    wszystkie(
        plik_istnieje("pizzeria.html"),
        html5("pizzeria.html", wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False),
    ),
)

kryterium(
    "R.2.2",
    "Tytuł strony: 'Pizzeria Margherita'",
    html_tytul("pizzeria.html", "Pizzeria Margherita"),
)

_ok_bloki, _pow_bloki = _rozne_bloki(b_baner, b_lewy, b_srodkowy, b_prawy, b_dolny, b_stopka)
if _ok_bloki:
    recznie(
        "R.2.3",
        "Podział na 6 bloków sekcji (baner, 3 panele obok siebie, dolny, stopka) i układ zgodny z obrazem 2 w arkuszu",
    )
else:
    kryterium(
        "R.2.3",
        "Podział na 6 bloków sekcji (baner, 3 panele obok siebie, dolny, stopka) i układ zgodny z obrazem 2 w arkuszu",
        (False, _pow_bloki),
    )

kryterium(
    "R.2.4",
    "Baner h2 'Najlepsza pizza w mieście', w panelach min. jeden h3 (Pizzeria Margherita / Oferta / Oblicz koszt dostawy) i paragraf ('U nas zamówisz pizzę z dowozem' / 'ul. Botaniczna 4, Zielona Góra')",
    wszystkie(
        html_tekst(b_baner, "h2", "Najlepsza pizza w mieście"),
        ktorykolwiek(
            html_tekst(b_lewy, "h3", "Pizzeria Margherita"),
            html_tekst(b_srodkowy, "h3", "Pizzeria Margherita"),
            html_tekst(b_prawy, "h3", "Oferta"),
            html_tekst(b_dolny, "h3", "Oblicz koszt dostawy"),
        ),
        ktorykolwiek(
            html_tekst(b_lewy, "p", "U nas zamówisz pizzę z dowozem"),
            html_tekst(b_srodkowy, "p", "U nas zamówisz pizzę z dowozem"),
        ),
        ktorykolwiek(
            html_tekst(b_srodkowy, "p", "ul. Botaniczna 4"),
            html_tekst(b_lewy, "p", "ul. Botaniczna 4"),
        ),
    ),
)

kryterium(
    "R.2.5",
    "W banerze obraz z logo (logo.png) o wysokości 100px (ustawionej w dowolny sposób)",
    wszystkie(
        html_atrybut(b_baner, "img", "src", "logo.png"),
        ktorykolwiek(
            html_atrybut(b_baner, "img[src='logo.png']", "height", ("100", "100px")),
            css_dla("styl6.css", b_baner, "height", "100px", selektor_html="img"),
        ),
    ),
)

kryterium(
    "R.2.6",
    "Przynajmniej jeden działający odsyłacz: 'Nasze logo' (lewy -> logo.png) lub 'Pobierz pełną ofertę' (prawy -> Oferta.txt)",
    ktorykolwiek(
        wszystkie(
            html_link(b_lewy, href="logo.png", tekst="Nasze logo", wzgledna=True),
            plik_istnieje("logo.png"),
        ),
        wszystkie(
            html_link(b_prawy, href="Oferta.txt", tekst="Pobierz pełną ofertę", wzgledna=True),
            plik_istnieje("Oferta.txt"),
        ),
    ),
)

kryterium(
    "R.2.7",
    "W panelu prawym lista numerowana ol z 3 elementami: Pizza, Lasagne, Sałatki",
    html_wartosci(b_prawy, "ol li", [["Pizza", "Pizze"], "Lasagne", "Sałatki"]),
)

kryterium(
    "R.2.8",
    "W panelu dolnym pole typu numerycznego oraz pole typu checkbox",
    wszystkie(
        html_element(b_dolny, "input[type='number']", min_ile=1),
        html_element(b_dolny, "input[type='checkbox']", min_ile=1),
    ),
)


def _sprawdz_przycisk():
    if b_dolny.tag is None:
        return False, "nie znaleziono panelu dolnego"
    for el in b_dolny.tag.select("button, input[type='button'], input[type='submit']"):
        et = el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(et) == normalizuj_tekst("Oblicz"):
            return True, ""
    return False, "brak przycisku o treści 'Oblicz'"


kryterium(
    "R.2.9",
    "Pod polami przycisk o treści 'Oblicz'",
    wszystkie(
        _sprawdz_przycisk(),
        html_kolejnosc(b_dolny, ["input[type='number']", "button, input[type='button'], input[type='submit']"]),
        html_kolejnosc(b_dolny, ["input[type='checkbox']", "button, input[type='button'], input[type='submit']"]),
    ),
)


def _sprawdz_stopke():
    """Czy tekst zaraz po "Stronę internetową opracował:" (numer zdającego, a nie dowolne słowo stopki) jest pogrubiony?"""
    ok, powod = html_podpis(b_stopka, None, "Stronę internetową opracował:")
    if not ok:
        return False, powod
    etykieta, przed = re.sub(r"\W", "", normalizuj_tekst("Stronę internetową opracował:")), ""
    for tekst in b_stopka.tag.find_all(string=True):
        nowy = przed + re.sub(r"\W", "", normalizuj_tekst(tekst))
        if etykieta in nowy and not nowy.endswith(etykieta):
            for el in tekst.parents:
                if el.name in ("b", "strong") or css_dla("styl6.css", ElementRef(b_stopka.strona, el), "font-weight", ["bold", "700"])[0]:
                    return True, ""
            return False, "numer zdającego w stopce nie jest pogrubiony"
        przed = nowy
    return False, "w stopce brak numeru zdającego"


kryterium(
    "R.2.10",
    "Stopka: 'Stronę internetową opracował:' + pogrubiony numer PESEL",
    _sprawdz_stopke(),
)

# ---------------------------------------------------------------------------
# R.3 Rezultat 3: Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.3.1",
    "Styl CSS w pliku styl6.css, jedyne źródło formatowania",
    html_arkusz_css("pizzeria.html", "styl6.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

kryterium(
    "R.3.2",
    "Kolory tła: baner/stopka #4E885C, lewy/prawy #72A37D, środkowy/dolny #A2C3A9",
    wszystkie(
        css_dla("styl6.css", b_baner, "background-color", "#4E885C"),
        css_dla("styl6.css", b_stopka, "background-color", "#4E885C"),
        css_dla("styl6.css", b_lewy, "background-color", "#72A37D"),
        css_dla("styl6.css", b_prawy, "background-color", "#72A37D"),
        css_dla("styl6.css", b_srodkowy, "background-color", "#A2C3A9"),
        css_dla("styl6.css", b_dolny, "background-color", "#A2C3A9"),
    ),
)

kryterium(
    "R.3.3",
    "Wyrównanie tekstu do środka dla banera, panelu prawego i dolnego",
    wszystkie(
        css_dla("styl6.css", b_baner, "text-align", "center"),
        css_dla("styl6.css", b_prawy, "text-align", "center"),
        css_dla("styl6.css", b_dolny, "text-align", "center"),
    ),
)

_POMARANCZOWE = ("orange", "darkorange", "orangered", "coral", "tomato", "#FFA500", "#FF8C00", "#FF7F00", "#FF6600", "#FF9900")

kryterium(
    "R.3.4",
    "Pomarańczowy kolor czcionki dla banera i stopki",
    wszystkie(
        css_dla("styl6.css", b_baner, "color", _POMARANCZOWE),
        css_dla("styl6.css", b_stopka, "color", _POMARANCZOWE),
    ),
)

kryterium(
    "R.3.5",
    "Wysokość: baner 110px, panele lewy/środkowy/prawy 300px, dolny 250px",
    wszystkie(
        css_dla("styl6.css", b_baner, "height", "110px"),
        css_dla("styl6.css", b_lewy, "height", "300px"),
        css_dla("styl6.css", b_srodkowy, "height", "300px"),
        css_dla("styl6.css", b_prawy, "height", "300px"),
        css_dla("styl6.css", b_dolny, "height", "250px"),
    ),
)

kryterium(
    "R.3.6",
    "Szerokość: panel lewy i prawy 30%, środkowy 40%",
    wszystkie(
        css_dla("styl6.css", b_lewy, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl6.css", b_prawy, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl6.css", b_srodkowy, "width", "40%", akceptuj_flex_grid=True),
    ),
)

_ZOLTE_POM = ("orange", "darkorange", "orangered", "coral", "tomato", "#FFA500", "#FF8C00", "#FF7F00", "#FF6600", "#FF9900")
_ZIELONE = ("green", "darkgreen", "lime", "limegreen", "forestgreen", "seagreen", "mediumseagreen", "lightgreen", "darkolivegreen", "olive", "olivedrab", "springgreen", "lawngreen", "chartreuse", "yellowgreen", "darkseagreen", "palegreen", "mediumspringgreen", "greenyellow")

kryterium(
    "R.3.7",
    "Styl odsyłacza wyłącznie w panelu prawym: tło pomarańczowe, kolor zielony, padding 15px (nie dotyczy innych odsyłaczy)",
    wszystkie(
        css_dla("styl6.css", b_prawy, "background-color", _ZOLTE_POM, selektor_html="a"),
        css_dla("styl6.css", b_prawy, "color", _ZIELONE, selektor_html="a"),
        css_dla("styl6.css", b_prawy, "padding", "15px", selektor_html="a"),
        nie_(
            css_dla("styl6.css", b_lewy, "background-color", _ZOLTE_POM, selektor_html="a"),
            "styl odsyłacza zmienia także tło linku w panelu lewym",
        ),
        nie_(
            css_dla("styl6.css", b_lewy, "color", _ZIELONE, selektor_html="a"),
            "styl odsyłacza zmienia także kolor linku w panelu lewym",
        ),
        nie_(
            css_dla("styl6.css", b_lewy, "padding", "15px", selektor_html="a"),
            "styl odsyłacza zmienia także padding linku w panelu lewym",
        ),
    ),
)

_URL_PIZZA = ['url("pizza.png")', "url(pizza.png)", "url('pizza.png')"]

kryterium(
    "R.3.8",
    "Dla panelu środkowego obraz pizza.png jako tło",
    wszystkie(
        plik_istnieje("pizza.png"),
        ktorykolwiek(
            css_dla("styl6.css", b_srodkowy, "background-image", _URL_PIZZA),
            css_dla("styl6.css", b_srodkowy, "background", _URL_PIZZA),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.4 Rezultat 4: Skrypt (JavaScript, uruchamiany w przeglądarce)
# ---------------------------------------------------------------------------

SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"
ZA_DARMO = re.compile(r"Dowieziemy Twoj[ąa] pizz[ęe] za darmo", re.I)


def _oblicz(km, z_zielonej_gory):
    """Strona po wpisaniu liczby kilometrów, ustawieniu pola checkbox i wciśnięciu przycisku."""
    return uruchom_js("pizzeria.html", [
        ("wpisz", "input[type='number']", km),
        ("zaznacz" if z_zielonej_gory else "odznacz", "input[type='checkbox']"),
        ("klik", SEL_PRZYCISK),
    ])


def _dowoz(koszt=r"\d+"):
    return re.compile(rf"Dow[óo]z b[ęe]dzie Ci[ęe] kosztowa[łl]:? ?{koszt}(?:[.,]0+)? ?z[łl]otych", re.I)


def _nie_wysyla(strona):
    if strona.blad:
        return False, strona.blad
    return not strona.wyslano, "przycisk wysyła formularz, więc strona się przeładowuje i wynik znika"


s_darmo = _oblicz(5, True)
s_5km = _oblicz(5, False)
s_8km = _oblicz(8, False)

kryterium(
    "R.4.1",
    "Skrypt napisano w języku JavaScript",
    wszystkie(html_skrypt("pizzeria.html"), js_istnieje("pizzeria.html")),
)

kryterium(
    "R.4.2",
    "Obsługa zdarzenia kliknięcia przycisku przypisująca funkcję zdefiniowaną w skrypcie",
    wszystkie(
        js_funkcja("pizzeria.html"),
        html_zdarzenie("pizzeria.html", SEL_PRZYCISK, "onclick", istnieje_funkcja=True),
    ),
)

kryterium(
    "R.4.3",
    "Skrypt odczytuje dane z pola numerycznego (.value)",
    js_zawiera("pizzeria.html", r"\.value\b", regex=True),
)

kryterium(
    "R.4.4",
    "Skrypt odczytuje dane z pola typu checkbox (.checked)",
    js_zawiera("pizzeria.html", r"\.checked\b", regex=True),
)

kryterium(
    "R.4.5",
    "Zaznaczony checkbox: pod przyciskiem tekst 'Dowieziemy Twoją pizzę za darmo'",
    wszystkie(
        html_tekst_po(s_darmo, SEL_PRZYCISK, ZA_DARMO),
        nie_(html_tekst_po(s_darmo, SEL_PRZYCISK, _dowoz()), "przy zaznaczonym polu wypisano też koszt dowozu"),
        _nie_wysyla(s_darmo),
    ),
)

kryterium(
    "R.4.6",
    "Odznaczony checkbox: koszt dowozu 2 zł za km (1 zł za km w obie strony), 'Dowóz będzie Cię kosztował … złotych'",
    wszystkie(
        html_tekst_po(s_5km, SEL_PRZYCISK, _dowoz(10)),
        html_tekst_po(s_8km, SEL_PRZYCISK, _dowoz(16)),
        nie_(html_tekst_po(s_5km, SEL_PRZYCISK, ZA_DARMO), "przy odznaczonym polu wypisano darmowy dowóz"),
        _nie_wysyla(s_5km),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
