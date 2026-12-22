import json
import re
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-06-08", baza="klienci", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy klienci udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: imie i nazwisko osób urodzonych po 2000 r. (3 rekordy)",
    wszystkie(
        zapytanie(
            1,
            wierszy=3,
            kolumn=2,
            nazwy_kolumn=["imie", "nazwisko"],
            wszystkie_wiersze=[
                ("Anna", "Kowalewska"),
                ("Ewa", "Kowalska"),
                ("Andrzej", "Nowak"),
            ],
            kolejnosc=False,
        ),
        # daty graniczne: 2000-06-15 i 2000-12-31 to jeszcze rok 2000, a 2001-01-01 już nie
        zapytanie_jak_wzor(
            1,
            "SELECT imie, nazwisko FROM osoby WHERE YEAR(dataUr) > 2000",
            przed="UPDATE osoby SET dataUr = '2000-06-15' WHERE id = 4; UPDATE osoby SET dataUr = '2000-12-31' WHERE id = 5; "
            "UPDATE osoby SET dataUr = '2001-01-01' WHERE id = 6",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: unikalne nazwy miast rosnąco (Kraków, Poznań, Warszawa, Wrocław)",
    wszystkie(
        zapytanie(
            2,
            wierszy=4,
            kolumn=1,
            wszystkie_wiersze=[
                ("Kraków",),
                ("Poznań",),
                ("Warszawa",),
                ("Wrocław",),
            ],
            kolejnosc=True,
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT DISTINCT miasto FROM adresy ORDER BY miasto",
            przed="INSERT INTO adresy (Osoby_id, ulica, numer, miasto) VALUES (5, 'Leśna', 1, 'Zakopane'), (6, 'Polna', 2, 'Gdańsk'), (7, 'Polna', 3, 'Gdańsk')",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: imie, nazwisko i numer telefonu (9 rekordów, po 2 dla Anny Kowalewskiej i Anny Nowak)",
    wszystkie(
        zapytanie(
            3,
            wierszy=9,
            kolumn=3,
            zawiera_wiersz=[
                ("Anna", "Kowalewska", "111222333"),
                ("Anna", "Kowalewska", "223344556"),
                ("Anna", "Nowak", "223344555"),
                ("Anna", "Nowak", "123456789"),
            ],
        ),
        zapytanie_jak_wzor(
            3,
            "SELECT imie, nazwisko, telefony.numer FROM osoby JOIN telefony ON osoby.id = telefony.Osoby_id",
            przed="UPDATE telefony SET Osoby_id = 7 WHERE id IN (1, 4)",
        ),
    ),
)


def _kolumna_po_numer(wiersze):
    nazwy = [str(r[0]).lower() for r in wiersze]
    if "numermieszkania" not in nazwy or "numer" not in nazwy:
        return False, f"brak kolumny numerMieszkania lub numer w tabeli adresy: {nazwy}"
    if nazwy.index("numermieszkania") != nazwy.index("numer") + 1:
        return False, f"kolumna numerMieszkania nie znajduje się bezpośrednio po numer: {nazwy}"
    return True, ""


kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie kolumny numerMieszkania typu całkowitego do adresy po kolumnie numer",
    wszystkie(
        zapytanie(4),
        zapytanie_jak_wzor(4, "ALTER TABLE adresy ADD COLUMN numerMieszkania INT AFTER numer"),
        sql_tabela_istnieje("adresy", kolumny={"numerMieszkania": "int"}),
        sql_sprawdz("SHOW COLUMNS FROM adresy", warunek_wierszy=_kolumna_po_numer),
    ),
)

# Bloki strony
b_baner = blok("rejestracja.html", selektor="header")
b_stopka = blok("rejestracja.html", selektor="footer")
b_boczny = blok("rejestracja.html", zawiera_tekst="Sprawdź promocje")
b_glowny = blok("rejestracja.html", selektor="main")
if b_glowny.tag is None:
    b_glowny = blok("rejestracja.html", zawiera_tekst="Klient")
b_k1 = blok("rejestracja.html", zawiera_tekst="Data urodzenia")
b_k2 = blok("rejestracja.html", zawiera_tekst="Ulica")
b_k3 = blok("rejestracja.html", zawiera_tekst="Numer komórkowy")
bloki_kontrolek = [b_k1, b_k2, b_k3]


def _znajdz_pasek_postepu():
    s, blad = sprawdzarka._wczytaj_strone("rejestracja.html")
    if blad:
        return ElementRef(None, None, "pasek postępu"), ElementRef(None, None, "pasek wewnętrzny")
    body = s.soup.body or s.soup
    for el in body.find_all(["section", "div", "aside", "article"]):
        if el.get_text(strip=True):
            continue
        if el.find(["img", "table", "input", "button"]):
            continue
        dzieci = [d for d in el.find_all(["section", "div", "article"], recursive=False) if not d.get_text(strip=True)]
        if len(dzieci) == 1:
            return ElementRef(s, el, "blok paska postępu"), ElementRef(s, dzieci[0], "wewnętrzny pasek postępu")
    return ElementRef(s, None, "blok paska postępu"), ElementRef(s, None, "wewnętrzny pasek postępu")


b_pasek, b_pasek_wew = _znajdz_pasek_postepu()
SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"
SEL_POLE = "input:not([type='checkbox']):not([type='button']):not([type='submit'])"
SEMANTYCZNE = ["main", "section", "article", "aside", "nav"]


def _blok_semantyczny(b):
    """Czy blok jest semantycznym znacznikiem HTML5 albo blokiem div zagnieżdżonym w takim znaczniku?"""
    ok = b.tag is not None and (b.tag.name in SEMANTYCZNE or b.tag.find_parent(SEMANTYCZNE) is not None)
    return ok, f"blok nie jest semantycznym znacznikiem sekcji: {b.opis}"


def _plakietka():
    """Czy na obrazie jest tylko cała niebieska plakietka z pętelką, bez zniekształcenia i z przezroczystym tłem?"""
    ok, powod = obraz("obraz.png", wysokosc=200, przezroczyste=True, format="PNG")
    if not ok:
        return False, powod
    im = Image.open(sprawdzarka._sciezka_rozwiazania("obraz.png")).convert("RGBA")
    if im.getpixel((0, 0))[3] or im.getpixel((im.width - 1, 0))[3]:
        return False, "obraz.png: tło obok plakietki nie jest przezroczyste"
    lewo, gora, prawo, dol = sprawdzarka._szary_na_bialym(im).point(lambda p: 255 if p < 235 else 0).getbbox() or (0, 0, 1, 1)
    # w oryginale plakietka z pętelką zajmuje 286 x 620 px
    if abs((prawo - lewo) / (dol - gora) - 286 / 620) > 0.03:
        return False, f"obraz.png: widoczny fragment ma wymiary {prawo - lewo}x{dol - gora} px, a sama plakietka z pętelką ma proporcje 92x200 px"
    dane = im.crop((lewo, gora, prawo, dol)).tobytes()
    niebieskie = sum(1 for i in range(0, len(dane), 4) if dane[i + 3] and dane[i + 2] > max(dane[i], dane[i + 1]) + 60)
    return niebieskie > 0.4 * len(dane) / 4, "obraz.png: widoczna plakietka nie jest niebieska"


def _sciezka(b):
    """Selektor CSS prowadzący do tego jednego elementu (dla kroków "js" w uruchom_js)."""
    czesci, el = [], b.tag
    while el is not None and el.name not in ("body", "html", "[document]"):
        czesci.append(f"{el.name}:nth-of-type({len(el.find_previous_siblings(el.name)) + 1})")
        el = el.parent
    return " > ".join(["body", *reversed(czesci)])


def _zapisz(opis, wyrazenie):
    """Krok wypisujący w konsoli wartość wyrażenia JS w danej chwili działania strony."""
    return ("js", f"console.log('@{opis} ' + {wyrazenie})")


def _zapisane(strona, opis):
    return [k.split(" ", 1)[1] for k in strona.konsola if k.startswith(f"@{opis} ")]


# Szerokość paska (w procentach) na początku i po opuszczeniu pola 1, 2 i 12 razy
SZEROKOSC = (
    "(e => e.style.width.endsWith('%') ? parseFloat(e.style.width) : "
    "100 * parseFloat(getComputedStyle(e).width) / parseFloat(getComputedStyle(e.parentElement).width))"
    f"(document.querySelector({json.dumps(_sciezka(b_pasek_wew))}))"
)
OPUSC_POLE = ("wpisz", (SEL_POLE, 0), "Anna")
s_pasek = uruchom_js("rejestracja.html", [
    _zapisz("pasek", SZEROKOSC),
    ("js", f"document.querySelector({json.dumps(SEL_PRZYCISK)})?.click()"),  # zakładka Klient, gdyby blok był ukryty
    OPUSC_POLE, _zapisz("pasek", SZEROKOSC), OPUSC_POLE, _zapisz("pasek", SZEROKOSC),
    *[OPUSC_POLE] * 10, _zapisz("pasek", SZEROKOSC),
])

# Widoczność trzech bloków z kontrolkami na początku i po kliknięciu kolejnych zakładek
WIDOCZNE = (
    f"{json.dumps([_sciezka(b) for b in bloki_kontrolek])}.map(s => document.querySelector(s))"
    ".map(e => e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden' ? 'tak' : 'nie').join(' ')"
)
s_zakladki = uruchom_js("rejestracja.html", [
    _zapisz("bloki", WIDOCZNE),
    *(krok for zakladka in ("Adres", "Kontakt", "Klient") for krok in (("klik", SEL_PRZYCISK, zakladka), _zapisz("bloki", WIDOCZNE))),
])

# Zatwierdzenie danych: każde pole ma inną wartość
pola = [el for b in bloki_kontrolek if b.tag is not None for el in b.tag.select(SEL_POLE)]
WARTOSCI = [{"date": "1990-05-17", "number": "347", "tel": "111222333"}.get(el.get("type"), f"Dane{i}") for i, el in enumerate(pola)]
s_zatwierdz = uruchom_js("rejestracja.html", [
    *(("wpisz", (SEL_POLE, i), wartosc) for i, wartosc in enumerate(WARTOSCI)),
    ("zaznacz", "input[type='checkbox']"), ("klik", SEL_PRZYCISK, "Zatwierdź dane"),
])


def _szerokosci_paska(nr, warunek, oczekiwane):
    """Sprawdza warunek dla zapisanej szerokości paska (nr: 0 - początek, 1 i 2 - po opuszczeniu pola, 3 - po 12 opuszczeniach)."""
    if b_pasek_wew.tag is None:
        return False, "nie znaleziono bloku paska postępu z pustym blokiem wewnętrznym"
    if s_pasek.blad:
        return False, s_pasek.blad
    szer = float(_zapisane(s_pasek, "pasek")[nr])
    return warunek(szer), f"pasek ma szerokość {szer:.0f}%, oczekiwano {oczekiwane}"


def _widoczne_bloki(nr, oczekiwane):
    if s_zakladki.blad:
        return False, s_zakladki.blad
    widoczne = _zapisane(s_zakladki, "bloki")[nr]
    return widoczne == oczekiwane, f"widoczność bloków 1-3: {widoczne}, oczekiwano: {oczekiwane}"


def _css_lub_js(wynik_css, wynik_js):
    """Stan początkowy strony: wynik działania w przeglądarce, a bez Chrome wystarczy poprawny styl CSS."""
    bez_przegladarki = sprawdzarka._BLAD_JS in str(wynik_js[1]) and not wynik_js[0]
    return (True, "") if bez_przegladarki and wynik_css[0] else wynik_js


def _ukryty(b):
    return ktorykolwiek(css_dla("styl.css", b, "display", "none"), css_dla("styl.css", b, "visibility", "hidden"))


def _wartosci_w_konsoli():
    if s_zatwierdz.blad:
        return False, s_zatwierdz.blad
    konsola = " ".join(s_zatwierdz.konsola)
    braki = [w for w in WARTOSCI if w not in konsola]
    return bool(WARTOSCI) and not braki, f"w konsoli brak wartości pól: {', '.join(braki)} (jest: {konsola!r})"


def _pobrane_pola():
    """Czy skrypt odwołuje się do wszystkich pól edycyjnych i pola wyboru funkcjami obiektu document?"""
    kod, blad = sprawdzarka._wczytaj_js("rejestracja.html")
    if blad:
        return False, blad
    soup = sprawdzarka._wczytaj_strone("rejestracja.html")[0].soup
    selektory = {
        "getElementById": '[id="{}"]', "getElementsByName": '[name="{}"]', "getElementsByClassName": '[class~="{}"]',
        "getElementsByTagName": "{}", "querySelector": "{}", "querySelectorAll": "{}",
    }
    pobrane = set()
    for funkcja, argument in re.findall(rf"\bdocument\s*\.\s*({'|'.join(selektory)})\s*\(((?:[^()]|\([^()]*\))*)\)", kod):
        napis = re.fullmatch(r"""\s*(["'`])(.*?)\1\s*""", argument)
        if not napis or "${" in argument:
            # nazwa pola jest w zmiennej: pobranie danych potwierdza działanie skryptu (R.5.7)
            return _wartosci_w_konsoli()
        elementy = soup.select(selektory[funkcja].format(napis.group(2)))
        pobrane.update(id(el) for el in (elementy[:1] if funkcja == "querySelector" else elementy))
    wszystkie_pola = pola + (b_k3.tag.select("input[type='checkbox']") if b_k3.tag is not None else [])
    braki = [sprawdzarka._opis_tagu(el) for el in wszystkie_pola if id(el) not in pobrane]
    return bool(wszystkie_pola) and not braki, f"skrypt nie odwołuje się do pól: {', '.join(braki)}"


# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "obraz.png przeskalowano do wysokości 200 px, jest przezroczysty, widać tylko niebieską plakietkę z pętelką",
    _plakietka(),
)
kryterium(
    "R.2.2",
    "rejestracja.html: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(plik_istnieje("rejestracja.html"), html5("rejestracja.html")),
)
kryterium("R.2.3", "Tytuł strony 'Sklep - rejestracja'", html_tytul("rejestracja.html", "Sklep - rejestracja"))
kryterium(
    "R.2.4",
    "Podział strony na bloki (boczny, baner, główny, pasek postępu, stopka) ze znacznikami semantycznymi",
    wszystkie(
        html_semantyczne("rejestracja.html", ["header", "footer"]),
        (b_pasek.tag is not None, "nie znaleziono bloku paska postępu z pustym blokiem wewnętrznym"),
        *(_blok_semantyczny(b) for b in (b_boczny, b_glowny, b_pasek)),
    ),
)
kryterium(
    "R.2.5",
    "Nagłówki h2 ('Sprawdź promocje'), h1 ('Zarejestruj się w sklepie'), h4 z numerem zdającego w stopce",
    wszystkie(
        html_tekst(b_boczny, "h2", "Sprawdź promocje"),
        html_tekst(b_baner, "h1", "Zarejestruj się w sklepie"),
        html_podpis(b_stopka, "h4", "Rejestrację do sklepu wykonał:"),
    ),
)
kryterium(
    "R.2.6",
    "W bloku bocznym obraz 'obraz' (PNG/JPG) z alt='promocje'",
    html_znacznik(b_boczny, "img", {"src": ["obraz.png", "obraz.jpg", "obraz.jpeg"], "alt": "promocje"}),
)
kryterium(
    "R.2.7",
    "W bloku bocznym tabela (co?, ile taniej?, ubrania 15%, buty 25%) z <th> i <td>",
    wszystkie(
        html_tabela(b_boczny, wierszy=3, kolumn=2, wymagaj_th=True, wymagaj_td=True),
        html_wartosci(b_boczny, "table tr:first-child th", ["co?", "ile taniej?"]),
        html_wiersze_tabeli(b_boczny, [("co?", "ile taniej?"), ("ubrania", "15%"), ("buty", "25%")], tylko_te=True),
    ),
)
kryterium(
    "R.2.8",
    "W bloku głównym trzy przyciski: 'Klient', 'Adres', 'Kontakt'",
    wszystkie(
        ktorykolwiek(
            html_tekst(b_glowny, "button", "Klient"),
            html_atrybut(b_glowny, "input[type='button'], input[type='submit']", "value", "Klient", tolerancyjnie=True),
        ),
        ktorykolwiek(
            html_tekst(b_glowny, "button", "Adres"),
            html_atrybut(b_glowny, "input[type='button'], input[type='submit']", "value", "Adres", tolerancyjnie=True),
        ),
        ktorykolwiek(
            html_tekst(b_glowny, "button", "Kontakt"),
            html_atrybut(b_glowny, "input[type='button'], input[type='submit']", "value", "Kontakt", tolerancyjnie=True),
        ),
    ),
)
kryterium(
    "R.2.9",
    "W bloku głównym 3 bloki, w każdym co najmniej jedno pole edycyjne i podpis w <p>",
    wszystkie(
        *(
            wszystkie(
                html_element(bk, "input", min_ile=1),
                html_element(bk, "p", min_ile=1),
            )
            for bk in bloki_kontrolek
        ),
        (len({id(bk.tag) for bk in bloki_kontrolek}) == 3, "pola nie są podzielone na trzy osobne bloki"),
    ),
)
kryterium(
    "R.2.10",
    "W trzecim bloku przycisk 'Zatwierdź dane'",
    ktorykolwiek(
        html_tekst(b_k3, "button", "Zatwierdź dane"),
        html_atrybut(b_k3, "input[type='button'], input[type='submit']", "value", "Zatwierdź dane", tolerancyjnie=True),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")


def _ile_pol_tekstowych(blok_ref):
    if blok_ref.tag is None:
        return 0
    return sum(
        1 for el in blok_ref.tag.find_all("input")
        if (el.get("type") or "text").strip().lower() == "text"
    )


kryterium(
    "R.3.2",
    "1. blok: 2 pola tekstowe, 1 pole typu date oraz placeholder 'Wpisz dane...'",
    wszystkie(
        (_ile_pol_tekstowych(b_k1) == 2, f"w 1. bloku znaleziono {_ile_pol_tekstowych(b_k1)} pól tekstowych, oczekiwano 2"),
        html_element(b_k1, "input[type='date']", dokladnie=1),
        (
            bool(pola) and normalizuj_tekst(pola[0].get("placeholder")) == "wpisz dane...",
            "pole do wpisywania imienia nie ma podpowiedzi 'Wpisz dane...'",
        ),
    ),
)
kryterium(
    "R.3.3",
    "2. blok: 2 pola tekstowe i 1 pole typu number",
    wszystkie(
        (_ile_pol_tekstowych(b_k2) == 2, f"w 2. bloku znaleziono {_ile_pol_tekstowych(b_k2)} pól tekstowych, oczekiwano 2"),
        html_element(b_k2, "input[type='number']", dokladnie=1),
    ),
)
kryterium(
    "R.3.4",
    "3. blok: 1 pole typu tel i 1 pole typu checkbox",
    wszystkie(
        html_element(b_k3, "input[type='tel']", dokladnie=1),
        html_element(b_k3, "input[type='checkbox']", dokladnie=1),
    ),
)
kryterium(
    "R.3.5",
    "Co najmniej jedno pole edycyjne ma zdarzenie onblur/onfocusout z przypisaną funkcją",
    wszystkie(
        ktorykolwiek(
            html_zdarzenie("rejestracja.html", SEL_POLE, "onblur", istnieje_funkcja=True),
            html_zdarzenie("rejestracja.html", SEL_POLE, "onfocusout", istnieje_funkcja=True),
        ),
        js_funkcja("rejestracja.html"),
    ),
)
kryterium(
    "R.3.6",
    "Co najmniej jeden przycisk zakładek ma zdarzenie onclick z przypisaną funkcją",
    wszystkie(
        html_zdarzenie(b_glowny, SEL_PRZYCISK, "onclick", istnieje_funkcja=True),
        js_funkcja("rejestracja.html"),
    ),
)
kryterium(
    "R.3.7",
    "Przycisk zatwierdzenia danych ma zdarzenie onclick z przypisaną funkcją",
    wszystkie(
        html_zdarzenie(b_k3, SEL_PRZYCISK, "onclick", istnieje_funkcja=True),
        js_funkcja("rejestracja.html"),
    ),
)
kryterium(
    "R.3.8",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css("rejestracja.html", "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Cambria", css("styl.css", "*", "font-family", "Cambria"))
kryterium(
    "R.4.2",
    "Tło: Linen (body), SteelBlue (boczny, baner, stopka, przyciski), LightGrey (pasek), LightBlue (bloki kontrolek)",
    wszystkie(
        css("styl.css", "body", "background-color", "Linen"),
        css_dla("styl.css", b_boczny, "background-color", "SteelBlue"),
        css_dla("styl.css", b_baner, "background-color", "SteelBlue"),
        css_dla("styl.css", b_stopka, "background-color", "SteelBlue"),
        css_dla("styl.css", b_glowny, "background-color", "SteelBlue", selektor_html=SEL_PRZYCISK, wszystkie=True),
        css_dla("styl.css", b_pasek, "background-color", "LightGrey"),
        *(css_dla("styl.css", bk, "background-color", "LightBlue") for bk in bloki_kontrolek),
    ),
)
kryterium(
    "R.4.3",
    "Biały kolor czcionki dla bocznego, banera, stopki i przycisków",
    wszystkie(
        css_dla("styl.css", b_boczny, "color", "white"),
        css_dla("styl.css", b_baner, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white"),
        css_dla("styl.css", b_glowny, "color", "white", selektor_html=SEL_PRZYCISK, wszystkie=True),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość: boczny 510px, baner 80px, główny 400px, pasek postępu 30px",
    wszystkie(
        css_dla("styl.css", b_boczny, "height", "510px"),
        css_dla("styl.css", b_baner, "height", "80px"),
        css_dla("styl.css", b_glowny, "height", "400px"),
        ktorykolwiek(
            css_dla("styl.css", b_pasek_wew, "height", "30px"),
            css_dla("styl.css", b_pasek, "height", "30px"),
        ),
    ),
)
kryterium(
    "R.4.5",
    "Szerokość: boczny 25%, baner/główny/pasek 73%, przyciski 20%, tabela 100%",
    wszystkie(
        css_dla("styl.css", b_boczny, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_baner, "width", "73%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_glowny, "width", "73%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_pasek, "width", "73%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_glowny, "width", "20%", selektor_html=SEL_PRZYCISK, wszystkie=True),
        css_dla("styl.css", b_boczny, "width", "100%", selektor_html="table"),
    ),
)
kryterium(
    "R.4.6",
    "text-align center (boczny, baner, stopka) oraz font-size 130% dla przycisków",
    wszystkie(
        css_dla("styl.css", b_boczny, "text-align", "center"),
        css_dla("styl.css", b_baner, "text-align", "center"),
        css_dla("styl.css", b_stopka, "text-align", "center"),
        css_dla("styl.css", b_glowny, "font-size", "130%", selektor_html=SEL_PRZYCISK, wszystkie=True),
    ),
)
kryterium(
    "R.4.7",
    "padding 15px (przyciski), 10px (bloki kontrolek); margin boczny 0 1%, przyciski top 30px, kontrolki right 80px, pasek bottom 10px",
    wszystkie(
        css_dla("styl.css", b_glowny, "padding", "15px", selektor_html=SEL_PRZYCISK, wszystkie=True),
        *(css_dla("styl.css", bk, "padding", "10px") for bk in bloki_kontrolek),
        css_jedynie("styl.css", b_boczny, "margin", {"left": "1%", "right": "1%"}),
        css_dla("styl.css", b_glowny, "margin-top", "30px", selektor_html=SEL_PRZYCISK, wszystkie=True),
        *(css_dla("styl.css", bk, "margin-right", "80px") for bk in bloki_kontrolek),
        css_dla("styl.css", b_pasek, "margin-bottom", "10px"),
    ),
)
kryterium(
    "R.4.8",
    "Blok boczny: box-shadow 4px 4px 5px DimGray",
    css_dla("styl.css", b_boczny, "box-shadow", "4px 4px 5px DimGray"),
)
kryterium(
    "R.4.9",
    "Obramowanie tabeli 1px dotted Navy oraz brak obramowania dla przycisków",
    wszystkie(
        css_dla("styl.css", b_boczny, "border", "1px dotted Navy", selektor_html="table"),
        ktorykolwiek(
            css_dla("styl.css", b_glowny, "border", "none", selektor_html=SEL_PRZYCISK, wszystkie=True),
            css_dla("styl.css", b_glowny, "border", "0", selektor_html=SEL_PRZYCISK, wszystkie=True),
            css_dla("styl.css", b_glowny, "border-style", "none", selektor_html=SEL_PRZYCISK, wszystkie=True),
            css_dla("styl.css", b_glowny, "border-width", "0", selektor_html=SEL_PRZYCISK, wszystkie=True),
        ),
    ),
)
kryterium(
    "R.4.10",
    "Hover na przycisku zmienia tło na Navy",
    css_dla("styl.css", b_glowny, "background-color", "Navy", selektor_html=SEL_PRZYCISK, pseudoklasa="hover", wszystkie=True),
)

# R.5 Skrypt
kryterium(
    "R.5.1",
    "Skrypt JavaScript podpięty i zawiera instrukcje JS",
    wszystkie(html_skrypt("rejestracja.html"), js_istnieje("rejestracja.html")),
)
kryterium(
    "R.5.2",
    "W stanie początkowym pasek postępu ma szerokość 4% (w CSS lub skrypcie)",
    _css_lub_js(css_dla("styl.css", b_pasek_wew, "width", "4%"), _szerokosci_paska(0, lambda szer: abs(szer - 4) < 0.5, "4%")),
)
kryterium(
    "R.5.3",
    "Po opuszczeniu pola edycyjnego pasek postępu zwiększa swoją szerokość o 12% (16%, 28%)",
    wszystkie(
        _szerokosci_paska(1, lambda szer: abs(szer - 16) < 0.5, "16% po pierwszym opuszczeniu pola"),
        _szerokosci_paska(2, lambda szer: abs(szer - 28) < 0.5, "28% po drugim opuszczeniu pola"),
    ),
)
kryterium(
    "R.5.4",
    "Szerokość paska postępu ograniczona warunkiem do maks. 100%",
    wszystkie(
        js_zawiera("rejestracja.html", r"\b100\b", regex=True),
        js_zawiera("rejestracja.html", r"\bif\s*\(|Math\.min|\?", regex=True),
        _szerokosci_paska(3, lambda szer: szer <= 100.5, "najwyżej 100% po 12 opuszczeniach pola"),
    ),
)
kryterium(
    "R.5.5",
    "W stanie początkowym widoczny 1. blok kontrolek, a 2. i 3. ukryte (CSS lub skrypt)",
    _css_lub_js(
        wszystkie(nie_(_ukryty(b_k1), "pierwszy blok jest ukryty"), _ukryty(b_k2), _ukryty(b_k3)),
        _widoczne_bloki(0, "tak nie nie"),
    ),
)
kryterium(
    "R.5.6",
    "Kliknięcie przycisku zakładki pokazuje odpowiadający blok, a pozostałe ukrywa",
    wszystkie(
        _widoczne_bloki(1, "nie tak nie"),
        _widoczne_bloki(2, "nie nie tak"),
        _widoczne_bloki(3, "tak nie nie"),
    ),
)
kryterium("R.5.7", "Kliknięcie przycisku zatwierdzającego wyświetla w konsoli wartości wpisane w pola", _wartosci_w_konsoli())
kryterium(
    "R.5.8",
    "W funkcji zatwierdzającej odwołania do pól edycyjnych i pola wyboru oraz wypisanie w konsoli",
    wszystkie(_pobrane_pola(), js_zawiera("rejestracja.html", r"\bconsole\s*\.\s*\w+\s*\(", regex=True)),
)
recznie("R.5.9", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
