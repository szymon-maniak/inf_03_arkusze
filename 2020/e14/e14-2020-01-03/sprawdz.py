"""Sprawdzarka e14-2020-01-03 (to samo zadanie co e14-2024-01-01, inna numeracja kryteriów)."""

import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2020-01-03", bez_komentarzy=True)

CSS = "styl10.css"
STRONY = ("index.html", "zamowienie.html")
Z = "zamowienie.html"


def _kt(f, strony=STRONY):
    """Kryterium spełnione na przynajmniej jednej ze stron."""
    return ktorykolwiek(*[f(s) for s in strony])


# ---------------------------------------------------------------------------
# R.1 Grafika
# ---------------------------------------------------------------------------

kryterium("R.1.1", "Plik logotyp zapisano w formacie umożliwiającym przezroczystość (np. PNG)", obraz("logotyp.png", format=("PNG", "GIF", "WEBP", "TIFF")))
kryterium("R.1.2", "Zdjęcie cukierki1.jpg zapisane w kolorach szarości", obraz("cukierki1.jpg", skala_szarosci=True))
recznie("R.1.3", "Logotyp zawiera czerwonego żelka w kształcie misia, żadne inne żelki nie są widoczne")
recznie("R.1.4", "Napis 'Cukierki' nad żelkiem opisany na kole, czcionka szeryfowa, kolor fioletowy")
kryterium("R.1.5", "Plik z logotypem ma przezroczyste tło", obraz("logotyp.png", przezroczyste=True))
kryterium("R.1.6", "Wysokość pliku z logotypem wynosi 170px", obraz("logotyp.png", wysokosc=170))
kryterium("R.1.7", "Zdjęcie cukierki3.jpg: 600 x 450px (±2px)", obraz("cukierki3.jpg", szerokosc=600, wysokosc=450, tolerancja=2))

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------


