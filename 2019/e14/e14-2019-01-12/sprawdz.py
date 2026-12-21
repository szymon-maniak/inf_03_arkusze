"""Sprawdzarka e14-2019-01-12."""

import sys
from pathlib import Path

from PIL import Image as _Image, ImageChops as _ImageChops, ImageOps as _ImageOps, ImageStat as _ImageStat

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-01-12")

CSS = "styl6.css"
STRONY = ("index.html", "pies.html", "kot.html")
_ROZ = Path(__file__).resolve().parent / (sys.argv[1] if len(sys.argv) > 1 else "rozwiazanie")


def _kt(f, strony=STRONY):
    """Kryterium spełnione na przynajmniej jednej ze stron."""
    return ktorykolwiek(*[f(s) for s in strony])


# ---------------------------------------------------------------------------
# R.1 Grafika
# ---------------------------------------------------------------------------

_OBRAZY = ("kot1", "pies1", "pies2", "pies3")

kryterium(
    "R.1.1",
    "Przynajmniej jeden obraz przeskalowany z zachowaniem proporcji: wysokość 410px, szerokość 616px (±5px)",
    ktorykolwiek(*[obraz(f"{n}.jpg", szerokosc=616, wysokosc=410, tolerancja=5) for n in _OBRAZY]),
)

kryterium(
    "R.1.2",
    "Obrazy kot1-odbicie, pies1-odbicie, pies2-odbicie, pies3-odbicie zapisane w formacie JPG",
    wszystkie(*[obraz(f"{n}-odbicie.jpg", format="JPEG") for n in _OBRAZY]),
)


def _wczytaj(n):
    return _Image.open(_ROZ / n).convert("RGB")


def _mala(im):
    return im.resize((48, 32)).convert("L")


def _roznica(a, b):
    return _ImageStat.Stat(_ImageChops.difference(a, b)).mean[0]


def _jasnosc(im):
    return _ImageStat.Stat(im.convert("L")).mean[0]


def _odbity(n, negatyw=False):
    """Czy obraz n-odbicie.jpg jest odbity poziomo względem n.jpg (z uwzględnieniem zmiany jasności)."""
    ok, pow_ = pliki_istnieja(f"{n}.jpg", f"{n}-odbicie.jpg")
    if not ok:
        return False, pow_
    o = _mala(_wczytaj(f"{n}.jpg"))
    r = _mala(_wczytaj(f"{n}-odbicie.jpg"))
    if negatyw:
        r = _ImageOps.invert(r)
    sr_o, sr_r = _jasnosc(o), _jasnosc(r)
    # wyrównanie średniej jasności, aby zmiana jasności nie zaburzała porównania
    def norm(im, sr):
        return im.point(lambda p, s=sr: max(0, min(255, int(p - s + 128))))
    o_n, r_n = norm(o, sr_o), norm(r, sr_r)
    odbity = _roznica(_ImageOps.mirror(o_n), r_n)
    zwykly = _roznica(o_n, r_n)
    if odbity >= zwykly:
        return False, f"{n}-odbicie.jpg nie jest odbity poziomo (różnica z odbiciem {odbity:.1f}, bez odbicia {zwykly:.1f})"
    return True, ""




def _ciemniejszy():
    ok, pow_ = pliki_istnieja("kot1.jpg", "kot1-odbicie.jpg")
    if not ok:
        return False, pow_
    a, b = _jasnosc(_wczytaj("kot1.jpg")), _jasnosc(_wczytaj("kot1-odbicie.jpg"))
    if b > a * 0.85:
        return False, f"kot1-odbicie.jpg nie jest wyraźnie ciemniejszy od kot1.jpg (jasność {b:.0f} wobec {a:.0f})"
    return True, ""


def _jasniejszy():
    ok, pow_ = pliki_istnieja("pies1.jpg", "pies1-odbicie.jpg")
    if not ok:
        return False, pow_
    a, b = _jasnosc(_wczytaj("pies1.jpg")), _jasnosc(_wczytaj("pies1-odbicie.jpg"))
    if b < a * 1.1:
        return False, f"pies1-odbicie.jpg nie jest wyraźnie jaśniejszy od pies1.jpg (jasność {b:.0f} wobec {a:.0f})"
    return True, ""


