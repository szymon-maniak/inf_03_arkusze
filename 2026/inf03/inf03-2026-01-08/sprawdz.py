import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-01-08", baza="korona", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy korona udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: 28 szczytów (id, nazwa) malejąco wg wysokości (1 Rysy, 9 Babia Góra, 26 Śnieżka)",
    zapytanie(
        1,
        wierszy=28,
        kolumn=2,
        warunek_wierszy=lambda w: (
            [(int(r[0]), normalizuj_tekst(r[1])) for r in w[:3]]
            == [(1, "rysy"), (9, "babia gora"), (26, "sniezka")],
            f"pierwsze 3 rekordy to {w[:3]}, oczekiwano (1, Rysy), (9, Babia Góra), (26, Śnieżka)",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: pierwsze 10 rekordów (plik, nazwa), ostatni to (gora.jpg, Czupel)",
    zapytanie(
        2,
        wierszy=10,
        kolumn=2,
        warunek_wierszy=lambda w: (
            (normalizuj_tekst(w[-1][0]), normalizuj_tekst(w[-1][1])) == ("gora.jpg", "czupel"),
            f"ostatni rekord to {w[-1]}, oczekiwano ('gora.jpg', 'Czupel')",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: plik, nazwa, wysokosc, pasmo, opis dla id = 1 (Rysy)",
    zapytanie(
        3,
        wierszy=1,
        kolumn=5,
        warunek_wierszy=lambda w: (
            normalizuj_tekst(w[0][1]) == "rysy",
            f"zwrócono {w[0][1]!r}, oczekiwano 'Rysy'",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: 7 szczytów z pasm zaczynających się od 'Beskid'",
    zapytanie(
        4,
        wierszy=7,
        kolumn=3,
        warunek_wierszy=lambda w: (
            all(normalizuj_tekst(r[2]).startswith("beskid") for r in w),
            f"nie wszystkie pasma zaczynają się od 'Beskid': {[r[2] for r in w]}",
        ),
    ),
)

strona = pobierz_php("index.php")
strona_rysy = pobierz_php("szczyty.php", get={"id": "1"})
strona_babia = pobierz_php("szczyty.php", get={"id": "9"})

b_nagl1 = blok(strona, selektor="header", indeks=0)
b_nagl2 = blok(strona, selektor="header", indeks=1)
b_main = blok(strona, selektor="main")
b_section = blok(strona, selektor="section")
b_stopka1 = blok(strona, selektor="footer", indeks=0)
b_stopka2 = blok(strona, selektor="footer", indeks=1)

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "Grafika logo.png ma wysokość dokładnie 100 px (kadrowanie prawego szczytu sprawdzić wizualnie)",
    obraz("logo.png", wysokosc=100, format="PNG"),
)
kryterium("R.2.2", "Grafika logo.png ma przezroczyste tło", obraz("logo.png", przezroczyste=True, format="PNG"))
kryterium(
    "R.2.3",
    "index.php lub szczyty.php: DOCTYPE HTML5, lang='pl', charset i tytuł 'Korona gór polskich'",
    ktorykolwiek(
        wszystkie(html5(strona), html_tytul(strona, "Korona gór polskich")),
        wszystkie(html5(strona_rysy), html_tytul(strona_rysy, "Korona gór polskich")),
    ),
)
kryterium(
    "R.2.4",
    "Podział strony: 2x header, main, section, 2x footer",
    wszystkie(
        html_element(strona, "header", min_ile=2),
        html_semantyczne(strona, ["header", "main", "section", "footer"]),
        html_element(strona, "footer", min_ile=2),
    ),
)
kryterium(
    "R.2.5",
    "h1 'Korona Gór Polskich' w header2, h3 'Kontakt' i h3 z numerem zdającego w stopkach",
    wszystkie(
        html_tekst(b_nagl2, "h1", "Korona Gór Polskich"),
        html_tekst(b_stopka1, "h3", "Kontakt"),
        html_podpis(b_stopka2, "h3", "Wykonane przez:"),
    ),
)
kryterium(
    "R.2.6",
    "W header1 grafika logo.png z tekstem alternatywnym 'Logo'",
    wszystkie(
        html_atrybut(b_nagl1, "img", "src", "logo.png"),
        html_atrybut(b_nagl1, "img[src='logo.png']", "alt", "Logo", tolerancyjnie=True),
    ),
)
kryterium(
    "R.2.7",
    "W stopce 1 jedna lista punktowana <ul> z 2 elementami <li>",
    wszystkie(html_element(b_stopka1, "ul", dokladnie=1), html_element(b_stopka1, "ul li", dokladnie=2)),
)
kryterium("R.2.8", "W stopce 2 znak copyright ©", html_tekst(b_stopka2, None, "©"))
kryterium("R.2.9", "Na index.php znajduje się przynajmniej jeden znacznik <span>", html_element(strona, "span"))
kryterium(
    "R.2.10",
    "Przynajmniej jedna grafika w section ma klasę 'miniatury'",
    html_element(b_section, "img.miniatury"),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 4 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    ktorykolwiek(
        html_arkusz_css(strona, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(strona_rysy, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)
kryterium(
    "R.3.3",
    "Odnośnik pocztowy 'Napisz do nas' z href='mailto:korona@gory.pl'",
    html_link(strona, href="mailto:korona@gory.pl", tekst="Napisz do nas"),
)
kryterium(
    "R.3.4",
    "Przynajmniej jeden odnośnik ze strony głównej otwiera szczyty.php",
    html_atrybut(strona, "a", "href", "szczyty.php", zawiera=True),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "*: font-family Lato, sans-serif; text-align center; color #333",
    wszystkie(
        css("styl.css", "*", "font-family", "Lato, sans-serif"),
        css("styl.css", "*", "text-align", "center"),
        css("styl.css", "*", "color", "#333"),
    ),
)
kryterium("R.4.2", "main: background-color #E0F2F1", css_dla("styl.css", b_main, "background-color", "#E0F2F1"))
kryterium(
    "R.4.3",
    "Wysokość: header i footer 100px, section 90px",
    wszystkie(
        css_dla("styl.css", b_nagl1, "height", "100px"),
        css_dla("styl.css", b_nagl2, "height", "100px"),
        css_dla("styl.css", b_stopka1, "height", "100px"),
        css_dla("styl.css", b_stopka2, "height", "100px"),
        css_dla("styl.css", b_section, "height", "90px"),
    ),
)
kryterium("R.4.4", ".miniatury: height 90px", css("styl.css", ".miniatury", "height", "90px"))
kryterium(
    "R.4.5",
    "Szerokość: header1 i stopka1 30%, header2 i stopka2 70%",
    wszystkie(
        css_dla("styl.css", b_nagl1, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_stopka1, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_nagl2, "width", "70%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_stopka2, "width", "70%", akceptuj_flex_grid=True),
    ),
)
kryterium("R.4.6", "section: overflow hidden", css_dla("styl.css", b_section, "overflow", "hidden"))
kryterium(
    "R.4.7",
    "main: padding 100px; selektor span: padding-left 30px",
    wszystkie(
        css_dla("styl.css", b_main, "padding", "100px"),
        css("styl.css", "span", "padding-left", "30px"),
    ),
)
kryterium("R.4.8", "Selektor li: text-align left", css("styl.css", "li", "text-align", "left"))


def _sprawdz_r49():
    pary = [
        (2, 11, "200%"),
        (3, 15, "150%"),
        (4, 17, "120%"),
        (5, 21, "170%"),
        (7, 27, "130%"),
        (9, 25, "160%"),
    ]
    ile = 0
    for a, b, rozmiar in pary:
        ok_a = css("styl.css", (f"span:nth-child({a})", f"main span:nth-child({a})"), "font-size", rozmiar)[0]
        ok_b = css("styl.css", (f"span:nth-child({b})", f"main span:nth-child({b})"), "font-size", rozmiar)[0]
        if ok_a and ok_b:
            ile += 1
    if ile >= 4:
        return True, ""
    return False, f"spełniono tylko {ile}/6 par nth-child (wymagane min. 4)"


kryterium("R.4.9", "span:nth-child(...) dla co najmniej 4 z 6 par szczytów", _sprawdz_r49())


def _sprawdz_font_face():
    ok, powod = plik_istnieje("styl.css")
    if not ok:
        return False, powod
    katalog = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("rozwiazanie")
    if not katalog.is_absolute():
        katalog = Path(__file__).resolve().parent / katalog
    tresc = katalog / "styl.css"
    tekst = tresc.read_text(encoding="utf-8", errors="replace")
    bloki = re.findall(r"@font-face\s*\{([^}]+)\}", tekst, re.I | re.S)
    if not bloki:
        return False, "w styl.css brak dyrektywy @font-face"
    for b in bloki:
        if "lato" not in b.lower():
            continue
        urle = re.findall(r"url\(\s*['\"]?([^'\")\s]+)['\"]?\s*\)", b, re.I)
        if urle and any(plik_istnieje(u.lstrip("./"))[0] for u in urle):
            return True, ""
    return False, "w @font-face brak istniejących ścieżek URL do plików czcionki Lato"


kryterium("R.4.10", "@font-face dla Lato z rzeczywistymi ścieżkami URL do plików czcionki", _sprawdz_font_face())

# R.5 Skrypt połączenia z bazą
kryterium(
    "R.5.1",
    "Połączenie z bazą korona, zamknięcie połączenia oraz brak błędów PHP",
    wszystkie(
        php_ok(strona),
        php_ok(strona_rysy),
        php_ok(strona_babia),
        php_polaczenie("index.php", "korona", wymagaj_zamkniecia=True),
        php_polaczenie("szczyty.php", "korona", wymagaj_zamkniecia=True),
    ),
)
kryterium(
    "R.5.2",
    "Skrypt 1 wysyła zapytanie 1 lub skrypt 2 wysyła zapytanie 2",
    ktorykolwiek(
        kod_php("index.php", r"SELECT\b[^;]*\bFROM\s+`?szczyty`?\s+ORDER\s+BY\s+[`\w.]*wysokosc`?\s+DESC"),
        kod_php("index.php", r"SELECT\b[^;]*\bplik\b[^;]*\bFROM\s+`?szczyty`?\s+LIMIT\s+(0\s*,\s*)?10\b"),
    ),
)
kryterium(
    "R.5.3",
    "Skrypt 1 wyświetla wszystkie 28 nazw szczytów w <span> (od Rysów do Łysicy)",
    html_wartosci(b_main, "span", [r[0] for r in sql_wiersze("SELECT nazwa FROM szczyty ORDER BY wysokosc DESC")]),
)
kryterium(
    "R.5.4",
    "Linki szczyty.php?id=<wartość> działają dla co najmniej 2 szczytów (Rysy i Babia Góra)",
    wszystkie(
        html_link(b_main, href="szczyty.php?id=1", tekst="Rysy"),
        html_link(b_main, href="szczyty.php?id=9", tekst="Babia Góra"),
        html_tekst(strona_rysy, "main", "Rysy"),
        html_tekst(strona_babia, "main", "Babia Góra"),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 2 używa pętli przetwarzającej wszystkie zwrócone rekordy (10 miniatur)",
    wszystkie(
        kod_php("index.php", r"\b(while|foreach|for)\s*\("),
        html_element(b_section, "img", dokladnie=10),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt 2 wyświetla 10 obrazów z nazwami plików i alt z nazwami szczytów",
    wszystkie(
        *(
            html_znacznik(b_section, "img", {"src": plik, "alt": nazwa})
            for plik, nazwa in sql_wiersze("SELECT plik, nazwa FROM szczyty LIMIT 10")
        )
    ),
)


def _dane_szczytu(podstrona, id_szczytu):
    """Zwraca wyniki sprawdzenia (obraz i opis, nagłówki) szczytu na podstronie z danymi z bazy."""
    dane = sql_wiersze(
        "SELECT plik, nazwa, wysokosc, pasmo, opis FROM szczyty JOIN opis ON szczyty.id = szczyty_id "
        f"WHERE szczyty.id = {id_szczytu}"
    )
    if not dane:
        brak = (False, f"w bazie brak szczytu o id {id_szczytu}")
        return brak, brak
    plik, nazwa, wysokosc, pasmo, opis = dane[0]
    return (
        wszystkie(
            html_znacznik(podstrona, "main img", {"src": plik, "alt": "szczyt"}),
            html_tekst(podstrona, "main p", opis),
        ),
        wszystkie(
            html_tekst(podstrona, "main h2", nazwa),
            html_tekst(podstrona, "main h3", f"wysokość: {wysokosc} metrów n.p.m."),
            html_tekst(podstrona, "main h3", f"pasmo górskie: {pasmo}"),
        ),
    )


rysy_obraz_opis, rysy_naglowki = _dane_szczytu(strona_rysy, 1)
babia_obraz_opis, babia_naglowki = _dane_szczytu(strona_babia, 9)

kryterium(
    "R.5.7",
    "Skrypt 3 w szczyty.php wysyła zmodyfikowane zapytanie 3 dla $_GET['id']",
    wszystkie(
        kod_php("szczyty.php", r"\$_GET"),
        kod_php("szczyty.php", r"SELECT\b[^;]*\bopis\b[^;]*\bWHERE\b[^;]*[$?:]"),
        html_tekst(strona_rysy, "main", "Rysy"),
        html_tekst(strona_babia, "main", "Babia Góra"),
    ),
)
kryterium(
    "R.5.8",
    "Na szczyty.php wyświetlony obraz szczytu z alt='szczyt' oraz paragraf z jego opisem",
    wszystkie(rysy_obraz_opis, babia_obraz_opis),
)
kryterium(
    "R.5.9",
    "Na szczyty.php nazwa szczytu w <h2> oraz <h3>: 'wysokość: ... metrów n.p.m.' i 'pasmo górskie: ...'",
    wszystkie(rysy_naglowki, babia_naglowki),
)
recznie("R.5.10", "Zastosowana zmienna oraz nazwy wszystkich zmiennych znaczące (PL lub EN)")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
