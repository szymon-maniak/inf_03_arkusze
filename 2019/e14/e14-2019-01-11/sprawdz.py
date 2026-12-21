"""Sprawdzarka e14-2019-01-11."""

import sys
from pathlib import Path

from PIL import Image as _Image, ImageChops as _ImageChops, ImageFilter as _ImageFilter, ImageStat as _ImageStat

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-01-11")

CSS = "styl5.css"
STRONY = ("index.html", "psy.html", "koty.html")
_ROZ = Path(__file__).resolve().parent / (sys.argv[1] if len(sys.argv) > 1 else "rozwiazanie")


def _kt(f, strony=STRONY):
    """Kryterium spełnione na przynajmniej jednej ze stron."""
    return ktorykolwiek(*[f(s) for s in strony])


# ---------------------------------------------------------------------------
# R.1 Grafika
# ---------------------------------------------------------------------------

_OBRAZY = ("pies1", "pies2", "pies3", "kot1")

kryterium(
    "R.1.1",
    "Przynajmniej jeden obraz przeskalowany z zachowaniem proporcji: wysokość 400px, szerokość 601px (±5px)",
    ktorykolwiek(*[obraz(f"{n}.jpg", szerokosc=601, wysokosc=400, tolerancja=5) for n in _OBRAZY]),
)

kryterium(
    "R.1.2",
    "Obrazy kot1-szary, pies1-szary, pies2-szary, pies3-szary zapisane w formacie JPG",
    wszystkie(*[obraz(f"{n}-szary.jpg", format="JPEG") for n in _OBRAZY]),
)

kryterium(
    "R.1.3",
    "Przynajmniej jeden obraz zapisany w odcieniach szarości",
    ktorykolwiek(*[obraz(f"{n}-szary.jpg", skala_szarosci=True) for n in _OBRAZY]),
)

_JADRO = _ImageFilter.Kernel((3, 3), [0, -1, 0, -1, 4, -1, 0, -1, 0], scale=1, offset=128)


def _szary(n):
    return _Image.open(_ROZ / n).convert("L")


def _roznica(n):
    ok, pow_ = plik_istnieje(f"{n}-szary.jpg")
    if not ok:
        return False, pow_
    ok, pow_ = plik_istnieje(f"{n}.jpg")
    if not ok:
        return False, pow_
    a, b = _szary(f"{n}.jpg"), _szary(f"{n}-szary.jpg")
    if a.size != b.size:
        b = b.resize(a.size)
    return _ImageStat.Stat(_ImageChops.difference(a, b)).mean[0], ""


def _kot_znieksztalcony():
    r, pow_ = _roznica("kot1")
    if pow_:
        return False, pow_
    if r < 12:
        return False, f"kot1-szary.jpg nie różni się wyraźnie od oryginału (średnia różnica jasności {r:.1f})"
    return True, ""


def _pies2_rozmyty():
    r, pow_ = _roznica("pies2")
    if pow_:
        return False, pow_
    a, b = _szary("pies2.jpg"), _szary("pies2-szary.jpg")
    wa = _ImageStat.Stat(a.filter(_JADRO)).var[0]
    wb = _ImageStat.Stat(b.filter(_JADRO)).var[0]
    if wb >= wa * 0.8:
        return False, f"pies2-szary.jpg nie jest rozmyty (ostrość {wb:.0f} wobec {wa:.0f} dla oryginału)"
    return True, ""


kryterium("R.1.4", "Obraz kot1-szary: filtr zniekształcający (wyraźnie różni się od oryginału)", _kot_znieksztalcony())
recznie("R.1.5", "Obraz pies1-szary ma nałożony filtr pikselowanie (widoczna pikselizacja)")
kryterium("R.1.6", "Obraz pies2-szary jest rozmyty (mniejsza ostrość niż oryginał)", _pies2_rozmyty())
recznie("R.1.7", "Obraz pies3-szary jest skomponowany z kafelków (co najmniej dwóch)")

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------


def _bloki(s):
    return {
        "baner": blok(s, zawiera_selektor="h1", indeks=0),
        "lewy": blok(s, zawiera_selektor="ul"),
        "p1": blok(s, zawiera_selektor="h1", indeks=1),
        "p2": blok(s, zawiera_selektor="p img"),
        "stopka": blok(s, zawiera_tekst="Galerię zdjęć opracował"),
    }


