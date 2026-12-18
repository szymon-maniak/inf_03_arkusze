import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2026-06-06", baza="recepty", uzytkownicy=["Lekarz"])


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
kryterium("R.1.3", "Zapytanie 1: nazwy i ilości leków w sztukach (5 rekordów)", zapytanie(1, wierszy=5, kolumn=2, sql_zawiera=r"szt"))
kryterium(
    "R.1.4",
    "Zapytanie 2: pacjenci urodzeni po 2000 z imieniem na 'a' (1 rekord: Anna Kowalska 2001)",
    zapytanie(2, wierszy=1, kolumn=3, pierwszy_wiersz=("Anna", "Kowalska", 2001)),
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
    wszystkie(zapytanie(4, sql_zawiera=r"Lek@rz"), sql_uzytkownik("Lekarz", host="localhost")),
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
        html_element(b_footer, "p"),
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
        wszystkie(html_element(b_prawa2, "div p"), html_element(b_prawa2, "div h4")),
        wszystkie(
            js_zawiera("skrypt.js", r"createElement\(\s*['\"]p['\"]", regex=True),
            js_zawiera("skrypt.js", r"createElement\(\s*['\"]h4['\"]", regex=True),
        ),
    ),
)
kryterium(
    "R.2.9",
    "Lista numerowana z przynajmniej jednym elementem (HTML lub skrypt)",
    ktorykolwiek(
        html_element(S, "ol li"),
        wszystkie(
            js_zawiera("skrypt.js", r"createElement\(\s*['\"]ol['\"]", regex=True),
            js_zawiera("skrypt.js", r"createElement\(\s*['\"]li['\"]", regex=True),
        ),
    ),
)
kryterium("R.2.10", "Numer zdającego w znaczniku <em>", html_element(b_footer, "em"))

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
        js_zawiera("skrypt.js", r"recepty\s*[:\"']*\s*\[", regex=True),
        js_zawiera("skrypt.js", "wystawca"),
        js_zawiera("skrypt.js", r"recepty\s*\[\s*\w+\s*\]|recepty\.(length|forEach|map)|of\s+\w*\.?recepty", regex=True),
        ktorykolwiek(
            js_zawiera("skrypt.js", r"lek1"),
            js_zawiera("skrypt.js", r"\[\s*['\"]lek"),
        ),
    ),
)
kryterium(
    "R.5.4",
    "Pętla po wszystkich elementach tablicy recepty (uniwersalnie, np. recepty.length)",
    ktorykolwiek(
        js_zawiera("skrypt.js", r"for\s*\([^)]*\.recepty\.length", regex=True),
        js_zawiera("skrypt.js", r"for\s*\(\s*(let|const|var)\s+\w+\s+of\s+\w*\.?recepty", regex=True),
        js_zawiera("skrypt.js", r"recepty\.(forEach|map)\s*\(", regex=True),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt tworzy bloki (div) z klasą recepty i dołącza je do bloku sekcji prawej (appendChild)",
    wszystkie(
        js_zawiera("skrypt.js", r"createElement\(\s*['\"]div['\"]\s*\)", regex=True),
        js_zawiera("skrypt.js", r"setAttribute\(\s*['\"]class['\"]\s*,\s*['\"]recepty['\"]|className\s*=\s*['\"]recepty['\"]|classList\.add\(\s*['\"]recepty['\"]|class=['\"]recepty['\"]", regex=True),
        js_zawiera("skrypt.js", r"getElementById\(\s*['\"]prawa2['\"]\s*\)|querySelector\([^)]*prawa2", regex=True),
        js_zawiera("skrypt.js", r"appendChild\(|innerHTML\s*\+=|insertAdjacentHTML", regex=True),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt tworzy w bloku element <p> lub <h4>",
    ktorykolwiek(
        js_zawiera("skrypt.js", r"createElement\(\s*['\"](p|h4)['\"]\s*\)", regex=True),
        js_zawiera("skrypt.js", r"<(p|h4)>", regex=True),
    ),
)
kryterium(
    "R.5.7",
    "Skrypt tworzy listę <ol> z elementami <li> tylko dla niepustych pól lek1, lek2, lek3",
    wszystkie(
        ktorykolwiek(
            js_zawiera("skrypt.js", r"createElement\(\s*['\"]ol['\"]\s*\)", regex=True),
            js_zawiera("skrypt.js", r"<ol>", regex=True),
        ),
        ktorykolwiek(
            js_zawiera("skrypt.js", r"createElement\(\s*['\"]li['\"]\s*\)", regex=True),
            js_zawiera("skrypt.js", r"<li>", regex=True),
        ),
        js_zawiera("skrypt.js", r"lek2", bez_wielkosci=True),
        js_zawiera("skrypt.js", r"lek3", bez_wielkosci=True),
        js_zawiera("skrypt.js", r"(if\s*\(|!=\s*['\"]{2}|!==\s*['\"]{2}|\.length|\?)", regex=True),
    ),
)
kryterium(
    "R.5.8",
    "Na stronie tyle bloków, ile elementów w tablicy recepty (pętla), każdy z klasą recepty",
    wszystkie(
        js_zawiera("skrypt.js", r"(for|forEach|map)\b", regex=True),
        js_zawiera("skrypt.js", r"recepty['\"]\)?|\.recepty\b|class=['\"]recepty", regex=True),
        html_zdarzenie(S, selektor="body", zdarzenie="onload", plik_js="skrypt.js"),
    ),
)
kryterium(
    "R.5.9",
    "Każdy blok zawiera paragraf z datą, listę n-elementową i nagłówek h4 'Kod: '",
    wszystkie(
        js_zawiera("skrypt.js", r"Data wystawienia", bez_wielkosci=True),
        js_zawiera("skrypt.js", r"\.data\b|\[\s*['\"]data['\"]\s*\]", regex=True),
        js_zawiera("skrypt.js", r"Kod:", bez_wielkosci=True),
        js_zawiera("skrypt.js", r"\.kod\b|\[\s*['\"]kod['\"]\s*\]", regex=True),
        js_zawiera("skrypt.js", r"createElement\(\s*['\"]h4['\"]\s*\)|<h4>", regex=True),
    ),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
