import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-06-12", baza="baza", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy baza udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: imie i pensja pracowników ze stażem < 5 (Janusz 4700, Andżelika 4700)",
    wszystkie(
        zapytanie(
            1,
            wierszy=2,
            kolumn=2,
            nazwy_kolumn=["imie", "pensja"],
            wszystkie_wiersze=[
                ("Janusz", 4700),
                ("Andżelika", 4700),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            1,
            "SELECT imie, pensja FROM pracownicy WHERE staz < 5",
            przed="UPDATE pracownicy SET staz = 4 WHERE id = 3; UPDATE pracownicy SET staz = 0 WHERE id = 10",
        ),
    ),
)


def _sprawdz_srednie_stanowiska(wiersze):
    ocz = {
        "dyrektor": 8000,
        "kadrowa": 5000,
        "kierownik": 6000,
        "logistyk": 4890,
        "operator": 3920,
    }
    mapa = {}
    for r in wiersze:
        a, b = r[0], r[1]
        if isinstance(a, str) and not isinstance(b, str):
            nazwa, val = normalizuj_tekst(a), float(b)
        else:
            nazwa, val = normalizuj_tekst(b), float(a)
        mapa[nazwa] = val
    if set(mapa.keys()) != set(ocz.keys()):
        return False, f"oczekiwano stanowisk {sorted(ocz.keys())}, otrzymano {sorted(mapa.keys())}"
    for k, v_ocz in ocz.items():
        if abs(mapa[k] - v_ocz) > 1.0:
            return False, f"dla {k} średnia to {mapa[k]}, oczekiwano {v_ocz}"
    return True, ""


