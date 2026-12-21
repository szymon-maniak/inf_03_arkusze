import base64
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2026-06-06", baza="recepty", uzytkownicy=["Lekarz"], bez_komentarzy=True)


def _kolory_recepty(nazwa):
    """Butelka i nakrętka czarne, krzyż w odcieniu czerwonego (analiza nieprzezroczystych pikseli)."""
    ok, powod = plik_istnieje(nazwa)
    if not ok:
        return False, powod
    im = Image.open(sprawdzarka._stan.folder_rozwiazania / nazwa).convert("RGBA")
    dane = im.tobytes()
    piksele = [tuple(dane[i:i + 4]) for i in range(0, len(dane), 4) if dane[i + 3] > 200]
    if not piksele:
        return False, f"{nazwa}: brak nieprzezroczystych pikseli"
    czarne = sum(1 for r, g, b, a in piksele if r < 60 and g < 60 and b < 60)
    czerwone = sum(1 for r, g, b, a in piksele if r > 150 and g < 90 and b < 90)
    biale = sum(1 for r, g, b, a in piksele if r > 235 and g > 235 and b > 235)
    if czarne < 0.1 * len(piksele):
        return False, f"{nazwa}: za mało czarnych pikseli (butelka i nakrętka powinny być czarne)"
    if czerwone < 0.01 * len(piksele):
        return False, f"{nazwa}: brak czerwonego krzyża"
    if biale > 0.2 * len(piksele):
        return False, f"{nazwa}: widoczne są białe piksele (tło powinno być przezroczyste)"
    return True, ""


# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy recepty udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: nazwy i ilości leków w sztukach (5 rekordów)",
    wszystkie(
        zapytanie(1, wierszy=5, kolumn=2),
        zapytanie_jak_wzor(1, "SELECT nazwa, ilosc FROM leki WHERE jednostka = 'szt.'"),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: pacjenci urodzeni po 2000 z imieniem na 'a' (1 rekord: Anna Kowalska 2001)",
    wszystkie(
        zapytanie(2, wierszy=1, kolumn=3, pierwszy_wiersz=("Anna", "Kowalska", 2001)),
        zapytanie_jak_wzor(
            2,
            "SELECT imie, nazwisko, rokUr FROM pacjenci WHERE imie LIKE '%a' AND rokUr > 2000",
            # rok 2000 (nie "po 2000") i imię z literą a w środku
            przed="INSERT INTO pacjenci (imie, nazwisko, rokUr) VALUES ('Ewa', 'Nowak', 2000), ('Marek', 'Nowak', 2005),"
                  " ('Julia', 'Nowak', 2010)",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: typy leków i liczba leków (syrop 3; tabletki 7; tabletki musujące 3)",
    zapytanie(
        3,
        wierszy=3,
        kolumn=2,
        wszystkie_wiersze=[("syrop", 3), ("tabletki", 7), ("tabletki musujące", 3)],
        kolejnosc=False,
        sql_zawiera=r"GROUP\s+BY",
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: użytkownik Lekarz na localhost z hasłem Lek@rz",
    wszystkie(zapytanie(4), sql_haslo("Lekarz", "Lek@rz", host="localhost")),
)

# Strony
S = "recepty.html"
b_header = blok(S, selektor="header")
b_nav = blok(S, selektor="nav")
b_main = blok(S, selektor="main")
b_lewa1 = blok(S, selektor="main section", zawiera_selektor="img[src='pacjent.png']")
b_lewa2 = blok(S, selektor="main section", zawiera_selektor="img[src='lekarz.png']")
b_prawa1 = blok(S, selektor="main section", zawiera_selektor="img[src='recepta.png']")
_wolne = [
    s for s in (b_main.tag.find_all("section") if b_main.tag is not None else []) if not s.find("img")
]
b_prawa2 = ElementRef(b_main.strona, _wolne[0] if _wolne else None, "blok sekcji prawa2 (bez obrazu)")
b_footer = blok(S, selektor="footer")

# Strona po działaniu skryptu - kryteria 5.5-5.9 nie zależą od sposobu tworzenia elementów (createElement lub innerHTML)
s_po = uruchom_js(S)


def _blok_prawa2(s):
    """Blok sekcji prawa2 (bez obrazu) na stronie po działaniu skryptu."""
    if s.blad:
        return ElementRef(s, None, "blok sekcji prawa2")
    wolne = [x for x in s.soup.select("main section:not(.recepty):not(.recepty section)") if not x.find("img")]
    return ElementRef(s, wolne[0] if wolne else None, "blok sekcji prawa2 (bez obrazu)")


b_recepty = _blok_prawa2(s_po)
_json = (Path(__file__).resolve().parent / "materialy/dane.json").read_text(encoding="utf-8")
_dane = json.loads(_json[_json.index("{"):_json.rindex("}") + 1])


def _leki(recepta):
    return [recepta[pole] for pole in ("lek1", "lek2", "lek3") if recepta[pole]]


def _z_dodatkowa_recepta(recepta):
    """Uruchamia stronę ze skryptem, w którym do tablicy recepty dopisano nowy element (plik zdającego się nie zmienia)."""
    kod, blad = sprawdzarka._wczytaj_js("skrypt.js")
    if blad:
        return Strona(S, "", blad=blad)
    nowy, ile = re.subn(
        r"""(\brecepty["']?\s*[:=]\s*\[)""", lambda m: m.group(1) + json.dumps(recepta, ensure_ascii=False) + ",", kod, count=1
    )
    if not ile:
        return Strona(S, "", blad="w skrypcie brak tablicy recepty")
    adres = "data:text/javascript;charset=utf-8;base64," + base64.b64encode(nowy.encode("utf-8")).decode()
    html = re.sub(
        r"""(<script\b[^>]*\bsrc\s*=\s*["']?)(?:\./)?skrypt\.js""", lambda m: m.group(1) + adres, b_main.strona.html
    ) if b_main.strona is not None else ""
    return uruchom_js(Strona(S, html))


def _bloki_recept(b_sekcja, recepty):
    """Porównuje bloki .recepty z danymi: data w p, niepuste leki w ol, kod w h4."""
    warunki = [html_element(b_sekcja, ".recepty", dokladnie=len(recepty))]
    if warunki[0][0]:
        for el, recepta in zip(b_sekcja.tag.select(".recepty"), recepty):
            b = ElementRef(b_sekcja.strona, el, f"blok recepty {recepta['kod']}")
            warunki += [
                html_tekst(b, "p", f"Data wystawienia: {recepta['data']}"),
                html_wartosci(b, "ol li", _leki(recepta)),
                html_tekst(b, "h4", f"Kod: {recepta['kod']}"),
            ]
    return wszystkie(*warunki)


# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Grafika recepta.png ma przezroczyste tło i wymiary 100x100 px", obraz("recepta.png", 100, 100, przezroczyste=True))
kryterium("R.2.2", "Butelka i nakrętka wypełnione czarnym kolorem, krzyż w odcieniu czerwonego", _kolory_recepty("recepta.png"))
kryterium(
    "R.2.3",
    "recepty.html: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    wszystkie(plik_istnieje(S), html5(S, wymagaj_charset=False, wymagaj_head_body=False)),
)
kryterium(
    "R.2.4",
    "W head kodowanie znaków i tytuł 'Konto pacjenta'",
    wszystkie(html5(S, wymagaj_lang=False), html_tytul(S, "Konto pacjenta")),
)
kryterium(
    "R.2.5",
    "Semantyczny podział: header, nav, main -> 4 sekcje, footer",
    wszystkie(
        html_semantyczne(S, ["header", "nav", "main", "section", "footer"]),
        html_element(b_main, "section", dokladnie=4),
    ),
)
kryterium(
    "R.2.6",
    "h2 'Strefa pacjenta', h3: 'Dane pacjenta', 'Dane recept', 'Dane lekarza'; po dwa <p> w lewa1 i lewa2; p w stopce",
    wszystkie(
        html_tekst(b_header, "h2", "Strefa pacjenta"),
        html_tekst(b_lewa1, "h3", "Dane pacjenta"),
        html_tekst(b_prawa1, "h3", "Dane recept"),
        html_tekst(b_lewa2, "h3", "Dane lekarza"),
        html_element(b_lewa1, "p", dokladnie=2),
        html_element(b_lewa2, "p", dokladnie=2),
        html_tekst(b_lewa1, "p", ["Agnieszka", "Nowak"]),
        html_tekst(b_lewa2, "p", ["lek. Marian Kowal", "numer PWZ: 4387203"]),
        html_podpis(b_footer, "p", "Autor strony:"),
    ),
)
kryterium(
    "R.2.7",
    "Obrazy z alt: pacjent.png 'dane pacjenta', lekarz.png 'dane lekarza', recepta.png 'dane recept'",
    wszystkie(
        html_atrybut(b_lewa1, "img[src='pacjent.png']", "alt", "dane pacjenta"),
        html_atrybut(b_lewa2, "img[src='lekarz.png']", "alt", "dane lekarza"),
        html_atrybut(b_prawa1, "img[src='recepta.png']", "alt", "dane recept"),
    ),
)
kryterium(
    "R.2.8",
    "W bloku sekcji prawa2 blok z paragrafem i nagłówkiem h4 (w HTML lub skrypcie)",
    ktorykolwiek(
        html_element(b_recepty, ":is(div, article, section):has(p):has(h4)"),
        wszystkie(
            js_zawiera("skrypt.js", r"createElement\(\s*['\"]p['\"]|<p\b", regex=True),
            js_zawiera("skrypt.js", r"createElement\(\s*['\"]h4['\"]|<h4\b", regex=True),
        ),
    ),
)
kryterium(
    "R.2.9",
    "Lista numerowana z przynajmniej jednym elementem (HTML lub skrypt)",
    ktorykolwiek(
        html_element(s_po, "ol li"),
        wszystkie(
            js_zawiera("skrypt.js", r"createElement\(\s*['\"]ol['\"]|<ol\b", regex=True),
            js_zawiera("skrypt.js", r"createElement\(\s*['\"]li['\"]|<li\b", regex=True),
        ),
    ),
)
kryterium("R.2.10", "Numer zdającego w znaczniku <em>", html_podpis(b_footer, None, "Autor strony:", "em"))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 4 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(S, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium("R.3.3", "Odnośnik 'Strona główna' prowadzi do index.html", html_link(b_nav, href="index.html", tekst="Strona główna"))
kryterium("R.3.4", "Odnośnik 'Recepty' prowadzi do recepty.html", html_link(b_nav, href="recepty.html", tekst="Recepty"))
kryterium("R.3.5", "Odnośnik 'Skierowania' prowadzi do skierowania.html", html_link(b_nav, href="skierowania.html", tekst="Skierowania"))

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family 'Trebuchet MS', sans-serif", css("styl.css", "*", "font-family", "Trebuchet MS, sans-serif"))
kryterium(
    "R.4.2",
    "Tło: nagłówek i stopka #B17948, nawigacja #D9A97E",
    wszystkie(
        css_dla("styl.css", b_header, "background-color", "#B17948"),
        css_dla("styl.css", b_footer, "background-color", "#B17948"),
        css_dla("styl.css", b_nav, "background-color", "#D9A97E"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki: nagłówek, stopka, nawigacja i selektor a - biały; selektor h4 - czerwony (dowolny odcień)",
    wszystkie(
        css_dla("styl.css", b_header, "color", "white"),
        css_dla("styl.css", b_footer, "color", "white"),
        css_dla("styl.css", b_nav, "color", "white"),
        css("styl.css", "a", "color", "white"),
        css("styl.css", "h4", "color", ["red", "crimson", "firebrick", "darkred", "indianred", "orangered", "tomato", "#f00", "#ff0000", "#c00", "#cc0000", "#d00", "#e00"]),
    ),
)
kryterium(
    "R.4.4",
    "Sekcje: wysokość lewa1/lewa2 200px, prawa1 120px, prawa2 400px; szerokość lewe 40%, prawe 60%",
    wszystkie(
        css_dla("styl.css", b_lewa1, "height", "200px"),
        css_dla("styl.css", b_lewa2, "height", "200px"),
        css_dla("styl.css", b_prawa1, "height", "120px"),
        css_dla("styl.css", b_prawa2, "height", "400px"),
        css_dla("styl.css", b_lewa1, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_lewa2, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawa1, "width", "60%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawa2, "width", "60%", akceptuj_flex_grid=True),
    ),
)
kryterium(
    "R.4.5",
    "text-align: nagłówek, stopka, nawigacja - center; h4 - right",
    wszystkie(
        css_dla("styl.css", b_header, "text-align", "center"),
        css_dla("styl.css", b_footer, "text-align", "center"),
        css_dla("styl.css", b_nav, "text-align", "center"),
        css("styl.css", "h4", "text-align", "right"),
    ),
)
kryterium(
    "R.4.6",
    "Padding nagłówek i stopka 5px; margin: img 20px, a 30px",
    wszystkie(
        css_dla("styl.css", b_header, "padding", "5px"),
        css_dla("styl.css", b_footer, "padding", "5px"),
        css("styl.css", "img", "margin", "20px"),
        css("styl.css", "a", "margin", "30px"),
    ),
)
kryterium(
    "R.4.7",
    "font-size: h4 120%, a 150%",
    wszystkie(css("styl.css", "h4", "font-size", "120%"), css("styl.css", "a", "font-size", "150%")),
)
kryterium(
    "R.4.8",
    "img: float left; prawa2: overflow scroll",
    wszystkie(
        css("styl.css", "img", "float", "left"),
        ktorykolwiek(
            css_dla("styl.css", b_prawa2, "overflow", "scroll"),
            css_dla("styl.css", b_prawa2, "overflow-y", "scroll"),
        ),
    ),
)
kryterium(
    "R.4.9",
    ".recepty: tło PeachPuff, padding 20px, margin 40px, border-radius 20px",
    wszystkie(
        css("styl.css", ".recepty", "background-color", "PeachPuff"),
        css("styl.css", ".recepty", "padding", "20px"),
        css("styl.css", ".recepty", "margin", "40px"),
        css("styl.css", ".recepty", "border-radius", "20px"),
    ),
)
kryterium("R.4.10", ".recepty:hover: tło #D9A97E", css("styl.css", ".recepty:hover", "background-color", "#D9A97E"))

# R.5 Skrypt JavaScript
kryterium("R.5.1", "Skrypt JavaScript istnieje, jest podpięty i zawiera instrukcje", wszystkie(js_istnieje("skrypt.js"), html_skrypt(S, "skrypt.js")))
kryterium("R.5.2", "Zastosowana zmienna lub funkcja o znaczącej nazwie", js_funkcja("skrypt.js"))
kryterium(
    "R.5.3",
    "Dane ze struktury z dane.json (pełna struktura, odwołanie do tablicy recepty)",
    wszystkie(
        *(
            js_zawiera("skrypt.js", rf"""["'`]{re.escape(wartosc)}["'`]""", regex=True)
            for wartosc in [w for w in _dane.values() if isinstance(w, str)]
            + [w for recepta in _dane["recepty"] for w in recepta.values() if w]
        ),
        js_zawiera("skrypt.js", r"\w\.recepty\b|\brecepty['\"]?\s*\]|\brecepty\s*\[\s*\w+\s*\]", regex=True),
    ),
)
_nowa_recepta = {"id": "4", "data": "7.11.2025", "kod": "9876", "lek1": "Magnez", "lek2": "", "lek3": "Rutinoscorbin"}
s_nowa = _z_dodatkowa_recepta(_nowa_recepta)
kryterium(
    "R.5.4",
    "Pętla po wszystkich elementach tablicy recepty (sprawdzone także po dopisaniu do tablicy nowej recepty)",
    wszystkie(
        js_zawiera("skrypt.js", r"\b(for|while)\s*\(|\.(forEach|map)\s*\(", regex=True),
        html_element(_blok_prawa2(s_nowa), ".recepty", dokladnie=len(_dane["recepty"]) + 1),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt tworzy bloki (np. div) z klasą recepty w bloku sekcji prawej",
    wszystkie(js_bez_bledow(s_po), html_element(b_recepty, ".recepty")),
)
kryterium("R.5.6", "Skrypt tworzy w bloku element <p> lub <h4>", html_element(b_recepty, ".recepty p, .recepty h4"))
kryterium(
    "R.5.7",
    "Skrypt tworzy w bloku listę <ol> z elementami <li> tylko dla niepustych pól lek1, lek2, lek3",
    wszystkie(
        html_element(b_recepty, ".recepty ol", dokladnie=len(_dane["recepty"])),
        html_wartosci(b_recepty, ".recepty ol li", [lek for recepta in _dane["recepty"] for lek in _leki(recepta)]),
    ),
)
kryterium(
    "R.5.8",
    "Na stronie tyle bloków z klasą recepty, ile elementów w tablicy recepty (4)",
    html_element(b_recepty, ".recepty", dokladnie=len(_dane["recepty"])),
)
kryterium(
    "R.5.9",
    "Każdy blok zawiera paragraf z datą, listę n-elementową i nagłówek h4 'Kod: '",
    wszystkie(
        _bloki_recept(b_recepty, _dane["recepty"]),
        _bloki_recept(_blok_prawa2(s_nowa), [_nowa_recepta, *_dane["recepty"]]),
    ),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
