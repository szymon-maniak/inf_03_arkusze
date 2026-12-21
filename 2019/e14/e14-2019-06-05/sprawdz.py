"""Sprawdzarka e14-2019-06-05."""

import sys
from pathlib import Path

from PIL import Image as _Image

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-06-05")

CSS = "styl.css"
STRONY = ("index.html", "uslugi.html", "kontakt.html")
_ROZ = Path(__file__).resolve().parent / (sys.argv[1] if len(sys.argv) > 1 else "rozwiazanie")


def _kt(f, strony=STRONY):
    """Kryterium spełnione na przynajmniej jednej ze stron."""
    return ktorykolwiek(*[f(s) for s in strony])


# ---------------------------------------------------------------------------
# R.1 Grafika
# ---------------------------------------------------------------------------

kryterium(
    "R.1.1",
    "Przynajmniej jeden z obrazów logo, baner1, baner2 ma tło przezroczyste",
    ktorykolwiek(*[obraz(f"{n}.png", przezroczyste=True) for n in ("logo", "baner1", "baner2")]),
)


def _logo_niebieskie():
    ok, pow_ = plik_istnieje("logo.png")
    if not ok:
        return False, pow_
    im = _Image.open(_ROZ / "logo.png").convert("RGBA")
    pix = im.load()
    px = [pix[x, y] for x in range(im.width) for y in range(im.height) if pix[x, y][3] > 128]
    if not px:
        return False, "logo.png nie zawiera widocznych pikseli"
    niebieskie = sum(1 for r, g, b, a in px if b > r + 40 and b > g + 20)
    if niebieskie < max(20, 0.05 * len(px)):
        return False, "na logo.png nie znaleziono napisu w kolorze niebieskim"
    return True, ""


kryterium("R.1.2", "Logo zawiera napis 'IT' w kolorze niebieskim (analiza kolorów obrazu)", _logo_niebieskie())
kryterium("R.1.3", "Logo: wysokość i szerokość 100px (±5px)", obraz("logo.png", szerokosc=100, wysokosc=100, tolerancja=5))
recznie("R.1.4", "W banerze obraz grafika.jpg przeskalowany do wysokości banera, wyrównany do lewej")
recznie("R.1.5", "Baner1: napis 'Usługi informatyczne', baner2: 'doświadczenie, niezawodność, konkurencyjne ceny' (trzy linie), czcionka szeryfowa, pochylona, niebieska")
kryterium(
    "R.1.6",
    "Pliki baner1 i baner2: wysokość 200px, szerokość 1000px (±5px)",
    wszystkie(*[obraz(f"{n}.png", szerokosc=1000, wysokosc=200, tolerancja=5) for n in ("baner1", "baner2")]),
)

# ---------------------------------------------------------------------------
# R.2 Animacja
# ---------------------------------------------------------------------------

kryterium("R.2.1", "Animację zapisano jako animacja.gif", obraz("animacja.gif", format="GIF"))
kryterium("R.2.2", "Obrazy wyświetlają się zamiennie z pliku GIF (2 klatki)", obraz("animacja.gif", klatki=2))
kryterium("R.2.3", "Opóźnienie między klatkami 3000 ms (zrzut klatki.jpg oceniany ręcznie)", obraz("animacja.gif", czas_klatki=3000))

# ---------------------------------------------------------------------------
# R.3 Wygląd witryny internetowej
# ---------------------------------------------------------------------------


def _bloki(s):
    b = {
        "logo": blok(s, zawiera_selektor="img[src='logo.png']"),
        "menu": blok(s, zawiera_selektor="a[href='kontakt.html']"),
        "baner": blok(s, zawiera_selektor="img[src='animacja.gif']"),
        "glowny": blok(s, zawiera_selektor="hr"),
        "stopka": blok(s, zawiera_tekst="Autor strony"),
    }
    t = b["logo"].tag
    b["kontener"] = ElementRef(b["logo"].strona, t.parent if t is not None else None, "kontener")
    return b


B = {s: _bloki(s) for s in STRONY}
BI = B["index.html"]


def _rozne(b):
    tagi = [b[k].tag for k in ("kontener", "logo", "menu", "baner", "glowny", "stopka")]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.3.1",
    "Pliki index.html, uslugi.html, kontakt.html; kodowanie polskich znaków przynajmniej na jednej stronie",
    wszystkie(pliki_istnieja(*STRONY), _kt(lambda s: html5(s, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False))),
)
kryterium("R.3.2", "Przynajmniej jedna strona z tytułem 'Usługi informatyczne'", _kt(lambda s: html_tytul(s, "Usługi informatyczne")))
kryterium("R.3.3", "Ikona witryny (favicon) z pliku logo.png na przynajmniej jednej stronie", _kt(lambda s: html_favicon(s, "logo.png")))

