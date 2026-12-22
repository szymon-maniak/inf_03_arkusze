import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from bs4 import BeautifulSoup
from PIL import Image
from sprawdzarka import *

start("inf03-2024-01-03", bez_komentarzy=True)
# Brak zasad oceniania w repozytorium - kryteria A.1, A.2, ... wynikają z treści arkusza.


def _plik_graficzny(nazwa):
    for rozsz in ("png", "gif", "webp", "tiff", "bmp"):
        if plik_istnieje(f"{nazwa}.{rozsz}")[0]:
            return f"{nazwa}.{rozsz}"
    return f"{nazwa}.png"


LOGO, BANER1, BANER2 = _plik_graficzny("logo"), _plik_graficzny("baner1"), _plik_graficzny("baner2")
G, U, K = "index.html", "uslugi.html", "kontakt.html"
STRONY = [G, U, K]
PRZYCISKI = "input[type=button], input[type=reset], input[type=submit], button"
PRZYCISK_PRZESLIJ = "button:not([type=reset]), input[type=button], input[type=submit]"

b_kontener = blok(G, selektor="body > div")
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


def _akapit_pod_linia(strona, tekst):
    """Czy tekst jest w akapicie bloku głównego pod poziomą linią?"""
    b = blok(strona, zawiera_selektor="h2")
    return wszystkie(js_bez_bledow(strona), html_tekst(b, "p", tekst), html_tekst_po(b, "hr", tekst))


def _nazwy_znaczace():
    """Odrzuca nazwy zmiennych i funkcji typu a, x, x1 (dozwolone: licznik pętli i zdarzenie)."""
    kod, blad = sprawdzarka._wczytaj_js(K)
    if blad:
        return False, blad
    kod = sprawdzarka._usun_napisy_js(kod)
    nazwy = re.findall(r"\b(?:let|var|const|function)\s+([A-Za-z_$][\w$]*)|(?<![\w.$])([A-Za-z_$][\w$]*)\s*=(?![=>])", kod)
    zle = sorted({n for para in nazwy for n in para if re.fullmatch(r"[A-Za-z_$]\d*", n)} - set("ijke"))
    return not zle, f"nic nieznaczące nazwy: {', '.join(zle)}"


# Grafika i animacja
kryterium("A.1", "Logo: tło przezroczyste, wysokość i szerokość 100 px, format umożliwiający zapis przezroczystości", obraz(LOGO, 100, 100, przezroczyste=True))
recznie("A.2", "Logo: napis 'IT' koloru niebieskiego wypełnia całą przestrzeń grafiki")
kryterium("A.3", "Banery baner1 i baner2: tło przezroczyste, wysokość 200 px, szerokość 1000 px", wszystkie(obraz(BANER1, 1000, 200, przezroczyste=True), obraz(BANER2, 1000, 200, przezroczyste=True)))
recznie("A.4", "Banery: grafika.jpg przeskalowana do wysokości 200 px po lewej stronie; z prawej napisy ('Usługi informatyczne' / 'doświadczenie, niezawodność, konkurencyjne ceny'), czcionka szeryfowa, pochylona, niebieska")
kryterium("A.5", "Animacja animacja.gif: baner1 i baner2 na zmianę (2 klatki), opóźnienie 3000 ms", wszystkie(obraz("animacja.gif", 1000, 200, klatki=2, czas_klatki=3000, czas_tolerancja=10, format="GIF"), _klatki_to_banery()))
recznie("A.6", "Zrzut ekranu klatki.jpg z oknem z wprowadzoną wartością opóźnienia (cały ekran z paskiem zadań)")