def _negatyw():
    ok, pow_ = pliki_istnieja("pies2.jpg", "pies2-odbicie.jpg")
    if not ok:
        return False, pow_
    o, r = _wczytaj("pies2.jpg"), _wczytaj("pies2-odbicie.jpg")
    a, b = _jasnosc(o), _jasnosc(r)
    if abs((255 - a) - b) > 15:
        return False, f"pies2-odbicie.jpg nie jest negatywem pies2.jpg (jasność {b:.0f}, oczekiwano ok. {255 - a:.0f})"
    mo, mr = _mala(o), _mala(r)
    neg = min(_roznica(_ImageOps.invert(mo), mr), _roznica(_ImageOps.invert(_ImageOps.mirror(mo)), mr))
    if neg >= _roznica(mo, mr):
        return False, "pies2-odbicie.jpg nie ma odwróconych kolorów względem pies2.jpg"
    return True, ""


def _niebieski():
    ok, pow_ = pliki_istnieja("pies3.jpg", "pies3-odbicie.jpg")
    if not ok:
        return False, pow_

    def przewaga(n):
        r, g, b = _ImageStat.Stat(_wczytaj(n)).mean
        return b - (r + g) / 2

    a, b = przewaga("pies3.jpg"), przewaga("pies3-odbicie.jpg")
    if b < a + 10:
        return False, f"pies3-odbicie.jpg nie jest nasycony kolorem niebieskim (przewaga niebieskiego {b:.0f} wobec {a:.0f} w oryginale)"
    return True, ""


kryterium(
    "R.1.3",
    "Przynajmniej jeden obraz odbity w płaszczyźnie poziomej",
    ktorykolwiek(_odbity("kot1"), _odbity("pies1"), wszystkie(_negatyw(), _odbity("pies2", negatyw=True)), _odbity("pies3")),
)
kryterium("R.1.4", "Obraz kot1-odbicie jest przyciemniony w porównaniu z kot1", _ciemniejszy())
kryterium("R.1.5", "Obraz pies1-odbicie jest rozjaśniony w porównaniu z pies1", _jasniejszy())


kryterium("R.1.6", "Obraz pies2-odbicie jest negatywem obrazu pies2", _negatyw())
kryterium("R.1.7", "Obraz pies3-odbicie ma zmodyfikowany balans kolorów (odcienie niebieskiego)", _niebieski())

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------


def _bloki(s):
    return {
        "baner": blok(s, zawiera_selektor="h2", indeks=0),
        "lewy": blok(s, zawiera_selektor="ul"),
        "p1": blok(s, zawiera_selektor="h2", indeks=1),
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
    "Pliki index.html, pies.html, kot.html; kodowanie polskich znaków przynajmniej na jednej stronie",
    wszystkie(
        pliki_istnieja(*STRONY),
        _kt(lambda s: html5(s, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False)),
    ),
)

kryterium("R.2.2", "Przynajmniej jedna strona z tytułem 'Nasze zdjęcia'", _kt(lambda s: html_tytul(s, "Nasze zdjęcia")))

_wyn = [_rozne(B[s]) for s in STRONY]
_opis_23 = "Podział na bloki: baner, panel lewy, dwa panele prawe jeden pod drugim, stopka (znaczniki sekcji)"
if any(w[0] for w in _wyn):
    recznie("R.2.3", _opis_23)
else:
    kryterium("R.2.3", _opis_23, (False, _wyn[0][1]))

kryterium(
    "R.2.4",
    "Na jednej stronie: baner h2 ('Fotografie zwierząt' / 'Nasze psy' / 'Nasze koty'), panel lewy h1 'Wybierz' i h5 'Do strony głównej', panel prawy górny h2 ('Zdjęcie miesiąca' / 'Kliknij na zdjęcie')",
    _kt(
        lambda s: wszystkie(
            ktorykolwiek(
                html_tekst(B[s]["baner"], "h2", "Fotografie zwierząt"),
                html_tekst(B[s]["baner"], "h2", "Nasze psy"),
                html_tekst(B[s]["baner"], "h2", "Nasze koty"),
            ),
            html_tekst(B[s]["lewy"], "h1", "Wybierz"),
            html_tekst(B[s]["lewy"], "h5", "Do strony głównej"),
            ktorykolwiek(html_tekst(B[s]["p1"], "h2", "Zdjęcie miesiąca"), html_tekst(B[s]["p1"], "h2", "Kliknij na zdjęcie")),
        )
    ),
)