def _bloki(s):
    return {
        "g1": blok(s, zawiera_selektor="a[href='zamowienie.html']"),
        "g2": blok(s, zawiera_selektor="img[src='logotyp.png']"),
        "baner": blok(s, zawiera_selektor="h1"),
        "lewy": blok(s, zawiera_selektor="img[src='cukierki3.jpg']") if s == "index.html" else blok(s, zawiera_selektor="input[type='number']"),
        "prawy": blok(s, zawiera_selektor="table"),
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
kryterium("R.2.2", "Przynajmniej jedna strona z tytułem 'Fabryka cukierków'", _kt(lambda s: html_tytul(s, "Fabryka cukierków")))

_wyn = [_rozne(B[s]) for s in STRONY]
_opis_23 = "Podział na bloki: dwa górne, baner, dwa główne (lewy i prawy), stopka (znaczniki sekcji)"
if any(w[0] for w in _wyn):
    recznie("R.2.3", _opis_23)
else:
    kryterium("R.2.3", _opis_23, (False, _wyn[0][1]))

kryterium(
    "R.2.4",
    "Na jednej stronie: baner h1 'Słodka kraina' lub 'Strefa zamówień'; w bloku prawym h2 'Nasza oferta'",
    _kt(
        lambda s: wszystkie(
            ktorykolwiek(html_tekst(B[s]["baner"], "h1", "Słodka kraina"), html_tekst(B[s]["baner"], "h1", "Strefa zamówień")),
            html_tekst(B[s]["prawy"], "h2", "Nasza oferta"),
        )
    ),
)


def _tabela(s):
    p = B[s]["prawy"]
    if p.tag is None:
        return False, f"{s}: nie znaleziono bloku prawego"
    t = p.tag.find("table")
    if t is None:
        return False, f"{s}: brak tabeli w bloku prawym"
    wiersze = t.find_all("tr")
    if len(wiersze) != 2:
        return False, f"{s}: tabela ma {len(wiersze)} wierszy, oczekiwano 2"
    sc = [c for c in t.find_all("td") if str(c.get("rowspan", "")).strip() == "2"]
    if len(sc) != 1 or not sc[0].get_text(strip=True):
        return False, f"{s}: brak scalonej (rowspan=2) komórki z tekstem w drugiej kolumnie"
    if len(wiersze[0].find_all("td")) != 2 or len(wiersze[1].find_all("td")) != 1:
        return False, f"{s}: układ komórek tabeli niezgodny z 2x2 ze scaloną drugą kolumną"
    return True, ""


kryterium("R.2.5", "Blok prawy: tabela 2x2 ze scalonymi wierszami drugiej kolumny i tekstem (table, tr, td)", _kt(_tabela))

kryterium(
    "R.2.6",
    "Lista numerowana (ol, li): cytryna, liść, banan",
    _kt(lambda s: wszystkie(html_element(B[s]["prawy"], "ol li", dokladnie=3), html_tekst(B[s]["prawy"], "ol li", ["cytryna", "liść", "banan"]))),
)

kryterium(
    "R.2.7",
    "Logotyp w bloku górnym; na index.html obraz cukierki3.jpg w bloku głównym po lewej",
    wszystkie(
        _kt(lambda s: html_atrybut(B[s]["g2"], "img", "src", "logotyp.png")),
        html_atrybut(BI["lewy"], "img", "src", "cukierki3.jpg"),
    ),
)

kryterium(
    "R.2.8",
    "Przynajmniej jeden obraz z tekstem alternatywnym: logotyp – 'Nasze logo', cukierki3.jpg – 'Nasze cukierki'",
    ktorykolwiek(
        _kt(lambda s: html_atrybut(B[s]["g2"], "img[src='logotyp.png']", "alt", "Nasze logo")),
        html_atrybut(BI["lewy"], "img[src='cukierki3.jpg']", "alt", "Nasze cukierki"),
    ),
)

kryterium(
    "R.2.9",
    "zamowienie.html: cztery pola edycyjne",
    html_element(BZ["lewy"], "input:not([type='button']):not([type='submit']):not([type='reset'])", dokladnie=4),
)


def _stopka_bold(s):
    b = B[s]["stopka"]
    ok, powod = html_podpis(b, None, "Autor strony:")
    if not ok:
        return False, powod
    if css_dla(CSS, b, "font-weight", "bold")[0]:
        return True, ""
    # znacznik, w którym jest PESEL: b, strong albo inny z odpowiednim stylem
    style = [t for t in {e.name for e in b.tag.select("*")} if css_dla(CSS, b, "font-weight", "bold", selektor_html=t)[0]]
    znaczniki = ", ".join(["b, strong", *style])
    if any(html_podpis(ElementRef(b.strona, el), None, "Autor strony:")[0] for el in b.tag.select(znaczniki)):
        return True, ""  # cały tekst stopki razem z numerem
    return html_podpis(b, None, "Autor strony:", znaczniki)


kryterium("R.2.10", "Stopka: 'Autor strony:' + pogrubiony numer PESEL", _kt(_stopka_bold))

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Na przynajmniej jednej stronie dwa działające odnośniki (do index.html i zamowienie.html)",
    _kt(
        lambda s: wszystkie(
            html_link(B[s]["g2"], href="index.html", wzgledna=True),
            html_link(B[s]["g1"], href="zamowienie.html", wzgledna=True),
            plik_istnieje("zamowienie.html"),
        )
    ),
)

kryterium(
    "R.3.3",
    "Odnośnik z logotypem otwiera index.html, odnośnik 'Zamów cukierki' – zamowienie.html",
    wszystkie(
        ktorykolwiek(html_link(BI["g2"], href="index.html", zawiera_img="logotyp.png"), html_link(BI["g2"], href="index.html", tekst="Nasze logo")),
        html_link(BI["g1"], href="zamowienie.html", tekst="Zamów cukierki"),
    ),
)

kryterium("R.3.4", "Przynajmniej jedno pole edycyjne typu number", html_element(BZ["lewy"], "input[type='number']", min_ile=1))


