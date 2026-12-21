"""Sprawdzarka e14-2019-01-04."""

import sys
from pathlib import Path

from PIL import Image as _Image

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-01-04")

CSS = "styl4.css"
STRONY = ("index.html", "zamowienia.html")
_FOLDER = Path(__file__).resolve().parent / (sys.argv[1] if len(sys.argv) > 1 else "rozwiazanie")


def _kt(f):
    """Kryterium spełnione na przynajmniej jednej ze stron głównych."""
    return ktorykolwiek(*[f(s) for s in STRONY])


# ---------------------------------------------------------------------------
# R.1 Grafika
# ---------------------------------------------------------------------------

kryterium(
    "R.1.1",
    "Obraz logo przeskalowany z zachowaniem proporcji: wysokość 100px, szerokość 180px (±5px)",
    obraz("logo.png", szerokosc=180, wysokosc=100, tolerancja=5),
)


def _kawa():
    for nazwa in ("kawa.png", "kawa.gif", "kawa.webp", "kawa.tif", "kawa.tiff"):
        if (_FOLDER / nazwa).is_file():
            try:
                im = _Image.open(_FOLDER / nazwa)
                im.load()
            except Exception as e:
                return False, f"nie można otworzyć {nazwa}: {e}"
            if im.height > 400:
                return False, f"{nazwa}: wysokość {im.height}px, dopuszczalne maks. 400px"
            return True, ""
    return False, "brak obrazu kawa w formacie umożliwiającym przezroczystość (PNG/GIF/WEBP)"


kryterium("R.1.2", "Obraz kawa w formacie z przezroczystością (np. PNG), wysokość nie większa niż 400px", _kawa())

kryterium("R.1.3", "Obraz kawa jest przezroczysty", obraz("kawa.png", przezroczyste=True))

recznie("R.1.4", "Na obrazie kompletna filiżanka i imbryk (imbryk po prawej, obrócony tak, jakby wlewał do filiżanki)")
recznie("R.1.5", "Na obrazie brązowy napis „Poczęstuj się kawą” czcionką Serif")
recznie("R.1.6", "Tekst opisany na okręgu, okrąg niewidoczny")

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------


def _bloki(s):
    return {
        "logo": blok(s, zawiera_selektor="img[src='logo.png']"),
        "menu": blok(s, zawiera_selektor="a[href='blog.html']"),
        "baner": blok(s, zawiera_selektor="h1"),
        "lewy": blok(s, zawiera_selektor="ol"),
        "prawy": blok(s, zawiera_selektor="img[src='kawa.png']") if s == "index.html" else blok(s, zawiera_selektor="input[type='number']"),
        "stopka": blok(s, zawiera_tekst="Stronę przygotował"),
    }


B = {s: _bloki(s) for s in STRONY}
BI = B["index.html"]


def _rozne(b):
    tagi = [b[k].tag for k in ("logo", "menu", "baner", "lewy", "prawy", "stopka")]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 6 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Pliki index.html, zamowienia.html i blog.html; kodowanie polskich znaków w przynajmniej jednym",
    wszystkie(
        pliki_istnieja("index.html", "zamowienia.html", "blog.html"),
        ktorykolwiek(*[html5(s, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False) for s in (*STRONY, "blog.html")]),
    ),
)

kryterium("R.2.2", "Przynajmniej jedna strona z tytułem 'Hurtownia'", ktorykolwiek(*[html_tytul(s, "Hurtownia") for s in (*STRONY, "blog.html")]))

_wyn_podzialu = [_rozne(B[s]) for s in STRONY]
_opis_23 = "Podział na bloki: logo i menu, baner, lewy i prawy, stopka (znaczniki sekcji)"
if any(w[0] for w in _wyn_podzialu):
    recznie("R.2.3", _opis_23)
else:
    kryterium("R.2.3", _opis_23, (False, _wyn_podzialu[0][1]))

kryterium(
    "R.2.4",
    "Baner: h1 'Hurtownia kawy', blok lewy: h2 'Oferta' (przynajmniej na jednej stronie)",
    _kt(lambda s: wszystkie(html_tekst(B[s]["baner"], "h1", "Hurtownia kawy"), html_tekst(B[s]["lewy"], "h2", "Oferta"))),
)

kryterium(
    "R.2.5",
    "Blok lewy: lista numerowana ol/li: Kawa palona Arabica, Kawa palona Robusta, Kawa bezkofeinowa, Kawa zielona",
    _kt(
        lambda s: wszystkie(
            html_element(B[s]["lewy"], "ol li", dokladnie=4),
            html_tekst(B[s]["lewy"], "ol li", ["Kawa palona Arabica", "Kawa palona Robusta", "Kawa bezkofeinowa", "Kawa zielona"]),
        )
    ),
)

