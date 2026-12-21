import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-06-11", baza="atlas_drzew", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy atlas_drzew udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa, nazwaNaukowa, sredniaDlugoscZycia dla rodzaju 2, malejąco (Cis, Cedr, Cyprys, Daglezja, Jodła, Świerk, Sosna, Modrzew)",
    wszystkie(
        zapytanie(
            1,
            wierszy=8,
            kolumn=3,
            sql_zawiera=r"ORDER\s+BY\s+[`\w.]*sredniaDlugoscZycia`?\s+DESC",
            warunek_wierszy=lambda w: (
                [r[0] for r in w] == ["Cis", "Cedr", "Cyprys", "Daglezja", "Jodła", "Świerk", "Sosna", "Modrzew"],
                f"nazwy: {[r[0] for r in w]}",
            ),
        ),
        zapytanie_jak_wzor(
            1, "SELECT nazwa, nazwaNaukowa, sredniaDlugoscZycia FROM gatunki WHERE rodzaj = 2", kolejnosc=False
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: id, stanZdrowia, nazwa dla drzew posadzonych 6.06.2008 (id 24, 95, 115)",
    wszystkie(
        zapytanie(
            2,
            wierszy=3,
            kolumn=3,
            warunek_wierszy=lambda w: (sorted(int(r[0]) for r in w) == [24, 95, 115], f"id: {sorted(r[0] for r in w)}"),
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT drzewa.id, stanZdrowia, nazwa FROM drzewa JOIN gatunki ON gatunki.id = drzewa.gatunek_id "
            "WHERE dataPosadzenia = '2008-06-06'",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: rodzaj i liczba gatunków (alias 'ilość'): 1-23, 2-8, 3-22",
    zapytanie(
        3,
        wierszy=3,
        kolumn=2,
        nazwy_kolumn={1: "ilość"},
        wszystkie_wiersze=[(1, 23), (2, 8), (3, 22)],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: nazwa, dataPosadzenia, stanZdrowia dla 'Gdańsk, Polska' i nazw na 'a' (9 rekordów)",
    wszystkie(
        zapytanie(4, wierszy=9, kolumn=3),
        zapytanie_jak_wzor(
            4,
            "SELECT nazwa, dataPosadzenia, stanZdrowia FROM drzewa JOIN gatunki ON gatunki.id = drzewa.gatunek_id "
            "JOIN lokalizacje ON drzewa.lokalizacja_id = lokalizacje.id WHERE opis = 'Gdańsk, Polska' AND nazwa LIKE '%a'",
        ),
    ),
)

# Strona lisciaste.html
S = "lisciaste.html"
b_header = blok(S, selektor="header")
b_aside = blok(S, selektor="aside")
b_nav = blok(S, selektor="nav")
b_main = blok(S, selektor="main")
b_footer = blok(S, selektor="footer")
b_obrazy = rodzic(blok(S, selektor="aside img"))

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Grafika dab.jpg: szerokość 300 px, wysokość 200 px (±5 px)", obraz("dab.jpg", 300, 200, tolerancja=5))
kryterium(
    "R.2.2",
    "lisciaste.html: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    wszystkie(plik_istnieje(S), html5(S, wymagaj_charset=False, wymagaj_head_body=False)),
)
kryterium("R.2.3", "W head kodowanie znaków i tytuł 'Atlas drzew'", wszystkie(html5(S, wymagaj_lang=False), html_tytul(S, "Atlas drzew")))
kryterium(
    "R.2.4",
    "Semantyczny podział: header, aside, nav, main, footer",
    html_semantyczne(S, ["header", "aside", "nav", "main", "footer"]),
)
kryterium(
    "R.2.5",
    "h1 'Atlas drzew', h3 'Wybierz drzewo, aby przeczytać o nim informacje' w bocznym, p 'Witamy w naszym...' w głównym, p w stopce",
    wszystkie(
        html_tekst(b_header, "h1", "Atlas drzew"),
        html_tekst(b_aside, "h3", "Wybierz drzewo, aby przeczytać o nim informacje"),
        html_tekst(b_main, "p", "Witamy w naszym"),
        html_podpis(b_footer, "p", "Autor:"),
    ),
)
kryterium(
    "R.2.6",
    "W bloku bocznym obraz z tekstem alternatywnym - nazwą drzewa z nazwy pliku",
    (
        b_aside.tag is not None
        and any(
            i.get("alt") and normalizuj_tekst(i.get("alt")) == normalizuj_tekst(Path(i.get("src", "")).stem)
            for i in b_aside.tag.select("img")
        ),
        "żaden obraz w bloku bocznym nie ma alt zgodnego z nazwą pliku",
    ),
)
kryterium(
    "R.2.7",
    "W bloku bocznym pole edycyjne i przycisk 'Szukaj'",
    wszystkie(
        html_element(b_aside, "input[type=text], input:not([type]), input[type=search]"),
        html_tekst(b_aside, "button", "Szukaj"),
    ),
)
kryterium(
    "R.2.8",
    "W bloku nawigacyjnym jedna lista punktowana z trzema elementami (ul, li)",
    wszystkie(html_element(b_nav, "ul", dokladnie=1), html_element(b_nav, "ul li", dokladnie=3)),
)
kryterium("R.2.9", "W bloku głównym znacznik <strong> z tekstem 'Atlasie drzew'", html_tekst(b_main, "strong", "Atlasie drzew"))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(S, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "Dla obrazu w bloku bocznym lub przycisku zdarzenie kliknięcia uruchamia funkcję skryptu",
    html_zdarzenie(S, selektor="aside img, aside button", zdarzenie="onclick", plik_js="skrypt.js", istnieje_funkcja=True),
)
kryterium("R.3.4", "Pole edycyjne ma podpowiedź 'Wyszukaj drzewo…' (placeholder)", html_atrybut(b_aside, "input", "placeholder", "Wyszukaj drzewo", zawiera=True, tolerancyjnie=True))
kryterium(
    "R.3.5",
    "Odnośniki 'drzewa liściaste', 'drzewa iglaste', 'drzewa owocowe' otwierają lisciaste.html, iglaste.png, owocowe.png",
    wszystkie(
        html_link(S, href="lisciaste.html", tekst="drzewa liściaste"),
        html_link(S, href="iglaste.png", tekst="drzewa iglaste"),
        html_link(S, href="owocowe.png", tekst="drzewa owocowe"),
    ),
)
kryterium(
    "R.3.6",
    "Paragraf w bloku głównym ma klasę opis (w HTML lub w skrypcie)",
    ktorykolwiek(
        html_element(b_main, "p.opis"),
        js_zawiera("skrypt.js", r"classList\.add\(\s*['\"]opis['\"]|className\s*=\s*['\"]opis['\"]|setAttribute\(\s*['\"]class['\"]\s*,\s*['\"]opis['\"]", regex=True),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "Tło: nagłówek - obraz naglowek.png; stopka - Crimson",
    wszystkie(
        ktorykolwiek(
            css_dla("styl.css", b_header, "background-image", "url(naglowek.png)"),
            css_dla("styl.css", b_header, "background-image", 'url("naglowek.png")'),
            css_dla("styl.css", b_header, "background-image", "url('naglowek.png')"),
            css_dla("styl.css", b_header, "background", "url(naglowek.png)"),
        ),
        css_dla("styl.css", b_footer, "background-color", "Crimson"),
    ),
)
kryterium(
    "R.4.2",
    "Szerokość: boczny 25%, nawigacja i główny 55%, elementy listy 30%; wysokość: nagłówek 170px, boczny 720px, nawigacja 90px, główny i blok obrazów 530px",
    wszystkie(
        css_dla("styl.css", b_aside, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_nav, "width", "55%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_main, "width", "55%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_nav, "width", "30%", selektor_html="li", akceptuj_flex_grid=True),
        css_dla("styl.css", b_header, "height", "170px"),
        css_dla("styl.css", b_aside, "height", "720px"),
        css_dla("styl.css", b_nav, "height", "90px"),
        css_dla("styl.css", b_main, "height", "530px"),
        css_dla("styl.css", b_obrazy, "height", "530px"),
    ),
)
kryterium(
    "R.4.3",
    "Padding bloku głównego 22px; margin bloku głównego jedynie lewy 3%",
    wszystkie(
        css_dla("styl.css", b_main, "padding", "22px"),
        css_jedynie("styl.css", b_main, "margin", {"left": "3%"}),
    ),
)
kryterium(
    "R.4.4",
    "text-align center: blok boczny; box-shadow bloku głównego 0 0 25px Grey",
    wszystkie(
        css_dla("styl.css", b_aside, "text-align", "center"),
        css_dla("styl.css", b_main, "box-shadow", ["0 0 25px Grey", "0 0 25px Gray"]),
    ),
)
kryterium(
    "R.4.5",
    "overflow auto: blok główny i blok obrazów; elementy listy: display inline-block",
    wszystkie(
        css_dla("styl.css", b_main, "overflow", "auto"),
        css_dla("styl.css", b_obrazy, "overflow", "auto"),
        css_dla("styl.css", b_nav, "display", "inline-block", selektor_html="li"),
    ),
)
kryterium(
    "R.4.6",
    "h1: font-family Chiller, fantasy; kolor Crimson; font-size 152px; letter-spacing 30px; margin 0",
    wszystkie(
        css("styl.css", "h1", "font-family", "Chiller, fantasy"),
        css("styl.css", "h1", "color", "Crimson"),
        css("styl.css", "h1", "font-size", "152px"),
        css("styl.css", "h1", "letter-spacing", "30px"),
        css("styl.css", "h1", "margin", "0"),
    ),
)
kryterium(
    "R.4.7",
    "Odsyłacze: display block, kolor #382828, font-size 180%, bez podkreślenia, wielkie litery",
    wszystkie(
        css("styl.css", "a", "display", "block"),
        css("styl.css", "a", "color", "#382828"),
        css("styl.css", "a", "font-size", "180%"),
        css("styl.css", "a", "text-decoration", ["none", "underline none"]),
        css("styl.css", "a", "text-transform", "uppercase"),
    ),
)
kryterium(
    "R.4.8",
    ".opis: font-size 150%, line-height 150%, text-align justify",
    wszystkie(
        css("styl.css", ".opis", "font-size", "150%"),
        css("styl.css", ".opis", "line-height", "150%"),
        css("styl.css", ".opis", "text-align", "justify"),
    ),
)
kryterium(
    "R.4.9",
    "Jedynie obrazy w bloku bocznym: obramowanie tylko prawe i dolne 4px solid Crimson; border-radius 25px",
    wszystkie(
        css_jedynie(
            "styl.css",
            b_aside,
            "border",
            {"right": "4px solid Crimson", "bottom": "4px solid Crimson"},
            selektor_html="img",
            wszystkie=True,
        ),
        css_tylko_dla("styl.css", b_aside, "border-radius", "25px", selektor_html="img"),
    ),
)
def _obramowanie_po_najechaniu(wlasciwosc, wartosc):
    return css_dla(
        "styl.css", b_aside, wlasciwosc, wartosc, selektor_html="img", pseudoklasa="hover", wszystkie=True
    )


kryterium(
    "R.4.10",
    "Obraz w bloku bocznym po najechaniu: kolor obramowania Teal",
    ktorykolwiek(
        _obramowanie_po_najechaniu("border-color", "Teal"),
        *(
            wszystkie(*(_obramowanie_po_najechaniu(f"border-{bok}{koniec}", wartosc) for bok in ("right", "bottom")))
            for koniec, wartosc in (("-color", "Teal"), ("", "4px solid Teal"))
        ),
    ),
)

# R.5 Skrypt JavaScript
kryterium("R.5.1", "Skrypt JavaScript istnieje, jest podpięty i zawiera instrukcje", wszystkie(js_istnieje("skrypt.js"), html_skrypt(S, "skrypt.js")))
kryterium("R.5.2", "Zastosowana zmienna lub funkcja o znaczącej nazwie", js_funkcja("skrypt.js"))

# Nazwy i opisy drzew z pliku do_strony.txt (dwie tablice)
_tekst = (Path(__file__).resolve().parent / "materialy/do_strony.txt").read_text(encoding="utf-8")
NAZWY, _koniec = json.JSONDecoder().raw_decode(_tekst, _tekst.index("["))
OPISY, _ = json.JSONDecoder().raw_decode(_tekst, _tekst.index("[", _koniec))
BRAK_DRZEWA = "Drzewa, o którym chcesz znaleźć informacje, nie ma w naszym Atlasie drzew."
_ZAPISZ = (
    "js",
    "(() => { const b = document.body.dataset, m = document.querySelector('main'), etapy = JSON.parse(b.etapy || '[]');"
    " const teksty = sel => [...m.querySelectorAll(sel)].map(e => e.textContent);"
    " etapy.push({h2: teksty('h2'), p: teksty('p'), opis: teksty('p.opis'), tekst: m.textContent});"
    " b.etapy = JSON.stringify(etapy); })()",
)


def _uruchom(nazwy, kroki_dla):
    """Dla każdej nazwy wykonuje kroki i zapisuje zawartość bloku głównego; zwraca ({nazwa: zawartość}, wynik)."""
    s = uruchom_js(S, [krok for nazwa in nazwy for krok in (*kroki_dla(nazwa), _ZAPISZ)])
    if s.blad:
        return {}, (False, s.blad)
    return dict(zip(nazwy, json.loads(s.soup.body["data-etapy"]))), js_bez_bledow(s)


def _dla_kazdej(wynik_js, warunek, powod):
    """Sprawdza warunek(zawartość bloku głównego, nazwa drzewa, opis drzewa) po każdej akcji."""
    etapy, js_ok = wynik_js
    if not js_ok[0]:
        return js_ok
    for nazwa, etap in etapy.items():
        opis = OPISY[NAZWY.index(nazwa)] if nazwa in NAZWY else None
        if not warunek(etap, nazwa, opis):
            return False, f"{powod} (drzewo: {nazwa})"
    return True, ""


def _takie_same(teksty, oczekiwany):
    return [normalizuj_tekst(t) for t in teksty] == [normalizuj_tekst(oczekiwany)]


def _informacje(etap, nazwa, opis):
    return _takie_same(etap["h2"], nazwa) and _takie_same(etap["p"], opis)


# Skrypt 1: kliknięcie po kolei wszystkich obrazów; skrypt 2: wyszukanie dwóch drzew z atlasu i jednego spoza niego
po_obrazach = _uruchom(NAZWY, lambda nazwa: [("klik", f"aside img[src$='{normalizuj_tekst(nazwa)}.jpg']")])


def _szukaj(nazwa):
    return ("wpisz", "aside input", nazwa), ("klik", "aside button, aside input", "Szukaj")


po_szukaniu = _uruchom(["klon", "buk"], _szukaj)
po_akacji = _uruchom(["akacja"], _szukaj)

kryterium(
    "R.5.3",
    "Skrypt 1 usuwa zawartość bloku głównego (bez innerHTML +=)",
    wszystkie(
        nie_(js_zawiera("skrypt.js", r"innerHTML\s*\+=", regex=True), "zastosowano innerHTML += (niedozwolone)"),
        _dla_kazdej(
            po_obrazach,
            lambda e, nazwa, opis: "Witamy w naszym" not in e["tekst"] and len(e["h2"]) <= 1 and len(e["p"]) <= 1,
            "po kliknięciu obrazu w bloku głównym zostaje poprzednia zawartość",
        ),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt tworzy element h2 z nazwą klikniętego drzewa",
    wszystkie(
        js_zawiera("skrypt.js", r"createElement\(\s*['\"]h2['\"]\s*\)", regex=True, bez_wielkosci=True),
        _dla_kazdej(po_obrazach, lambda e, nazwa, opis: _takie_same(e["h2"], nazwa), "h2 nie zawiera nazwy drzewa"),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt tworzy element p z opisem i dodaje do niego klasę opis",
    wszystkie(
        js_zawiera("skrypt.js", r"createElement\(\s*['\"]p['\"]\s*\)", regex=True, bez_wielkosci=True),
        _dla_kazdej(
            po_obrazach, lambda e, nazwa, opis: _takie_same(e["opis"], opis), "paragraf z klasą opis nie zawiera opisu drzewa"
        ),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt 1 dodaje utworzone elementy do bloku głównego (są wyświetlane na stronie)",
    _dla_kazdej(po_obrazach, _informacje, "w bloku głównym nie ma nagłówka h2 i paragrafu z opisem"),
)
kryterium(
    "R.5.7",
    "Skrypt 2 pobiera dane z pola edycyjnego (value)",
    wszystkie(
        js_zawiera("skrypt.js", r"\.value\b", regex=True),
        html_zdarzenie(S, selektor="aside button, aside input[type=button]", zdarzenie="onclick", plik_js="skrypt.js"),
    ),
)
kryterium(
    "R.5.8",
    "Skrypt 2 sprawdza czy wartość znajduje się w tablicy nazw drzew",
    wszystkie(
        js_tablica("skrypt.js", min_elementow=2),
        js_zawiera("skrypt.js", r"\.(indexOf|includes|find|findIndex|some)\(|\b(for|while)\s*\(|\.forEach\(", regex=True),
        _dla_kazdej(po_szukaniu, lambda e, nazwa, opis: BRAK_DRZEWA not in e["tekst"], "nie znaleziono drzewa z tablicy"),
    ),
)
kryterium(
    "R.5.9",
    f"Skrypt 2 wypisuje informacje o drzewie (sprawdzone dla: klon, buk) lub tekst '{BRAK_DRZEWA}' (akacja)",
    wszystkie(
        _dla_kazdej(po_szukaniu, _informacje, "po wyszukaniu nie wyświetlono nazwy i opisu drzewa"),
        _dla_kazdej(
            po_akacji,
            lambda e, nazwa, opis: normalizuj_tekst(BRAK_DRZEWA) in normalizuj_tekst(e["tekst"]) and not e["h2"],
            "po wyszukaniu drzewa spoza atlasu nie wyświetlono komunikatu",
        ),
    ),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
