"""Sprawdzarka e14-2019-06-06."""

import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup
from PIL import Image as _Image

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-06-06", bez_komentarzy=True)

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


# Kolor da się sprawdzić automatycznie, treść napisu - nie
_ok_f, _pow_f = _favicon_czerwony()
_opis_12 = "Favicon zawiera napis 'IT' w kolorze ciemnoczerwonym (dowolny odcień)"
if _ok_f:
    recznie("R.1.2", _opis_12)
else:
    kryterium("R.1.2", _opis_12, (False, _pow_f))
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
    ok, powod = html_podpis(b, "p", "Autor strony:")
    if not ok:
        return False, powod
    if css_dla(CSS, b, "font-weight", "bold", selektor_html="p")[0]:
        return True, ""
    # znacznik, w którym jest PESEL: b, strong albo inny z odpowiednim stylem
    style = [t for t in {e.name for e in b.tag.select("p *")} if css_dla(CSS, b, "font-weight", "bold", selektor_html=t)[0]]
    if html_podpis(b, "p", "Autor strony:", ", ".join(["b, strong", *style]))[0]:
        return True, ""
    return False, f"{s}: PESEL nie jest pogrubiony"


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
    html_wartosci(
        "index.html",
        "section ul li",
        ["naprawiamy komputery stacjonarne i laptopy", "odzyskujemy dane", "usuwamy problemy z oprogramowaniem", "konfigurujemy sieć LAN", "i wiele więcej"],
        kolejnosc=False,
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
        html_element(_F, "form input[type='text'], form input[type='email'], form input:not([type])", dokladnie=3),
        html_element(_F, "form select", dokladnie=1),
        html_element(_F, "form input[type='checkbox']", dokladnie=1),
    ),
)

kryterium(
    "R.4.4",
    "Pod polami przycisk czyszczenia formularza (reset) i przycisk uruchamiający skrypt",
    wszystkie(
        html_element(_F, "form button[type='reset'], form input[type='reset']", min_ile=1),
        html_zdarzenie(_F, "button:not([type='reset']), input[type='button'], input[type='submit']", "onclick", istnieje_funkcja=True),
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

PRZYCISK = "button:not([type='reset']), input[type='button'], input[type='submit']"
POLA = "input[type='text'], input[type='email'], input:not([type])"


def _zostaje_na_stronie(strona):
    return not strona.wyslano, "przycisk wysyła formularz, więc strona się przeładowuje i wynik znika"


def _wiersze_wyniku(strona):
    """Wiersze tekstu widoczne poniżej przycisku (nowy wiersz: <br>, akapit, blok), z zachowaną wielkością liter."""
    zupa = BeautifulSoup(str(strona.soup), "html.parser")
    for el in zupa.select("script, style"):
        el.decompose()
    przycisk = zupa.select_one(PRZYCISK)
    if przycisk is None:
        return []
    przycisk.insert_after("\x00")
    html = re.sub(r"\s+", " ", str(zupa).split("\x00", 1)[1])
    html = re.sub(r"</?(br|p|li|ol|ul|div|section|article|main|footer|form|table|tr|h[1-6]|hr)\b[^>]*>", "\n", html, flags=re.I)
    return [w.strip() for w in BeautifulSoup(html, "html.parser").get_text().split("\n") if w.strip()]


def _nr_wiersza(wiersze, wzorzec):
    """Numer pierwszego wiersza pasującego do wzorca (bez wielkości liter) albo None."""
    return next((i for i, w in enumerate(wiersze) if re.search(wzorzec, w, re.I)), None)


def _element_z_tekstem(strona, wzorzec):
    """Najmniejszy element poniżej przycisku, w którym jest tekst pasujący do wzorca."""
    przycisk = strona.soup.select_one(PRZYCISK)
    pasujace = [
        el for el in (przycisk.find_all_next() if przycisk else [])
        if el.name not in ("script", "style") and re.search(wzorzec, re.sub(r"\s+", " ", el.get_text()), re.I)
    ]
    return ElementRef(strona, pasujace[-1] if pasujace else None, f"tekst {wzorzec!r} poniżej przycisku")


def _uruchom(usluga):
    """Wypełnia formularz, wybiera usługę z listy i klika przycisk."""
    return uruchom_js(K, [
        ("wpisz", (POLA, 0), "Ewelina"),
        ("wpisz", (POLA, 1), "Zawadzka"),
        ("wpisz", (POLA, 2), "Ewa.Z@Poczta.PL"),
        ("wybierz", "form select", usluga),
        ("klik", PRZYCISK),
    ])


_USLUGI = ("konfiguracja sieci LAN", "odzyskiwanie danych")
S_USLUGI = {usluga: _uruchom(usluga) for usluga in _USLUGI}
s_js = S_USLUGI[_USLUGI[0]]

_IMIE_NAZWISKO = r"Ewelina\W+Zawadzka"
_EMAIL = r"ewa\.z@poczta\.pl"


def _dane_z_formularza():
    """Czy w pierwszej linii jest imię i nazwisko, a w którejś z następnych e-mail?"""
    if s_js.blad:
        return False, s_js.blad
    wiersze = _wiersze_wyniku(s_js)
    nazwisko, email = _nr_wiersza(wiersze, _IMIE_NAZWISKO), _nr_wiersza(wiersze, _EMAIL)
    if nazwisko is None or email is None:
        return False, f"poniżej formularza jest {wiersze}, a powinno być imię i nazwisko oraz e-mail"
    return nazwisko < email, f"imię i nazwisko powinny być w pierwszej linii, a e-mail poniżej: {wiersze}"


kryterium(
    "R.6.3",
    "Poniżej formularza w pierwszej linii imię i nazwisko, poniżej e-mail",
    wszystkie(_zostaje_na_stronie(s_js), _dane_z_formularza()),
)

kryterium(
    "R.6.4",
    "Skrypt wyświetla treść zaznaczonego pola listy rozwijalnej",
    wszystkie(*[html_tekst_po(S_USLUGI[usluga], PRZYCISK, usluga) for usluga in _USLUGI]),
)

kryterium(
    "R.6.5",
    "E-mail wyświetlany małymi literami (także po wpisaniu wielkich)",
    ktorykolwiek(
        html_tekst_po(s_js, PRZYCISK, re.compile(_EMAIL)),
        js_styl(_element_z_tekstem(s_js, _EMAIL), None, "text-transform", "lowercase"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