# Strona po wciśnięciu przycisku „Zamówienie” dla różnych numerów kształtu i kolorów RGB
PRZYCISKI = "button, input[type='button'], input[type='submit']"
POLA = "input:not([type='button']):not([type='submit']):not([type='reset'])"
ZAMOWIENIA = {
    "cytryna": (1, (10, 20, 30)),
    "liść": (2, (200, 100, 50)),
    "banan": (3, (0, 255, 127)),
    "inny": (7, (90, 0, 160)),
}


def _przycisk(strona, tekst):
    """Przycisk o podanej treści i jego numer wśród wszystkich przycisków na stronie."""
    for nr, el in enumerate(strona.soup.select(PRZYCISKI)):
        if normalizuj_tekst(el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)) == normalizuj_tekst(tekst):
            return el, nr
    return None, None


def _zamow(ksztalt, rgb):
    """Wpisuje numer kształtu oraz R, G, B i wciska przycisk „Zamówienie”."""
    if BZ["lewy"].tag is None:
        return Strona(Z, "", kod_http=0, blad=f"{Z}: nie znaleziono bloku z polami edycyjnymi")
    _, nr = _przycisk(BZ["lewy"].strona, "Zamówienie")
    if nr is None:
        return Strona(Z, "", kod_http=0, blad=f"{Z}: brak przycisku 'Zamówienie'")
    return uruchom_js(Z, [*[("wpisz", (POLA, i), w) for i, w in enumerate((ksztalt, *rgb))], ("klik", (PRZYCISKI, nr))])


WYNIKI = {nazwa: _zamow(ksztalt, rgb) for nazwa, (ksztalt, rgb) in ZAMOWIENIA.items()}


def _przycisk_zamow():
    """Czy skrypt wywołuje właśnie przycisk „Zamówienie”?"""
    if BZ["lewy"].tag is None:
        return False, "nie znaleziono bloku lewego"
    strona = BZ["lewy"].strona
    przycisk, _ = _przycisk(strona, "Zamówienie")
    if przycisk is None or not any(p is BZ["lewy"].tag for p in przycisk.parents):
        return False, "brak przycisku 'Zamówienie'"
    if przycisk.get("onclick"):
        sam_przycisk = ElementRef(strona, BeautifulSoup(str(przycisk), "html.parser"), "przycisk 'Zamówienie'")
        return html_zdarzenie(sam_przycisk, PRZYCISKI, "onclick", istnieje_funkcja=True)
    # Zdarzenie podpięte w skrypcie (addEventListener) - wciśnięcie tego przycisku ma zmienić stronę
    po = next(iter(WYNIKI.values()))
    if po.blad:
        return False, po.blad
    return po.soup.body.get_text() != strona.soup.body.get_text(), "wciśnięcie przycisku 'Zamówienie' nie wywołuje skryptu"


kryterium(
    "R.3.5",
    "Przycisk 'Zamówienie' wywołuje skrypt",
    _przycisk_zamow(),
)