_wyn = [_rozne(B[s]) for s in STRONY]
_opis_34 = "Podział na bloki: kontener, w nim logo i menu, baner, blok główny, stopka (znaczniki sekcji)"
if any(w[0] for w in _wyn):
    recznie("R.3.4", _opis_34)
else:
    kryterium("R.3.4", _opis_34, (False, _wyn[0][1]))

kryterium(
    "R.3.5",
    "Na jednej stronie: logo z alt 'logo firmy', w bloku głównym dwie linie poziome, w banerze animacja.gif",
    _kt(
        lambda s: wszystkie(
            html_atrybut(B[s]["logo"], "img[src='logo.png']", "alt", "logo firmy"),
            html_element(B[s]["glowny"], "hr", dokladnie=2),
            html_atrybut(B[s]["baner"], "img", "src", "animacja.gif"),
        )
    ),
)

kryterium(
    "R.3.6",
    "Nagłówki w bloku głównym: index – h1 'Firma IT - Usługi Informatyczne', uslugi – h1 'Oferowane usługi', kontakt – h2 'Kontakt'",
    wszystkie(
        html_tekst(B["index.html"]["glowny"], "h1", "Firma IT - Usługi Informatyczne"),
        html_tekst(B["uslugi.html"]["glowny"], "h1", "Oferowane usługi"),
        html_tekst(B["kontakt.html"]["glowny"], "h2", "Kontakt"),
    ),
)


def _stopka_bold(s):
    b = B[s]["stopka"]
    if b.tag is None:
        return False, f"{s}: nie znaleziono stopki"
    p = b.tag.find("p")
    if p is None or "autor strony" not in normalizuj_tekst(p.get_text(" ", strip=True)):
        return False, f"{s}: brak akapitu 'Autor strony:' w stopce"
    po = p.get_text(" ", strip=True).split(":", 1)[1].strip() if ":" in p.get_text() else ""
    if not po:
        return False, f"{s}: w stopce brak numeru PESEL"
    if not (p.find(["b", "strong"]) or css_dla(CSS, b, "font-weight", "bold", selektor_html="p")[0]):
        return False, f"{s}: PESEL nie jest pogrubiony"
    return True, ""


kryterium(
    "R.3.7",
    "Strona główna: dwa paragrafy z opisem firmy; przynajmniej na jednej stronie w stopce pogrubiony PESEL",
    wszystkie(
        html_tekst(BI["glowny"], "p", ["Jesteśmy firmą z wieloletnim doświadczeniem w zakresie IT.", "Co nas cechuje?", "Doświadczenie, niezawodność, konkurencyjne ceny."]),
        html_element(BI["glowny"], "p", min_ile=2),
        _kt(_stopka_bold),
    ),
)

kryterium(
    "R.3.8",
    "uslugi.html: lista punktowana (ul, li) z sześcioma usługami w bloku głównym",
    wszystkie(
        html_element(B["uslugi.html"]["glowny"], "ul li", dokladnie=6),
        html_tekst(
            B["uslugi.html"]["glowny"],
            "ul li",
            ["Outsourcing IT", "Instalacja i konfiguracja systemów operacyjnych", "Sprzęt komputerowy", "Serwis komputerów", "Projektowanie i aktualizacja stron WWW", "Hosting"],
        ),
    ),
)

kryterium("R.3.9", "kontakt.html: w bloku głównym formularz (form)", html_element(B["kontakt.html"]["glowny"], "form", min_ile=1))

# ---------------------------------------------------------------------------
# R.4 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.4.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")


def _menu(s):
    m = B[s]["menu"]
    return wszystkie(
        html_link(m, href="index.html", tekst="O nas", wzgledna=True),
        html_link(m, href="uslugi.html", tekst="Usługi", wzgledna=True),
        html_link(m, href="kontakt.html", tekst="Kontakt", wzgledna=True),
    )


kryterium("R.4.2", "Działające odnośniki menu: O nas, Usługi, Kontakt", _kt(_menu))

_K = B["kontakt.html"]["glowny"]

kryterium(
    "R.4.3",
    "kontakt.html: trzy pola edycyjne, jedno pole wielowierszowe i pole wyboru",
    wszystkie(
        html_element(_K, "input[type='text'], input:not([type])", dokladnie=3),
        html_element(_K, "textarea", dokladnie=1),
        html_element(_K, "input[type='checkbox']", dokladnie=1),
    ),
)

