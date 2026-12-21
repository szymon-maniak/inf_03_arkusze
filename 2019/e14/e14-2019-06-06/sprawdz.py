"""Sprawdzarka e14-2019-06-06."""

import sys
from pathlib import Path

from PIL import Image as _Image

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-06-06")

CSS = "styl.css"
STRONY = ("index.html", "kontakt.html")
_ROZ = Path(__file__).resolve().parent / (sys.argv[1] if len(sys.argv) > 1 else "rozwiazanie")


def _kt(f, strony=STRONY):
    """Kryterium spełnione na przynajmniej jednej ze stron."""
    return ktorykolwiek(*[f(s) for s in strony])


# ---------------------------------------------------------------------------
# R.1 Grafika
# ---------------------------------------------------------------------------

kryterium(
    "R.1.1",
    "Przynajmniej jeden z obrazów favicon, baner1, baner2 ma tło przezroczyste",
    ktorykolwiek(*[obraz(f"{n}.png", przezroczyste=True) for n in ("favicon", "baner1", "baner2")]),
)


def _favicon_czerwony():
    ok, pow_ = plik_istnieje("favicon.png")
    if not ok:
        return False, pow_
    im = _Image.open(_ROZ / "favicon.png").convert("RGBA")
    pix = im.load()
    px = [pix[x, y] for x in range(im.width) for y in range(im.height) if pix[x, y][3] > 128]
    if not px:
        return False, "favicon.png nie zawiera widocznych pikseli"
    czerwone = sum(1 for r, g, b, a in px if r > g + 40 and r > b + 40 and r < 230)
    if czerwone < max(10, 0.05 * len(px)):
        return False, "na favicon.png nie znaleziono napisu w kolorze ciemnoczerwonym"
    return True, ""


kryterium("R.1.2", "Favicon zawiera napis 'IT' w kolorze ciemnoczerwonym (analiza kolorów obrazu)", _favicon_czerwony())
kryterium("R.1.3", "Favicon: wysokość i szerokość 50px (±5px)", obraz("favicon.png", szerokosc=50, wysokosc=50, tolerancja=5))
recznie("R.1.4", "W banerze dwukrotnie umieszczony obraz mysz.png przeskalowany do wysokości banera (obraz 1b)")
recznie("R.1.5", "Napis 'POGOTOWIE KOMPUTEROWE' czcionką bezszeryfową: czerwony (baner1), żółty (baner2)")
kryterium(
    "R.1.6",
    "Baner1 i baner2: wysokość 200px, szerokość 1000px (±5px)",
    wszystkie(*[obraz(f"{n}.png", szerokosc=1000, wysokosc=200, tolerancja=5) for n in ("baner1", "baner2")]),
)

# ---------------------------------------------------------------------------
# R.2 Animacja
# ---------------------------------------------------------------------------

kryterium("R.2.1", "Animację zapisano jako animacja.gif", obraz("animacja.gif", format="GIF"))
kryterium("R.2.2", "Obrazy wyświetlają się zamiennie w pliku GIF (2 klatki)", obraz("animacja.gif", klatki=2))
kryterium("R.2.3", "Opóźnienie między klatkami 4000 ms (zrzut klatki.jpg oceniany ręcznie)", obraz("animacja.gif", czas_klatki=4000))

# ---------------------------------------------------------------------------
# R.3 Wygląd witryny internetowej
# ---------------------------------------------------------------------------


def _bloki(s):
    b = {
        "baner": blok(s, zawiera_selektor="img[src='animacja.gif']"),
        "menu": blok(s, zawiera_selektor="a[href='kontakt.html']"),
        "stopka": blok(s, zawiera_tekst="Autor strony"),
    }
    for i in range(3):
        b[f"k{i}"] = blok(s, selektor="main > section, #kontener > section, body > div > section", indeks=i)
    t = b["baner"].tag
    b["kontener"] = ElementRef(b["baner"].strona, t.parent if t is not None else None, "kontener")
    return b


B = {s: _bloki(s) for s in STRONY}
BI = B["index.html"]
BK = B["kontakt.html"]


def _rozne(b):
    tagi = [b[k].tag for k in ("kontener", "baner", "menu", "k0", "k1", "k2", "stopka")]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony (kontener, baner, menu, trzy kolumny, stopka)"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.3.1",
    "Pliki index.html i kontakt.html; kodowanie polskich znaków przynajmniej na jednej stronie",
    wszystkie(pliki_istnieja(*STRONY), _kt(lambda s: html5(s, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False))),
)
kryterium("R.3.2", "Przynajmniej jedna strona z tytułem 'Pogotowie komputerowe'", _kt(lambda s: html_tytul(s, "Pogotowie komputerowe")))
kryterium("R.3.3", "Ikona witryny (favicon) z pliku favicon.png na przynajmniej jednej stronie", _kt(lambda s: html_favicon(s, "favicon.png")))

