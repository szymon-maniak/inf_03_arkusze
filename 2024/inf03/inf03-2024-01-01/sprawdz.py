import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from bs4 import BeautifulSoup
from PIL import Image
from sprawdzarka import *

start("inf03-2024-01-01", bez_komentarzy=True)


def _plik_graficzny(nazwa):
    """Zwraca nazwę pliku (nazwa + rozszerzenie umożliwiające przezroczystość), np. logo.png / logo.gif."""
    for rozsz in ("png", "gif", "webp", "tiff", "bmp"):
        if plik_istnieje(f"{nazwa}.{rozsz}")[0]:
            return f"{nazwa}.{rozsz}"
    return f"{nazwa}.png"


LOGO, BANER1, BANER2 = _plik_graficzny("logo"), _plik_graficzny("baner1"), _plik_graficzny("baner2")
STRONY = ["index.html", "uslugi.html", "kontakt.html"]
G, U, K = STRONY
PRZYCISKI = "input[type=button], input[type=reset], input[type=submit], button"

b_kontener = blok(G, selektor="body > *:not(script)")
b_logo = blok(G, zawiera_selektor=f"img[src='{LOGO}']")
b_menu = blok(G, zawiera_selektor="a")
b_baner = blok(G, zawiera_selektor="img[src='animacja.gif']")
b_glowny = blok(G, zawiera_selektor="h2")
b_stopka = blok(G, zawiera_selektor="strong")
b_glowny_u = blok(U, zawiera_selektor="h2")
b_glowny_k = blok(K, zawiera_selektor="h2")


def _klatki_to_banery():
    """Czy jedna klatka animacji przedstawia baner1, a druga baner2 (a nie dwa razy ten sam obraz)?"""
    ok, powod = obraz("animacja.gif", klatki=2, szerokosc=1000, wysokosc=200, tolerancja=2)
    if not ok or not pliki_istnieja(BANER1, BANER2)[0]:
        return ok, powod
    folder = sprawdzarka._stan.folder_rozwiazania
    gif, klatki = Image.open(folder / "animacja.gif"), []
    for nr in range(2):
        gif.seek(nr)
        klatki.append(sprawdzarka._szary_na_bialym(gif).resize((250, 50)))
    banery = [sprawdzarka._szary_na_bialym(Image.open(folder / b)).resize((250, 50)) for b in (BANER1, BANER2)]
    podobne = [min((0, 1), key=lambda b: sprawdzarka._roznica_obrazow(klatka, banery[b])) for klatka in klatki]
    return sorted(podobne) == [0, 1], "klatki animacji nie przedstawiają dwóch różnych banerów"


def _styl_przyciskow(wlasciwosc, wartosc):
    """Czy KAŻDY przycisk strony kontakt.html ma styl nadany selektorem elementu (nie klasy ani id), a pola edycyjne go nie mają?"""
    przyciski = b_glowny_k.tag.select(PRZYCISKI) if b_glowny_k.tag is not None else []
    # same przyciski, bez klas, identyfikatorów i bloków nadrzędnych
    kopie = "".join(f'<{p.name} type="{p.get("type", "submit")}"></{p.name}>' for p in przyciski)
    strona = Strona(K, f"<body>{kopie}</body>")
    return css_tylko_dla("styl.css", strona, wlasciwosc, wartosc, selektor_html=PRZYCISKI, poza="input[type=text], input[type=email], textarea")


def _po_kliknieciu(*kroki):
    """Strona kontakt.html po wypełnieniu pól i wykonaniu kroków."""
    return uruchom_js(K, [
        ("wpisz", ("input[type=text], input:not([type])", 0), "Anna"),
        ("wpisz", ("input[type=text], input:not([type])", 1), "Nowak"),
        ("wpisz", "input[type=email]", "anna@poczta.pl"),
        ("wpisz", "textarea", "Kiedy odebrać sprzęt?"),
        *kroki,
    ])


PRZESLIJ, REGULAMIN = ("klik", PRZYCISKI, "Prześlij"), "Musisz zapoznać się z regulaminem"
s_bez_zgody = _po_kliknieciu(PRZESLIJ)
# najpierw bez zgody: kolor czerwony musi się potem zmienić na Navy
s_ze_zgoda = _po_kliknieciu(PRZESLIJ, ("zaznacz", "input[type=checkbox]"), PRZESLIJ)
s_reset = _po_kliknieciu(("zaznacz", "input[type=checkbox]"), ("klik", PRZYCISKI, "Resetuj"))