kryterium(
    "R.1.4",
    "Zapytanie 2: średnia pensja wg stanowiska (5 rekordów: 8000, 5000, 6000, 4890, 3920)",
    wszystkie(
        zapytanie(2, wierszy=5, kolumn=2, warunek_wierszy=_sprawdz_srednie_stanowiska),
        # po zmianie danych średnie są liczbami całkowitymi, więc ich zaokrąglenie nie ma znaczenia
        zapytanie_jak_wzor(
            2,
            [
                f"SELECT {pola} FROM pracownicy JOIN stanowiska ON stanowiska_id = stanowiska.id GROUP BY nazwa"
                for pola in ("AVG(pensja), nazwa", "nazwa, AVG(pensja)")
            ],
            przed="UPDATE pracownicy SET stanowiska_id = 1 WHERE id = 2",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: imie, nazwisko, pensja najlepiej zarabiającego (Krzysztof Dobromilski 8000, zapytanie uniwersalne)",
    wszystkie(
        zapytanie(
            3,
            wierszy=1,
            kolumn=3,
            wszystkie_wiersze=[("Krzysztof", "Dobromilski", 8000)],
            sql_zawiera=r"MAX\s*\(|ORDER\s+BY.+DESC.+LIMIT\s+1",
        ),
        # nowy najlepiej zarabiający; zasady dopuszczają też samo MAX(pensja) w wybieranych polach
        zapytanie_jak_wzor(
            3,
            [
                "SELECT imie, nazwisko, pensja FROM pracownicy WHERE pensja = (SELECT MAX(pensja) FROM pracownicy)",
                "SELECT imie, nazwisko, MAX(pensja) FROM pracownicy",
            ],
            przed="UPDATE pracownicy SET pensja = 9500 WHERE id = 5",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: zwiększenie stażu wszystkich pracowników o 1 rok",
    wszystkie(
        zapytanie(4),
        zapytanie_jak_wzor(4, "UPDATE pracownicy SET staz = staz + 1"),
        sql_sprawdz("SELECT SUM(staz) FROM pracownicy", wartosc=152),
        sql_sprawdz("SELECT staz FROM pracownicy WHERE id = 1", wartosc=31),
        sql_sprawdz("SELECT staz FROM pracownicy WHERE id = 7", wartosc=2),
    ),
)

# Bloki strony
b_baner = blok("obrazki.html", selektor="header")
b_stopka = blok("obrazki.html", selektor="footer")
b_blok1 = blok("obrazki.html", zawiera_selektor="img[src='pszczola.jpg']")
b_blok2 = blok("obrazki.html", zawiera_selektor="img[src='pomarancza.jpg']")
b_blok3 = blok("obrazki.html", zawiera_selektor="img[src='owoce.jpg']")
b_blok4 = blok("obrazki.html", zawiera_selektor="img[src='zolw.jpg']")
bloki4 = [b_blok1, b_blok2, b_blok3, b_blok4]
SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"
SEMANTYCZNE = ["main", "section", "article", "aside", "nav"]


def _blok_semantyczny(b):
    """Czy blok jest semantycznym znacznikiem HTML5 albo blokiem div zagnieżdżonym w takim znaczniku?"""
    ok = b.tag is not None and (b.tag.name in SEMANTYCZNE or b.tag.find_parent(SEMANTYCZNE) is not None)
    return ok, f"blok nie jest semantycznym znacznikiem sekcji: {b.opis}"


def _w_bloku(b, selektor):
    """Selektor CSS elementów leżących w tym jednym bloku (dla kroków uruchom_js)."""
    czesci, el = [], b.tag
    while el is not None and el.name not in ("body", "html", "[document]"):
        czesci.append(f"{el.name}:nth-of-type({len(el.find_previous_siblings(el.name)) + 1})")
        el = el.parent
    sciezka = " > ".join(["body", *reversed(czesci)])
    return ", ".join(f"{sciezka} {sel.strip()}" for sel in selektor.split(","))


def _nr_elementu(b, selektor, tekst, domyslny):
    """Numer pola lub przycisku podpisanego danym tekstem (a gdy nie ma takiego podpisu - numer z arkusza)."""
    for nr, el in enumerate(b.tag.select(selektor) if b.tag is not None else []):
        podpis = el.get_text(strip=True) or el.get("value", "")
        if el.get("type") == "radio":
            podpis = next((s for s in el.next_elements if isinstance(s, str) and s.strip()), "")
        if normalizuj_tekst(tekst) in normalizuj_tekst(podpis):
            return nr
    return domyslny


def _efekty(b, *zestawy):
    """Wykonuje kolejne zestawy kroków i po każdym zapisuje filtr obrazu z bloku, np. [("blur", 5.0)]."""
    zapisz = f"(e => console.log('@filtr ' + e.filter + ' ' + e.opacity))(getComputedStyle(document.querySelector({json.dumps(_w_bloku(b, 'img'))})))"
    strona = uruchom_js("obrazki.html", [krok for kroki in zestawy for krok in (*kroki, ("js", zapisz))])
    filtry = []
    for wpis in (k for k in strona.konsola if k.startswith("@filtr ")):
        filtr, krycie = wpis[len("@filtr "):].rsplit(" ", 1)
        filtry.append([(nazwa, float(wartosc)) for nazwa, wartosc in re.findall(r"([a-z-]+)\(([\d.]+)(?:px)?\)", filtr)])
        if float(krycie) < 1:  # zasady dopuszczają też właściwość opacity zamiast filtra
            filtry[-1].append(("opacity", float(krycie)))
    return strona.blad, filtry


def _filtr(efekty, nr, nazwa, od, do=None):
    """Czy po zestawie kroków nr obraz ma tylko filtr `nazwa` o wartości od..do (domyślnie dokładnie od)?"""
    blad, filtry = efekty
    if blad:
        return False, blad
    do = od if do is None else do
    ok = len(filtry[nr]) == 1 and filtry[nr][0][0] == nazwa and od - 0.005 <= filtry[nr][0][1] <= do + 0.005
    opis = ", ".join(f"{n}({w:g})" for n, w in filtry[nr]) or "brak"
    return ok, f"filtr obrazu: {opis}, oczekiwano {nazwa}({od:g}" + (f" ÷ {do:g})" if do != od else ")")


ZASTOSUJ1, ZASTOSUJ3, ZASTOSUJ4 = (("klik", _w_bloku(b, SEL_PRZYCISK)) for b in (b_blok1, b_blok3, b_blok4))
e_blok1 = _efekty(b_blok1, *(
    [("zaznacz", (_w_bloku(b_blok1, "input[type='radio']"), _nr_elementu(b_blok1, "input[type='radio']", opcja, nr))), ZASTOSUJ1]
    for nr, opcja in enumerate(("Blur", "Sepia", "Negatyw"))
))
nr_szary = _nr_elementu(b_blok2, SEL_PRZYCISK, "Czarno", 1)
e_blok2 = _efekty(b_blok2, *([("klik", (_w_bloku(b_blok2, SEL_PRZYCISK), nr))] for nr in (nr_szary, 1 - nr_szary)))
e_blok3 = _efekty(b_blok3, *([("wpisz", _w_bloku(b_blok3, "input[type='range']"), w), ZASTOSUJ3] for w in (30, 80)))
e_blok4 = _efekty(b_blok4, *([("wpisz", _w_bloku(b_blok4, "input[type='range']"), w), ZASTOSUJ4] for w in (200, 40)))


def _szary_i_kolorowy():
    """Czy Czarno-biały daje pełną skalę szarości, a Kolorowy ją usuwa?"""
    ok, powod = _filtr(e_blok2, 0, "grayscale", 1)
    if not ok:
        return False, powod
    return all(nazwa == "grayscale" and wartosc == 0 for nazwa, wartosc in e_blok2[1][1]), "po wybraniu przycisku Kolorowy obraz nadal ma filtr"


# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "pszczola.jpg przeskalowano do szerokości 500 px i wysokości 330 px (± 5 px)",
    wszystkie(
        obraz("pszczola.jpg", szerokosc=500, format="JPG"),
        obraz("pszczola.jpg", wysokosc=330, tolerancja=5),
    ),
)
kryterium(
    "R.2.2",
    "obrazki.html: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(plik_istnieje("obrazki.html"), html5("obrazki.html")),
)
kryterium("R.2.3", "Tytuł strony 'Efekty obrazu'", html_tytul("obrazki.html", "Efekty obrazu"))
kryterium(
    "R.2.4",
    "Podział strony na baner, cztery bloki i stopkę ze znacznikami semantycznymi HTML5",
    wszystkie(
        html_semantyczne("obrazki.html", ["header", "footer"]),
        *(_blok_semantyczny(b) for b in bloki4),
        *(html_element(b, "img", dokladnie=1) for b in bloki4),
    ),
)
kryterium(
    "R.2.5",
    "W banerze nagłówek h2 ('Efekty na obrazach') oraz dwa paragrafy w stopce",
    wszystkie(
        html_tekst(b_baner, "h2", "Efekty na obrazach"),
        html_element(b_stopka, "p", min_ile=2),
        html_tekst(b_stopka, "p", re.compile(r"\w"), wszystkie=True),
    ),
)
kryterium(
    "R.2.6",
    "Obrazy pszczola.jpg, pomarancza.jpg, owoce.jpg, zolw.jpg w blokach 1..4 z tekstami alt",
    wszystkie(
        html_znacznik(b_blok1, "img", {"src": "pszczola.jpg", "alt": None}),
        html_znacznik(b_blok2, "img", {"src": "pomarancza.jpg", "alt": None}),
        html_znacznik(b_blok3, "img", {"src": "owoce.jpg", "alt": None}),
        html_znacznik(b_blok4, "img", {"src": "zolw.jpg", "alt": None}),
    ),
)
kryterium(
    "R.2.7",
    "W bloku 1 trzy pola typu radio: 'Blur', 'Sepia', 'Negatyw'",
    wszystkie(
        html_element(b_blok1, "input[type='radio']", dokladnie=3),
        html_tekst(b_blok1, None, ["Blur", "Sepia", "Negatyw"]),
    ),
)


def _ma_przycisk(cel, teksty):
    if isinstance(teksty, str):
        teksty = [teksty]
    return ktorykolwiek(
        *(html_tekst(cel, "button", t) for t in teksty),
        *(html_atrybut(cel, "input[type='button'], input[type='submit']", "value", t, tolerancyjnie=True) for t in teksty),
    )


kryterium(
    "R.2.8",
    "W bloku 2 przyciski 'Kolorowy' i 'Czarno-biały', w blokach 1, 3 i 4 przycisk 'Zastosuj'",
    wszystkie(
        _ma_przycisk(b_blok2, ["Kolorowy", "Kolory"]),
        _ma_przycisk(b_blok2, "Czarno-biały"),
        _ma_przycisk(b_blok1, "Zastosuj"),
        _ma_przycisk(b_blok3, "Zastosuj"),
        _ma_przycisk(b_blok4, "Zastosuj"),
    ),
)
kryterium(
    "R.2.9",
    "W bloku 3 i 4 pole typu range",
    wszystkie(
        html_element(b_blok3, "input[type='range']", min_ile=1),
        html_element(b_blok4, "input[type='range']", min_ile=1),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "Odnośnik do http://www.css.com/ otwierany w nowej karcie (target='_blank')",
    html_link_zewnetrzny("obrazki.html", "www.css.com", nowa_karta=True),
)


def _radio_jedna_grupa():
    if b_blok1.tag is None:
        return False, "brak bloku 1"
    radia = b_blok1.tag.select("input[type='radio']")
    if len(radia) != 3:
        return False, f"znaleziono {len(radia)} pól radio, oczekiwano 3"
    nazwy = {(r.get("name") or "").strip() for r in radia}
    if len(nazwy) != 1 or "" in nazwy:
        return False, f"pola radio nie mają wspólnego atrybutu name: {nazwy}"
    return True, ""


kryterium("R.3.3", "Pola radio zgrupowane jednym wspólnym atrybutem name", _radio_jedna_grupa())
kryterium(
    "R.3.4",
    "Suwaki: min=0 oraz max=100 (blok 3) lub max=250 (blok 4), suwak w bloku 3 ma value=100",
    wszystkie(
        ktorykolwiek(
            wszystkie(
                html_atrybut(b_blok3, "input[type='range']", "min", "0"),
                html_atrybut(b_blok3, "input[type='range']", "max", "100"),
            ),
            wszystkie(
                html_atrybut(b_blok4, "input[type='range']", "min", "0"),
                html_atrybut(b_blok4, "input[type='range']", "max", "250"),
            ),
        ),
        html_atrybut(b_blok3, "input[type='range']", "value", "100"),
    ),
)
kryterium(
    "R.3.5",
    "Dla przycisku zdefiniowano zdarzenie kliknięcia odwołujące się do funkcji skryptu",
    wszystkie(
        html_zdarzenie("obrazki.html", SEL_PRZYCISK, "onclick", istnieje_funkcja=True),
        js_funkcja("obrazki.html"),
    ),
)
kryterium(
    "R.3.6",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css("obrazki.html", "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "*: font-family Century, Serif (w tej kolejności) i text-align center",
    wszystkie(
        css("styl.css", "*", "font-family", "Century, Serif"),
        css("styl.css", "*", "text-align", "center"),
    ),
)
kryterium(
    "R.4.2",
    "Tło Indigo (baner, stopka) oraz SlateBlue (przyciski)",
    wszystkie(
        css_dla("styl.css", b_baner, "background-color", "Indigo"),
        css_dla("styl.css", b_stopka, "background-color", "Indigo"),
        css_dla("styl.css", "obrazki.html", "background-color", "SlateBlue", selektor_html=SEL_PRZYCISK, wszystkie=True),
    ),
)
kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera, stopki, odnośnika i przycisków",
    wszystkie(
        css_dla("styl.css", b_baner, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white", selektor_html="a"),
        css_dla("styl.css", "obrazki.html", "color", "white", selektor_html=SEL_PRZYCISK, wszystkie=True),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość czterech bloków: 470px",
    wszystkie(*(css_dla("styl.css", b, "height", "470px") for b in bloki4)),
)
kryterium(
    "R.4.5",
    "Szerokość czterech bloków 50% oraz jedynie dla suwaków (range) 80%",
    wszystkie(
        *(css_dla("styl.css", b, "width", "50%", akceptuj_flex_grid=True) for b in bloki4),
        css_dla("styl.css", b_blok3, "width", "80%", selektor_html="input[type='range']"),
        css_dla("styl.css", b_blok4, "width", "80%", selektor_html="input[type='range']"),
        nie_(css_dla("styl.css", b_blok1, "width", "80%", selektor_html="input[type='radio']"), "width: 80% dotyczy też pól radio"),
    ),
)
kryterium(
    "R.4.6",
    "Tekst pochylony (italic) dla banera i stopki",
    wszystkie(
        css_dla("styl.css", b_baner, "font-style", ("italic", "oblique")),
        css_dla("styl.css", b_stopka, "font-style", ("italic", "oblique")),
    ),
)
kryterium(
    "R.4.7",
    "padding 2px (baner, stopka), 3px (selektor img), 10px 20px (przyciski)",
    wszystkie(
        css_dla("styl.css", b_baner, "padding", "2px"),
        css_dla("styl.css", b_stopka, "padding", "2px"),
        css("styl.css", "img", "padding", "3px"),
        css_dla("styl.css", "obrazki.html", "padding-top", "10px", selektor_html=SEL_PRZYCISK, wszystkie=True),
        css_dla("styl.css", "obrazki.html", "padding-bottom", "10px", selektor_html=SEL_PRZYCISK, wszystkie=True),
        css_dla("styl.css", "obrazki.html", "padding-left", "20px", selektor_html=SEL_PRZYCISK, wszystkie=True),
        css_dla("styl.css", "obrazki.html", "padding-right", "20px", selektor_html=SEL_PRZYCISK, wszystkie=True),
    ),
)
kryterium(
    "R.4.8",
    "margin 10px dla obrazu (img) i margin-top 10px dla przycisków",
    wszystkie(
        css("styl.css", "img", "margin", "10px"),
        css_dla("styl.css", "obrazki.html", "margin-top", "10px", selektor_html=SEL_PRZYCISK, wszystkie=True),
    ),
)
kryterium(
    "R.4.9",
    "Obramowanie obrazu 2px dashed SlateBlue oraz brak obramowania dla przycisków",
    wszystkie(
        css("styl.css", "img", "border", "2px dashed SlateBlue"),
        ktorykolwiek(
            css_dla("styl.css", "obrazki.html", "border", "none", selektor_html=SEL_PRZYCISK, wszystkie=True),
            css_dla("styl.css", "obrazki.html", "border", "0", selektor_html=SEL_PRZYCISK, wszystkie=True),
            css_dla("styl.css", "obrazki.html", "border-style", "none", selektor_html=SEL_PRZYCISK, wszystkie=True),
        ),
    ),
)
kryterium(
    "R.4.10",
    "Hover na przycisku zmienia kolor tła na Indigo",
    css_dla("styl.css", "obrazki.html", "background-color", "Indigo", selektor_html=SEL_PRZYCISK, pseudoklasa="hover", wszystkie=True),
)

# R.5 Skrypt
kryterium(
    "R.5.1",
    "Skrypt JavaScript podpięty i zawiera instrukcje JS",
    wszystkie(html_skrypt("obrazki.html"), js_istnieje("obrazki.html")),
)
kryterium(
    "R.5.2",
    "Blok 1: ustawienie .style.filter (blur/sepia/invert) lub sprawdzenie .checked na radio",
    ktorykolwiek(
        wszystkie(
            js_zawiera("obrazki.html", ".style.filter"),
            js_zawiera("obrazki.html", r"blur|sepia|invert", regex=True, bez_wielkosci=True),
        ),
        js_zawiera("obrazki.html", ".checked"),
    ),
)
kryterium(
    "R.5.3",
    "Blok 2: ustawienie .style.filter na grayscale (0 / 100% / 1)",
    wszystkie(
        js_zawiera("obrazki.html", ".style.filter"),
        js_zawiera("obrazki.html", r"grayscale\s*\(\s*(?:0|100%|1)\s*\)", regex=True, bez_wielkosci=True),
    ),
)
kryterium(
    "R.5.4",
    "Blok 3/4: ustawienie filter opacity/brightness (lub .style.opacity) albo pobranie .value suwaka",
    ktorykolwiek(
        wszystkie(
            js_zawiera("obrazki.html", ".style.filter"),
            js_zawiera("obrazki.html", r"opacity|brightness", regex=True, bez_wielkosci=True),
        ),
        js_zawiera("obrazki.html", ".style.opacity"),
        js_zawiera("obrazki.html", ".value"),
    ),
)
kryterium("R.5.5", "Blok 1: dla opcji Blur obraz jest rozmyty (4 px ÷ 8 px)", _filtr(e_blok1, 0, "blur", 4, 8))
kryterium("R.5.6", "Blok 1: dla opcji Sepia obraz jest w pełnej sepii (100%)", _filtr(e_blok1, 1, "sepia", 1))
kryterium("R.5.7", "Blok 1: dla opcji Negatyw obraz jest w pełnym negatywie (100%)", _filtr(e_blok1, 2, "invert", 1))
kryterium("R.5.8", "Blok 2: 'Czarno-biały' nakłada 100% szarości, 'Kolorowy' przywraca kolory", _szary_i_kolorowy())
kryterium(
    "R.5.9",
    "Blok 3 i 4: suwaki po zatwierdzeniu zmieniają przezroczystość (blok 3) i jasność (blok 4)",
    wszystkie(
        _filtr(e_blok3, 0, "opacity", 0.3),
        _filtr(e_blok3, 1, "opacity", 0.8),
        _filtr(e_blok4, 0, "brightness", 2),
        _filtr(e_blok4, 1, "brightness", 0.4),
    ),
)
recznie("R.5.10", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
