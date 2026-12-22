import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from bs4 import BeautifulSoup
from PIL import Image
from sprawdzarka import *

start("inf03-2024-01-02", bez_komentarzy=True)


def _plik_graficzny(nazwa):
    for rozsz in ("png", "gif", "webp", "tiff", "bmp"):
        if plik_istnieje(f"{nazwa}.{rozsz}")[0]:
            return f"{nazwa}.{rozsz}"
    return f"{nazwa}.png"


FAVICON, BANER1, BANER2 = _plik_graficzny("favicon"), _plik_graficzny("baner1"), _plik_graficzny("baner2")
G, K = "index.html", "kontakt.html"
PRZYCISKI = "input[type=button], input[type=reset], input[type=submit], button"
PRZYCISK_WYSLIJ = "button:not([type=reset]), input[type=button], input[type=submit]"
USLUGI = ["naprawa komputerów", "odzyskiwanie danych", "wirusy", "konfiguracja LAN"]

b_kontener = blok(G, selektor="body > div")
b_baner = blok(G, selektor="#kontener > header, body > div > header")
b_menu = blok(G, selektor="nav")
b_g = [blok(G, selektor="section", indeks=i) for i in range(3)]
b_stopka = blok(G, selektor="footer")
b_k = [blok(K, selektor="section", indeks=i) for i in range(3)]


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


def _styl_przycisku(wlasciwosc, wartosc, pseudoklasa=None):
    """Czy przycisk 'Wyślij' ma styl nadany selektorem elementu (nie klasy ani id), a pola edycyjne go nie mają?"""
    przyciski = b_k[1].tag.select(PRZYCISK_WYSLIJ) if b_k[1].tag is not None else []
    # sam przycisk, bez klas, identyfikatorów i bloków nadrzędnych
    kopie = "".join(f'<{p.name} type="{p.get("type", "submit")}"></{p.name}>' for p in przyciski)
    strona = Strona(K, f"<body>{kopie}</body>")
    return css_tylko_dla(
        "styl.css", strona, wlasciwosc, wartosc, selektor_html=PRZYCISK_WYSLIJ,
        poza="input[type=text], input[type=email], select", pseudoklasa=pseudoklasa,
    )


def _po_kliknieciu(usluga, *kroki):
    """Strona kontakt.html po wypełnieniu pól, wybraniu usługi z listy i wykonaniu kroków."""
    return uruchom_js(K, [
        ("wpisz", ("input[type=text], input:not([type])", 0), "Anna"),
        ("wpisz", ("input[type=text], input:not([type])", 1), "Nowak"),
        ("wpisz", "input[type=email]", "ANNA@Poczta.pl"),
        ("wybierz", "select", usluga),
        *kroki,
    ])


# dwie ostatnie usługi z listy rozwijalnej: {usługa: strona po wciśnięciu przycisku "Wyślij"}
_opcje = [o.get_text(" ", strip=True) for o in (b_k[1].tag.select("select option") if b_k[1].tag is not None else [])]
WYSLANE = {usluga: _po_kliknieciu(usluga, ("klik", PRZYCISKI, "Wyślij")) for usluga in _opcje[-2:] or USLUGI[-1:]}
s_wyslane = list(WYSLANE.values())[-1]
s_czysc = _po_kliknieciu(list(WYSLANE)[-1], ("klik", PRZYCISKI, "Czyść"))


def _linie(cel):
    """Tekst elementu podzielony na linie tak, jak widać go w przeglądarce (<br> i znaczniki blokowe)."""
    if cel.tag is None:
        return []
    kopia = BeautifulSoup(re.sub(r"\s+", " ", str(cel.tag)), "html.parser")
    for el in kopia.select("br, p, div, h1, h2, h3, h4, h5, h6, li, tr"):
        el.insert_before("\n")
        el.insert_after("\n")
    return [linia.strip() for linia in kopia.get_text().split("\n") if linia.strip()]


