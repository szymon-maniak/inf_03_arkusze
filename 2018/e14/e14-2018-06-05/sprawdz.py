"""Sprawdzarka e14-2018-06-05."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2018-06-05")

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

recznie("R.1.3", "Na obrazie dwie litery DW przesunięte w pionie (D wyżej niż W) i nachodzące na siebie")
recznie("R.1.4", "Litery zapisano czcionką typu Sans Serif, kolor wypełnienia niebieski")
recznie("R.1.5", "Na kształtach liter wykonano funkcję wykluczenia (część wspólna nie jest wypełniona kolorem niebieskim)")
recznie("R.1.6", "Obrączki umieszczono za literami")

# ---------------------------------------------------------------------------
# R.2 Rezultat 2: Witryna internetowa
# ---------------------------------------------------------------------------

b_baner = blok("wesela.html", zawiera_selektor="h1")
b_lewy = blok("wesela.html", zawiera_tekst="Przemysłowa")
b_srodkowy = blok("wesela.html", zawiera_selektor="ul")
b_prawy = blok("wesela.html", zawiera_tekst="czytaj regulamin")
b_dolny = blok("wesela.html", zawiera_selektor="input[type='number']")
b_stopka = blok("wesela.html", zawiera_tekst="Stronę internetową opracował")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 6 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Witryna zapisana w pliku wesela.html z kodowaniem polskich znaków",
    wszystkie(
        plik_istnieje("wesela.html"),
        html5("wesela.html", wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False),
    ),
)

kryterium(
    "R.2.2",
    "Tytuł strony: 'Dom Weselny'",
    html_tytul("wesela.html", "Dom Weselny"),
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
    "Baner h1 'Dom Weselny zorganizuje wesele za Ciebie', min. jeden h2 w panelach, w lewym 2 paragrafy z adresem",
    wszystkie(
        html_tekst(b_baner, "h1", "Dom Weselny zorganizuje wesele za Ciebie"),
        ktorykolwiek(
            html_tekst(b_lewy, "h2", "Dom Weselny"),
            html_tekst(b_srodkowy, "h2", "Oferujemy"),
            html_tekst(b_dolny, "h2", "Ile będzie kosztowało moje wesele?"),
        ),
        html_element(b_lewy, "p", min_ile=2),
        html_tekst(b_lewy, "p", ["ul. Przemysłowa 5", "Kalisz"]),
    ),
)

kryterium(
    "R.2.5",
    "W banerze co najmniej jeden obraz logo.png o wysokości 70px (ustawionej w dowolny sposób)",
    wszystkie(
        html_atrybut(b_baner, "img", "src", "logo.png"),
        ktorykolwiek(
            html_atrybut(b_baner, "img[src='logo.png']", "height", ("70", "70px")),
            css_dla("styl5.css", b_baner, "height", "70px", selektor_html="img"),
        ),
    ),
)

kryterium(
    "R.2.6",
    "Przynajmniej jeden działający odsyłacz: 'Pobierz logo' (lewy -> logo.png) lub 'czytaj regulamin' (prawy -> Regulamin.txt)",
    ktorykolwiek(
        wszystkie(
            html_link(b_lewy, href="logo.png", tekst="Pobierz logo", wzgledna=True),
            plik_istnieje("logo.png"),
        ),
        wszystkie(
            html_link(b_prawy, href="Regulamin.txt", tekst="czytaj regulamin", wzgledna=True),
            plik_istnieje("Regulamin.txt"),
        ),
    ),
)

kryterium(
    "R.2.7",
    "W panelu środkowym lista punktowana ul z 3 elementami: Wesela, Bankiety, Konferencje",
    wszystkie(
        html_element(b_srodkowy, "ul li", dokladnie=3),
        html_tekst(b_srodkowy, "ul li", ["Wesela", "Bankiety", "Konferencje"]),
    ),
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
        if normalizuj_tekst(et) == normalizuj_tekst("Oblicz koszt"):
            return True, ""
    return False, "brak przycisku o treści 'Oblicz koszt'"


kryterium(
    "R.2.9",
    "Pod polami przycisk o treści 'Oblicz koszt'",
    wszystkie(
        _sprawdz_przycisk(),
        html_kolejnosc(b_dolny, ["input[type='number']", "input[type='checkbox']", "button, input[type='button'], input[type='submit']"]),
    ),
)


def _sprawdz_stopke():
    if b_stopka.tag is None:
        return False, "nie znaleziono stopki"
    txt = b_stopka.tag.get_text(" ", strip=True)
    if normalizuj_tekst("Stronę internetową opracował:") not in normalizuj_tekst(txt):
        return False, f"w stopce brak napisu 'Stronę internetową opracował:' (jest: {txt!r})"
    po = txt.split(":", 1)[1].strip() if ":" in txt else ""
    if not po:
        return False, "w stopce brak numeru PESEL / danych autora"
    ma_pochylenie = bool(b_stopka.tag.find(["i", "em"])) or css_dla("styl5.css", b_stopka, "font-style", "italic")[0]
    if not ma_pochylenie:
        return False, "numer PESEL w stopce nie jest pochylony (<i> / <em> / font-style: italic)"
    return True, ""


kryterium(
    "R.2.10",
    "Stopka: 'Stronę internetową opracował:' + pochylony numer PESEL",
    _sprawdz_stopke(),
)

# ---------------------------------------------------------------------------
# R.3 Rezultat 3: Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.3.1",
    "Styl CSS w pliku styl5.css, jedyne źródło formatowania",
    html_arkusz_css("wesela.html", "styl5.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

kryterium(
    "R.3.2",
    "Kolory tła: baner/stopka #1C59A7, lewy #3A70B5, środkowy #5A8AC8, prawy/dolny #86ACDD",
    wszystkie(
        css_dla("styl5.css", b_baner, "background-color", "#1C59A7"),
        css_dla("styl5.css", b_stopka, "background-color", "#1C59A7"),
        css_dla("styl5.css", b_lewy, "background-color", "#3A70B5"),
        css_dla("styl5.css", b_srodkowy, "background-color", "#5A8AC8"),
        css_dla("styl5.css", b_prawy, "background-color", "#86ACDD"),
        css_dla("styl5.css", b_dolny, "background-color", "#86ACDD"),
    ),
)

kryterium(
    "R.3.3",
    "Wyrównanie tekstu do środka dla banera, panelu prawego i dolnego",
    wszystkie(
        css_dla("styl5.css", b_baner, "text-align", "center"),
        css_dla("styl5.css", b_prawy, "text-align", "center"),
        css_dla("styl5.css", b_dolny, "text-align", "center"),
    ),
)

kryterium(
    "R.3.4",
    "Biały kolor czcionki dla banera i stopki",
    wszystkie(
        css_dla("styl5.css", b_baner, "color", "white"),
        css_dla("styl5.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.3.5",
    "Wysokość: baner 80px, panele lewy/środkowy/prawy 200px, dolny 300px",
    wszystkie(
        css_dla("styl5.css", b_baner, "height", "80px"),
        css_dla("styl5.css", b_lewy, "height", "200px"),
        css_dla("styl5.css", b_srodkowy, "height", "200px"),
        css_dla("styl5.css", b_prawy, "height", "200px"),
        css_dla("styl5.css", b_dolny, "height", "300px"),
    ),
)

kryterium(
    "R.3.6",
    "Szerokość: panel lewy i środkowy 33%, prawy 34%",
    wszystkie(
        css_dla("styl5.css", b_lewy, "width", "33%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_srodkowy, "width", "33%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_prawy, "width", "34%", akceptuj_flex_grid=True),
    ),
)

_ZOLTE = ("yellow", "gold", "lightyellow", "lemonchiffon", "khaki", "palegoldenrod", "goldenrod")
_NIEBIESKIE = (
    "blue", "darkblue", "mediumblue", "navy", "royalblue", "dodgerblue",
    "deepskyblue", "steelblue", "cornflowerblue", "skyblue", "lightskyblue", "midnightblue",
)

kryterium(
    "R.3.7",
    "Styl odsyłacza wyłącznie w panelu prawym: tło żółte, kolor niebieski, padding 10px (nie dotyczy innych odsyłaczy)",
    wszystkie(
        css_dla("styl5.css", b_prawy, "background-color", _ZOLTE, selektor_html="a"),
        css_dla("styl5.css", b_prawy, "color", _NIEBIESKIE, selektor_html="a"),
        css_dla("styl5.css", b_prawy, "padding", "10px", selektor_html="a"),
        nie_(
            css_dla("styl5.css", b_lewy, "background-color", _ZOLTE, selektor_html="a"),
            "styl odsyłacza zmienia także tło linku w panelu lewym",
        ),
        nie_(
            css_dla("styl5.css", b_lewy, "padding", "10px", selektor_html="a"),
            "styl odsyłacza zmienia także padding linku w panelu lewym",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.4 Rezultat 4: Skrypt (JavaScript)
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Skrypt napisano w języku JavaScript",
    wszystkie(html_skrypt("wesela.html"), js_istnieje("wesela.html")),
)

kryterium(
    "R.4.2",
    "Obsługa zdarzenia kliknięcia przycisku przypisująca funkcję zdefiniowaną w skrypcie",
    wszystkie(
        js_funkcja("wesela.html"),
        html_zdarzenie("wesela.html", "button, input[type='button'], input[type='submit']", "onclick"),
    ),
)

kryterium(
    "R.4.3",
    "Skrypt odczytuje dane z pola numerycznego (.value)",
    js_zawiera("wesela.html", r"\.value\b", regex=True),
)

kryterium(
    "R.4.4",
    "Skrypt odczytuje dane z pola typu checkbox (.checked)",
    js_zawiera("wesela.html", r"\.checked\b", regex=True),
)

kryterium(
    "R.4.5",
    "Skrypt oblicza koszt wesela dla liczby gości (100 zł za gościa)",
    js_zawiera("wesela.html", r"(\*\s*100\b|\b100\s*\*)", regex=True),
)

kryterium(
    "R.4.6",
    "Skrypt powiększa koszt wesela o 30% w przypadku zaznaczonego pola checkbox",
    wszystkie(
        js_zawiera("wesela.html", r"\bif\s*\(", regex=True),
        js_zawiera("wesela.html", r"(1\.3\b|0\.3\b|\b30\s*/\s*100|\b130\b)", regex=True),
    ),
)

kryterium(
    "R.4.7",
    "Wynik wypisywany pod przyciskiem: 'Koszt Twojego wesela to ... złotych'",
    wszystkie(
        js_zawiera("wesela.html", r"(innerHTML|textContent|innerText)", regex=True),
        js_zawiera("wesela.html", r"Koszt Twojego wesela to", regex=True, bez_wielkosci=True),
        js_zawiera("wesela.html", r"z[łl]otych", regex=True, bez_wielkosci=True),
        html_kolejnosc(b_dolny, ["button, input[type='button'], input[type='submit']", "p"]),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