_wyn = [_rozne(B[s]) for s in STRONY]
_opis_34 = "Podział na bloki: kontener, w nim baner, menu, trzy kolumny bloku głównego, stopka (znaczniki sekcji)"
if any(w[0] for w in _wyn):
    recznie("R.3.4", _opis_34)
else:
    kryterium("R.3.4", _opis_34, (False, _wyn[0][1]))

kryterium("R.3.5", "Na przynajmniej jednej stronie w banerze animacja.gif", _kt(lambda s: html_atrybut(B[s]["baner"], "img", "src", "animacja.gif")))

kryterium(
    "R.3.6",
    "index.html: nagłówki h2 'Kim jesteśmy?', 'Co robimy?', 'Co nas cechuje?'; kontakt.html: h3 'Formularz kontaktowy'",
    wszystkie(
        html_tekst("index.html", "h2", ["Kim jesteśmy?", "Co robimy?", "Co nas cechuje?"]),
        html_tekst("kontakt.html", "h3", "Formularz kontaktowy"),
    ),
)


def _stopka_bold(s):
    b = B[s]["stopka"]
    if b.tag is None:
        return False, f"{s}: nie znaleziono stopki"
    p = b.tag.find("p")
    if p is None:
        return False, f"{s}: brak akapitu w stopce"
    tekst = p.get_text(" ", strip=True)
    po = tekst.split(":", 1)[1].strip() if ":" in tekst else ""
    if not po:
        return False, f"{s}: w stopce brak numeru PESEL"
    if not (p.find(["b", "strong"]) or css_dla(CSS, b, "font-weight", "bold", selektor_html="p")[0]):
        return False, f"{s}: PESEL nie jest pogrubiony"
    return True, ""


kryterium(
    "R.3.7",
    "index.html: dwa paragrafy ('Jesteśmy firmą z wieloletnim doświadczeniem w zakresie IT.', 'Doświadczenie, niezawodność, konkurencyjne ceny.'); w stopce pogrubiony PESEL",
    wszystkie(
        html_tekst("index.html", "section p", ["Jesteśmy firmą z wieloletnim doświadczeniem w zakresie IT.", "Doświadczenie, niezawodność, konkurencyjne ceny."]),
        _kt(_stopka_bold),
    ),
)

kryterium(
    "R.3.8",
    "index.html: lista punktowana (ul, li) z pięcioma elementami",
    wszystkie(
        html_element("index.html", "section ul li", dokladnie=5),
        html_tekst(
            "index.html",
            "section ul li",
            ["naprawiamy komputery", "odzyskujemy dane", "usuwamy problemy z oprogramowaniem", "konfigurujemy sieć LAN", "i wiele więcej"],
        ),
    ),
)

kryterium("R.3.9", "kontakt.html: w bloku głównym formularz (form)", html_element("kontakt.html", "section form", min_ile=1))

# ---------------------------------------------------------------------------
# R.4 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.4.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")


def _menu(s):
    m = B[s]["menu"]
    return wszystkie(
        html_link(m, href="index.html", tekst="O nas", wzgledna=True),
        html_link(m, href="kontakt.html", tekst="Kontakt", wzgledna=True),
    )


kryterium("R.4.2", "Działające odnośniki menu: O nas -> index.html, Kontakt -> kontakt.html", _kt(_menu))

_F = "kontakt.html"

kryterium(
    "R.4.3",
    "kontakt.html: trzy pola edycyjne, lista rozwijalna i pole wyboru",
    wszystkie(
        html_element(_F, "form input[type='text'], form input:not([type])", dokladnie=3),
        html_element(_F, "form select", dokladnie=1),
        html_element(_F, "form input[type='checkbox']", dokladnie=1),
    ),
)

kryterium(
    "R.4.4",
    "Pod polami przycisk czyszczenia formularza (reset) i przycisk uruchamiający skrypt",
    wszystkie(
        html_element(_F, "button[type='reset'], input[type='reset']", min_ile=1),
        html_zdarzenie(_F, "button, input[type='button'], input[type='submit']", "onclick"),
        html_kolejnosc(_F, ["input[type='checkbox']", "button, input[type='button'], input[type='submit'], input[type='reset']"]),
    ),
)

kryterium(
    "R.4.5",
    "Przynajmniej jedna strona z połączeniem z arkuszem styl.css, formatowanie jedynie z CSS",
    _kt(lambda s: html_arkusz_css(s, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True)),
)

# ---------------------------------------------------------------------------
# R.5 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Kolor tła całej strony #99FFCC (body, html lub kontener)",
    ktorykolwiek(
        css(CSS, ("body", "html"), "background-color", "#99FFCC"),
        css(CSS, ("body", "html"), "background", "#99FFCC"),
        css_dla(CSS, BI["kontener"], "background-color", "#99FFCC"),
    ),
)