kryterium(
    "R.3.6",
    "Połączenie z arkuszem styl10.css, formatowanie jedynie z CSS",
    _kt(lambda s: html_arkusz_css(s, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True)),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

GORNE = (BI["g1"], BI["g2"])
GLOWNE = (BI["lewy"], BI["prawy"])
_ZIEL = "rgb(146, 184, 112)"
_BRAZ = "rgb(100, 61, 49)"
_ZIELONE = ("green", "darkgreen", "lime", "limegreen", "forestgreen", "seagreen", "mediumseagreen", "lightgreen", "darkolivegreen", "olive", "olivedrab", "springgreen", "lawngreen", "chartreuse", "yellowgreen", "darkseagreen", "palegreen")

kryterium("R.4.1", "Krój czcionki Helvetica dla całej strony", css(CSS, ("*", "body", "html"), "font-family", "Helvetica"))

kryterium(
    "R.4.2",
    "Tło: bloki górne i główne rgb(146, 184, 112); baner i stopka rgb(100, 61, 49)",
    wszystkie(
        *[css_dla(CSS, b, "background-color", _ZIEL) for b in (*GORNE, *GLOWNE)],
        css_dla(CSS, BI["baner"], "background-color", _BRAZ),
        css_dla(CSS, BI["stopka"], "background-color", _BRAZ),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki: baner i stopka",
    wszystkie(css_dla(CSS, BI["baner"], "color", "white"), css_dla(CSS, BI["stopka"], "color", "white")),
)

kryterium(
    "R.4.4",
    "Wysokość: bloki górne 170px, baner i stopka 80px, bloki główne 450px",
    wszystkie(
        *[css_dla(CSS, b, "height", "170px") for b in GORNE],
        css_dla(CSS, BI["baner"], "height", "80px"),
        css_dla(CSS, BI["stopka"], "height", "80px"),
        *[css_dla(CSS, b, "height", "450px") for b in GLOWNE],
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
    "Padding 5px: baner i stopka",
    wszystkie(css_dla(CSS, BI["baner"], "padding", "5px"), css_dla(CSS, BI["stopka"], "padding", "5px")),
)

_URL1 = ['url("cukierki1.jpg")', "url(cukierki1.jpg)", "url('cukierki1.jpg')"]


def _styl_zamow():
    g = BI["g1"]
    tlo = ktorykolwiek(
        css_dla(CSS, g, "background-image", _URL1, selektor_html="a"),
        css_dla(CSS, g, "background", _URL1, selektor_html="a"),
    )[0]
    if not tlo:
        return False, "odnośnik Zamów cukierki nie ma tła w postaci obrazu cukierki1.jpg (background-image)"
    cechy = {
        "padding-right 30px": css_dla(CSS, g, "padding-right", "30px", selektor_html="a")[0],
        "padding-bottom 120px": css_dla(CSS, g, "padding-bottom", "120px", selektor_html="a")[0],
        "font-size 150%": css_dla(CSS, g, "font-size", "150%", selektor_html="a")[0],
        "text-decoration none": css_dla(CSS, g, "text-decoration", "none", selektor_html="a")[0],
    }
    ile = 1 + sum(cechy.values())
    if ile < 4:
        return False, f"odnośnik Zamówienie: spełniono {ile} z 5 cech (wymagane 4 w tym background-image): brak {', '.join(k for k, v in cechy.items() if not v)}"
    wspolne = [
        f"{w}: {v}"
        for w, v in (("background-image", _URL1), ("background", _URL1), ("padding-right", "30px"), ("padding-bottom", "120px"), ("font-size", "150%"), ("text-decoration", "none"))
        if css_dla(CSS, BI["g2"], w, v, selektor_html="a")[0]
    ]
    if wspolne:
        return False, f"styl odnośnika Zamówienie zmienia także odnośnik z logotypem: {wspolne[0]}"
    return True, ""


kryterium(
    "R.4.8",
    "Wyłącznie odnośnik Zamówienie: tło obraz cukierki1.jpg, padding prawy 30px, dolny 120px, font-size 150%, bez podkreślenia (min. 4 z 5, w tym background-image)",
    _styl_zamow(),
)

kryterium(
    "R.4.9",
    "Tabela i komórki: obramowanie 2px kreskowane zielone, margines zewnętrzny 30px, wewnętrzny 20px",
    wszystkie(
        *[
            wszystkie(
                ktorykolwiek(
                    css_dla(CSS, BI["prawy"], "border", [f"2px dashed {k}" for k in _ZIELONE], selektor_html=sel),
                    wszystkie(
                        css_dla(CSS, BI["prawy"], "border-width", "2px", selektor_html=sel),
                        css_dla(CSS, BI["prawy"], "border-style", "dashed", selektor_html=sel),
                        css_dla(CSS, BI["prawy"], "border-color", _ZIELONE, selektor_html=sel),
                    ),
                ),
                css_dla(CSS, BI["prawy"], "margin", "30px", selektor_html=sel),
                css_dla(CSS, BI["prawy"], "padding", "20px", selektor_html=sel),
            )
            for sel in ("table", "td")
        ]
    ),
)

kryterium(
    "R.4.10",
    "Nagłówek h1: odległość między literami 20px, rozmiar czcionki 250%",
    wszystkie(
        css_dla(CSS, BI["baner"], "letter-spacing", "20px", selektor_html="h1"),
        css_dla(CSS, BI["baner"], "font-size", "250%", selektor_html="h1"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt (JavaScript, zamowienie.html)
# ---------------------------------------------------------------------------

kryterium("R.5.1", "Skrypt napisano w języku JavaScript", wszystkie(html_skrypt(Z), js_istnieje(Z), js_funkcja(Z)))


def _wzorzec(nazwa):
    """Wyświetlany tekst z tolerancją dla polskich znaków, wielkości liter i cudzysłowów."""
    tekst = "".join({"ó": "[óo]", "ł": "[łl]", "ś": "[śs]", "ć": "[ćc]", "ż": "[żz]", " ": r"\W+"}.get(z, z) for z in f"Twoje zamówienie to cukierek {nazwa}")
    return re.compile(rf"(?<!\w){tekst}(?!\w)", re.I)


def _tekst_na_stronie(nazwa):
    """Czy po wpisaniu numeru kształtu na stronie jest właściwy tekst?"""
    strona = WYNIKI[nazwa]
    if strona.blad:
        return False, strona.blad
    return html_tekst_po(strona, "head", _wzorzec(nazwa))[0], f"po wpisaniu kształtu {ZAMOWIENIA[nazwa][0]} brak tekstu 'Twoje zamówienie to cukierek {nazwa}'"


def _tekst_w_akapicie(nazwa):
    """Czy tekst jest widoczny w akapicie poniżej przycisku „Zamówienie”?"""
    strona = WYNIKI[nazwa]
    if strona.blad:
        return False, strona.blad
    if strona.wyslano:
        return False, "przycisk wysyła formularz, więc strona się przeładowuje i tekst znika"
    przycisk, _ = _przycisk(strona, "Zamówienie")
    for p in przycisk.find_all_next("p") if przycisk is not None else []:
        akapit = ElementRef(strona, p, "akapit pod przyciskiem")
        if html_tekst(akapit, None, _wzorzec(nazwa))[0]:
            return js_styl(akapit, None, "widoczny", "tak")
    return False, f"w akapicie poniżej przycisku 'Zamówienie' brak tekstu 'Twoje zamówienie to cukierek {nazwa}'"


def _kolor_przycisku(nazwa):
    """Czy przycisk „Kolor” ma tło zgodne z wpisanymi wartościami RGB?"""
    strona = WYNIKI[nazwa]
    if strona.blad:
        return False, strona.blad
    if strona.wyslano:
        return False, "przycisk wysyła formularz, więc strona się przeładowuje i kolor znika"
    przycisk, _ = _przycisk(strona, "Kolor")
    if przycisk is None:
        return False, "brak przycisku 'Kolor'"
    return js_styl(ElementRef(strona, przycisk, "przycisk 'Kolor'"), None, "background-color", "rgb({}, {}, {})".format(*ZAMOWIENIA[nazwa][1]))


kryterium(
    "R.5.2",
    "Skrypt pobiera numer kształtu i wyświetla 'Twoje zamówienie to cukierek ' + cytryna / liść / banan / inny",
    wszystkie(*[_tekst_na_stronie(nazwa) for nazwa in ZAMOWIENIA]),
)

kryterium(
    "R.5.3",
    "Tekst wyświetlany w akapicie poniżej przycisku 'Zamówienie'",
    wszystkie(*[_tekst_w_akapicie(nazwa) for nazwa in ZAMOWIENIA]),
)

kryterium(
    "R.5.4",
    "Skrypt pobiera wartości RGB i zmienia tło przycisku 'Kolor' na odpowiadający kolor",
    wszystkie(*[_kolor_przycisku(nazwa) for nazwa in ZAMOWIENIA]),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