# Witryna internetowa
kryterium("A.7", "index.html, uslugi.html, kontakt.html: HTML5, lang='pl', jawne kodowanie znaków", wszystkie(pliki_istnieja(*STRONY), *(html5(s) for s in STRONY)))
kryterium("A.8", "Tytuł strony 'Firma IT' na wszystkich stronach", wszystkie(*(html_tytul(s, "Firma IT") for s in STRONY)))
kryterium("A.9", "Ikona witryny z pliku logo na karcie przeglądarki", wszystkie(*(html_favicon(s, LOGO) for s in STRONY)))
kryterium(
    "A.10",
    "Podział na bloki: kontener, w nim obok siebie bloki logo i menu, poniżej baner, blok główny i stopka (znaczniki sekcji)",
    wszystkie(
        (b_kontener.tag is not None and all(b.tag is not None and b_kontener.tag in b.tag.parents for b in (b_logo, b_menu, b_baner, b_glowny, b_stopka)), "brak kontenera zawierającego bloki logo, menu, baner, główny i stopkę"),
        (len({id(b.tag) for b in (b_logo, b_menu, b_baner, b_glowny, b_stopka)}) == 5, "bloki logo, menu, baner, główny i stopka nie są osobnymi blokami"),
        html_semantyczne(G, ["footer"]),
    ),
)
kryterium("A.11", "Blok logo: obraz logo z alt='firma it'", html_atrybut(b_logo, f"img[src='{LOGO}']", "alt", "firma it"))
kryterium(
    "A.12",
    "Blok menu: 'Strona Główna' -> index.html, 'Usługi' -> uslugi.html, 'Kontakt' -> kontakt.html",
    wszystkie(html_link(b_menu, href="index.html", tekst="Strona Główna"), html_link(b_menu, href="uslugi.html", tekst="Usługi"), html_link(b_menu, href="kontakt.html", tekst="Kontakt")),
)
kryterium("A.13", "Baner: animacja.gif z alt='Usługi informatyczne'", html_atrybut(b_baner, "img[src='animacja.gif']", "alt", "Usługi informatyczne"))
kryterium("A.14", "Stopka: 'Autor strony: ' i numer zdającego w <strong>", html_podpis(b_stopka, None, "Autor strony:", "strong"))
kryterium("A.15", "index.html: h2 'Firma IT', paragraf 'Jesteśmy firmą z wieloletnim doświadczeniem w zakresie IT.', linia pozioma", wszystkie(html_tekst(b_glowny, "h2", "Firma IT"), html_tekst(b_glowny, "p", "Jesteśmy firmą z wieloletnim doświadczeniem w zakresie IT."), html_element(b_glowny, "hr")))
kryterium(
    "A.16",
    "uslugi.html: h2 'Oferta', lista numerowana (Outsourcing IT, Konfiguracja komputerów, Sprzęt komputerowy, Strony internetowe), linia pozioma",
    wszystkie(html_tekst(b_glowny_u, "h2", "Oferta"), html_element(b_glowny_u, "ol li", dokladnie=4), html_tekst(b_glowny_u, "ol li", ["Outsourcing IT", "Konfiguracja komputerów", "Sprzęt komputerowy", "Strony internetowe"]), html_element(b_glowny_u, "hr")),
)
kryterium("A.17", "kontakt.html: h2 'Kontakt', tabela 2 kolumny x 6 wierszy, linia pozioma", wszystkie(html_tekst(b_glowny_k, "h2", "Kontakt"), html_tabela(b_glowny_k, wierszy=6, kolumn=2, wymagaj_td=True), html_element(b_glowny_k, "hr")))
kryterium(
    "A.18",
    "kontakt.html - zawartość tabeli: pola edycyjne (imię, nazwisko, e-mail typu email), textarea 10 wierszy x 40 kolumn, pole wyboru z napisem, przycisk 'Resetuj' czyszczący kontrolki i przycisk 'Prześlij'",
    wszystkie(
        html_tekst(b_glowny_k, "td", ["Imię", "Nazwisko", "E-mail", "Zgłoszenie", "Zapoznałam/em się z regulaminem"]),
        html_element(b_glowny_k, "input[type=text], input:not([type])", dokladnie=2),
        html_element(b_glowny_k, "input[type=email]", dokladnie=1),
        html_atrybut(b_glowny_k, "textarea", "rows", "10"),
        html_atrybut(b_glowny_k, "textarea", "cols", "40"),
        html_element(b_glowny_k, "input[type=checkbox]", dokladnie=1),
        html_element(b_glowny_k, PRZYCISKI, dokladnie=2),
        html_atrybut(s_reset, "input[type=text], input[type=email], input:not([type])", "value", "", wszystkie=True),
        html_tekst(s_reset, "textarea", "", dokladnie=True),
        nie_(html_atrybut(s_reset, "input[type=checkbox]", "checked"), "przycisk 'Resetuj' nie czyści pola wyboru"),
    ),
)
recznie("A.19", "Układ bloków w przeglądarce zgodny z Obrazem 3 w arkuszu")
kryterium("A.20", "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza", wszystkie(*(html_arkusz_css(s, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True) for s in STRONY)))