def _wynik_w_liniach(dalej=False):
    """Czy skrypt wyświetla linię z imieniem i nazwiskiem, a pod nią email (dalej=True: i w trzeciej linii usługę)?"""
    for usluga, strona in WYSLANE.items():
        if strona.blad:
            return False, strona.blad
        linie = [normalizuj_tekst(linia) for linia in _linie(blok(strona, selektor="body"))]
        oczekiwane = ["anna nowak", "anna@poczta.pl"] + ([normalizuj_tekst(f"Usługa: {usluga}")] if dalej else [])
        if not any(linie[i:i + len(oczekiwane)] == oczekiwane for i in range(len(linie))):
            return False, f"po wybraniu usługi {usluga!r} brak kolejnych linii: {', '.join(oczekiwane)}"
    return True, ""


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
    "Przynajmniej jeden z obrazów (favicon, baner1, baner2) w formacie umożliwiającym przezroczystość, z przezroczystym tłem",
    ktorykolwiek(obraz(FAVICON, przezroczyste=True), obraz(BANER1, przezroczyste=True), obraz(BANER2, przezroczyste=True)),
)
recznie("R.1.2", "Favicon zawiera napis 'IT' w kolorze czerwonym, wypełniający całą przestrzeń grafiki")
kryterium("R.1.3", "Favicon: wysokość i szerokość 50 px (±2 px)", obraz(FAVICON, 50, 50, tolerancja=2))
recznie("R.1.4", "Baner zawiera dwukrotnie mysz.jpg: po lewej obrócona o 180 stopni, po prawej niezmieniona; obie w całości")
recznie("R.1.5", "Banery zawierają napis 'POGOTOWIE KOMPUTEROWE' (czcionka bezszeryfowa; czerwona w pierwszym, żółta w drugim banerze)")
kryterium("R.1.6", "Pliki banerów: wysokość 200 px (±2 px), szerokość 1000 px (±2 px)", wszystkie(obraz(BANER1, 1000, 200, tolerancja=2), obraz(BANER2, 1000, 200, tolerancja=2)))
kryterium("R.1.7", "Animacja zapisana jako animacja.gif", obraz("animacja.gif", format="GIF"))
kryterium("R.1.8", "Animacja zawiera obrazy dwóch banerów wyświetlane na zmianę (2 klatki)", _klatki_to_banery())
kryterium("R.1.9", "Opóźnienie między klatkami 4000 ms (zrzut klatki.jpg z oknem z wartością - sprawdzić ręcznie)", wszystkie(obraz("animacja.gif", czas_klatki=4000, czas_tolerancja=10), plik_istnieje("klatki.jpg")))

