"""Sprawdzarka e14-2024-01-01 (to samo zadanie co e14-2025-01-01).

Brak oficjalnych zasad oceniania – kryteria wynikają z treści arkusza (numeracja A.1, A.2, ...):
A.1 grafika, A.2 zawartość witryny, A.3 działanie witryny, A.4 styl CSS, A.5 skrypt.
"""

import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2024-01-01", bez_komentarzy=True)

CSS = "styl10.css"
STRONY = ("index.html", "zamowienie.html")

# ---------------------------------------------------------------------------
# A.1 Grafika
# ---------------------------------------------------------------------------

kryterium("A.1.1", "Zdjęcie cukierki1.jpg zapisane w odcieniach szarości", obraz("cukierki1.jpg", skala_szarosci=True))

recznie("A.1.2", "Logotyp: zdjęcie skadrowane tak, że widoczny jest tylko czerwony żelek")
recznie("A.1.3", "Logotyp: nad żelkiem napis „Cukierki” opisany na okręgu (Georgia / Times New Roman, pogrubiony, fioletowy)")

kryterium(
    "A.1.4",
    "Logotyp: tło przezroczyste, wysokość dokładnie 170 px, zapis jako logotyp.png",
    wszystkie(obraz("logotyp.png", wysokosc=170, przezroczyste=True, format="PNG")),
)

kryterium("A.1.5", "Zdjęcie cukierki3.jpg przeskalowane do 600 x 450 px", obraz("cukierki3.jpg", szerokosc=600, wysokosc=450))

# ---------------------------------------------------------------------------
# A.2 Zawartość witryny internetowej (wspólne cechy dla obu stron)
# ---------------------------------------------------------------------------


def _bloki(strona):
    b = {
        "g1": blok(strona, zawiera_selektor="a[href='zamowienie.html']"),
        "g2": blok(strona, zawiera_selektor="img[src='logotyp.png']"),
        "baner": blok(strona, zawiera_selektor="h1"),
        "prawy": blok(strona, zawiera_selektor="table"),
        "stopka": blok(strona, zawiera_tekst="Autor strony"),
    }
    if strona == "index.html":
        b["lewy"] = blok(strona, zawiera_selektor="img[src='cukierki3.jpg']")
    else:
        b["lewy"] = blok(strona, zawiera_selektor="input[type='number']")
    return b


B = {s: _bloki(s) for s in STRONY}


def _rozne_bloki(bloki):
    tagi = [bloki[k].tag for k in ("g1", "g2", "baner", "lewy", "prawy", "stopka")]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 6 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


def _tabela(strona):
    b = B[strona]["prawy"]
    if b.tag is None:
        return False, "nie znaleziono prawego bloku głównego"
    tabele = b.tag.select("table")
    if not tabele:
        return False, "brak tabeli w bloku prawym"
    t = tabele[0]
    wiersze = t.find_all("tr")
    if len(wiersze) != 2:
        return False, f"tabela ma {len(wiersze)} wierszy, oczekiwano 2"
    scalona = [c for c in t.find_all(["td", "th"]) if str(c.get("rowspan", "")).strip() == "2"]
    if len(scalona) != 1:
        return False, "brak scalonej komórki (rowspan=2) w drugiej kolumnie"
    ostatnia = wiersze[0].find_all(["td", "th"])[-1]
    if ostatnia is not scalona[0]:
        return False, "komórka scalona nie jest w drugiej kolumnie"
    if len(wiersze[0].find_all(["td", "th"])) != 2 or len(wiersze[1].find_all(["td", "th"])) != 1:
        return False, "układ komórek tabeli niezgodny z 2x2 ze scaloną drugą kolumną"
    # treść scalonej komórki podzielona znacznikami <br>
    linie = [
        normalizuj_tekst(BeautifulSoup(cz, "html.parser").get_text(" ", strip=True))
        for cz in re.split(r"<br\s*/?>(?:\s*</br>)?", scalona[0].decode_contents())
    ]
    if linie != [normalizuj_tekst("Możesz zamówić"), "dowolny kolor cukierka"]:
        return False, f"tekst w scalonej komórce powinien być złamany (<br>) po słowie 'zamówić', wiersze: {linie}"
    return True, ""


def _stopka(s):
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


kryterium("A.2.1", "Pliki index.html oraz zamowienie.html istnieją", pliki_istnieja("index.html", "zamowienie.html"))

kryterium(
    "A.2.2",
    "Obie strony: kodowanie polskich znaków (UTF-8)",
    wszystkie(*[html5(s, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False) for s in STRONY]),
)