B = {s: _bloki(s) for s in STRONY}


def _rozne(b):
    tagi = [b[k].tag for k in ("baner", "lewy", "p1", "p2", "stopka")]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 5 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Pliki index.html, psy.html, koty.html; kodowanie polskich znaków przynajmniej na jednej stronie",
    wszystkie(
        pliki_istnieja(*STRONY),
        _kt(lambda s: html5(s, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False)),
    ),
)

kryterium("R.2.2", "Przynajmniej jedna strona z tytułem 'Galeria zdjęć'", _kt(lambda s: html_tytul(s, "Galeria zdjęć")))

_wyn = [_rozne(B[s]) for s in STRONY]
_opis_23 = "Podział na bloki: baner, panel lewy, dwa panele prawe jeden pod drugim, stopka (znaczniki sekcji)"
if any(w[0] for w in _wyn):
    recznie("R.2.3", _opis_23)
else:
    kryterium("R.2.3", _opis_23, (False, _wyn[0][1]))

kryterium(
    "R.2.4",
    "Na jednej stronie: baner h1 ('Zdjęcia naszych pupilów' / 'Zdjęcia psów' / 'Zdjęcia kotów'), panel lewy h2 'Kategorie' i h4 'Powrót do strony głównej', panel prawy górny h1 ('Zdjęcie tygodnia' / 'Wybierz zdjęcie')",
    _kt(
        lambda s: wszystkie(
            ktorykolwiek(
                html_tekst(B[s]["baner"], "h1", "Zdjęcia naszych pupilów"),
                html_tekst(B[s]["baner"], "h1", "Zdjęcia psów"),
                html_tekst(B[s]["baner"], "h1", "Zdjęcia kotów"),
            ),
            html_tekst(B[s]["lewy"], "h2", "Kategorie"),
            html_tekst(B[s]["lewy"], "h4", "Powrót do strony głównej"),
            ktorykolwiek(html_tekst(B[s]["p1"], "h1", "Zdjęcie tygodnia"), html_tekst(B[s]["p1"], "h1", "Wybierz zdjęcie")),
        )
    ),
)


def _pochylony_pesel(s):
    b = B[s]["stopka"]
    if b.tag is None:
        return False, f"{s}: nie znaleziono stopki"
    txt = b.tag.get_text(" ", strip=True)
    if "galerie zdjec opracowal" not in normalizuj_tekst(txt):
        return False, f"{s}: w stopce brak napisu 'Galerię zdjęć opracował:'"
    po = txt.split(":", 1)[1].strip() if ":" in txt else ""
    if not po:
        return False, f"{s}: w stopce brak numeru PESEL"
    if not (b.tag.find(["i", "em"]) or css_dla(CSS, b, "font-style", "italic")[0]):
        return False, f"{s}: PESEL w stopce nie jest pochylony"
    return True, ""


kryterium(
    "R.2.5",
    "Strona główna: akapit 'Azor, 4 miesiące'; przynajmniej na jednej stronie stopka z pochylonym PESEL",
    wszystkie(html_tekst("index.html", "p", "Azor, 4 miesiące"), _kt(_pochylony_pesel)),
)

kryterium(
    "R.2.6",
    "Na jednej stronie w panelu lewym lista punktowana: Psy, Koty, Gryzonie, Jaszczurki, Inne zdjęcia",
    _kt(
        lambda s: wszystkie(
            html_element(B[s]["lewy"], "ul li", dokladnie=5),
            html_tekst(B[s]["lewy"], "ul li", ["Psy", "Koty", "Gryzonie", "Jaszczurki", "Inne zdjęcia"]),
        )
    ),
)

kryterium(
    "R.2.7",
    "Panel prawy górny: psy.html – pies1.jpg, pies2.jpg, pies3.jpg (min. jedno z alt), koty.html – kot1.jpg z alt",
    wszystkie(
        wszystkie(*[html_atrybut(B["psy.html"]["p1"], "img", "src", f"pies{i}.jpg") for i in (1, 2, 3)]),
        ktorykolwiek(*[html_atrybut(B["psy.html"]["p1"], f"img[src='pies{i}.jpg']", "alt", f"pies{i}") for i in (1, 2, 3)]),
        html_atrybut(B["koty.html"]["p1"], "img[src='kot1.jpg']", "alt", "kot1"),
    ),
)