def _pogrubiony_pesel(s):
    b = B[s]["stopka"]
    if b.tag is None:
        return False, f"{s}: nie znaleziono stopki"
    txt = b.tag.get_text(" ", strip=True)
    if "galerie zdjec opracowal" not in normalizuj_tekst(txt):
        return False, f"{s}: w stopce brak napisu 'Galerię zdjęć opracował:'"
    po = txt.split(":", 1)[1].strip() if ":" in txt else ""
    if not po:
        return False, f"{s}: w stopce brak numeru PESEL"
    if not (b.tag.find(["b", "strong"]) or css_dla(CSS, b, "font-weight", "bold")[0]):
        return False, f"{s}: PESEL w stopce nie jest pogrubiony"
    return True, ""


kryterium(
    "R.2.5",
    "Strona główna: akapit 'Fafik, 1 rok'; przynajmniej na jednej stronie stopka z pogrubionym PESEL",
    wszystkie(html_tekst("index.html", "p", "Fafik, 1 rok"), _kt(_pogrubiony_pesel)),
)

kryterium(
    "R.2.6",
    "Na jednej stronie w panelu lewym lista punktowana: Psy, Koty, Konie, Rybki, Inne zdjęcia",
    _kt(
        lambda s: wszystkie(
            html_element(B[s]["lewy"], "ul li", dokladnie=5),
            html_tekst(B[s]["lewy"], "ul li", ["Psy", "Koty", "Konie", "Rybki", "Inne zdjęcia"]),
        )
    ),
)

kryterium(
    "R.2.7",
    "Panel prawy górny: pies.html – pies1.jpg, pies2.jpg, pies3.jpg (min. jedno z alt), kot.html – kot1.jpg z alt",
    wszystkie(
        wszystkie(*[html_atrybut(B["pies.html"]["p1"], "img", "src", f"pies{i}.jpg") for i in (1, 2, 3)]),
        ktorykolwiek(*[html_atrybut(B["pies.html"]["p1"], f"img[src='pies{i}.jpg']", "alt") for i in (1, 2, 3)]),
        html_atrybut(B["kot.html"]["p1"], "img[src='kot1.jpg']", "alt"),
    ),
)

kryterium(
    "R.2.8",
    "Panel prawy dolny: zdjęcie w paragrafie: index – pies3.jpg, pies – pies2.jpg, kot – kot1.jpg; min. jeden obraz z alt",
    wszystkie(
        html_atrybut(B["index.html"]["p2"], "p img", "src", "pies3.jpg"),
        html_atrybut(B["pies.html"]["p2"], "p img", "src", "pies2.jpg"),
        html_atrybut(B["kot.html"]["p2"], "p img", "src", "kot1.jpg"),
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
            wszystkie(html_link(l, href="pies.html", tekst="Psy", wzgledna=True), plik_istnieje("pies.html"))[0],
            wszystkie(html_link(l, href="kot.html", tekst="Koty", wzgledna=True), plik_istnieje("kot.html"))[0],
            wszystkie(html_link(l, href="index.html", tekst="Do strony głównej", wzgledna=True), plik_istnieje("index.html"))[0],
        )
        if ok
    )
    if dzialajace < 2:
        return False, f"{s}: działają {dzialajace} z 3 odnośników (Psy, Koty, Do strony głównej), wymagane 2"
    return True, ""


kryterium("R.3.2", "Działające odnośniki: Psy -> pies.html, Koty -> kot.html, Do strony głównej -> index.html (min. dwa)", _kt(_linki))


def _zdarzenie(s, *nazwy):
    return ktorykolwiek(*[html_zdarzenie(B[s]["p1"], "img", z) for z in nazwy])


_PODSTRONY = ("pies.html", "kot.html")

kryterium(
    "R.3.3",
    "Zdjęcie z panelu prawego górnego ma zdarzenie onclick wywołujące funkcję",
    wszystkie(_kt(lambda s: _zdarzenie(s, "onclick"), _PODSTRONY), js_funkcja("pies.html")),
)
kryterium(
    "R.3.4",
    "Zdjęcie z panelu prawego górnego ma zdarzenie onmouseover (lub onmouseenter) wywołujące funkcję",
    wszystkie(_kt(lambda s: _zdarzenie(s, "onmouseover", "onmouseenter"), _PODSTRONY), js_funkcja("pies.html")),
)
kryterium(
    "R.3.5",
    "Zdjęcie z panelu prawego górnego ma zdarzenie onmouseout (lub onmouseleave) wywołujące funkcję",
    wszystkie(_kt(lambda s: _zdarzenie(s, "onmouseout", "onmouseleave"), _PODSTRONY), js_funkcja("pies.html")),
)