kryterium(
    "A.2.3",
    "Obie strony: tytuł 'Fabryka cukierków'",
    wszystkie(*[html_tytul(s, "Fabryka cukierków") for s in STRONY]),
)

kryterium(
    "A.2.4",
    "Obie strony: arkusz stylów styl10.css połączony z kodem strony",
    wszystkie(*[html_arkusz_css(s, CSS, tylko_zewnetrzny=False, sprawdz_selektory=False) for s in STRONY]),
)

for _s in STRONY:
    _ok, _pow = _rozne_bloki(B[_s])
    _opis = f"{_s}: podział na bloki: dwa górne, baner, lewy i prawy główny, stopka (układ zgodny z obrazem 2)"
    if _ok:
        recznie("A.2.5" if _s == "index.html" else "A.2.5b", _opis)
    else:
        kryterium("A.2.5" if _s == "index.html" else "A.2.5b", _opis, (False, _pow))

kryterium(
    "A.2.6",
    "Obie strony: pierwszy blok górny z odsyłaczem „Zamów cukierki” do zamowienie.html",
    wszystkie(*[html_link(B[s]["g1"], href="zamowienie.html", tekst="Zamów cukierki", wzgledna=True) for s in STRONY]),
)

kryterium(
    "A.2.7",
    "Obie strony: drugi blok górny z odsyłaczem do index.html w formie obrazu logotyp.png z alt „Nasze logo”",
    wszystkie(
        *[
            wszystkie(
                html_link(B[s]["g2"], href="index.html", wzgledna=True, zawiera_img="logotyp.png"),
                html_atrybut(B[s]["g2"], "a img", "alt", "Nasze logo"),
            )
            for s in STRONY
        ]
    ),
)

kryterium(
    "A.2.8",
    "Obie strony: w prawym bloku nagłówek h2 „Nasza oferta”",
    wszystkie(*[html_tekst(B[s]["prawy"], "h2", "Nasza oferta") for s in STRONY]),
)

kryterium(
    "A.2.9",
    "Obie strony: tabela 2x2 (druga kolumna scalona): „Kształty” i „Możesz zamówić / dowolny kolor cukierka” z łamaniem po słowie „zamówić”",
    wszystkie(
        *[
            wszystkie(
                _tabela(s),
                html_tekst(B[s]["prawy"], "table td", "Kształty"),
            )
            for s in STRONY
        ]
    ),
)

kryterium(
    "A.2.10",
    "Obie strony: lista numerowana ol z elementami „cytryna”, „liść”, „banan” w tabeli (drugi wiersz)",
    wszystkie(
        *[
            wszystkie(
                html_element(B[s]["prawy"], "table ol li", dokladnie=3),
                html_tekst(B[s]["prawy"], "table ol li", ["cytryna", "liść", "banan"]),
            )
            for s in STRONY
        ]
    ),
)

kryterium(
    "A.2.11",
    "Obie strony: stopka „Autor strony: PESEL” z pogrubionym numerem",
    wszystkie(*[_stopka(s) for s in STRONY]),
)

kryterium(
    "A.2.12",
    "index.html: baner z nagłówkiem h1 „Słodka kraina”",
    html_tekst(B["index.html"]["baner"], "h1", "Słodka kraina"),
)

kryterium(
    "A.2.13",
    "index.html: lewy blok główny z obrazem cukierki3.jpg i alt „Nasze cukierki”",
    wszystkie(
        html_atrybut(B["index.html"]["lewy"], "img", "src", "cukierki3.jpg"),
        html_atrybut(B["index.html"]["lewy"], "img[src='cukierki3.jpg']", "alt", "Nasze cukierki"),
    ),
)

kryterium(
    "A.2.14",
    "zamowienie.html: baner z nagłówkiem h1 „Strefa zamówień”",
    html_tekst(B["zamowienie.html"]["baner"], "h1", "Strefa zamówień"),
)

_L = B["zamowienie.html"]["lewy"]

kryterium(
    "A.2.15",
    "zamowienie.html: lewy blok: „Numer kształtu:”, pole numeryczne, „skomponuj swój kolor, podaj RGB:”, trzy pola numeryczne z napisami R:, G:, B:",
    wszystkie(
        html_tekst(_L, None, ["Numer kształtu", "skomponuj swój kolor, podaj RGB", "R:", "G:", "B:"]),
        html_element(_L, "input[type='number']", dokladnie=4),
        html_kolejnosc(
            _L,
            ["input[type='number']", "input[type='number']", "input[type='number']", "input[type='number']"],
        ),
    ),
)