kryterium(
    "R.2.6",
    "Blok logo: logo.png z alt 'hurtownia' (przynajmniej na jednej stronie)",
    _kt(lambda s: wszystkie(html_atrybut(B[s]["logo"], "img", "src", "logo.png"), html_atrybut(B[s]["logo"], "img[src='logo.png']", "alt", "hurtownia"))),
)

kryterium(
    "R.2.7",
    "Strona główna, blok prawy: obraz kawa z alt 'Poczęstuj się'",
    wszystkie(
        html_atrybut(BI["prawy"], "img", "src", ("kawa.png", "kawa.gif", "kawa.webp")),
        html_atrybut(BI["prawy"], "img", "alt", "Poczęstuj się"),
    ),
)


def _przycisk_zamow():
    b = B["zamowienia.html"]["prawy"]
    if b.tag is None:
        return False, "nie znaleziono prawego bloku na stronie zamówień"
    for el in b.tag.select("button, input[type='button'], input[type='submit']"):
        et = el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(et) == normalizuj_tekst("Zamów"):
            return True, ""
    return False, "brak przycisku 'Zamów'"


kryterium(
    "R.2.8",
    "Strona zamówień, blok prawy: dwa pola do wprowadzania danych i przycisk 'Zamów'",
    wszystkie(html_element(B["zamowienia.html"]["prawy"], "input:not([type='button']):not([type='submit'])", dokladnie=2), _przycisk_zamow()),
)


def _stopka_bold(s):
    b = B[s]["stopka"]
    if b.tag is None:
        return False, f"{s}: nie znaleziono stopki"
    txt = b.tag.get_text(" ", strip=True)
    po = txt.split(":", 1)[1].strip() if ":" in txt else ""
    if not po:
        return False, f"{s}: w stopce brak numeru PESEL / danych autora"
    if not (b.tag.find(["b", "strong"]) or css_dla(CSS, b, "font-weight", "bold")[0]):
        return False, f"{s}: PESEL w stopce nie jest pogrubiony"
    return True, ""


kryterium("R.2.9", "Stopka: 'Stronę przygotował:' + pogrubiony numer PESEL (przynajmniej na jednej stronie)", _kt(_stopka_bold))

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")


def _linki(s):
    m = B[s]["menu"]
    return wszystkie(
        html_link(m, href="index.html", tekst="Strona główna", wzgledna=True),
        html_link(m, href="zamowienia.html", tekst="Zamówienia", wzgledna=True),
        html_link(m, href="blog.html", tekst="Blog o kawie", wzgledna=True),
        html_tekst(m, "a[href*='gatunki-kawy.pl']", "Odwiedź także"),
    )


kryterium("R.3.2", "Odnośniki w menu: Strona główna, Zamówienia, Blog o kawie, Odwiedź także (gatunki-kawy.pl)", _kt(_linki))

kryterium(
    "R.3.3",
    "Odnośnik 'Odwiedź także' otwiera stronę w osobnym oknie (target=_blank)",
    _kt(lambda s: html_atrybut(B[s]["menu"], "a[href*='gatunki-kawy.pl']", "target", "_blank")),
)

kryterium(
    "R.3.4",
    "Przynajmniej jedno pole do wprowadzania danych jest typu number",
    html_element("zamowienia.html", "input[type='number']", min_ile=1),
)

kryterium(
    "R.3.5",
    "Kliknięcie przycisku wywołuje funkcję ze skryptu",
    wszystkie(js_funkcja("zamowienia.html"), html_zdarzenie("zamowienia.html", "button, input[type='button'], input[type='submit']", "onclick")),
)

