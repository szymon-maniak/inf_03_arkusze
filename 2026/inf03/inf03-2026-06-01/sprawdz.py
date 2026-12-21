import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-06-01", baza="islandia", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy islandia udokumentowany w pliku import.jpg (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: idObiekt, plik, nazwa dla Islandii (9 rekordów o id 46-54)",
    wszystkie(
        zapytanie(
            1,
            wierszy=9,
            kolumn=3,
            warunek_wierszy=lambda w: (
                sorted(int(r[0]) for r in w) == list(range(46, 55)),
                f"oczekiwano idObiekt 46-54, otrzymano {sorted(r[0] for r in w)}",
            ),
        ),
        zapytanie_jak_wzor(
            1,
            "SELECT idObiekt, plik, nazwa FROM obiekty WHERE panstwo = 'Islandia'",
            # zmienione państwa - sprawdza warunek na polu panstwo, a nie na numerach id
            przed="UPDATE obiekty SET panstwo = 'Islandia' WHERE idObiekt = 42;"
                  "UPDATE obiekty SET panstwo = 'Polska' WHERE idObiekt = 54",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: plik, nazwa, nazwaCechy, wartoscCechy, opis, rodzaj dla obiektu 46 (1 rekord - Strokkur)",
    wszystkie(
        zapytanie(2, wierszy=1, kolumn=6, warunek_wierszy=lambda w: (w[0][1] == "Strokkur", f"nazwa to {w[0][1]!r}")),
        zapytanie_jak_wzor(
            2,
            "SELECT plik, nazwa, nazwaCechy, wartoscCechy, opis, rodzaj FROM obiekty "
            "JOIN rodzaje ON obiekty.idRodzaj = rodzaje.idRodzaj WHERE idObiekt = 46",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwy obiektów z Islandii o idRodzaj = 10 (Skogafoss, Seljalandsfoss, Godafoss, Dettifoss)",
    zapytanie(
        3,
        wierszy=4,
        kolumn=1,
        wszystkie_wiersze=[("Skogafoss",), ("Seljalandsfoss",), ("Godafoss",), ("Dettifoss",)],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: rodzaj i liczba obiektów (alias 'Liczba obiektów'), 8 rekordów",
    zapytanie(
        4,
        wierszy=8,
        kolumn=2,
        nazwy_kolumn={1: "Liczba obiektów"},
        wszystkie_wiersze=[
            ("gorące źródło", 1), ("jaskinia", 2), ("jezioro", 1), ("park narodowy", 1),
            ("siedlisko zwierząt", 2), ("szczyt", 4), ("wodospad", 12), ("wulkan", 2),
        ],
        kolejnosc=False,
    ),
)

# Strony
s_isl = pobierz_php("islandia.php")
_linki_obiekty = s_isl.soup.select("a[href^='obiekty.php?']")


def _parametr_get(link):
    """Nazwa i wartość jedynego parametru GET z odnośnika do obiekty.php (nazwa nie jest narzucona)."""
    parametry = urllib.parse.parse_qsl(urllib.parse.urlparse(link["href"]).query)
    return parametry[0] if len(parametry) == 1 else (None, None)


_nazwa_parametru = (_parametr_get(_linki_obiekty[0])[0] if _linki_obiekty else None) or "id"
s_obi = pobierz_php("obiekty.php", get={_nazwa_parametru: 46})
s_obi2 = pobierz_php("obiekty.php", get={_nazwa_parametru: 51})
b_header = blok(s_isl, selektor="header")
b_aside = blok(s_isl, selektor="aside")
b_main = blok(s_isl, selektor="main")
b_section = blok(s_isl, selektor="main section")
b_footer = blok(s_isl, selektor="footer")
b_main_o = blok(s_obi, selektor="main")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "Deklaracja HTML5 <!DOCTYPE HTML> i lang='pl' (islandia.php lub obiekty.php)",
    ktorykolwiek(
        html5(s_isl, wymagaj_charset=False, wymagaj_head_body=False),
        html5(s_obi, wymagaj_charset=False, wymagaj_head_body=False),
    ),
)
kryterium(
    "R.2.2",
    "W head kodowanie znaków i tytuł 'Islandia'",
    ktorykolwiek(
        wszystkie(html5(s_isl, wymagaj_lang=False, wymagaj_charset=True), html_tytul(s_isl, "Islandia")),
        wszystkie(html5(s_obi, wymagaj_lang=False, wymagaj_charset=True), html_tytul(s_obi, "Islandia")),
    ),
)
kryterium(
    "R.2.3",
    "Semantyczny podział: header, aside, main -> section, footer",
    wszystkie(
        html_semantyczne(s_isl, ["header", "aside", "main", "section", "footer"]),
        html_element(s_isl, "main section"),
    ),
)
kryterium(
    "R.2.4",
    "h1 'Zwiedzaj Islandię' w nagłówku, h3 'Do zwiedzania' w bocznym, h2 'Galeria'/'Opis miejsca' w głównym, p w stopce",
    wszystkie(
        html_tekst(b_header, "h1", "Zwiedzaj Islandię"),
        html_tekst(b_aside, "h3", "Do zwiedzania"),
        html_tekst(b_main, "h2", "Galeria"),
        html_tekst(b_main_o, "h2", "Opis miejsca"),
        html_podpis(b_footer, "p", "Autor:"),
    ),
)
kryterium(
    "R.2.5",
    "W bloku bocznym jedna lista <ul> z elementami 'Wodospady:' i 'Siedliska zwierząt:'",
    wszystkie(
        html_element(b_aside, "ul", dokladnie=1),
        html_element(b_aside, "ul > li", dokladnie=2),
        html_tekst(b_aside, "ul > li", ["Wodospady:", "Siedliska zwierząt:"]),
    ),
)
kryterium(
    "R.2.6",
    "Element listy zawiera zagnieżdżoną listę numerowaną <ol>",
    html_element(b_aside, "ul > li > ol"),
)
kryterium(
    "R.2.7",
    "W bloku głównym/sekcji obraz z tekstem alternatywnym",
    ktorykolwiek(
        html_atrybut(b_main, "img", "alt"),
        html_atrybut(b_section, "img", "alt"),
    ),
)
kryterium(
    "R.2.8",
    "Na obiekty.php w bloku głównym h2, h3 i przynajmniej jeden p",
    wszystkie(
        html_element(b_main_o, "h2"),
        html_element(b_main_o, "h3"),
        html_element(b_main_o, "p"),
    ),
)
kryterium(
    "R.2.9",
    "Stopka zawiera linię poziomą (<hr> lub obramowanie CSS)",
    ktorykolwiek(
        html_element(b_footer, "hr"),
        css_dla("styl.css", b_footer, "border-top", None),
        css_dla("styl.css", b_footer, "border", None),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 4 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    wszystkie(
        html_arkusz_css(s_isl, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(s_obi, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)
kryterium(
    "R.3.3",
    "Odnośnik z bloku nagłówkowego prowadzi do islandia.php",
    ktorykolwiek(
        html_link(b_header, href="islandia.php"),
        html_link(blok(s_obi, selektor="header"), href="islandia.php"),
    ),
)
kryterium(
    "R.3.4",
    "Na islandia.php odnośnik do obiekty.php z jednym parametrem GET",
    (
        any(_parametr_get(a)[0] for a in _linki_obiekty),
        "brak odnośnika do obiekty.php?param lub więcej niż jeden parametr",
    ),
)
kryterium(
    "R.3.5",
    "Przynajmniej jeden obraz z islandia.php ma klasę miniatury i atrybut title",
    html_znacznik(s_isl, "img.miniatury", {"title": None}),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "*: font-family 'Comic Sans MS', sans-serif",
    css("styl.css", "*", "font-family", "Comic Sans MS, sans-serif"),
)
kryterium(
    "R.4.2",
    "Kolor tła PaleTurquoise: blok nagłówkowy i boczny",
    wszystkie(
        css_dla("styl.css", b_header, "background-color", "PaleTurquoise"),
        css_dla("styl.css", b_aside, "background-color", "PaleTurquoise"),
    ),
)
kryterium(
    "R.4.3",
    "Szerokość: nagłówkowy i główny 70%, boczny 25%; wysokość: nagłówkowy 100px, boczny 700px, sekcja 400px",
    wszystkie(
        css_dla("styl.css", b_header, "width", "70%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_main, "width", "70%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_aside, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_header, "height", "100px"),
        css_dla("styl.css", b_aside, "height", "700px"),
        css_dla("styl.css", b_section, "height", "400px"),
    ),
)
kryterium(
    "R.4.4",
    "Padding: nagłówkowy 2%, stopka jedynie padding-top 10px; margin sekcji: górny i dolny 10px, pozostałe 50px",
    wszystkie(
        css_dla("styl.css", b_header, "padding", "2%"),
        css_jedynie("styl.css", b_footer, "padding", {"top": "10px"}),
        css_jedynie("styl.css", b_section, "margin", {"top": "10px", "right": "50px", "bottom": "10px", "left": "50px"}),
    ),
)
kryterium(
    "R.4.5",
    "text-align center: blok nagłówkowy i główny",
    wszystkie(
        css_dla("styl.css", b_header, "text-align", "center"),
        css_dla("styl.css", b_main, "text-align", "center"),
    ),
)
kryterium(
    "R.4.6",
    "Sekcja: obramowanie 1px dashed DimGray, overflow auto",
    wszystkie(
        css_dla("styl.css", b_section, "border", "1px dashed DimGray"),
        ktorykolwiek(
            css_dla("styl.css", b_section, "overflow", "auto"),
            css_dla("styl.css", b_section, "overflow-y", "auto"),
        ),
    ),
)
kryterium(
    "R.4.7",
    "border-radius 20px: blok nagłówkowy i boczny",
    wszystkie(
        css_dla("styl.css", b_header, "border-radius", "20px"),
        css_dla("styl.css", b_aside, "border-radius", "20px"),
    ),
)
kryterium("R.4.8", "Blok boczny: line-height 2", css_dla("styl.css", b_aside, "line-height", "2"))
kryterium(
    "R.4.9",
    ".miniatury: height 200px, padding 10px, opacity 0.8, transition 1s",
    wszystkie(
        css("styl.css", ".miniatury", "height", "200px"),
        css("styl.css", ".miniatury", "padding", "10px"),
        css("styl.css", ".miniatury", "opacity", "0.8"),
        ktorykolwiek(
            css("styl.css", ".miniatury", "transition", ["1s", "all 1s", "opacity 1s", "1s all", "1s opacity"]),
            css("styl.css", ".miniatury", "transition-duration", "1s"),
        ),
    ),
)
kryterium("R.4.10", ".miniatury:hover: opacity 1", css("styl.css", ".miniatury:hover", "opacity", "1"))

# R.5 Skrypty PHP
kryterium(
    "R.5.1",
    "Połączenie z bazą islandia (localhost, root) i zamknięcie połączenia",
    ktorykolwiek(
        php_polaczenie("islandia.php", "islandia", wymagaj_zamkniecia=True),
        php_polaczenie("obiekty.php", "islandia", wymagaj_zamkniecia=True),
    ),
)
kryterium("R.5.2", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna("islandia.php"))
kryterium(
    "R.5.3",
    "Zapytania w skryptach: idRodzaj = 10, idRodzaj = 14, zapytanie 1 (islandia.php), zapytanie 2 z $_GET (obiekty.php)",
    wszystkie(
        php_ok(s_isl),
        php_ok(s_obi),
        kod_php("islandia.php", r"idRodzaj\s*=\s*10"),
        kod_php("islandia.php", r"idRodzaj\s*=\s*14"),
        kod_php("islandia.php", r"SELECT\s+idObiekt\s*,\s*plik\s*,\s*nazwa\s+FROM\s+`?obiekty`?"),
        kod_php("obiekty.php", r"\$_GET"),
        kod_php("obiekty.php", r"JOIN\s+`?rodzaje`?"),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt 1 lub skrypt 2 wyświetla wszystkie zwrócone nazwy jako elementy listy",
    ktorykolwiek(
        *(
            html_wartosci(
                b_aside,
                f"ul > li:nth-of-type({nr}) > ol > li",
                [r[0] for r in sql_wiersze(f"SELECT nazwa FROM obiekty WHERE idRodzaj = {rodzaj} AND panstwo = 'Islandia'")],
                kolejnosc=False,
            )
            for nr, rodzaj in ((1, 10), (2, 14))
        )
    ),
)
_obiekty_islandii = sql_wiersze("SELECT idObiekt, plik, nazwa FROM obiekty WHERE panstwo = 'Islandia'")
kryterium(
    "R.5.5",
    "Skrypt 3: dla każdego wiersza odnośnik z idObiekt jako parametr GET (9 odnośników, id 46-54)",
    wszystkie(
        html_element(b_section, "a[href^='obiekty.php?']", dokladnie=9),
        (
            sorted(_parametr_get(a)[1] or "" for a in _linki_obiekty) == sorted(str(r[0]) for r in _obiekty_islandii),
            "wartości parametru w odnośnikach to nie identyfikatory 46-54",
        ),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt 3: każdy odnośnik jest obrazem o źródle z pola plik, alt i title z pola nazwa",
    wszystkie(
        html_element(b_section, "a img", dokladnie=9),
        *(
            html_znacznik(b_section, f"a[href$='={id_obiektu}'] img", {"src": plik, "alt": nazwa, "title": nazwa})
            for id_obiektu, plik, nazwa in _obiekty_islandii
        ),
    ),
)


def _dane_obiektu(podstrona, id_obiektu):
    """Sprawdza, czy skrypt 4 wyświetla obraz i dane obiektu o podanym id."""
    dane = sql_wiersze(
        "SELECT plik, nazwa, rodzaj, nazwaCechy, wartoscCechy, opis FROM obiekty "
        f"JOIN rodzaje ON obiekty.idRodzaj = rodzaje.idRodzaj WHERE idObiekt = {id_obiektu}"
    )
    if not dane:
        return False, f"w bazie brak obiektu o id {id_obiektu}"
    plik, nazwa, rodzaj, cecha, wartosc, opis = dane[0]
    sekcja = blok(podstrona, selektor="main section")
    return wszystkie(
        html_znacznik(sekcja, "img", {"src": plik, "alt": nazwa}),
        html_tekst(sekcja, "h2", nazwa),
        html_tekst(sekcja, "h3", rodzaj),
        html_tekst(sekcja, "p", [f"{cecha}: {wartosc}", opis]),
    )


kryterium(
    "R.5.7",
    "Skrypt 4: obraz, nazwa (h2), rodzaj (h3), '<cecha>: <wartość>' i opis (p) obiektu o przesłanym id (sprawdzone dla 46 i 51)",
    wszystkie(_dane_obiektu(s_obi, 46), php_ok(s_obi2), _dane_obiektu(s_obi2, 51)),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