def _kolejnosc_tekstow_lewy():
    if _L.tag is None:
        return False, "nie znaleziono lewego bloku"
    txt = normalizuj_tekst(_L.tag.get_text(" ", strip=True))
    pozycje = []
    for fr in ["numer kształtu", "skomponuj swój kolor", "r:", "g:", "b:", "zamówienie", "twoje zamówienie", "kolor"]:
        p = txt.find(normalizuj_tekst(fr), pozycje[-1] + 1 if pozycje else 0)
        if p < 0:
            return False, f"w lewym bloku nie znaleziono w oczekiwanej kolejności napisu {fr!r}"
        pozycje.append(p)
    return True, ""


def _przyciski():
    if _L.tag is None:
        return False, "nie znaleziono lewego bloku"
    przyc = []
    for el in _L.tag.select("button, input[type='button'], input[type='submit']"):
        przyc.append(el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True))
    nn = [normalizuj_tekst(p) for p in przyc]
    if normalizuj_tekst("Zamówienie") not in nn:
        return False, f"brak przycisku 'Zamówienie' (są: {przyc})"
    if normalizuj_tekst("Kolor") not in nn:
        return False, f"brak przycisku 'Kolor' (są: {przyc})"
    return True, ""


kryterium(
    "A.2.16",
    "zamowienie.html: przycisk „Zamówienie”, pod nim paragraf „Twoje zamówienie”, pod nim przycisk „Kolor”",
    wszystkie(
        _przyciski(),
        html_tekst(_L, "p", "Twoje zamówienie"),
        _kolejnosc_tekstow_lewy(),
        html_kolejnosc(_L, ["input[type='number']", "button, input[type='button'], input[type='submit']", "p", "button, input[type='button'], input[type='submit']"]),
    ),
)

# ---------------------------------------------------------------------------
# A.3 Działanie witryny
# ---------------------------------------------------------------------------

recznie("A.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu (dwa górne obok siebie, baner, lewy i prawy obok siebie, stopka)")
recznie("A.3.2", "Wybranie odnośników „Zamów cukierki” i logotypu przenosi odpowiednio do zamowienie.html i index.html")

# ---------------------------------------------------------------------------
# A.4 Styl CSS witryny
# ---------------------------------------------------------------------------

_ZIELONY = "rgb(146, 184, 112)"
_BRAZ = "rgb(100, 61, 49)"
_DASH = "2px dashed green"


def dla_stron(f):
    return wszystkie(*[f(s, B[s]) for s in STRONY])


kryterium(
    "A.4.1",
    "Wspólne: krój czcionki Helvetica",
    ktorykolwiek(
        css(CSS, "body", "font-family", "Helvetica"),
        css(CSS, "html", "font-family", "Helvetica"),
        css(CSS, "*", "font-family", "Helvetica"),
    ),
)

kryterium(
    "A.4.2",
    "Bloki górne: tło RGB(146, 184, 112), tekst na środek, szerokość 50%, wysokość 170px",
    dla_stron(
        lambda s, b: wszystkie(
            *[
                wszystkie(
                    css_dla(CSS, b[k], "background-color", _ZIELONY),
                    css_dla(CSS, b[k], "text-align", "center"),
                    css_dla(CSS, b[k], "width", "50%", akceptuj_flex_grid=True),
                    css_dla(CSS, b[k], "height", "170px"),
                )
                for k in ("g1", "g2")
            ]
        )
    ),
)

kryterium(
    "A.4.3",
    "Baner i stopka: tło RGB(100, 61, 49), biała czcionka, tekst na środek, wysokość 80px, padding 5px",
    dla_stron(
        lambda s, b: wszystkie(
            *[
                wszystkie(
                    css_dla(CSS, b[k], "background-color", _BRAZ),
                    css_dla(CSS, b[k], "color", "white"),
                    css_dla(CSS, b[k], "text-align", "center"),
                    css_dla(CSS, b[k], "height", "80px"),
                    css_dla(CSS, b[k], "padding", "5px"),
                )
                for k in ("baner", "stopka")
            ]
        )
    ),
)

kryterium(
    "A.4.4",
    "Bloki główne: tło RGB(146, 184, 112), szerokość 50%, wysokość 450px",
    dla_stron(
        lambda s, b: wszystkie(
            *[
                wszystkie(
                    css_dla(CSS, b[k], "background-color", _ZIELONY),
                    css_dla(CSS, b[k], "width", "50%", akceptuj_flex_grid=True),
                    css_dla(CSS, b[k], "height", "450px"),
                )
                for k in ("lewy", "prawy")
            ]
        )
    ),
)