# R.2 Wygląd witryny internetowej
kryterium("R.2.1", "index.html i kontakt.html: HTML5, lang='pl', kodowanie znaków", ktorykolwiek(wszystkie(pliki_istnieja(G, K), html5(G)), wszystkie(pliki_istnieja(G, K), html5(K))))
kryterium("R.2.2", "Tytuł strony 'Komputery'", ktorykolwiek(html_tytul(G, "Komputery"), html_tytul(K, "Komputery")))
kryterium("R.2.3", "Na karcie przeglądarki ikona z obrazem favicon", ktorykolwiek(html_favicon(G, FAVICON), html_favicon(K, FAVICON)))
kryterium(
    "R.2.4",
    "Podział na bloki: kontener, w nim baner, menu, trzy bloki główne, stopka (znaczniki sekcji)",
    wszystkie(
        (b_kontener.tag is not None and all(b.tag is not None and b_kontener.tag in b.tag.parents for b in [b_baner, b_menu, b_stopka] + b_g), "brak kontenera zawierającego baner, menu, trzy bloki główne i stopkę"),
        html_element(b_kontener, "section", dokladnie=3),
    ),
)
kryterium(
    "R.2.5",
    "W banerze animacja.gif z alt='Pogotowie komputerowe' lub w prawym bloku głównym favicon.png z alt='Doświadczenie i niezawodność'",
    ktorykolwiek(
        html_atrybut(b_baner, "img[src='animacja.gif']", "alt", "Pogotowie komputerowe"),
        html_atrybut(b_g[2], f"img[src='{FAVICON}']", "alt", "Doświadczenie i niezawodność"),
    ),
)
kryterium(
    "R.2.6",
    "Strona główna: przynajmniej jeden h3 ('Kim jesteśmy?' / 'Co robimy?' / 'Jaki jest nasz znak?'); podstrona: h2 'Kontakt'",
    wszystkie(
        ktorykolwiek(*(html_tekst(b, "h3", t) for b in b_g for t in ("Kim jesteśmy?", "Co robimy?", "Jaki jest nasz znak?"))),
        html_tekst(b_k[1], "h2", "Kontakt"),
    ),
)
kryterium(
    "R.2.7",
    "W stopce numer zdającego w <em>; strona główna: paragraf 'Jesteśmy firmą z wieloletnim doświadczeniem w zakresie IT.'; podstrona: linia pozioma <hr>",
    wszystkie(html_podpis(b_stopka, None, "Autor:", "em"), html_tekst(G, "p", "Jesteśmy firmą z wieloletnim doświadczeniem w zakresie IT."), html_element(K, "hr")),
)
kryterium(
    "R.2.8",
    "Strona główna, środkowy blok: jedna lista punktowana: naprawa komputerów, odzyskiwanie danych, wirusy, konfiguracja LAN",
    wszystkie(html_element(b_g[1], "ul", dokladnie=1), html_element(b_g[1], "ul li", dokladnie=4), html_tekst(b_g[1], "ul li", ["naprawa komputerów", "odzyskiwanie danych", "wirusy", "konfiguracja LAN"])),
)
kryterium("R.2.9", "Podstrona, środkowy blok: tabela o 2 kolumnach i 6 wierszach", html_tabela(b_k[1], wierszy=6, kolumn=2, wymagaj_td=True))
kryterium(
    "R.2.10",
    "Podstrona: trzy pola edycyjne, jedna lista rozwijalna (4 usługi), jedno pole wyboru, dwa przyciski",
    wszystkie(
        html_element(K, "input[type=text], input[type=email], input:not([type])", dokladnie=3),
        html_element(K, "select", dokladnie=1),
        html_wartosci(K, "select option", USLUGI, tylko_te=False, kolejnosc=False),
        html_element(K, "input[type=checkbox]", dokladnie=1),
        html_element(K, "input[type=button], input[type=reset], input[type=submit], button", dokladnie=2),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z Obrazem 3 w arkuszu")
kryterium(
    "R.3.2",
    "Odnośniki w bloku menu: 'Strona Główna' -> index.html, 'Kontakt' -> kontakt.html",
    wszystkie(html_link(b_menu, href="index.html", tekst="Strona Główna"), html_link(b_menu, href="kontakt.html", tekst="Kontakt")),
)
kryterium("R.3.3", "Podstrona: jedno pole edycyjne typu email; pole wyboru zaznaczone", wszystkie(html_element(K, "input[type=email]"), html_atrybut(K, "input[type=checkbox]", "checked")))
kryterium(
    "R.3.4",
    "Jeden przycisk czyści dane z pól ('Czyść'), drugi uruchamia skrypt (zdarzenie kliknięcia)",
    wszystkie(
        html_atrybut(s_czysc, "input[type=text], input[type=email], input:not([type])", "value", "", wszystkie=True),
        nie_(html_element(s_czysc, "select option[selected]:not(:first-child)"), "przycisk 'Czyść' nie czyści listy rozwijalnej"),
        html_zdarzenie(K, selektor=PRZYCISK_WYSLIJ, zdarzenie="onclick", istnieje_funkcja=True),
    ),
)
kryterium(
    "R.3.5",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    ktorykolwiek(html_arkusz_css(G, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True), html_arkusz_css(K, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True)),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "Cała strona (body/html): font-family Arial, text-align center, tło #E0F7FA",
    ktorykolwiek(
        wszystkie(css("styl.css", "body", "font-family", "Arial"), css("styl.css", "body", "text-align", "center"), css("styl.css", "body", "background-color", "#E0F7FA")),
        wszystkie(css("styl.css", "html", "font-family", "Arial"), css("styl.css", "html", "text-align", "center"), css("styl.css", "html", "background-color", "#E0F7FA")),
    ),
)
kryterium(
    "R.4.2",
    "Tło: baner #00838F; menu i stopka #006064",
    wszystkie(css_dla("styl.css", b_baner, "background-color", "#00838F"), css_dla("styl.css", b_menu, "background-color", "#006064"), css_dla("styl.css", b_stopka, "background-color", "#006064")),
)
kryterium(
    "R.4.3",
    "Biały kolor czcionki: odsyłacze jedynie w bloku menu i stopka",
    wszystkie(css_tylko_dla("styl.css", b_menu, "color", "white", selektor_html="a"), css_dla("styl.css", b_stopka, "color", "white")),
)
kryterium(
    "R.4.4",
    "Szerokość: kontener 95%, trzy bloki główne 33%",
    wszystkie(css_dla("styl.css", b_kontener, "width", "95%", akceptuj_flex_grid=True), *(css_dla("styl.css", b, "width", "33%", akceptuj_flex_grid=True) for b in b_g)),
)
kryterium(
    "R.4.5",
    "Wysokość: baner 200px, trzy bloki główne 350px",
    wszystkie(css_dla("styl.css", b_baner, "height", "200px"), *(css_dla("styl.css", b, "height", "350px") for b in b_g)),
)
kryterium("R.4.6", "text-align: stopka right; selektor ul left", wszystkie(css_dla("styl.css", b_stopka, "text-align", "right"), css("styl.css", "ul", "text-align", "left")))
kryterium(
    "R.4.7",
    "Kontener: margin auto; padding: menu 15px, stopka 10px",
    wszystkie(css_dla("styl.css", b_kontener, "margin", ["auto", "0 auto"]), css_dla("styl.css", b_menu, "padding", "15px"), css_dla("styl.css", b_stopka, "padding", "10px")),
)
kryterium(
    "R.4.8",
    "Odsyłacze: bez podkreślenia, font-size 150%",
    wszystkie(css_dla("styl.css", b_menu, "text-decoration", "none", selektor_html="a"), css_dla("styl.css", b_menu, "font-size", "150%", selektor_html="a")),
)
kryterium(
    "R.4.9",
    "Selektor przycisków (button lub input[type=button], nie klasa): tło #00838F, biały kolor czcionki",
    wszystkie(_styl_przycisku("background-color", "#00838F"), _styl_przycisku("color", "white")),
)
kryterium(
    "R.4.10",
    "Przycisk po najechaniu: kolor czcionki #80DEEA",
    css_dla("styl.css", K, "color", "#80DEEA", selektor_html=PRZYCISK_WYSLIJ, pseudoklasa="hover", wszystkie=True),
)

# R.5 Skrypt JavaScript
kryterium(
    "R.5.1",
    "Skrypt w języku uruchamianym w przeglądarce; funkcja wywoływana po wciśnięciu przycisku 'Wyślij'",
    wszystkie(js_istnieje(K), html_skrypt(K), js_funkcja(K), html_zdarzenie(K, selektor=PRZYCISK_WYSLIJ, zdarzenie="onclick", istnieje_funkcja=True)),
)
kryterium("R.5.2", "Skrypt pobiera wartość z przynajmniej jednej kontrolki", js_zawiera(K, r"\.value\b", regex=True))
kryterium("R.5.3", "Skrypt wyświetla w pierwszej linii imię i nazwisko, poniżej email", _wynik_w_liniach())
kryterium("R.5.4", "Skrypt w trzeciej linii wyświetla 'Usługa: ' i wartość wybranego pola listy rozwijalnej", _wynik_w_liniach(dalej=True))
kryterium("R.5.5", "Komunikat wyświetlany w paragrafie", html_tekst(s_wyslane, "p", ["Anna Nowak", "anna@poczta.pl", "Usługa:"]))
kryterium(
    "R.5.6",
    "Dla pola email zastosowano funkcję zmiany na małe litery (toLowerCase)",
    wszystkie(
        js_zawiera(K, r"toLowerCase\s*\(|toLocaleLowerCase\s*\(", regex=True),
        # gdy skrypt nic nie wyświetla, zasady każą sprawdzić samą funkcję w kodzie
        ktorykolwiek(
            html_tekst(s_wyslane, "body", "anna@poczta.pl", wielkosc_liter=True),
            (not s_wyslane.blad and not html_tekst(s_wyslane, "body", "anna@poczta.pl")[0], s_wyslane.blad or "email nie jest zapisany małymi literami"),
        ),
    ),
)
kryterium("R.5.7", "Znaczące nazewnictwo wszystkich zmiennych i funkcji (nazwy typu a, x są błędem)", wszystkie(js_funkcja(K), _nazwy_znaczace()))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