def _komunikat(strona, tekst):
    """Najbardziej zagnieżdżony element strony, w którym jest podany tekst."""
    if strona.blad or strona.soup.body is None:
        return ElementRef(strona, None, f"komunikat {tekst!r}")
    pasujace = [e for e in strona.soup.body.find_all(True) if e.name not in ("script", "style") and html_tekst(ElementRef(strona, e), None, tekst)[0]]
    return ElementRef(strona, pasujace[-1] if pasujace else None, f"komunikat {tekst!r}")


def _linie(cel):
    """Tekst elementu podzielony na linie tak, jak widać go w przeglądarce (<br> i znaczniki blokowe)."""
    if cel.tag is None:
        return []
    kopia = BeautifulSoup(re.sub(r"\s+", " ", str(cel.tag)), "html.parser")
    for el in kopia.select("br, p, div, h1, h2, h3, h4, h5, h6, li, tr"):
        el.insert_before("\n")
        el.insert_after("\n")
    return [linia.strip() for linia in kopia.get_text().split("\n") if linia.strip()]


def _dane_w_liniach():
    """Czy w pierwszej linii jest imię i nazwisko, a w następnej 'Treść Twojej sprawy:' i treść zgłoszenia?"""
    if s_ze_zgoda.blad:
        return False, s_ze_zgoda.blad
    linie = [normalizuj_tekst(linia) for linia in _linie(blok(s_ze_zgoda, selektor="body"))]
    ok = any(a == "anna nowak" and re.fullmatch(r"tresc twojej sprawy: ?kiedy odebrac sprzet\?\W*", b) for a, b in zip(linie, linie[1:]))
    return ok, "po zaznaczeniu pola wyboru brak linii 'ANNA NOWAK', a pod nią 'Treść Twojej sprawy: Kiedy odebrać sprzęt?'"


def _nazwy_znaczace():
    """Odrzuca nazwy zmiennych i funkcji typu a, x, x1 (dozwolone: licznik pętli i zdarzenie)."""
    kod, blad = sprawdzarka._wczytaj_js(K)
    if blad:
        return False, blad
    kod = sprawdzarka._usun_napisy_js(kod)
    nazwy = re.findall(r"\b(?:let|var|const|function)\s+([A-Za-z_$][\w$]*)|(?<![\w.$])([A-Za-z_$][\w$]*)\s*=(?![=>])", kod)
    zle = sorted({n for para in nazwy for n in para if re.fullmatch(r"[A-Za-z_$]\d*", n)} - set("ijke"))
    return not zle, f"nic nieznaczące nazwy: {', '.join(zle)}"


# R.1 Grafika i animacja
kryterium(
    "R.1.1",
    "Przynajmniej jeden z obrazów (logo, baner1, baner2) w formacie umożliwiającym przezroczystość, z przezroczystym tłem",
    ktorykolwiek(obraz(LOGO, przezroczyste=True), obraz(BANER1, przezroczyste=True), obraz(BANER2, przezroczyste=True)),
)
recznie("R.1.2", "Logo zawiera napis 'IT' w kolorze niebieskim, wypełniający całą przestrzeń grafiki")
kryterium("R.1.3", "Logo: wysokość i szerokość 100 px (±2 px)", obraz(LOGO, 100, 100, tolerancja=2))
recznie("R.1.4", "Baner zawiera grafikę z pliku grafika.jpg wyrównaną do lewej, w całości (obie myszy widoczne)")
recznie("R.1.5", "baner1: napis 'Usługi informatyczne'; baner2: 'doświadczenie, niezawodność, konkurencyjne ceny' w trzech liniach; czcionka szeryfowa, pochylona, niebieska")
kryterium("R.1.6", "baner1 i baner2: wysokość 200 px (±2 px), szerokość 1000 px (±2 px)", wszystkie(obraz(BANER1, 1000, 200, tolerancja=2), obraz(BANER2, 1000, 200, tolerancja=2)))
kryterium("R.1.7", "Animacja zapisana jako animacja.gif", obraz("animacja.gif", format="GIF"))
kryterium("R.1.8", "Animacja zawiera obrazy dwóch banerów wyświetlane na zmianę (2 klatki)", _klatki_to_banery())
kryterium("R.1.9", "Opóźnienie między klatkami 3000 ms (zrzut klatki.jpg z oknem z wartością opóźnienia - sprawdzić ręcznie)", wszystkie(obraz("animacja.gif", czas_klatki=3000, czas_tolerancja=10), plik_istnieje("klatki.jpg")))