_ODN = "a[href='zamowienie.html']"
_URL1 = ['url("cukierki1.jpg")', "url(cukierki1.jpg)", "url('cukierki1.jpg')"]


def _tylko_zamowienie(b):
    """Czy styl odnośnika „Zamów cukierki” nie zmienia także odnośnika z logotypem?"""
    for w, v in (("background-image", _URL1), ("background", _URL1), ("padding-right", "30px"), ("padding-bottom", "120px"), ("font-size", "150%"), ("text-decoration", "none")):
        if css_dla(CSS, b["g2"], w, v, selektor_html="a")[0]:
            return False, f"styl odnośnika „Zamów cukierki” ({w}) zmienia także odnośnik z logotypem"
    return True, ""


kryterium(
    "A.4.5",
    "Odnośnik „Zamów cukierki” z górnego bloku (tylko ten): tło obraz cukierki1.jpg, padding-right 30px, padding-bottom 120px, font-size 150%, bez podkreślenia",
    dla_stron(
        lambda s, b: wszystkie(
            ktorykolwiek(
                css_dla(CSS, b["g1"], "background-image", _URL1, selektor_html=_ODN),
                css_dla(CSS, b["g1"], "background", _URL1, selektor_html=_ODN),
            ),
            css_dla(CSS, b["g1"], "padding-right", "30px", selektor_html=_ODN),
            css_dla(CSS, b["g1"], "padding-bottom", "120px", selektor_html=_ODN),
            css_dla(CSS, b["g1"], "font-size", "150%", selektor_html=_ODN),
            css_dla(CSS, b["g1"], "text-decoration", "none", selektor_html=_ODN),
            _tylko_zamowienie(b),
        )
    ),
)

kryterium(
    "A.4.6",
    "Tabela i komórki: obramowanie 2px kreskowane zielone, margines zewnętrzny 30px, wewnętrzny 20px",
    dla_stron(
        lambda s, b: wszystkie(
            *[
                wszystkie(
                    css_dla(CSS, b["prawy"], "border", _DASH, selektor_html=sel),
                    css_dla(CSS, b["prawy"], "margin", "30px", selektor_html=sel),
                    css_dla(CSS, b["prawy"], "padding", "20px", selektor_html=sel),
                )
                for sel in ("table", "td")
            ]
        )
    ),
)

kryterium(
    "A.4.7",
    "Nagłówek h1: odstęp między literami 20px, rozmiar czcionki 250%",
    dla_stron(
        lambda s, b: wszystkie(
            css_dla(CSS, b["baner"], "letter-spacing", "20px", selektor_html="h1"),
            css_dla(CSS, b["baner"], "font-size", "250%", selektor_html="h1"),
        )
    ),
)

# ---------------------------------------------------------------------------
# A.5 Skrypt (JavaScript, zamowienie.html)
# ---------------------------------------------------------------------------

Z = "zamowienie.html"
BZ = B[Z]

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
    "A.5.1",
    "Skrypt JavaScript wywoływany przyciskiem „Zamówienie” (funkcja zdefiniowana w skrypcie)",
    wszystkie(html_skrypt(Z), js_funkcja(Z), _przycisk_zamow()),
)

kryterium(
    "A.5.2",
    "Skrypt odczytuje numer kształtu z pola (.value)",
    js_zawiera(Z, r"\.value\b", regex=True),
)


def _wzorzec(nazwa):
    """Wyświetlany tekst z tolerancją dla polskich znaków, wielkości liter i cudzysłowów."""
    tekst = "".join({"ó": "[óo]", "ł": "[łl]", "ś": "[śs]", "ć": "[ćc]", "ż": "[żz]", " ": r"\W+"}.get(z, z) for z in f"Twoje zamówienie to cukierek {nazwa}")
    return re.compile(rf"(?<!\w){tekst}(?!\w)", re.I)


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
    "A.5.3",
    "Skrypt wypisuje w paragrafie poniżej przycisku: „Twoje zamówienie to cukierek ” + cytryna / liść / banan / inny",
    wszystkie(*[_tekst_w_akapicie(nazwa) for nazwa in ZAMOWIENIA]),
)

kryterium(
    "A.5.4",
    "Skrypt odczytuje wartości RGB z trzech pól i zmienia kolor tła przycisku „Kolor”",
    wszystkie(*[_kolor_przycisku(nazwa) for nazwa in ZAMOWIENIA]),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
