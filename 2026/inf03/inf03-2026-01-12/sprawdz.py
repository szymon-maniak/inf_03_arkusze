import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-01-12", baza="studiotatuazu", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy studiotatuazu udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: czarne tatuaże droższe niż 100 zł malejąco (koliber 200, anioł 200, kwiat 130)",
    zapytanie(
        1,
        wierszy=3,
        kolumn=2,
        warunek_wierszy=lambda w: (
            sorted((normalizuj_tekst(r[0]), int(r[1])) for r in w)
            == sorted([("koliber", 200), ("aniol", 200), ("kwiat", 130)])
            and int(w[0][1]) >= int(w[1][1]) >= int(w[2][1]),
            f"niezgodne wyniki: {w}",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: liczba tatuaży wg koloru (8 kolorów)",
    zapytanie(
        2,
        wierszy=8,
        kolumn=2,
        wszystkie_wiersze=[
            ("czarny", 8), ("czerwony", 4), ("niebieski", 3), ("szary", 1),
            ("wielokolorowy", 1), ("zielony", 3), ("złoty", 1), ("żółty", 1),
        ],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: wzór i styl zielonych tatuaży (waz hanpoke, smok orientalne, kwiat orientalne)",
    zapytanie(
        3,
        wierszy=3,
        kolumn=2,
        wszystkie_wiersze=[("waz", "hanpoke"), ("smok", "orientalne"), ("kwiat", "orientalne")],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: podniesienie cen czerwonych tatuaży o 10% (165, 66, 44, 154)",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SELECT id, cena FROM tatuaze WHERE kolor = 'czerwony' ORDER BY id",
            warunek_wierszy=lambda w: (
                [(int(r[0]), round(float(r[1]))) for r in w] == [(6, 165), (9, 66), (11, 44), (15, 154)],
                f"ceny po aktualizacji: {w}, oczekiwano (6, 165), (9, 66), (11, 44), (15, 154)",
            ),
        ),
    ),
)

b_nagl1 = blok("index.html", selektor="header", indeks=0)
b_nagl2 = blok("index.html", selektor="header", indeks=1)
b_section = blok("index.html", selektor="section")
b_aside = blok("index.html", selektor="aside")
b_footer = blok("index.html", selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "Grafika logo.png ma wysokość dokładnie 300 px (kadrowanie do krawędzi ptaka sprawdzić wizualnie)",
    obraz("logo.png", wysokosc=300, format="PNG"),
)
recznie("R.2.2", "Na logo.png w prawym dolnym rogu litery 'S' i 'T' (T niżej niż S); zrzut czcionka.jpg")
kryterium(
    "R.2.3",
    "index.html: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    wszystkie(plik_istnieje("index.html"), html5("index.html", wymagaj_charset=False, wymagaj_head_body=False)),
)
kryterium(
    "R.2.4",
    "W head kodowanie polskich znaków i tytuł 'Tatuaże'",
    wszystkie(
        html5("index.html", wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
        html_tytul("index.html", "Tatuaże"),
    ),
)
kryterium(
    "R.2.5",
    "Podział strony: 2x header, section, aside, footer",
    wszystkie(
        html_element("index.html", "header", min_ile=2),
        html_semantyczne("index.html", ["header", "section", "aside", "footer"]),
    ),
)
kryterium(
    "R.2.6",
    "h1 'Studio Tatuażu', h2 'Galeria', h3 'Dodaj wzór' oraz <p> z numerem zdającego w stopce",
    wszystkie(
        html_tekst(b_nagl2, "h1", "Studio Tatuażu"),
        html_tekst(b_section, "h2", "Galeria"),
        html_tekst(b_aside, "h3", "Dodaj wzór"),
        html_podpis(b_footer, "p", "Autor strony:"),
    ),
)
kryterium(
    "R.2.7",
    "logo.png ('salon') w header1 oraz smok.png i koliber.png w section z odpowiednim alt",
    wszystkie(
        html_atrybut(b_nagl1, "img[src='logo.png']", "alt", "salon", tolerancyjnie=True),
        html_atrybut(b_section, "img[src='smok.png']", "alt", ("smok.png", "smok"), tolerancyjnie=True),
        html_atrybut(b_section, "img[src='koliber.png']", "alt", ("koliber.png", "koliber"), tolerancyjnie=True),
    ),
)
kryterium(
    "R.2.8",
    "Przynajmniej jedna etykieta <label> powiązana z kontrolką",
    ktorykolwiek(html_atrybut("index.html", "label", "for"), html_element("index.html", "label input, label select")),
)
kryterium(
    "R.2.9",
    "W aside 2 pola edycyjne, <select> oraz przycisk 'Dodaj Wzór'",
    wszystkie(
        html_element(b_aside, "input:not([type='button']):not([type='submit'])", min_ile=2),
        html_element(b_aside, "select"),
        ktorykolwiek(
            html_tekst(b_aside, "button", "Dodaj Wzór"),
            html_atrybut(b_aside, "input[type='button'], input[type='submit']", "value", "Dodaj Wzór", tolerancyjnie=True),
        ),
    ),
)
kryterium(
    "R.2.10",
    "Lista rozwijana <select> zawiera opcje: Czarny, Czerwony, Zielony, Niebieski",
    wszystkie(
        html_element(b_aside, "select option", min_ile=4),
        html_tekst(b_aside, "select option", ["Czarny", "Czerwony", "Zielony", "Niebieski"]),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css("index.html", "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "Dla przycisku zdefiniowane zdarzenie kliknięcia uruchamiające skrypt",
    wszystkie(
        html_zdarzenie("index.html", "button, input[type='button'], input[type='submit']", "onclick"),
        js_funkcja("index.html"),
    ),
)
kryterium(
    "R.3.4",
    "Pole input[type='file'] z accept='image/png' (lub '.png') oraz pole input[type='number']",
    wszystkie(
        html_atrybut(b_aside, "input[type='file']", "accept", ("image/png", ".png")),
        html_element(b_aside, "input[type='number']"),
    ),
)
kryterium(
    "R.3.5",
    "Obrazy w bloku sekcji mają przypisaną klasę 'miniatury'",
    wszystkie(
        html_element(b_section, "img.miniatury", min_ile=2),
        html_atrybut(b_section, "img[src='smok.png']", "class", "miniatury", zawiera=True),
        html_atrybut(b_section, "img[src='koliber.png']", "class", "miniatury", zawiera=True),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "body: font-family 'Dancing Script', serif; font-size 120%; text-align center",
    wszystkie(
        css("styl.css", "body", "font-family", "Dancing Script, serif"),
        css("styl.css", "body", "font-size", "120%"),
        css("styl.css", "body", "text-align", "center"),
    ),
)
kryterium(
    "R.4.2",
    "Tło RosyBrown dla obu header i aside",
    wszystkie(
        css_dla("styl.css", b_nagl1, "background-color", "RosyBrown"),
        css_dla("styl.css", b_nagl2, "background-color", "RosyBrown"),
        css_dla("styl.css", b_aside, "background-color", "RosyBrown"),
    ),
)
kryterium(
    "R.4.3",
    "Szerokość: header1 i aside 30%, header2 i section 70%",
    wszystkie(
        css_dla("styl.css", b_nagl1, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_aside, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_nagl2, "width", "70%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_section, "width", "70%", akceptuj_flex_grid=True),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość: header2 100px, aside 350px, section 550px",
    wszystkie(
        css_dla("styl.css", b_nagl2, "height", "100px"),
        css_dla("styl.css", b_aside, "height", "350px"),
        css_dla("styl.css", b_section, "height", "550px"),
    ),
)
kryterium("R.4.5", "aside: text-align left", css_dla("styl.css", b_aside, "text-align", "left"))
kryterium(
    "R.4.6",
    "section: paski przewijania scroll",
    ktorykolwiek(
        css_dla("styl.css", b_section, "overflow", "scroll"),
        css_dla("styl.css", b_section, "overflow-y", "scroll"),
    ),
)
kryterium("R.4.7", "label: line-height 50px", css("styl.css", "label", "line-height", "50px"))
kryterium("R.4.8", ".miniatury: width 150px", css("styl.css", ".miniatury", "width", "150px"))
kryterium(
    "R.4.9",
    ".miniatury:hover: tło Bisque, width 200px, animacja transition: width 1s",
    wszystkie(
        css("styl.css", ".miniatury:hover", "background-color", "Bisque"),
        css("styl.css", ".miniatury:hover", "width", "200px"),
        ktorykolwiek(
            css("styl.css", ".miniatury", "transition", "width 1s"),
            css("styl.css", ".miniatury:hover", "transition", "width 1s"),
        ),
    ),
)


def _sprawdz_font_face():
    ok, powod = plik_istnieje("styl.css")
    if not ok:
        return False, powod
    katalog = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("rozwiazanie")
    if not katalog.is_absolute():
        katalog = Path(__file__).resolve().parent / katalog
    tekst = (katalog / "styl.css").read_text(encoding="utf-8", errors="replace")
    bloki = re.findall(r"@font-face\s*\{([^}]+)\}", tekst, re.I | re.S)
    if not bloki:
        return False, "w styl.css brak dyrektywy @font-face"
    for b in bloki:
        if "dancing script" not in b.lower():
            continue
        urle = re.findall(r"url\(\s*['\"]?([^'\")\s]+)['\"]?\s*\)", b, re.I)
        if len(urle) >= 2 and all(plik_istnieje(u.lstrip("./"))[0] for u in urle):
            return True, ""
        if urle and any(plik_istnieje(u.lstrip("./"))[0] for u in urle):
            return False, "nie wszystkie ścieżki URL w @font-face wskazują na istniejące pliki"
    return False, "w @font-face brak istniejących ścieżek URL dla Dancing Script"


kryterium("R.4.10", "@font-face dla Dancing Script z rzeczywistymi ścieżkami URL w obu przypadkach", _sprawdz_font_face())

# R.5 Skrypt JavaScript
kryterium(
    "R.5.1",
    "Skrypt JS podpięty do index.html i zawiera instrukcje JavaScript",
    wszystkie(html_skrypt("index.html"), js_istnieje("index.html")),
)
kryterium(
    "R.5.2",
    "Skrypt pobiera dane z kontrolek (getElementById / querySelector + .value)",
    wszystkie(
        js_zawiera("index.html", r"(getElementById|querySelector)", regex=True),
        js_zawiera("index.html", ".value"),
    ),
)
kryterium(
    "R.5.3",
    "Nazwa pliku ustalana poprzez usunięcie ścieżki dostępu",
    js_zawiera("index.html", r"(lastIndexOf|split|replace|files\[0\]\.name)", regex=True),
)
recznie("R.5.4", "Komunikat: 'Wzór: <nazwaPliku>, kolor <kolor> w cenie <cena> zł'")

# Dodanie wzoru w przeglądarce: plik rozeta.png, kolor Zielony, cena 70 (jak na ilustracji 5)
strona_po_dodaniu = uruchom_js(
    "index.html",
    [
        ("js", "const pliki = new DataTransfer(); pliki.items.add(new File([''], 'rozeta.png', {type: 'image/png'}));"
               " document.querySelector('aside input[type=file]').files = pliki.files;"),
        ("wybierz", "aside select", "Zielony"),
        ("wpisz", "aside input[type=number]", 70),
        ("klik", "aside button, aside input[type=button], aside input[type=submit]"),
    ],
)


def _nowy_obraz():
    """Obraz dodany skryptem ma mieć src i alt z nazwą wybranego pliku (ze ścieżką lub bez)."""
    if strona_po_dodaniu.blad:
        return False, strona_po_dodaniu.blad
    ile_przed = len(blok("index.html", selektor="body").tag.find_all("img"))
    if len(strona_po_dodaniu.soup.find_all("img")) > ile_przed:
        nazwa = re.compile(r"(^|[\\/])rozeta\.png$", re.I)
        return html_znacznik(strona_po_dodaniu, "img", {"src": nazwa, "alt": nazwa})
    # Obraz nie trafił na stronę (to ocenia R.5.6) - wtedy sprawdzany jest sam kod
    return wszystkie(
        js_zawiera("index.html", r"createElement\s*\(\s*['\"]img['\"]\s*\)|new\s+Image\s*\(|<img", regex=True),
        js_zawiera("index.html", r"\.src\s*=|setAttribute\s*\(\s*['\"]src['\"]|<img[^>]*\ssrc=", regex=True),
        js_zawiera("index.html", r"\.alt\s*=|setAttribute\s*\(\s*['\"]alt['\"]|<img[^>]*\salt=", regex=True),
    )


kryterium("R.5.5", "Skrypt tworzy element img z src i alt takimi jak nazwa pliku", _nowy_obraz())
recznie("R.5.6", "Utworzony element img jest wyświetlany w bloku sekcji (Galeria)")
recznie("R.5.7", "Utworzony element img ma przypisaną klasę 'miniatury' (sprawdzić w inspektorze)")
recznie("R.5.8", "Zastosowana zmienna/funkcja oraz znaczące nazewnictwo (PL lub EN)")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