# Styl CSS witryny internetowej
kryterium("A.21", "Cała strona: tło #EEEEEE, font-family Helvetica", wszystkie(css("styl.css", "body", "background-color", "#EEEEEE"), css("styl.css", "body", "font-family", "Helvetica")))
kryterium("A.22", "Kontener: szerokość 90%, marginesy zewnętrzne wyliczone przez przeglądarkę (auto)", wszystkie(css_dla("styl.css", b_kontener, "width", "90%", akceptuj_flex_grid=True), css_dla("styl.css", b_kontener, "margin", ["auto", "0 auto"])))
kryterium(
    "A.23",
    "Bloki logo i menu: tło LightBlue, wysokość 100px, szerokość 50%, padding górny i dolny 10px",
    wszystkie(
        *(css_dla("styl.css", b, "background-color", "LightBlue") for b in (b_logo, b_menu)),
        *(css_dla("styl.css", b, "height", "100px") for b in (b_logo, b_menu)),
        *(css_dla("styl.css", b, "width", "50%", akceptuj_flex_grid=True) for b in (b_logo, b_menu)),
        *(css_dla("styl.css", b, "padding-top", "10px") for b in (b_logo, b_menu)),
        *(css_dla("styl.css", b, "padding-bottom", "10px") for b in (b_logo, b_menu)),
    ),
)
kryterium("A.24", "Baner: tło #DDDDDD, wysokość 200px", wszystkie(css_dla("styl.css", b_baner, "background-color", "#DDDDDD"), css_dla("styl.css", b_baner, "height", "200px")))
kryterium("A.25", "Blok główny: kolor czcionki Navy, margin 50px, wysokość 400px", wszystkie(css_dla("styl.css", b_glowny, "color", "Navy"), css_dla("styl.css", b_glowny, "margin", "50px"), css_dla("styl.css", b_glowny, "height", "400px")))
kryterium("A.26", "Stopka: text-align right, tło LightBlue, padding 10px", wszystkie(css_dla("styl.css", b_stopka, "text-align", "right"), css_dla("styl.css", b_stopka, "background-color", "LightBlue"), css_dla("styl.css", b_stopka, "padding", "10px")))
kryterium(
    "A.27",
    "Selektor przycisków (oba przyciski, selektor elementu): tło LightBlue, kolor czcionki Navy",
    wszystkie(_styl_przyciskow("background-color", "LightBlue"), _styl_przyciskow("color", "Navy")),
)
kryterium(
    "A.28",
    "Odnośniki jedynie z bloku menu: kolor Navy, font-size 150%, pogrubione, bez podkreślenia, margin 10px, padding 5px",
    wszystkie(
        css_tylko_dla("styl.css", b_menu, "color", "Navy", selektor_html="a"),
        css_tylko_dla("styl.css", b_menu, "font-size", "150%", selektor_html="a"),
        css_tylko_dla("styl.css", b_menu, "font-weight", "bold", selektor_html="a"),
        css_tylko_dla("styl.css", b_menu, "text-decoration", "none", selektor_html="a"),
        css_tylko_dla("styl.css", b_menu, "margin", "10px", selektor_html="a"),
        css_tylko_dla("styl.css", b_menu, "padding", "5px", selektor_html="a"),
    ),
)
kryterium("A.29", "Odnośnik menu po najechaniu: obramowanie 1px solid Navy", css_dla("styl.css", b_menu, "border", "1px solid Navy", selektor_html="a", pseudoklasa="hover"))

# Skrypt
kryterium(
    "A.30",
    "Skrypt po stronie przeglądarki na stronie kontakt.html, wywoływany przyciskiem 'Prześlij'",
    wszystkie(js_istnieje(K), html_skrypt(K), js_funkcja(K), html_zdarzenie(K, selektor=PRZYCISK_PRZESLIJ, zdarzenie="onclick", istnieje_funkcja=True)),
)
kryterium("A.31", "Skrypt pobiera wartości wprowadzone do kontrolek", js_zawiera(K, r"\.value\b", regex=True))
kryterium(
    "A.32",
    "Bez zaznaczonego pola wyboru komunikat 'Musisz zapoznać się z regulaminem' w kolorze czerwonym, w paragrafie pod linią poziomą",
    wszystkie(
        _akapit_pod_linia(s_bez_zgody, REGULAMIN),
        js_styl(_komunikat(s_bez_zgody, REGULAMIN), None, "color", "red"),
        nie_(html_tekst(s_ze_zgoda, "body", REGULAMIN), "komunikat jest także po zaznaczeniu pola wyboru"),
    ),
)
kryterium(
    "A.33",
    "Z zaznaczonym polem: '<IMIĘ> <NAZWISKO>' wielkimi literami, łamanie linii, 'Treść Twojej sprawy: <zgłoszenie>', kolor Navy, w paragrafie pod linią",
    wszystkie(
        _dane_w_liniach(),
        html_tekst(s_ze_zgoda, "body", "ANNA NOWAK", wielkosc_liter=True),
        _akapit_pod_linia(s_ze_zgoda, "Treść Twojej sprawy"),
        js_styl(_komunikat(s_ze_zgoda, "Treść Twojej sprawy"), None, "color", "Navy"),
    ),
)
kryterium("A.34", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim (nazwy typu a, x są błędem)", wszystkie(js_funkcja(K), _nazwy_znaczace()))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