kryterium(
    "R.4.4",
    "Pod polami przycisk czyszczenia formularza (reset) i przycisk uruchamiający skrypt",
    wszystkie(
        html_element(_K, "button[type='reset'], input[type='reset']", min_ile=1),
        html_zdarzenie(_K, "button, input[type='button'], input[type='submit']", "onclick"),
        html_kolejnosc(_K, ["input[type='checkbox']", "button, input[type='button'], input[type='submit'], input[type='reset']"]),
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
    "Kolor tła całej strony #EEEEEE (body, html lub kontener)",
    ktorykolwiek(
        css(CSS, ("body", "html"), "background-color", "#EEEEEE"),
        css(CSS, ("body", "html"), "background", "#EEEEEE"),
        css_dla(CSS, BI["kontener"], "background-color", "#EEEEEE"),
    ),
)

kryterium(
    "R.5.2",
    "Szerokość: kontener 1000px, logo 400px, menu 600px",
    wszystkie(
        css_dla(CSS, BI["kontener"], "width", "1000px"),
        css_dla(CSS, BI["logo"], "width", "400px"),
        css_dla(CSS, BI["menu"], "width", "600px"),
    ),
)

kryterium(
    "R.5.3",
    "Tło: logo, menu i stopka #C0C0C0, baner #DDDDDD",
    wszystkie(
        *[css_dla(CSS, BI[k], "background-color", "#C0C0C0") for k in ("logo", "menu", "stopka")],
        css_dla(CSS, BI["baner"], "background-color", "#DDDDDD"),
    ),
)

kryterium(
    "R.5.4",
    "Wysokość: logo i menu 100px, baner 200px",
    wszystkie(
        css_dla(CSS, BI["logo"], "height", "100px"),
        css_dla(CSS, BI["menu"], "height", "100px"),
        css_dla(CSS, BI["baner"], "height", "200px"),
    ),
)

kryterium(
    "R.5.5",
    "Wyrównanie tekstu: kontener do środka, stopka do prawej",
    wszystkie(css_dla(CSS, BI["kontener"], "text-align", "center"), css_dla(CSS, BI["stopka"], "text-align", "right")),
)

kryterium(
    "R.5.6",
    "Padding górny i dolny 10px: stopka, logo i menu; margines zewnętrzny 50px dla bloku głównego",
    wszystkie(
        *[css_dla(CSS, BI[k], "padding-top", "10px") for k in ("stopka", "logo", "menu")],
        *[css_dla(CSS, BI[k], "padding-bottom", "10px") for k in ("stopka", "logo", "menu")],
        css_dla(CSS, BI["glowny"], "margin", "50px"),
    ),
)

kryterium(
    "R.5.7",
    "Odnośniki w bloku górnym: kolor #555555, margines 50px, rozmiar czcionki 200%, bez podkreślenia",
    wszystkie(
        css_dla(CSS, BI["menu"], "color", "#555555", selektor_html="a"),
        css_dla(CSS, BI["menu"], "margin", "50px", selektor_html="a"),
        css_dla(CSS, BI["menu"], "font-size", "200%", selektor_html="a"),
        css_dla(CSS, BI["menu"], "text-decoration", "none", selektor_html="a"),
    ),
)

kryterium(
    "R.5.8",
    "Linia pozioma: kolor #C0C0C0, szerokość 70%, grubość 2px",
    wszystkie(
        ktorykolwiek(
            css_dla(CSS, BI["glowny"], "background-color", "#C0C0C0", selektor_html="hr"),
            css_dla(CSS, BI["glowny"], "color", "#C0C0C0", selektor_html="hr"),
            css_dla(CSS, BI["glowny"], "border-color", "#C0C0C0", selektor_html="hr"),
            css_dla(CSS, BI["glowny"], "border", "2px solid #C0C0C0", selektor_html="hr"),
        ),
        css_dla(CSS, BI["glowny"], "width", "70%", selektor_html="hr"),
        css_dla(CSS, BI["glowny"], "height", "2px", selektor_html="hr"),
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
    "Bez zaznaczonego pola wyboru: czerwony tekst 'Musisz zapoznać się z regulaminem'",
    wszystkie(
        js_zawiera(K, r"\.checked\b", regex=True),
        js_zawiera(K, r"Musisz zapozna[ćc] si[ęe] z regulaminem", regex=True, bez_wielkosci=True),
        js_zawiera(K, r"\bred\b|#f00\b|#ff0000|rgb\(\s*255\s*,\s*0\s*,\s*0", regex=True, bez_wielkosci=True),
    ),
)
kryterium(
    "R.6.4",
    "Z zaznaczonym polem wyboru: imię i nazwisko, 'Treść Twojej sprawy:' + treść z pola Usługa, 'Na podany e-mail zostanie wysłana oferta.'",
    wszystkie(
        js_zawiera(K, r"Tre[śs][ćc] Twojej sprawy", regex=True, bez_wielkosci=True),
        js_zawiera(K, r"Na podany e-?mail zostanie wys[łl]ana oferta", regex=True, bez_wielkosci=True),
        js_zawiera(K, r"\.value\b.*\.value\b.*\.value\b", regex=True),
    ),
)
kryterium(
    "R.6.5",
    "Tekst w akapicie poniżej przycisku, imię i nazwisko wielkimi literami",
    wszystkie(
        js_zawiera(K, r"toUpperCase\s*\(", regex=True),
        js_zawiera(K, r"(innerHTML|textContent|innerText)", regex=True),
        html_kolejnosc(K, ["button, input[type='button'], input[type='submit']", "p"]),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