kryterium(
    "R.2.8",
    "Panel prawy dolny: zdjęcie w paragrafie: index – pies2.jpg, psy – pies1.jpg, koty – kot1.jpg; min. jeden obraz z alt",
    wszystkie(
        html_atrybut(B["index.html"]["p2"], "p img", "src", "pies2.jpg"),
        html_atrybut(B["psy.html"]["p2"], "p img", "src", "pies1.jpg"),
        html_atrybut(B["koty.html"]["p2"], "p img", "src", "kot1.jpg"),
        ktorykolwiek(*[html_atrybut(B[s]["p2"], "p img", "alt") for s in STRONY]),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2a / 2b w arkuszu")


def _linki(s):
    l = B[s]["lewy"]
    dzialajace = sum(
        1
        for ok in (
            wszystkie(html_link(l, href="psy.html", tekst="Psy", wzgledna=True), plik_istnieje("psy.html"))[0],
            wszystkie(html_link(l, href="koty.html", tekst="Koty", wzgledna=True), plik_istnieje("koty.html"))[0],
            wszystkie(html_link(l, href="index.html", tekst="Powrót do strony głównej", wzgledna=True), plik_istnieje("index.html"))[0],
        )
        if ok
    )
    if dzialajace < 2:
        return False, f"{s}: działają {dzialajace} z 3 odnośników (Psy, Koty, Powrót do strony głównej), wymagane 2"
    return True, ""


kryterium("R.3.2", "Działające odnośniki: Psy -> psy.html, Koty -> koty.html, Powrót do strony głównej -> index.html (min. dwa)", _kt(_linki))

_IMG = "img"


def _zdarzenie(s, *nazwy):
    return ktorykolwiek(*[html_zdarzenie(B[s]["p1"], _IMG, z) for z in nazwy])


kryterium(
    "R.3.3",
    "Zdjęcie z panelu prawego górnego ma zdarzenie onclick wywołujące funkcję",
    wszystkie(_kt(lambda s: _zdarzenie(s, "onclick"), ("psy.html", "koty.html")), js_funkcja("psy.html")),
)
kryterium(
    "R.3.4",
    "Zdjęcie z panelu prawego górnego ma zdarzenie onmouseover (lub onmouseenter) wywołujące funkcję",
    wszystkie(_kt(lambda s: _zdarzenie(s, "onmouseover", "onmouseenter"), ("psy.html", "koty.html")), js_funkcja("psy.html")),
)
kryterium(
    "R.3.5",
    "Zdjęcie z panelu prawego górnego ma zdarzenie onmouseout (lub onmouseleave) wywołujące funkcję",
    wszystkie(_kt(lambda s: _zdarzenie(s, "onmouseout", "onmouseleave"), ("psy.html", "koty.html")), js_funkcja("psy.html")),
)

kryterium(
    "R.3.6",
    "Przynajmniej jedna strona z połączeniem z arkuszem styl5.css, formatowanie jedynie z CSS",
    _kt(lambda s: html_arkusz_css(s, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True)),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

BP = B["psy.html"]
BI = B["index.html"]
_SZARE = ("gray", "grey", "darkgray", "darkgrey", "lightgray", "lightgrey", "dimgray", "dimgrey", "silver", "gainsboro", "slategray", "lightslategray")

kryterium("R.4.1", "Domyślny (*) krój czcionki Verdana", css(CSS, "*", "font-family", "Verdana"))

kryterium(
    "R.4.2",
    "Tło: baner, panel lewy i stopka #9692B1; prawy górny #FFF4CC; prawy dolny #DBCC93",
    wszystkie(
        *[css_dla(CSS, BI[k], "background-color", "#9692B1") for k in ("baner", "lewy", "stopka")],
        css_dla(CSS, BI["p1"], "background-color", "#FFF4CC"),
        css_dla(CSS, BI["p2"], "background-color", "#DBCC93"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki: baner, panel lewy, stopka oraz odnośnik",
    wszystkie(
        *[css_dla(CSS, BI[k], "color", "white") for k in ("baner", "lewy", "stopka")],
        ktorykolwiek(css(CSS, "a", "color", "white"), css_dla(CSS, BI["lewy"], "color", "white", selektor_html="a")),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość: baner 80px, panel lewy 750px, prawy górny 300px, prawy dolny 450px",
    wszystkie(
        css_dla(CSS, BI["baner"], "height", "80px"),
        css_dla(CSS, BI["lewy"], "height", "750px"),
        css_dla(CSS, BI["p1"], "height", "300px"),
        css_dla(CSS, BI["p2"], "height", "450px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: panel lewy 20%, oba panele prawe 80%",
    wszystkie(
        css_dla(CSS, BI["lewy"], "width", "20%", akceptuj_flex_grid=True),
        css_dla(CSS, BI["p1"], "width", "80%", akceptuj_flex_grid=True),
        css_dla(CSS, BI["p2"], "width", "80%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu: baner i oba panele prawe do środka, stopka do prawej",
    wszystkie(
        css_dla(CSS, BI["baner"], "text-align", "center"),
        css_dla(CSS, BI["p1"], "text-align", "center"),
        css_dla(CSS, BI["p2"], "text-align", "center"),
        css_dla(CSS, BI["stopka"], "text-align", "right"),
    ),
)

kryterium(
    "R.4.7",
    "Obrazy tylko w panelu prawym górnym: szerokość 15%, margines zewnętrzny 20px",
    wszystkie(
        css_dla(CSS, BP["p1"], "width", "15%", selektor_html="img"),
        css_dla(CSS, BP["p1"], "margin", "20px", selektor_html="img"),
        nie_(css_dla(CSS, BP["p2"], "width", "15%", selektor_html="img"), "szerokość 15% dotyczy także obrazu w panelu prawym dolnym"),
    ),
)

kryterium(
    "R.4.8",
    "Obraz tylko w panelu prawym dolnym: obramowanie 4px linią ciągłą koloru #9692B1",
    wszystkie(
        css_dla(CSS, BP["p2"], "border", "4px solid #9692B1", selektor_html="img"),
        nie_(css_dla(CSS, BP["p1"], "border", "4px solid #9692B1", selektor_html="img"), "obramowanie dotyczy także obrazów w panelu prawym górnym"),
    ),
)

kryterium(
    "R.4.9",
    "Po najechaniu na obraz w panelu prawym dolnym kolor obramowania zmienia się na szary (:hover lub skrypt)",
    ktorykolwiek(
        css_dla(CSS, BP["p2"], "border-color", _SZARE, selektor_html="img", pseudoklasa="hover"),
        css_dla(CSS, BP["p2"], "border", [f"4px solid {k}" for k in _SZARE], selektor_html="img", pseudoklasa="hover"),
        wszystkie(html_zdarzenie(BP["p2"], "img", "onmouseover"), js_zawiera("psy.html", r"gr[ae]y", regex=True, bez_wielkosci=True)),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt
# ---------------------------------------------------------------------------

P = "psy.html"

kryterium("R.5.1", "Skrypt napisano w języku JavaScript", wszystkie(html_skrypt(P), js_istnieje(P)))

kryterium(
    "R.5.2",
    "Po najechaniu na miniaturę skrypt zmienia ją na obraz zmodyfikowany (-szary)",
    wszystkie(
        js_zawiera(P, r"\.src\s*=|setAttribute\s*\(\s*['\"]src['\"]", regex=True),
        ktorykolwiek(js_zawiera(P, r"-szary", bez_wielkosci=True), plik_zawiera(P, r"-szary")),
        ktorykolwiek(html_zdarzenie(BP["p1"], "img", "onmouseover"), html_zdarzenie(BP["p1"], "img", "onmouseenter")),
    ),
)

kryterium(
    "R.5.3",
    "Po opuszczeniu miniatury skrypt zmienia ją z powrotem na obraz pierwotny",
    wszystkie(
        js_zawiera(P, r"\.src\s*=|setAttribute\s*\(\s*['\"]src['\"]", regex=True),
        ktorykolwiek(html_zdarzenie(BP["p1"], "img", "onmouseout"), html_zdarzenie(BP["p1"], "img", "onmouseleave")),
    ),
)

kryterium(
    "R.5.4",
    "Po kliknięciu miniatury skrypt wyświetla kolorowy obraz w panelu prawym dolnym",
    wszystkie(
        html_zdarzenie(BP["p1"], "img", "onclick"),
        js_zawiera(P, r"function\s+\w+\s*\([^)]*\)\s*\{[^}]*\.src\s*=[^}]*\.src\s*=|function\s+\w+\s*\([^)]*\)\s*\{[^}]*\.src\s*=[^}]*getElementById", regex=True),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