kryterium(
    "R.3.6",
    "Połączenie z arkuszem styl4.css, formatowanie jedynie z CSS (na stronach głównej i zamówień)",
    wszystkie(*[html_arkusz_css(s, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True) for s in STRONY]),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium("R.4.1", "Domyślny (*) krój czcionki Arial", css(CSS, "*", "font-family", "Arial"))

_BR = "rgb(162, 117, 87)"
_CIEMNY = "rgb(74, 45, 32)"

kryterium(
    "R.4.2",
    "Tło rgb(162, 117, 87): logo, menu, lewy, prawy; rgb(74, 45, 32): baner i stopka",
    wszystkie(
        *[css_dla(CSS, BI[k], "background-color", _BR) for k in ("logo", "menu", "lewy", "prawy")],
        *[css_dla(CSS, BI[k], "background-color", _CIEMNY) for k in ("baner", "stopka")],
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki: baner, lewy, prawy, stopka",
    wszystkie(*[css_dla(CSS, BI[k], "color", "white") for k in ("baner", "lewy", "prawy", "stopka")]),
)

kryterium(
    "R.4.4",
    "Wysokość: logo i menu 100px, lewy i prawy 500px",
    wszystkie(
        *[css_dla(CSS, BI[k], "height", "100px") for k in ("logo", "menu")],
        *[css_dla(CSS, BI[k], "height", "500px") for k in ("lewy", "prawy")],
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: logo 20%, menu 80%, lewy i prawy 50%",
    wszystkie(
        css_dla(CSS, BI["logo"], "width", "20%", akceptuj_flex_grid=True),
        css_dla(CSS, BI["menu"], "width", "80%", akceptuj_flex_grid=True),
        css_dla(CSS, BI["lewy"], "width", "50%", akceptuj_flex_grid=True),
        css_dla(CSS, BI["prawy"], "width", "50%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu: baner i stopka do środka, menu do prawej",
    wszystkie(
        css_dla(CSS, BI["baner"], "text-align", "center"),
        css_dla(CSS, BI["stopka"], "text-align", "center"),
        css_dla(CSS, BI["menu"], "text-align", "right"),
    ),
)

kryterium(
    "R.4.7",
    "Padding 30px: baner i stopka",
    wszystkie(css_dla(CSS, BI["baner"], "padding", "30px"), css_dla(CSS, BI["stopka"], "padding", "30px")),
)

kryterium("R.4.8", "Selektor h1: odległość między literami 10px", css(CSS, "h1", "letter-spacing", "10px"))

_KOLOR_A = "rgb(65, 98, 85)"


def _styl_a():
    cechy = {
        "color": css(CSS, "a", "color", _KOLOR_A)[0],
        "padding": css(CSS, "a", "padding", "20px")[0],
        "margin": css(CSS, "a", "margin", "10px")[0],
        "font-size": css(CSS, "a", "font-size", "150%")[0],
        "line-height": css(CSS, "a", "line-height", "100px")[0],
        "border-width": ktorykolwiek(css(CSS, "a", "border", "1px"), css(CSS, "a", "border-width", "1px"))[0],
        "border-style": ktorykolwiek(css(CSS, "a", "border", "solid"), css(CSS, "a", "border-style", "solid"))[0],
        "border-color": ktorykolwiek(css(CSS, "a", "border", _KOLOR_A), css(CSS, "a", "border-color", _KOLOR_A))[0],
    }
    ile = sum(cechy.values())
    if ile < 4:
        return False, f"w selektorze a spełniono {ile} z 8 cech (wymagane 4): brak {', '.join(k for k, v in cechy.items() if not v)}"
    return True, ""


kryterium(
    "R.4.9",
    "Selektor a: kolor rgb(65, 98, 85), padding 20px, margin 10px, font-size 150%, line-height 100px, obramowanie 1px solid rgb(65, 98, 85) (min. 4 z 8 cech)",
    _styl_a(),
)

kryterium(
    "R.4.10",
    "Przekreślenie (line-through) tylko dla 4. elementu listy 'Kawa zielona'",
    wszystkie(
        css_dla(CSS, BI["lewy"], "text-decoration", "line-through", selektor_html="li:nth-of-type(4)"),
        *[nie_(css_dla(CSS, BI["lewy"], "text-decoration", "line-through", selektor_html=f"li:nth-of-type({i})"), f"przekreślony także element listy nr {i}") for i in (1, 2, 3)],
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt (JavaScript, zamowienia.html)
# ---------------------------------------------------------------------------

Z = "zamowienia.html"

kryterium("R.5.1", "Skrypt napisano w języku JavaScript", wszystkie(html_skrypt(Z), js_istnieje(Z)))

kryterium("R.5.2", "Skrypt pobiera wartości z pól (.value, dwa pola)", js_zawiera(Z, r"\.value\b.*\.value\b", regex=True))

kryterium(
    "R.5.3",
    "Skrypt oblicza koszt: waga * cena wg numeru kawy (1 - 5zł, 2 - 7zł, 3 - 6zł, inne - 0zł)",
    wszystkie(
        js_zawiera(Z, "*"),
        js_zawiera(Z, r"\b5\b", regex=True),
        js_zawiera(Z, r"\b7\b", regex=True),
        js_zawiera(Z, r"\b6\b", regex=True),
        ktorykolwiek(js_zawiera(Z, r"\bif\s*\(", regex=True), js_zawiera(Z, r"\bswitch\s*\(", regex=True), js_zawiera(Z, r"\[\s*\d")),
    ),
)

kryterium(
    "R.5.4",
    "Wynik wyświetlany pod przyciskiem: 'Koszt zamówienia wynosi: <koszt> zł'",
    wszystkie(
        js_zawiera(Z, r"(innerHTML|textContent|innerText)", regex=True),
        js_zawiera(Z, r"Koszt zam[óo]wienia wynosi", regex=True, bez_wielkosci=True),
        js_zawiera(Z, r"z[łl]", regex=True, bez_wielkosci=True),
        html_kolejnosc(Z, ["button, input[type='button'], input[type='submit']", "p, div, span"]),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
