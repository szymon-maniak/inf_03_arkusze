"""Sprawdzarka e14-2020-01-02."""

import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup
from PIL import Image as _Image

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2020-01-02", bez_komentarzy=True)

CSS = "styl9.css"
STRONY = ("index.html", "zamowienie.html")
Z = "zamowienie.html"
_ROZ = Path(__file__).resolve().parent / (sys.argv[1] if len(sys.argv) > 1 else "rozwiazanie")


def _kt(f, strony=STRONY):
    """Kryterium spełnione na przynajmniej jednej ze stron."""
    return ktorykolwiek(*[f(s) for s in strony])


# ---------------------------------------------------------------------------
# R.1 Grafika
# ---------------------------------------------------------------------------

_FMT = ("PNG", "GIF", "WEBP", "TIFF")

kryterium(
    "R.1.1",
    "Przynajmniej jedno ze zdjęć: cukierki1 lub logo zapisane w formacie umożliwiającym przezroczystość (np. PNG)",
    ktorykolwiek(obraz("cukierki1.png", format=_FMT), obraz("logo.png", format=_FMT)),
)


def _gorna_przezroczysta():
    ok, pow_ = plik_istnieje("cukierki1.png")
    if not ok:
        return False, pow_
    im = _Image.open(_ROZ / "cukierki1.png").convert("RGBA")
    pix = im.load()
    gorne = [pix[x, y][3] for x in range(im.width) for y in range(im.height // 8)]
    if sum(1 for a in gorne if a == 0) < 0.5 * len(gorne):
        return False, "górna część obrazu cukierki1 nie jest przezroczysta"
    dolne = [pix[x, y][3] for x in range(im.width) for y in range(im.height * 3 // 4, im.height)]
    if sum(1 for a in dolne if a > 0) < 0.3 * len(dolne):
        return False, "dolna część obrazu cukierki1 (żelki) jest przezroczysta"
    return True, ""


kryterium("R.1.2", "Zdjęcie cukierki1: przezroczyste w górnej części (miejsce białego tła nad cukierkami)", _gorna_przezroczysta())
recznie("R.1.3", "Logo zawiera zielonego żelka w kształcie misia, żadne inne żelki nie są widoczne")
recznie("R.1.4", "Logo: napis 'Fabryka' nad żelkiem i 'żelków' pod żelkiem")
recznie("R.1.5", "Napisy czcionką bezszeryfową, kolor zielony, kontur czarny")
kryterium("R.1.6", "Plik z logo ma przezroczyste tło", obraz("logo.png", przezroczyste=True))
kryterium("R.1.7", "Wysokość logo wynosi 180px", obraz("logo.png", wysokosc=180))
kryterium("R.1.8", "Zdjęcie cukierki3.jpg: 533 x 400px (±2px)", obraz("cukierki3.jpg", szerokosc=533, wysokosc=400, tolerancja=2))

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------


def _bloki(s):
    return {
        "g1": blok(s, zawiera_selektor="img[src='logo.png']"),
        "g2": blok(s, zawiera_selektor="a[href='zamowienie.html']"),
        "baner": blok(s, zawiera_selektor="h2"),
        "lewy": blok(s, zawiera_selektor="h1"),
        "prawy": blok(s, zawiera_selektor="img[src='cukierki3.jpg']") if s == "index.html" else blok(s, zawiera_selektor="input[type='number']"),
        "stopka": blok(s, zawiera_tekst="Autor strony"),
    }


B = {s: _bloki(s) for s in STRONY}
BI = B["index.html"]
BZ = B["zamowienie.html"]


def _rozne(b):
    tagi = [b[k].tag for k in ("g1", "g2", "baner", "lewy", "prawy", "stopka")]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 6 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Pliki index.html i zamowienie.html; kodowanie polskich znaków przynajmniej na jednej stronie",
    wszystkie(pliki_istnieja(*STRONY), _kt(lambda s: html5(s, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False))),
)
kryterium("R.2.2", "Przynajmniej jedna strona z tytułem 'Fabryka żelków'", _kt(lambda s: html_tytul(s, "Fabryka żelków")))

_wyn = [_rozne(B[s]) for s in STRONY]
_opis_23 = "Podział na bloki: dwa górne, baner, dwa główne (lewy i prawy), stopka (znaczniki sekcji)"
if any(w[0] for w in _wyn):
    recznie("R.2.3", _opis_23)
else:
    kryterium("R.2.3", _opis_23, (False, _wyn[0][1]))

kryterium(
    "R.2.4",
    "Na jednej stronie: baner h2 'Nasza oferta' lub 'Zamów nasz produkt' oraz blok lewy h1 'Oferta'",
    _kt(
        lambda s: wszystkie(
            ktorykolwiek(html_tekst(B[s]["baner"], "h2", "Nasza oferta"), html_tekst(B[s]["baner"], "h2", "Zamów nasz produkt")),
            html_tekst(B[s]["lewy"], "h1", "Oferta"),
        )
    ),
)


def _tabela(s):
    l = B[s]["lewy"]
    if l.tag is None:
        return False, f"{s}: nie znaleziono bloku lewego"
    t = l.tag.find("table")
    if t is None:
        return False, f"{s}: brak tabeli w bloku lewym"
    wiersze = t.find_all("tr")
    if len(wiersze) != 2 or any(len(w.find_all("td")) != 2 for w in wiersze):
        return False, f"{s}: tabela nie ma rozmiaru 2x2 (tr, td)"
    return True, ""


kryterium(
    "R.2.5",
    "Blok lewy: tabela 2x2 (table, tr, td) z napisami 'Kształty' i 'Kolory'",
    _kt(lambda s: wszystkie(_tabela(s), html_tekst(B[s]["lewy"], "table td", ["Kształty", "Kolory"]))),
)

kryterium(
    "R.2.6",
    "Lista numerowana (ol, li): miś, żabka, serce lub czerwony, niebieski, żółty, inny",
    _kt(
        lambda s: ktorykolwiek(
            wszystkie(html_element(B[s]["lewy"], "ol li", min_ile=3), html_tekst(B[s]["lewy"], "ol li", ["miś", "żabka", "serce"])),
            wszystkie(html_element(B[s]["lewy"], "ol li", min_ile=4), html_tekst(B[s]["lewy"], "ol li", ["czerwony", "niebieski", "żółty", "inny"])),
        )
    ),
)

kryterium(
    "R.2.7",
    "index.html: logo w górnym bloku po lewej, cukierki3.jpg w bloku głównym po prawej",
    wszystkie(html_atrybut(BI["g1"], "img", "src", "logo.png"), html_atrybut(BI["prawy"], "img", "src", "cukierki3.jpg")),
)

kryterium(
    "R.2.8",
    "Przynajmniej jeden obraz z tekstem alternatywnym: logo – 'logo fabryki', cukierki3.jpg – 'Nasze wyroby'",
    ktorykolwiek(
        _kt(lambda s: html_atrybut(B[s]["g1"], "img[src='logo.png']", "alt", "logo fabryki")),
        html_atrybut(BI["prawy"], "img[src='cukierki3.jpg']", "alt", "Nasze wyroby"),
    ),
)

kryterium(
    "R.2.9",
    "zamowienie.html: cztery pola edycyjne",
    html_element(BZ["prawy"], "input:not([type='button']):not([type='submit']):not([type='reset'])", dokladnie=4),
)


def _stopka_italic(s):
    b = B[s]["stopka"]
    ok, powod = html_podpis(b, None, "Autor strony:")
    if not ok:
        return False, powod
    if css_dla(CSS, b, "font-style", "italic")[0]:
        return True, ""
    # znacznik, w którym jest PESEL: i, em albo inny z odpowiednim stylem
    style = [t for t in {e.name for e in b.tag.select("*")} if css_dla(CSS, b, "font-style", "italic", selektor_html=t)[0]]
    znaczniki = ", ".join(["i, em", *style])
    if any(html_podpis(ElementRef(b.strona, el), None, "Autor strony:")[0] for el in b.tag.select(znaczniki)):
        return True, ""  # cały tekst stopki razem z numerem
    return html_podpis(b, None, "Autor strony:", znaczniki)


kryterium("R.2.10", "Stopka: 'Autor strony:' + pochylony numer PESEL", _kt(_stopka_italic))

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Na przynajmniej jednej stronie działające odnośniki: logo -> index.html, 'Zamówienie' -> zamowienie.html",
    _kt(
        lambda s: wszystkie(
            html_link(B[s]["g1"], href="index.html", wzgledna=True, zawiera_img="logo.png"),
            html_link(B[s]["g2"], href="zamowienie.html", tekst="Zamówienie", wzgledna=True),
            plik_istnieje("zamowienie.html"),
        )
    ),
)

kryterium(
    "R.3.3",
    "Wybranie odnośnika z logiem otwiera index.html, a 'Zamówienie' – zamowienie.html",
    wszystkie(
        ktorykolwiek(html_link(BI["g1"], href="index.html", zawiera_img="logo.png"), html_link(BI["g1"], href="index.html", tekst="logo fabryki")),
        html_link(BI["g2"], href="zamowienie.html", tekst="Zamówienie"),
    ),
)

kryterium("R.3.4", "Przynajmniej jedno pole edycyjne typu number", html_element(BZ["prawy"], "input[type='number']", min_ile=1))


# Strona po wciśnięciu przycisku „Zamów” dla różnych numerów kształtu i kolorów RGB
PRZYCISKI = "button, input[type='button'], input[type='submit']"
POLA = "input:not([type='button']):not([type='submit']):not([type='reset'])"
ZAMOWIENIA = {
    "miś": (1, (10, 20, 30)),
    "żabka": (2, (200, 100, 50)),
    "serce": (3, (0, 255, 127)),
    "inny kształt": (7, (90, 0, 160)),
}


def _przycisk(strona, tekst):
    """Przycisk o podanej treści i jego numer wśród wszystkich przycisków na stronie."""
    for nr, el in enumerate(strona.soup.select(PRZYCISKI)):
        if normalizuj_tekst(el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)) == normalizuj_tekst(tekst):
            return el, nr
    return None, None


def _zamow(ksztalt, rgb):
    """Wpisuje numer kształtu oraz R, G, B i wciska przycisk „Zamów”."""
    if BZ["prawy"].tag is None:
        return Strona(Z, "", kod_http=0, blad=f"{Z}: nie znaleziono bloku z polami edycyjnymi")
    _, nr = _przycisk(BZ["prawy"].strona, "Zamów")
    if nr is None:
        return Strona(Z, "", kod_http=0, blad=f"{Z}: brak przycisku 'Zamów'")
    return uruchom_js(Z, [*[("wpisz", (POLA, i), w) for i, w in enumerate((ksztalt, *rgb))], ("klik", (PRZYCISKI, nr))])


WYNIKI = {nazwa: _zamow(ksztalt, rgb) for nazwa, (ksztalt, rgb) in ZAMOWIENIA.items()}


def _przycisk_zamow():
    """Czy skrypt wywołuje właśnie przycisk „Zamów”, umieszczony pod polami edycyjnymi?"""
    if BZ["prawy"].tag is None:
        return False, "nie znaleziono bloku prawego"
    strona = BZ["prawy"].strona
    przycisk, _ = _przycisk(strona, "Zamów")
    if przycisk is None or not any(p is BZ["prawy"].tag for p in przycisk.parents):
        return False, "brak przycisku 'Zamów'"
    wczesniej = {id(el) for el in przycisk.find_all_previous("input")}
    if not all(id(p) in wczesniej for p in BZ["prawy"].tag.select(POLA)):
        return False, "przycisk '@Z@' nie jest pod polami edycyjnymi"
    if przycisk.get("onclick"):
        sam_przycisk = ElementRef(strona, BeautifulSoup(str(przycisk), "html.parser"), "przycisk 'Zamów'")
        return html_zdarzenie(sam_przycisk, PRZYCISKI, "onclick", istnieje_funkcja=True)
    # Zdarzenie podpięte w skrypcie (addEventListener) - wciśnięcie tego przycisku ma zmienić stronę
    po = next(iter(WYNIKI.values()))
    if po.blad:
        return False, po.blad
    return po.soup.body.get_text() != strona.soup.body.get_text(), "wciśnięcie przycisku 'Zamów' nie wywołuje skryptu"


kryterium(
    "R.3.5",
    "Pod polami przycisk 'Zamów' wywołujący skrypt",
    _przycisk_zamow(),
)

kryterium(
    "R.3.6",
    "Połączenie z arkuszem styl9.css, formatowanie jedynie z CSS",
    _kt(lambda s: html_arkusz_css(s, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True)),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

GORNE = (BI["g1"], BI["g2"])
GLOWNE = (BI["lewy"], BI["prawy"])
_ROZ_ = "rgb(197, 85, 160)"
_JASNY = "rgb(246, 226, 222)"
_NIEB = ("blue", "darkblue", "mediumblue", "navy", "royalblue", "dodgerblue", "deepskyblue", "steelblue", "cornflowerblue", "skyblue", "lightskyblue", "midnightblue", "lightblue")

kryterium("R.4.1", "Krój czcionki Georgia dla całej strony", css(CSS, ("*", "body", "html"), "font-family", "Georgia"))

kryterium(
    "R.4.2",
    "Tło: bloki górne i główne rgb(197, 85, 160); baner i stopka rgb(246, 226, 222)",
    wszystkie(
        *[css_dla(CSS, b, "background-color", _ROZ_) for b in (*GORNE, *GLOWNE)],
        css_dla(CSS, BI["baner"], "background-color", _JASNY),
        css_dla(CSS, BI["stopka"], "background-color", _JASNY),
    ),
)

kryterium("R.4.3", "Biały kolor czcionki: bloki główne", wszystkie(*[css_dla(CSS, b, "color", "white") for b in GLOWNE]))

kryterium(
    "R.4.4",
    "Wysokość: bloki górne 180px, baner i stopka 100px, bloki główne 400px",
    wszystkie(
        *[css_dla(CSS, b, "height", "180px") for b in GORNE],
        css_dla(CSS, BI["baner"], "height", "100px"),
        css_dla(CSS, BI["stopka"], "height", "100px"),
        *[css_dla(CSS, b, "height", "400px") for b in GLOWNE],
    ),
)

kryterium(
    "R.4.5",
    "Szerokość 50%: bloki górne i główne",
    wszystkie(*[css_dla(CSS, b, "width", "50%", akceptuj_flex_grid=True) for b in (*GORNE, *GLOWNE)]),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka: bloki górne, baner, stopka",
    wszystkie(*[css_dla(CSS, b, "text-align", "center") for b in (*GORNE, BI["baner"], BI["stopka"])]),
)

kryterium(
    "R.4.7",
    "Padding 10px: baner i stopka",
    wszystkie(css_dla(CSS, BI["baner"], "padding", "10px"), css_dla(CSS, BI["stopka"], "padding", "10px")),
)

_URL1 = ['url("cukierki1.png")', "url(cukierki1.png)", "url('cukierki1.png')"]


def _styl_zamowienie():
    g = BI["g2"]
    tlo = ktorykolwiek(
        css_dla(CSS, g, "background-image", _URL1, selektor_html="a"),
        css_dla(CSS, g, "background", _URL1, selektor_html="a"),
    )[0]
    if not tlo:
        return False, "odnośnik Zamówienie nie ma tła w postaci obrazu cukierki1 (background-image)"
    cechy = {
        "padding-right 70px": css_dla(CSS, g, "padding-right", "70px", selektor_html="a")[0],
        "padding-bottom 120px": css_dla(CSS, g, "padding-bottom", "120px", selektor_html="a")[0],
        "font-size 150%": css_dla(CSS, g, "font-size", "150%", selektor_html="a")[0],
        "text-decoration none": css_dla(CSS, g, "text-decoration", "none", selektor_html="a")[0],
    }
    ile = 1 + sum(cechy.values())
    if ile < 4:
        return False, f"odnośnik Zamówienie: spełniono {ile} z 5 cech (wymagane 4 w tym background-image): brak {', '.join(k for k, v in cechy.items() if not v)}"
    wspolne = [
        f"{w}: {v}"
        for w, v in (("background-image", _URL1), ("background", _URL1), ("padding-right", "70px"), ("padding-bottom", "120px"), ("font-size", "150%"), ("text-decoration", "none"))
        if css_dla(CSS, BI["g1"], w, v, selektor_html="a")[0]
    ]
    if wspolne:
        return False, f"styl odnośnika Zamówienie zmienia także odnośnik z logo: {wspolne[0]}"
    return True, ""


kryterium(
    "R.4.8",
    "Odnośnik Zamówienie (tylko ten): tło obraz cukierki1, padding prawy 70px, dolny 120px, font-size 150%, bez podkreślenia (min. 4 z 5, w tym background-image)",
    _styl_zamowienie(),
)

kryterium(
    "R.4.9",
    "Tabela i komórki: obramowanie 2px ciągłe niebieskie, margines zewnętrzny 20px, wewnętrzny 10px",
    wszystkie(
        *[
            wszystkie(
                ktorykolwiek(
                    css_dla(CSS, BI["lewy"], "border", [f"2px solid {k}" for k in _NIEB], selektor_html=sel),
                    wszystkie(
                        css_dla(CSS, BI["lewy"], "border-width", "2px", selektor_html=sel),
                        css_dla(CSS, BI["lewy"], "border-style", "solid", selektor_html=sel),
                        css_dla(CSS, BI["lewy"], "border-color", _NIEB, selektor_html=sel),
                    ),
                ),
                css_dla(CSS, BI["lewy"], "margin", "20px", selektor_html=sel),
                css_dla(CSS, BI["lewy"], "padding", "10px", selektor_html=sel),
            )
            for sel in ("table", "td")
        ]
    ),
)

kryterium(
    "R.4.10",
    "Nagłówek h2: odległość między literami 10px, rozmiar czcionki 200%",
    wszystkie(
        css_dla(CSS, BI["baner"], "letter-spacing", "10px", selektor_html="h2"),
        css_dla(CSS, BI["baner"], "font-size", "200%", selektor_html="h2"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt (JavaScript, zamowienie.html)
# ---------------------------------------------------------------------------

kryterium("R.5.1", "Skrypt napisano w języku JavaScript", wszystkie(html_skrypt(Z), js_istnieje(Z), js_funkcja(Z)))


def _wzorzec(nazwa):
    """Wyświetlany tekst z tolerancją dla polskich znaków, wielkości liter i cudzysłowów."""
    tekst = "".join({"ó": "[óo]", "ł": "[łl]", "ś": "[śs]", "ż": "[żz]", " ": r"\W+"}.get(z, z) for z in f"Zamówiłeś żelka {nazwa}")
    return re.compile(rf"(?<!\w){tekst}(?!\w)", re.I)


def _tekst_na_stronie(nazwa):
    """Czy po wpisaniu numeru kształtu na stronie jest właściwy tekst?"""
    strona = WYNIKI[nazwa]
    if strona.blad:
        return False, strona.blad
    return html_tekst_po(strona, "head", _wzorzec(nazwa))[0], f"po wpisaniu kształtu {ZAMOWIENIA[nazwa][0]} brak tekstu 'Zamówiłeś żelka: {nazwa}'"


def _tekst_w_akapicie(nazwa):
    """Czy tekst jest widoczny w akapicie poniżej przycisku „Zamów”?"""
    strona = WYNIKI[nazwa]
    if strona.blad:
        return False, strona.blad
    if strona.wyslano:
        return False, "przycisk wysyła formularz, więc strona się przeładowuje i tekst znika"
    przycisk, _ = _przycisk(strona, "Zamów")
    for p in przycisk.find_all_next("p") if przycisk is not None else []:
        akapit = ElementRef(strona, p, "akapit pod przyciskiem")
        if html_tekst(akapit, None, _wzorzec(nazwa))[0]:
            return js_styl(akapit, None, "widoczny", "tak")
    return False, f"w akapicie poniżej przycisku 'Zamów' brak tekstu 'Zamówiłeś żelka: {nazwa}'"


def _kolor_przycisku(nazwa):
    """Czy przycisk „Wybrany kolor” ma tło zgodne z wpisanymi wartościami RGB?"""
    strona = WYNIKI[nazwa]
    if strona.blad:
        return False, strona.blad
    if strona.wyslano:
        return False, "przycisk wysyła formularz, więc strona się przeładowuje i kolor znika"
    przycisk, _ = _przycisk(strona, "Wybrany kolor")
    if przycisk is None:
        return False, "brak przycisku 'Wybrany kolor'"
    return js_styl(ElementRef(strona, przycisk, "przycisk 'Wybrany kolor'"), None, "background-color", "rgb({}, {}, {})".format(*ZAMOWIENIA[nazwa][1]))


kryterium(
    "R.5.2",
    "Skrypt pobiera numer kształtu i wyświetla 'Zamówiłeś żelka: ' + miś / żabka / serce / inny kształt",
    wszystkie(*[_tekst_na_stronie(nazwa) for nazwa in ZAMOWIENIA]),
)

kryterium(
    "R.5.3",
    "Tekst wyświetlony w akapicie poniżej przycisku 'Zamów'",
    wszystkie(*[_tekst_w_akapicie(nazwa) for nazwa in ZAMOWIENIA]),
)

kryterium(
    "R.5.4",
    "Skrypt pobiera wartości RGB i zmienia tło przycisku 'Wybrany kolor' na odpowiadający kolor",
    wszystkie(*[_kolor_przycisku(nazwa) for nazwa in ZAMOWIENIA]),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
