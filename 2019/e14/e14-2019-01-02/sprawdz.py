"""Sprawdzarka e14-2019-01-02."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-01-02")

S = "formaty.html"
CSS = "styl2.css"

# ---------------------------------------------------------------------------
# R.1 Grafika
# ---------------------------------------------------------------------------

kryterium(
    "R.1.1",
    "Obraz przeskalowany z zachowaniem proporcji: wysokość 300px, szerokość 533px (±5px)",
    obraz("napisy.png", szerokosc=533, wysokosc=300, tolerancja=5),
)

kryterium(
    "R.1.2",
    "Obraz napisy zapisany w formacie umożliwiającym przezroczystość (np. PNG)",
    obraz("napisy.png", format=("PNG", "GIF", "WEBP", "TIFF")),
)

kryterium("R.1.3", "Obraz jest w odcieniach szarości", obraz("napisy.png", skala_szarosci=True))

kryterium("R.1.4", "Białe tło zastąpione przezroczystością", obraz("napisy.png", przezroczyste=True))

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

b_baner = blok(S, zawiera_selektor="h1")
b_g1 = blok(S, zawiera_selektor="ul")
b_g2 = blok(S, zawiera_selektor="table")
b_g3 = blok(S, zawiera_selektor="img[src='napisy.png']")
b_glowny = blok(S, zawiera_selektor="input[type='number']")
b_stopka = blok(S, zawiera_tekst="Formatowaniem tekstu zajmował")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 6 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Witryna w pliku formaty.html z kodowaniem polskich znaków",
    wszystkie(plik_istnieje(S), html5(S, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False)),
)

kryterium("R.2.2", "Tytuł strony: 'Formatowanie'", html_tytul(S, "Formatowanie"))

_ok_b, _pow_b = _rozne_bloki(b_baner, b_g1, b_g2, b_g3, b_glowny, b_stopka)
_opis_23 = "Podział na bloki: baner, trzy panele górne, panel główny, stopka (znaczniki sekcji)"
if _ok_b:
    recznie("R.2.3", _opis_23)
else:
    kryterium("R.2.3", _opis_23, (False, _pow_b))

kryterium(
    "R.2.4",
    "Baner h1 'Formatowanie dokumentów HTML', w panelach górnych h2 ('Przykład listy - hobby' / 'Przykład tabeli - rozkład dnia'), przynajmniej jeden paragraf w stopce lub panelu głównym",
    wszystkie(
        html_tekst(b_baner, "h1", "Formatowanie dokumentów HTML"),
        ktorykolwiek(
            html_tekst(b_g1, "h2", "Przykład listy - hobby"),
            html_tekst(b_g2, "h2", "Przykład tabeli - rozkład dnia"),
        ),
        ktorykolwiek(html_element(b_stopka, "p", min_ile=1), html_element(b_glowny, "p", min_ile=1)),
    ),
)


def _lista_zagniezdzona():
    if b_g1.tag is None:
        return False, "nie znaleziono pierwszego panelu górnego"
    ul = b_g1.tag.find("ul")
    if ul is None:
        return False, "brak listy punktowanej ul"
    ol = ul.find("ol")
    if ol is None:
        return False, "brak zagnieżdżonej listy numerowanej ol w ul"
    return True, ""


kryterium(
    "R.2.5",
    "Panel górny pierwszy: lista punktowana (muzyka, turystyka, książki) z zagnieżdżoną numerowaną (góry, jeziora, na rowerze)",
    wszystkie(
        _lista_zagniezdzona(),
        html_element(b_g1, "ul ol li", dokladnie=3),
        html_element(b_g1, "ul > li", dokladnie=3),
        html_tekst(b_g1, "ul li", ["muzyka", "turystyka", "książki", "góry", "jeziora", "na rowerze"]),
        html_kolejnosc(b_g1, ["ul > li", "ol", "ol li"]),
    ),
)


def _tabela():
    if b_g2.tag is None:
        return False, "nie znaleziono drugiego panelu górnego"
    t = b_g2.tag.find("table")
    if t is None:
        return False, "brak tabeli"
    wiersze = t.find_all("tr")
    if len(wiersze) != 5:
        return False, f"tabela ma {len(wiersze)} wierszy, oczekiwano 5"
    # liczba kolumn z uwzględnieniem scalonych komórek
    zajete = {}
    for i, w in enumerate(wiersze):
        kol = 0
        for c in w.find_all(["td", "th"]):
            while zajete.get((i, kol)):
                kol += 1
            rs = int(c.get("rowspan", 1) or 1)
            cs = int(c.get("colspan", 1) or 1)
            for r in range(rs):
                for k in range(cs):
                    zajete[(i + r, kol + k)] = True
            kol += cs
    kolumn = max(k for (_, k) in zajete) + 1
    if kolumn != 2:
        return False, f"tabela ma {kolumn} kolumn, oczekiwano 2"
    return True, ""


def _naglowki_i_scalenie():
    if b_g2.tag is None:
        return False, "nie znaleziono drugiego panelu górnego"
    t = b_g2.tag.find("table")
    if t is None:
        return False, "brak tabeli"
    wiersze = t.find_all("tr")
    if not wiersze or len(wiersze[0].find_all("th")) != 2 or wiersze[0].find("td"):
        return False, "pierwszy wiersz tabeli nie składa się z dwóch nagłówków th"
    if len(wiersze) != 5:
        return False, "tabela nie ma 5 wierszy"
    sc = [c for c in t.find_all(["td", "th"]) if str(c.get("rowspan", "1")).strip() == "2"]
    if not sc:
        return False, "brak scalonej komórki (rowspan=2) w drugiej kolumnie"
    ostatnie = wiersze[3].find_all(["td", "th"])
    if not ostatnie or ostatnie[-1] is not sc[0] or len(wiersze[4].find_all(["td", "th"])) != 1:
        return False, "dwa ostatnie wiersze drugiej kolumny nie są scalone"
    return True, ""


kryterium(
    "R.2.6",
    "Panel górny drugi: tabela 2 kolumny x 5 wierszy z tekstem z obrazu 4",
    wszystkie(
        _tabela(),
        html_tekst(
            b_g2,
            "table",
            ["Pora dnia", "obowiązki", "rano", "nauka", "południe", "zajęcia dodatkowe", "popołudnie", "moje hobby", "wieczór"],
        ),
    ),
)

kryterium(
    "R.2.7",
    "Pierwszy wiersz tabeli to nagłówki th, w drugiej kolumnie dwa ostatnie wiersze scalone",
    _naglowki_i_scalenie(),
)

kryterium(
    "R.2.8",
    "Panel górny trzeci: obraz napisy.png z alt 'technologia web'",
    wszystkie(
        html_atrybut(b_g3, "img", "src", "napisy.png"),
        html_atrybut(b_g3, "img[src='napisy.png']", "alt", "technologia web"),
    ),
)


def _lista_wyboru():
    if b_glowny.tag is None:
        return False, "nie znaleziono panelu głównego"
    opcje = [normalizuj_tekst(o.get_text(strip=True)) for o in b_glowny.tag.select("select option")]
    if sorted(opcje) != sorted([normalizuj_tekst("prosty"), normalizuj_tekst("kursywa")]):
        return False, f"lista wyboru powinna mieć opcje 'prosty' i 'kursywa' (jest: {opcje})"
    return True, ""


kryterium(
    "R.2.9",
    "Panel główny: pole do wprowadzania danych, lista wyboru z 'prosty' i 'kursywa' oraz trzy przyciski",
    wszystkie(
        html_element(b_glowny, "input[type='number']", min_ile=1),
        _lista_wyboru(),
        html_element(b_glowny, "button, input[type='button'], input[type='submit']", dokladnie=3),
    ),
)


def _stopka_pesel():
    if b_stopka.tag is None:
        return False, "nie znaleziono stopki"
    txt = b_stopka.tag.get_text(" ", strip=True)
    if "formatowaniem tekstu zajmowal" not in normalizuj_tekst(txt):
        return False, f"w stopce brak napisu 'Formatowaniem tekstu zajmował się:' (jest: {txt!r})"
    pochylone = b_stopka.tag.find(["i", "em"]) or css_dla(CSS, b_stopka, "font-style", "italic")[0]
    if not pochylone:
        return False, "numer PESEL w stopce nie jest pochylony (<i> / <em> / font-style: italic)"
    return True, ""


kryterium("R.2.10", "Stopka: 'Formatowaniem tekstu zajmował się:' + numer PESEL pochyloną czcionką", _stopka_pesel())

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "W stopce odnośnik do strony formatowanie.pl",
    html_tekst(b_stopka, "a[href*='formatowanie.pl']", "Odwiedź także"),
)

kryterium(
    "R.3.3",
    "Strona formatowanie.pl otwierana w osobnym oknie (target=_blank)",
    html_atrybut(b_stopka, "a[href*='formatowanie.pl']", "target", "_blank"),
)

kryterium("R.3.4", "Pole do wprowadzania danych jest typu number", html_element(b_glowny, "input[type='number']", min_ile=1))

kryterium(
    "R.3.5",
    "Kliknięcie przynajmniej jednego przycisku wywołuje funkcję ze skryptu",
    wszystkie(js_funkcja(S), html_zdarzenie(S, "button, input[type='button']", "onclick")),
)

kryterium(
    "R.3.6",
    "Połączenie z zewnętrznym arkuszem styl2.css, formatowanie jedynie z CSS",
    html_arkusz_css(S, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium("R.4.1", "Domyślny (*) krój czcionki Georgia", css(CSS, "*", "font-family", "Georgia"))

kryterium(
    "R.4.2",
    "Tło: baner i stopka #824555, trzy panele górne #A26475, panel główny #F0EAE2",
    wszystkie(
        css_dla(CSS, b_baner, "background-color", "#824555"),
        css_dla(CSS, b_stopka, "background-color", "#824555"),
        css_dla(CSS, b_g1, "background-color", "#A26475"),
        css_dla(CSS, b_g2, "background-color", "#A26475"),
        css_dla(CSS, b_g3, "background-color", "#A26475"),
        css_dla(CSS, b_glowny, "background-color", "#F0EAE2"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki: baner, trzy panele górne, stopka",
    wszystkie(*[css_dla(CSS, b, "color", "white") for b in (b_baner, b_g1, b_g2, b_g3, b_stopka)]),
)

kryterium(
    "R.4.4",
    "Wysokość trzech paneli górnych 300px",
    wszystkie(*[css_dla(CSS, b, "height", "300px") for b in (b_g1, b_g2, b_g3)]),
)

kryterium(
    "R.4.5",
    "Szerokość: pierwszy i drugi panel górny 30%, trzeci 40%",
    wszystkie(
        css_dla(CSS, b_g1, "width", "30%", akceptuj_flex_grid=True),
        css_dla(CSS, b_g2, "width", "30%", akceptuj_flex_grid=True),
        css_dla(CSS, b_g3, "width", "40%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu: baner i stopka do środka, trzeci panel górny do prawej",
    wszystkie(
        css_dla(CSS, b_baner, "text-align", "center"),
        css_dla(CSS, b_stopka, "text-align", "center"),
        css_dla(CSS, b_g3, "text-align", "right"),
    ),
)

kryterium(
    "R.4.7",
    "Padding: baner i stopka 20px, panel główny 50px",
    wszystkie(
        css_dla(CSS, b_baner, "padding", "20px"),
        css_dla(CSS, b_stopka, "padding", "20px"),
        css_dla(CSS, b_glowny, "padding", "50px"),
    ),
)


def _tabela_css(sel):
    cechy = [
        css_dla(CSS, b_g2, "border-width", "2px", selektor_html=sel)[0],
        css_dla(CSS, b_g2, "border-style", "solid", selektor_html=sel)[0],
        css_dla(CSS, b_g2, "border-color", "#69293A", selektor_html=sel)[0],
        css_dla(CSS, b_g2, "padding", "7px", selektor_html=sel)[0],
        css_dla(CSS, b_g2, "border-collapse", "collapse", selektor_html="table")[0],
    ]
    # zapis skrócony border: 2px solid #69293A
    if css_dla(CSS, b_g2, "border", "2px solid #69293A", selektor_html=sel)[0]:
        cechy[0] = cechy[1] = cechy[2] = True
    return cechy


def _stylowanie_tabeli():
    for sel in ("table", "td", "th"):
        cechy = _tabela_css(sel)
        if sum(cechy) < 4:
            return False, f"dla selektora {sel} spełniono {sum(cechy)} z 5 cech (obramowanie 2px solid #69293A, padding 7px, border-collapse), wymagane 4"
    return True, ""


kryterium(
    "R.4.8",
    "Selektory table, td, th: obramowanie 2px ciągłe #69293A, padding 7px, border-collapse: collapse (min. 4 z 5 cech)",
    _stylowanie_tabeli(),
)

kryterium(
    "R.4.9",
    "Lista punktowana: styl punktora kwadrat",
    css_dla(CSS, b_g1, "list-style-type", "square", selektor_html="ul"),
)

_btn = lambda i: blok(S, selektor="button, input[type='button'], input[type='submit']", indeks=i)
_CZERW = ("red", "darkred", "crimson", "firebrick", "indianred", "tomato", "orangered", "#ff0000", "#f00")
_ZIEL = ("green", "darkgreen", "lime", "limegreen", "forestgreen", "seagreen", "lightgreen", "mediumseagreen", "springgreen", "lawngreen", "chartreuse", "yellowgreen", "olive")
_NIEB = ("blue", "darkblue", "mediumblue", "navy", "royalblue", "dodgerblue", "deepskyblue", "steelblue", "cornflowerblue", "skyblue", "lightskyblue", "midnightblue", "lightblue")

kryterium(
    "R.4.10",
    "Przyciski: pierwszy tło czerwone, drugi zielone, trzeci niebieskie (dowolny odcień)",
    wszystkie(
        css_dla(CSS, _btn(0), "background-color", _CZERW),
        css_dla(CSS, _btn(1), "background-color", _ZIEL),
        css_dla(CSS, _btn(2), "background-color", _NIEB),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt
# ---------------------------------------------------------------------------

kryterium("R.5.1", "Skrypt napisano w języku JavaScript", wszystkie(html_skrypt(S), js_istnieje(S)))

kryterium(
    "R.5.2",
    "Skrypt odwołuje się do ostatniego paragrafu z panelu głównego",
    ktorykolwiek(
        js_zawiera(S, r"(getElementById|querySelector|getElementsByTagName|getElementsByClassName)\s*\(", regex=True),
    ),
)



def _html_lub_js(wzorzec):
    """Wartość może być zapisana w skrypcie albo w HTML (argument onclick, value opcji)."""
    return ktorykolwiek(
        js_zawiera(S, wzorzec, regex=True, bez_wielkosci=True),
        plik_zawiera(S, wzorzec, regex=True),
    )


kryterium(
    "R.5.3",
    "Przyciski zmieniają kolor czcionki paragrafu na czerwony / zielony / niebieski",
    wszystkie(
        js_zawiera(S, r"\.style\.color\b|\.style\[\s*['\"]color['\"]\s*\]|setAttribute\s*\(\s*['\"]style['\"]|style\.cssText", regex=True),
        _html_lub_js(r"\bred\b"),
        _html_lub_js(r"\bgreen\b"),
        _html_lub_js(r"\bblue\b"),
    ),
)

kryterium(
    "R.5.4",
    "Przycisk zmienia rozmiar czcionki paragrafu na wartość z pola, w procentach",
    wszystkie(
        js_zawiera(S, r"\.value\b", regex=True),
        js_zawiera(S, r"fontSize|font-size", regex=True),
        js_zawiera(S, r"%", regex=False),
    ),
)

kryterium(
    "R.5.5",
    "Przycisk zmienia styl czcionki paragrafu (pochylony 'kursywa' / wyprostowany 'prosty') wg listy wyboru",
    wszystkie(
        js_zawiera(S, r"fontStyle|font-style", regex=True),
        _html_lub_js(r"italic"),
        _html_lub_js(r"normal"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