kryterium(
    "R.5.2",
    "Szerokość: kontener 1000px, kolumny bloku głównego 310px",
    wszystkie(
        css_dla(CSS, BI["kontener"], "width", "1000px"),
        *[css_dla(CSS, BI[f"k{i}"], "width", "310px") for i in range(3)],
    ),
)

kryterium(
    "R.5.3",
    "Tło: baner #99FF66, menu i stopka #66CCFF; kolor czcionki stopki #006666",
    wszystkie(
        css_dla(CSS, BI["baner"], "background-color", "#99FF66"),
        css_dla(CSS, BI["menu"], "background-color", "#66CCFF"),
        css_dla(CSS, BI["stopka"], "background-color", "#66CCFF"),
        css_dla(CSS, BI["stopka"], "color", "#006666"),
    ),
)

kryterium(
    "R.5.4",
    "Wysokość: baner 200px, stopka 30px",
    wszystkie(css_dla(CSS, BI["baner"], "height", "200px"), css_dla(CSS, BI["stopka"], "height", "30px")),
)

_B_RESET = blok("kontakt.html", selektor="button[type='reset'], input[type='reset']")
_B_SKRYPT = blok("kontakt.html", selektor="button[type='button'], input[type='button'], input[type='submit']")

kryterium(
    "R.5.5",
    "Tło przycisków: czyszczącego #FF0000, uruchamiającego skrypt #00FF00",
    wszystkie(css_dla(CSS, _B_RESET, "background-color", "#FF0000"), css_dla(CSS, _B_SKRYPT, "background-color", "#00FF00")),
)

kryterium(
    "R.5.6",
    "Padding: stopka 20px, kolumny 10px, menu 20px (tylko górny i dolny)",
    wszystkie(
        css_dla(CSS, BI["stopka"], "padding", "20px"),
        *[css_dla(CSS, BI[f"k{i}"], "padding", "10px") for i in range(3)],
        css_dla(CSS, BI["menu"], "padding-top", "20px"),
        css_dla(CSS, BI["menu"], "padding-bottom", "20px"),
        nie_(css_dla(CSS, BI["menu"], "padding-left", "20px"), "padding menu ustawiono nie tylko od góry i dołu"),
    ),
)

kryterium(
    "R.5.7",
    "Odnośniki menu: kolor #006666, margines 50px, rozmiar czcionki 200%, bez podkreślenia",
    wszystkie(
        css_dla(CSS, BI["menu"], "color", "#006666", selektor_html="a"),
        css_dla(CSS, BI["menu"], "margin", "50px", selektor_html="a"),
        css_dla(CSS, BI["menu"], "font-size", "200%", selektor_html="a"),
        css_dla(CSS, BI["menu"], "text-decoration", "none", selektor_html="a"),
    ),
)

kryterium(
    "R.5.8",
    "Wyrównanie tekstu: nagłówki h2, h3 i menu do środka, stopka do prawej",
    wszystkie(
        css_dla(CSS, BI["k0"], "text-align", "center", selektor_html="h2"),
        css_dla(CSS, BK["k1"], "text-align", "center", selektor_html="h3"),
        css_dla(CSS, BI["menu"], "text-align", "center"),
        css_dla(CSS, BI["stopka"], "text-align", "right"),
    ),
)

# ---------------------------------------------------------------------------
# R.6 Skrypt
# ---------------------------------------------------------------------------

K = "kontakt.html"

kryterium("R.6.1", "Skrypt napisano w języku JavaScript", wszystkie(html_skrypt(K), js_istnieje(K)))
kryterium("R.6.2", "Skrypt pobiera dane z pola edycyjnego (.value)", js_zawiera(K, r"\.value\b", regex=True))
kryterium(
    "R.6.3",
    "Poniżej formularza w pierwszej linii imię i nazwisko, poniżej e-mail",
    wszystkie(
        js_zawiera(K, r"(innerHTML|textContent|innerText)", regex=True),
        js_zawiera(K, r"\.value\b.*\.value\b.*\.value\b", regex=True),
        js_zawiera(K, r"<br\s*/?>|\\n|<p>|<div>", regex=True, bez_wielkosci=True),
        ktorykolwiek(html_kolejnosc(K, ["form", "p"]), html_kolejnosc(K, ["form", "div"])),
    ),
)
kryterium(
    "R.6.4",
    "Skrypt wyświetla treść zaznaczonego pola listy rozwijalnej",
    wszystkie(
        ktorykolwiek(
            js_zawiera(K, r"getElementById\(\s*['\"]uslugi['\"]\s*\)\.(value|options|selectedIndex)", regex=True),
            js_zawiera(K, r"\.(selectedIndex|selectedOptions|options\s*\[)", regex=True),
            js_zawiera(K, r"select", regex=True, bez_wielkosci=True),
        ),
    ),
)
kryterium("R.6.5", "E-mail wyświetlany małymi literami (toLowerCase)", js_zawiera(K, r"toLowerCase\s*\(", regex=True))

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