kryterium(
    "R.3.6",
    "Przynajmniej jedna strona z połączeniem z arkuszem styl6.css, formatowanie jedynie z CSS",
    _kt(lambda s: html_arkusz_css(s, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True)),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

BP = B["pies.html"]
BI = B["index.html"]
_ZIELONE = ("green", "darkgreen", "lime", "limegreen", "forestgreen", "seagreen", "mediumseagreen", "lightgreen", "darkolivegreen", "olive", "olivedrab", "springgreen", "lawngreen", "chartreuse", "yellowgreen", "darkseagreen", "palegreen", "mediumspringgreen", "greenyellow")

kryterium(
    "R.4.1",
    "Domyślny (*) krój czcionki Garamond i rozmiar czcionki 110%",
    wszystkie(css(CSS, "*", "font-family", "Garamond"), css(CSS, "*", "font-size", "110%")),
)

kryterium(
    "R.4.2",
    "Tło: baner, panel lewy i stopka #965873; prawy górny #AAC28A; prawy dolny #86A25F",
    wszystkie(
        *[css_dla(CSS, BI[k], "background-color", "#965873") for k in ("baner", "lewy", "stopka")],
        css_dla(CSS, BI["p1"], "background-color", "#AAC28A"),
        css_dla(CSS, BI["p2"], "background-color", "#86A25F"),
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
    "Wysokość: baner 100px, panel lewy 750px, prawy górny 250px, prawy dolny 500px",
    wszystkie(
        css_dla(CSS, BI["baner"], "height", "100px"),
        css_dla(CSS, BI["lewy"], "height", "750px"),
        css_dla(CSS, BI["p1"], "height", "250px"),
        css_dla(CSS, BI["p2"], "height", "500px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: panel lewy 30%, oba panele prawe 70%",
    wszystkie(
        css_dla(CSS, BI["lewy"], "width", "30%", akceptuj_flex_grid=True),
        css_dla(CSS, BI["p1"], "width", "70%", akceptuj_flex_grid=True),
        css_dla(CSS, BI["p2"], "width", "70%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu: baner i panel prawy dolny do środka, panel prawy górny do prawej",
    wszystkie(
        css_dla(CSS, BI["baner"], "text-align", "center"),
        css_dla(CSS, BI["p2"], "text-align", "center"),
        css_dla(CSS, BI["p1"], "text-align", "right"),
    ),
)

kryterium(
    "R.4.7",
    "Obrazy tylko w panelu prawym górnym: szerokość 18%, margines zewnętrzny 10px",
    wszystkie(
        css_dla(CSS, BP["p1"], "width", "18%", selektor_html="img"),
        css_dla(CSS, BP["p1"], "margin", "10px", selektor_html="img"),
        nie_(css_dla(CSS, BP["p2"], "width", "18%", selektor_html="img"), "szerokość 18% dotyczy także obrazu w panelu prawym dolnym"),
    ),
)

kryterium(
    "R.4.8",
    "Obraz tylko w panelu prawym dolnym: obramowanie 6px linią kropkowaną koloru #965873",
    wszystkie(
        css_dla(CSS, BP["p2"], "border", "6px dotted #965873", selektor_html="img"),
        nie_(css_dla(CSS, BP["p1"], "border", "6px dotted #965873", selektor_html="img"), "obramowanie dotyczy także obrazów w panelu prawym górnym"),
    ),
)

kryterium(
    "R.4.9",
    "Po najechaniu na obraz w panelu prawym dolnym kolor obramowania zmienia się na zielony (:hover lub skrypt)",
    ktorykolwiek(
        css_dla(CSS, BP["p2"], "border-color", _ZIELONE, selektor_html="img", pseudoklasa="hover"),
        css_dla(CSS, BP["p2"], "border", [f"6px dotted {k}" for k in _ZIELONE], selektor_html="img", pseudoklasa="hover"),
        wszystkie(html_zdarzenie(BP["p2"], "img", "onmouseover"), js_zawiera("pies.html", r"green", regex=True, bez_wielkosci=True)),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt
# ---------------------------------------------------------------------------

P = "pies.html"

kryterium("R.5.1", "Skrypt napisano w języku JavaScript", wszystkie(html_skrypt(P), js_istnieje(P)))

kryterium(
    "R.5.2",
    "Po najechaniu na miniaturę skrypt zmienia ją na obraz zmodyfikowany (-odbicie)",
    wszystkie(
        js_zawiera(P, r"\.src\s*=|setAttribute\s*\(\s*['\"]src['\"]", regex=True),
        plik_zawiera(P, r"-odbicie"),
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
    "Po kliknięciu miniatury skrypt wyświetla w panelu prawym dolnym obraz w wersji oryginalnej",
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
