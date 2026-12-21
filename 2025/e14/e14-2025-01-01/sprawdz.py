"""Sprawdzarka e14-2025-01-01 (to samo zadanie co e14-2024-01-01).

Brak oficjalnych zasad oceniania – kryteria wynikają z treści arkusza (numeracja A.1, A.2, ...):
A.1 grafika, A.2 zawartość witryny, A.3 działanie witryny, A.4 styl CSS, A.5 skrypt.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2025-01-01")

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
    return True, ""


def _stopka(strona):
    b = B[strona]["stopka"]
    if b.tag is None:
        return False, "nie znaleziono stopki"
    txt = b.tag.get_text(" ", strip=True)
    if "autor strony" not in normalizuj_tekst(txt):
        return False, f"w stopce brak napisu 'Autor strony:' (jest: {txt!r})"
    po = txt.split(":", 1)[1].strip() if ":" in txt else ""
    if not po:
        return False, "w stopce brak numeru PESEL / danych autora"
    if not (b.tag.find(["b", "strong"]) or css_dla(CSS, b, "font-weight", "bold")[0]):
        return False, "PESEL w stopce nie jest pogrubiony"
    return True, ""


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
                html_tekst(B[s]["prawy"], "table td", ["Kształty", "Możesz zamówić", "dowolny kolor cukierka"]),
                html_element(B[s]["prawy"], "table br", min_ile=1),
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

kryterium(
    "A.4.5",
    "Odnośnik z górnego bloku: tło obraz cukierki1.jpg, padding-right 30px, padding-bottom 120px, font-size 150%, bez podkreślenia",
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
_PRZ = "button, input[type='button'], input[type='submit']"

kryterium(
    "A.5.1",
    "Skrypt JavaScript wywoływany przyciskiem „Zamówienie” (funkcja zdefiniowana w skrypcie)",
    wszystkie(html_skrypt(Z), js_funkcja(Z), html_zdarzenie(Z, _PRZ, "onclick")),
)

kryterium(
    "A.5.2",
    "Skrypt odczytuje numer kształtu z pola (.value)",
    js_zawiera(Z, r"\.value\b", regex=True),
)

kryterium(
    "A.5.3",
    "Skrypt wypisuje w paragrafie poniżej przycisku: „Twoje zamówienie to cukierek ” + cytryna / liść / banan / inny",
    wszystkie(
        js_zawiera(Z, r"(innerHTML|textContent|innerText)", regex=True),
        js_zawiera(Z, r"Twoje zam[óo]wienie to cukierek", regex=True, bez_wielkosci=True),
        js_zawiera(Z, r"cytryna", bez_wielkosci=True),
        js_zawiera(Z, r"li[śs][ćc]", regex=True, bez_wielkosci=True),
        js_zawiera(Z, r"banan", bez_wielkosci=True),
        js_zawiera(Z, r"inny", bez_wielkosci=True),
        ktorykolwiek(js_zawiera(Z, r"\bif\s*\(", regex=True), js_zawiera(Z, r"\bswitch\s*\(", regex=True)),
    ),
)

kryterium(
    "A.5.4",
    "Skrypt odczytuje wartości RGB z trzech pól i zmienia kolor tła przycisku „Kolor”",
    wszystkie(
        js_zawiera(Z, r"(getElementById|querySelector|getElementsBy)", regex=True),
        js_zawiera(Z, r"(backgroundColor|background-color|background\b)", regex=True),
        js_zawiera(Z, r"rgb\s*\(", regex=True, bez_wielkosci=True),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
