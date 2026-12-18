import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-01-06", baza="choroby")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy choroby udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: 7 nazw chorób zakaźnych posortowanych rosnąco",
    zapytanie(
        1,
        wierszy=7,
        kolumn=1,
        wszystkie_wiersze=[
            ("angina",), ("COVID-19",), ("grypa",), ("odra",),
            ("ospa",), ("różyczka",), ("świnka",),
        ],
        kolejnosc=True,
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: identyfikatory i nazwy wszystkich 16 chorób (id 1..16)",
    zapytanie(
        2,
        wierszy=16,
        kolumn=2,
        warunek_wierszy=lambda w: (
            sorted(int(r[0]) for r in w) == list(range(1, 17)),
            f"niezgodne id chorób: {sorted(int(r[0]) for r in w)}",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: 6 objawów dla choroby o id = 5",
    zapytanie(
        3,
        wierszy=6,
        kolumn=1,
        wszystkie_wiersze=[
            ("ból głowy",), ("gorączka",), ("mdłości",),
            ("rozwolnienie",), ("wymioty",), ("drgawki",),
        ],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: 7 chorób zakaźnych z liczbą ich objawów",
    zapytanie(
        4,
        wierszy=7,
        kolumn=2,
        wszystkie_wiersze=[
            ("angina", 9), ("COVID-19", 11), ("grypa", 8),
            ("odra", 4), ("ospa", 6), ("różyczka", 7), ("świnka", 6),
        ],
        kolejnosc=False,
    ),
)

strona_get = pobierz_php("zdrowie.php")
strona_post = wyslij_formularz("zdrowie.php", "5")

b_header = blok(strona_get, selektor="header")
b_nav = blok(strona_get, selektor="nav")
b_lewa = blok(strona_get, selektor="main > section", indeks=0)
b_prawa = blok(strona_get, selektor="main > section", indeks=1)
b_footer = blok(strona_get, selektor="footer")
b_objawy_post = blok(strona_post, zawiera_selektor="span")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "Grafika zdrowia.png ma wysokość dokładnie 100 px i przezroczyste tło (napis ZDROWIA sprawdzić wizualnie)",
    obraz("zdrowia.png", wysokosc=100, przezroczyste=True, format="PNG"),
)
kryterium(
    "R.2.2",
    "zdrowie.php: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    wszystkie(plik_istnieje("zdrowie.php"), html5(strona_get, wymagaj_charset=False, wymagaj_head_body=False)),
)
kryterium(
    "R.2.3",
    "W head kodowanie polskich znaków i tytuł 'Wykaz chorób'",
    wszystkie(
        html5(strona_get, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
        html_tytul(strona_get, "Wykaz chorób"),
    ),
)
kryterium(
    "R.2.4",
    "Podział strony: header, nav, main -> 2x section, footer",
    wszystkie(
        html_semantyczne(strona_get, ["header", "nav", "main", "section", "footer"]),
        html_element(strona_get, "main section", min_ile=2),
    ),
)
kryterium(
    "R.2.5",
    "h1 'Informacja o chorobach w Polsce', h2 'Choroby zakaźne' i 'Objawy chorób', <p> w stopce",
    wszystkie(
        html_tekst(b_header, "h1", "Informacja o chorobach w Polsce"),
        html_tekst(b_lewa, "h2", "Choroby zakaźne"),
        html_tekst(b_prawa, "h2", "Objawy chorób"),
        html_element(b_footer, "p"),
    ),
)
kryterium(
    "R.2.6",
    "Grafika zdrowia.png z tekstem alternatywnym 'Życzymy zdrowia!'",
    html_atrybut(strona_get, "img", "alt", "Życzymy zdrowia!", tolerancyjnie=True),
)
kryterium(
    "R.2.7",
    "W sekcji lewej jedna lista <ol> z elementami <li>",
    wszystkie(html_element(b_lewa, "ol", dokladnie=1), html_element(b_lewa, "ol li", min_ile=1)),
)
kryterium(
    "R.2.8",
    "W sekcji prawej formularz z listą rozwijaną <select> i przyciskiem 'Sprawdź'",
    wszystkie(
        html_element(b_prawa, "form"),
        html_element(b_prawa, "form select"),
        html_przycisk_submit(b_prawa, tekst="Sprawdź"),
    ),
)
kryterium(
    "R.2.9",
    "W sekcji prawej znajduje się blok (div / section)",
    html_element(b_prawa, "div, section"),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 4 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(strona_get, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)


def _sprawdz_link_zewn(tekst, domena):
    for a in strona_get.soup.find_all("a"):
        href = (a.get("href") or "").strip().lower().rstrip("/")
        target = (a.get("target") or "").strip().lower()
        t = normalizuj_tekst(a.get_text(" ", strip=True))
        if normalizuj_tekst(tekst) in t and target == "_blank" and href in (
            f"https://{domena}",
            f"https://www.{domena}",
            f"http://{domena}",
            f"http://www.{domena}",
        ):
            return True, ""
    return False, f"brak odnośnika {tekst!r} z target='_blank' do {domena}"


kryterium(
    "R.3.3",
    "Odnośniki Szpitale, Przychodnie, NFZ otwierają się w nowym oknie (target='_blank')",
    wszystkie(
        _sprawdz_link_zewn("Szpitale", "szpitale.pl"),
        _sprawdz_link_zewn("Przychodnie", "przychodnie.pl"),
        _sprawdz_link_zewn("NFZ", "nfz.gov.pl"),
    ),
)
kryterium(
    "R.3.4",
    "Formularz wysyła dane metodą POST do tego samego pliku",
    html_formularz(strona_get, metoda="post", ten_sam_plik=True),
)
kryterium(
    "R.3.5",
    "Przycisk wysyła dane z formularza (submit)",
    html_przycisk_submit(strona_get, tekst="Sprawdź"),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "*: font-family 'Trebuchet MS', sans-serif",
    css("styl.css", "*", "font-family", "Trebuchet MS, sans-serif"),
)
kryterium(
    "R.4.2",
    "Tło: header/nav/footer #FF8F00, lewa #FFF8E1, prawa #FFECB3; kolor a #FFECB3",
    wszystkie(
        css_dla("styl.css", b_header, "background-color", "#FF8F00"),
        css_dla("styl.css", b_nav, "background-color", "#FF8F00"),
        css_dla("styl.css", b_footer, "background-color", "#FF8F00"),
        css_dla("styl.css", b_lewa, "background-color", "#FFF8E1"),
        css_dla("styl.css", b_prawa, "background-color", "#FFECB3"),
        css("styl.css", "a", "color", "#FFECB3"),
    ),
)
kryterium(
    "R.4.3",
    "Selektor a: font-size 180%, text-decoration none",
    wszystkie(
        css("styl.css", "a", "font-size", "180%"),
        css("styl.css", "a", "text-decoration", "none"),
    ),
)
kryterium(
    "R.4.4",
    "Sekcje lewa i prawa: height 400px, width 50%",
    wszystkie(
        css_dla("styl.css", b_lewa, "height", "400px"),
        css_dla("styl.css", b_prawa, "height", "400px"),
        css_dla("styl.css", b_lewa, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawa, "width", "50%", akceptuj_flex_grid=True),
    ),
)
kryterium(
    "R.4.5",
    "text-align right dla header, nav i footer",
    wszystkie(
        css_dla("styl.css", b_header, "text-align", "right"),
        css_dla("styl.css", b_nav, "text-align", "right"),
        css_dla("styl.css", b_footer, "text-align", "right"),
    ),
)
kryterium(
    "R.4.6",
    "padding 10px (header/nav/footer), blok skryptu 3: padding 30px, margin 50px 180px 0 50px; a: margin-left 70px",
    wszystkie(
        css_dla("styl.css", b_header, "padding", "10px"),
        css_dla("styl.css", b_nav, "padding", "10px"),
        css_dla("styl.css", b_footer, "padding", "10px"),
        css_dla("styl.css", b_objawy_post, "padding", "30px"),
        css_dla("styl.css", b_objawy_post, "margin", "50px 180px 0 50px"),
        css("styl.css", "a", "margin-left", "70px"),
    ),
)
kryterium(
    "R.4.7",
    "Blok ze skryptem 3: border 1px dotted black",
    css_dla("styl.css", b_objawy_post, "border", "1px dotted black"),
)
kryterium(
    "R.4.8",
    "img: position absolute, left 100px, top 500px, z-index",
    wszystkie(
        css("styl.css", "img", "position", "absolute"),
        css("styl.css", "img", "left", "100px"),
        css("styl.css", "img", "top", "500px"),
        css("styl.css", "img", "z-index", None),
    ),
)
kryterium(
    "R.4.9",
    "span:nth-child(2/4/5/7/9/10): rozmiary czcionki 120%/240%/150%/160%/130%/190%",
    wszystkie(
        css("styl.css", "span:nth-child(2)", "font-size", "120%"),
        css("styl.css", "span:nth-child(4)", "font-size", "240%"),
        css("styl.css", "span:nth-child(5)", "font-size", "150%"),
        css("styl.css", "span:nth-child(7)", "font-size", "160%"),
        css("styl.css", "span:nth-child(9)", "font-size", "130%"),
        css("styl.css", "span:nth-child(10)", "font-size", "190%"),
    ),
)
kryterium(
    "R.4.10",
    "a:hover: color white, text-decoration underline",
    wszystkie(
        css("styl.css", "a:hover", "color", "white"),
        css("styl.css", "a:hover", "text-decoration", "underline"),
    ),
)

# R.5 Skrypt połączenia z bazą
kryterium(
    "R.5.1",
    "Połączenie z serwerem bazy i wybór bazy choroby (bez błędów PHP)",
    wszystkie(php_ok(strona_get), php_ok(strona_post), php_polaczenie("zdrowie.php", "choroby")),
)
kryterium("R.5.2", "Zamknięcie połączenia z bazą", php_zamkniecie("zdrowie.php"))
kryterium("R.5.3", "Wysłane przynajmniej jedno zapytanie do bazy", kod_php("zdrowie.php", r"mysqli_query|->\s*query\s*\("))
kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla 7 chorób zakaźnych w <ol><li>",
    wszystkie(
        html_element(b_lewa, "ol li", dokladnie=7),
        html_tekst(b_lewa, "ol li", ["angina", "COVID-19", "grypa", "świnka"]),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 2 wypełnia <select> 16 opcjami chorób (value=id, tekst=nazwa)",
    wszystkie(
        html_element(b_prawa, "select option", dokladnie=16),
        html_atrybut(b_prawa, "select option", "value", "5"),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt 3 sprawdza wysłanie danych i pobiera z $_POST / $_GET / $_REQUEST",
    wszystkie(
        kod_php("zdrowie.php", r"\bif\s*\(.*(isset|empty|\$_POST|\$_GET|\$_REQUEST)"),
        kod_php("zdrowie.php", r"\$_(POST|GET|REQUEST)"),
    ),
)
kryterium(
    "R.5.7",
    "Skrypt 3 wysyła zmodyfikowane zapytanie 3 dla wybranej choroby (id=5 -> 6 objawów)",
    wszystkie(
        kod_php("zdrowie.php", r"id_choroby"),
        html_element(b_objawy_post, "span", dokladnie=6),
    ),
)
kryterium(
    "R.5.8",
    "Skrypt 3 wyświetla objawy w <span> (dla id=5: ból głowy, gorączka, mdłości, rozwolnienie, wymioty, drgawki)",
    html_tekst(b_objawy_post, "span", ["ból głowy", "gorączka", "mdłości", "rozwolnienie", "wymioty", "drgawki"]),
)
recznie("R.5.9", "Zastosowana zmienna oraz nazwy wszystkich zmiennych znaczące (PL lub EN)")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