# R.2 Wygląd witryny internetowej
kryterium(
    "R.2.1",
    "index.html, uslugi.html, kontakt.html: HTML5, lang='pl', kodowanie znaków",
    ktorykolwiek(*(wszystkie(pliki_istnieja(*STRONY), html5(s)) for s in STRONY)),
)
kryterium("R.2.2", "Tytuł strony 'Firma IT'", ktorykolwiek(*(html_tytul(s, "Firma IT") for s in STRONY)))
kryterium("R.2.3", "Na karcie przeglądarki ikona z obrazem logo", ktorykolwiek(*(html_favicon(s, LOGO) for s in STRONY)))
kryterium(
    "R.2.4",
    "Podział na bloki: kontener, w nim blok logo i menu, baner, blok główny, stopka (znaczniki sekcji)",
    wszystkie(
        (b_kontener.tag is not None and all(b.tag is not None and b_kontener.tag in b.tag.parents for b in (b_logo, b_menu, b_baner, b_glowny, b_stopka)), "brak kontenera zawierającego bloki logo, menu, baner, główny i stopkę"),
        (len({id(b.tag) for b in (b_logo, b_menu, b_baner, b_glowny, b_stopka)}) == 5, "bloki logo, menu, baner, główny i stopka nie są osobnymi blokami"),
    ),
)
kryterium(
    "R.2.5",
    "W bloku logo obraz logo z alt='firma it' lub w banerze animacja.gif z alt='Usługi informatyczne'",
    ktorykolwiek(
        html_atrybut(G, f"img[src='{LOGO}']", "alt", "firma it"),
        html_atrybut(G, "img[src='animacja.gif']", "alt", "Usługi informatyczne"),
    ),
)
kryterium(
    "R.2.6",
    "W bloku głównym h2: 'Firma IT' (index.html), 'Oferta' (uslugi.html), 'Kontakt' (kontakt.html)",
    ktorykolwiek(html_tekst(b_glowny, "h2", "Firma IT"), html_tekst(b_glowny_u, "h2", "Oferta"), html_tekst(b_glowny_k, "h2", "Kontakt")),
)
kryterium(
    "R.2.7",
    "W stopce numer zdającego w <strong>; w bloku głównym <hr>; na stronie głównej paragraf 'Jesteśmy firmą z wieloletnim doświadczeniem w zakresie IT.'",
    wszystkie(html_podpis(b_stopka, None, "Autor strony:", "strong"), html_element(b_glowny, "hr"), html_tekst(b_glowny, "p", "Jesteśmy firmą z wieloletnim doświadczeniem w zakresie IT.")),
)
kryterium(
    "R.2.8",
    "uslugi.html: w bloku głównym jedna lista numerowana: Outsourcing IT, Konfiguracja komputerów, Sprzęt komputerowy, Strony internetowe",
    wszystkie(
        html_element(b_glowny_u, "ol", dokladnie=1),
        html_element(b_glowny_u, "ol li", dokladnie=4),
        html_tekst(b_glowny_u, "ol li", ["Outsourcing IT", "Konfiguracja komputerów", "Sprzęt komputerowy", "Strony internetowe"]),
    ),
)
kryterium("R.2.9", "kontakt.html: tabela o 2 kolumnach i 6 wierszach (table, tr, td)", html_tabela(b_glowny_k, wierszy=6, kolumn=2, wymagaj_td=True))
kryterium(
    "R.2.10",
    "kontakt.html: trzy pola edycyjne, jedno wielowierszowe (textarea), jedno pole wyboru i dwa przyciski",
    wszystkie(
        html_element(b_glowny_k, "input[type=text], input[type=email], input:not([type])", dokladnie=3),
        html_element(b_glowny_k, "textarea", dokladnie=1),
        html_element(b_glowny_k, "input[type=checkbox]", dokladnie=1),
        html_element(b_glowny_k, "input[type=button], input[type=reset], input[type=submit], button", dokladnie=2),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z Obrazem 3 w arkuszu")
kryterium(
    "R.3.2",
    "Odnośniki w bloku menu: 'Strona główna' -> index.html, 'Usługi' -> uslugi.html, 'Kontakt' -> kontakt.html",
    wszystkie(html_link(b_menu, href="index.html", tekst="Strona Główna"), html_link(b_menu, href="uslugi.html", tekst="Usługi"), html_link(b_menu, href="kontakt.html", tekst="Kontakt")),
)
kryterium(
    "R.3.3",
    "kontakt.html: jedno pole edycyjne typu email; pole wielowierszowe ma 10 wierszy i 40 kolumn",
    wszystkie(html_element(b_glowny_k, "input[type=email]"), html_atrybut(b_glowny_k, "textarea", "rows", "10"), html_atrybut(b_glowny_k, "textarea", "cols", "40")),
)
kryterium(
    "R.3.4",
    "Jeden przycisk czyści dane z pól ('Resetuj'), drugi uruchamia skrypt (zdarzenie kliknięcia)",
    wszystkie(
        html_atrybut(s_reset, "input[type=text], input[type=email], input:not([type])", "value", "", wszystkie=True),
        html_tekst(s_reset, "textarea", "", dokladnie=True),
        nie_(html_atrybut(s_reset, "input[type=checkbox]", "checked"), "przycisk 'Resetuj' nie czyści pola wyboru"),
        html_zdarzenie(K, selektor="button:not([type=reset]), input[type=button], input[type=submit]", zdarzenie="onclick", istnieje_funkcja=True),
    ),
)
kryterium(
    "R.3.5",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    ktorykolwiek(*(html_arkusz_css(s, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True) for s in STRONY)),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "Cała strona (body/html): font-family Helvetica, tło #EEEEEE",
    ktorykolwiek(
        wszystkie(css("styl.css", "body", "font-family", "Helvetica"), css("styl.css", "body", "background-color", "#EEEEEE")),
        wszystkie(css("styl.css", "html", "font-family", "Helvetica"), css("styl.css", "html", "background-color", "#EEEEEE")),
    ),
)
kryterium(
    "R.4.2",
    "Tło: logo, menu i stopka LightBlue; baner #DDDDDD",
    wszystkie(
        css_dla("styl.css", b_logo, "background-color", "LightBlue"),
        css_dla("styl.css", b_menu, "background-color", "LightBlue"),
        css_dla("styl.css", b_stopka, "background-color", "LightBlue"),
        css_dla("styl.css", b_baner, "background-color", "#DDDDDD"),
    ),
)
kryterium("R.4.3", "Blok główny: kolor czcionki Navy", css_dla("styl.css", b_glowny, "color", "Navy"))
kryterium(
    "R.4.4",
    "Szerokość: kontener 90%, bloki logo i menu 50%",
    wszystkie(
        css_dla("styl.css", b_kontener, "width", "90%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_logo, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_menu, "width", "50%", akceptuj_flex_grid=True),
    ),
)
kryterium(
    "R.4.5",
    "Wysokość: logo i menu 100px, baner 200px, główny 400px",
    wszystkie(css_dla("styl.css", b_logo, "height", "100px"), css_dla("styl.css", b_menu, "height", "100px"), css_dla("styl.css", b_baner, "height", "200px"), css_dla("styl.css", b_glowny, "height", "400px")),
)
kryterium("R.4.6", "Stopka: text-align right", css_dla("styl.css", b_stopka, "text-align", "right"))
kryterium(
    "R.4.7",
    "Margin: kontener auto, blok główny 50px; padding górny i dolny 10px: logo i menu; padding 10px: stopka",
    wszystkie(
        css_dla("styl.css", b_kontener, "margin", ["auto", "0 auto"]),
        css_dla("styl.css", b_glowny, "margin", "50px"),
        css_dla("styl.css", b_logo, "padding-top", "10px"),
        css_dla("styl.css", b_logo, "padding-bottom", "10px"),
        css_dla("styl.css", b_menu, "padding-top", "10px"),
        css_dla("styl.css", b_menu, "padding-bottom", "10px"),
        css_dla("styl.css", b_stopka, "padding", "10px"),
    ),
)
_cechy_menu = [
    css_tylko_dla("styl.css", b_menu, "color", "Navy", selektor_html="a"),
    css_tylko_dla("styl.css", b_menu, "font-size", "150%", selektor_html="a"),
    css_tylko_dla("styl.css", b_menu, "font-weight", "bold", selektor_html="a"),
    css_tylko_dla("styl.css", b_menu, "text-decoration", "none", selektor_html="a"),
    css_tylko_dla("styl.css", b_menu, "margin", "10px", selektor_html="a"),
    css_tylko_dla("styl.css", b_menu, "padding", "5px", selektor_html="a"),
]
kryterium(
    "R.4.8",
    "Odnośniki z bloku menu: Navy, 150%, pogrubione, bez podkreślenia, margin 10px, padding 5px (wystarczą 4 cechy z 6; styl tylko w bloku menu)",
    (sum(1 for r in _cechy_menu if r[0]) >= 4, f"spełnione tylko {sum(1 for r in _cechy_menu if r[0])} z 6 cech, wymagane 4"),
)
kryterium(
    "R.4.9",
    "Selektory przycisków (oba przyciski, selektor elementu): tło LightBlue i kolor czcionki Navy",
    wszystkie(_styl_przyciskow("background-color", "LightBlue"), _styl_przyciskow("color", "Navy")),
)
kryterium(
    "R.4.10",
    "Odnośnik menu po najechaniu: obramowanie 1px solid Navy",
    css_dla("styl.css", b_menu, "border", "1px solid Navy", selektor_html="a", pseudoklasa="hover"),
)

# R.5 Skrypt JavaScript
b_wynik = _komunikat(s_ze_zgoda, "Treść Twojej sprawy")
kryterium(
    "R.5.1",
    "Skrypt napisany w języku uruchamianym po stronie przeglądarki; funkcja wywoływana po wciśnięciu przycisku 'Prześlij'",
    wszystkie(
        js_istnieje(K),
        html_skrypt(K),
        js_funkcja(K),
        html_zdarzenie(K, selektor="button:not([type=reset]), input[type=button], input[type=submit]", zdarzenie="onclick", istnieje_funkcja=True),
    ),
)
kryterium("R.5.2", "Skrypt pobiera wartość z przynajmniej jednej kontrolki", js_zawiera(K, r"\.value\b|\.checked\b", regex=True))
kryterium(
    "R.5.3",
    "Bez zaznaczonego pola wyboru komunikat 'Musisz zapoznać się z regulaminem'",
    wszystkie(
        ktorykolwiek(html_tekst(s_bez_zgody, "body", REGULAMIN), js_komunikat(s_bez_zgody, REGULAMIN)),
        nie_(html_tekst(s_ze_zgoda, "body", REGULAMIN), "komunikat jest także po zaznaczeniu pola wyboru"),
    ),
)
kryterium("R.5.4", "Po zaznaczeniu pola wyboru: w pierwszej linii imię i nazwisko, poniżej 'Treść Twojej sprawy:', następnie treść zgłoszenia", _dane_w_liniach())
kryterium(
    "R.5.5",
    "Komunikat wyświetlany w bloku głównym, w akapicie",
    wszystkie(
        html_tekst(blok(s_bez_zgody, zawiera_selektor="h2"), "p", REGULAMIN),
        html_tekst(blok(s_ze_zgoda, zawiera_selektor="h2"), "p", "Treść Twojej sprawy"),
    ),
)
kryterium(
    "R.5.6",
    "Bez zaznaczenia pola komunikat w kolorze czerwonym, w innym przypadku w kolorze Navy",
    wszystkie(js_styl(_komunikat(s_bez_zgody, REGULAMIN), None, "color", "red"), js_styl(b_wynik, None, "color", "Navy")),
)
kryterium(
    "R.5.7",
    "Imię i nazwisko zmieniane na wielkie litery (toUpperCase)",
    wszystkie(
        js_zawiera(K, r"toUpperCase\s*\(|toLocaleUpperCase\s*\(", regex=True),
        # gdy skrypt nic nie wyświetla, zasady każą sprawdzić samą funkcję w kodzie
        ktorykolwiek(html_tekst(s_ze_zgoda, "body", "ANNA NOWAK", wielkosc_liter=True), (b_wynik.tag is None and not s_ze_zgoda.blad, s_ze_zgoda.blad or "imię lub nazwisko nie jest zapisane wielkimi literami")),
    ),
)
kryterium("R.5.8", "Znaczące nazewnictwo wszystkich zmiennych i funkcji (nazwy typu a, x są błędem)", wszystkie(js_funkcja(K), _nazwy_znaczace()))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
