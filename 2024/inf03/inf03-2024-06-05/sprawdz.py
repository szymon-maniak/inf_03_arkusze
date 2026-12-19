import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2024-06-05", baza="kupauto")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy kupauto udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: 9 nazw marek samochodów z tabeli marki",
    zapytanie(
        1,
        wierszy=9,
        kolumn=1,
        wszystkie_wiersze=[
            ("Audi",), ("BMW",), ("Volkswagen",), ("Opel",), ("Ford",),
            ("Mercedes",), ("Toyota",), ("Fiat",), ("Jeep",),
        ],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: model, rocznik, przebieg, paliwo, cena, zdjecie dla id=10 (Toyota Yaris)",
    zapytanie(
        2,
        wierszy=1,
        kolumn=6,
        nazwy_kolumn=["model", "rocznik", "przebieg", "paliwo", "cena", "zdjecie"],
        wszystkie_wiersze=[("Yaris", 2022, 0, "Benzyna", 94000, "ToyotaYaris.jpg")],
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: 4 wyróżnione samochody (nazwa, model, rocznik, cena, zdjecie)",
    zapytanie(
        3,
        wierszy=4,
        kolumn=5,
        nazwy_kolumn=["nazwa", "model", "rocznik", "cena", "zdjecie"],
        wszystkie_wiersze=[
            ("Audi", "A8 TDI QUattro", 2004, 18900, "AudiA8.jpg"),
            ("Audi", "A8", 2016, 18900, "AudiA8.jpg"),
            ("Opel", "Astra", 2010, 11500, "OpelAstra.jpg"),
            ("Opel", "Corsa", 2015, 20000, "OpelCorsa.jpg"),
        ],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: model, cena, zdjecie dla samochodów marki Audi (4 wiersze)",
    zapytanie(
        4,
        wierszy=4,
        kolumn=3,
        nazwy_kolumn=["model", "cena", "zdjecie"],
        wszystkie_wiersze=[
            ("A3", 85500, "AudiA3.jpg"),
            ("A8 TDI QUattro", 18900, "AudiA8.jpg"),
            ("A3", 40500, "AudiA3.jpg"),
            ("A8", 18900, "AudiA8.jpg"),
        ],
        kolejnosc=False,
    ),
)

# Pobranie strony (GET i POST dla marki 'Opel')
strona_get = pobierz_php("KupAuto.php")
strona_opel = wyslij_formularz("KupAuto.php", "Opel")

# Bloki strony
b_baner = blok(strona_get, selektor="header")
b_stopka = blok(strona_get, selektor="footer")
b_gl1 = blok(strona_get, zawiera_tekst="Oferta Dnia")
b_karta_wyr = blok(strona_get, zawiera_tekst="A8 TDI QUattro")
b_gl2 = blok(strona_get, selektor="main, section, article, div", zawiera_tekst="Oferty Wyróżnione")
b_gl3 = blok(strona_get, selektor="main, section, article, div", zawiera_tekst="Wybierz markę")
b_gl3_opel = blok(strona_opel, selektor="main, section, article, div", zawiera_tekst="Wybierz markę")
b_karta_opel = blok(strona_opel, zawiera_tekst="Opel Vectra")

# Jeśli b_gl2/b_gl3 złapało zewnętrzny kontener, zejdź do właściwej sekcji z h2
if b_gl2.tag is not None and b_gl3.tag is not None and b_gl2.tag is b_gl3.tag:
    b_gl2 = blok(strona_get, selektor="section, article, div", zawiera_tekst="Oferty Wyróżnione")
    b_gl3 = blok(strona_get, selektor="section, article, div", zawiera_tekst="Wybierz markę")
    b_gl3_opel = blok(strona_opel, selektor="section, article, div", zawiera_tekst="Wybierz markę")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "ToyotaYaris.jpg przeskalowano do szerokości 500 px i wysokości 332 px (± 5 px)",
    wszystkie(
        obraz("ToyotaYaris.jpg", szerokosc=500, format="JPG"),
        obraz("ToyotaYaris.jpg", wysokosc=332, tolerancja=5),
    ),
)
kryterium(
    "R.2.2",
    "KupAuto.php: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(plik_istnieje("KupAuto.php"), html5(strona_get)),
)
kryterium("R.2.3", "Tytuł strony 'Komis aut'", html_tytul(strona_get, "Komis aut"))
kryterium(
    "R.2.4",
    "Podział strony na bloki (baner, trzy główne, stopka) ze znacznikami semantycznymi HTML5",
    wszystkie(
        html_semantyczne(strona_get, ["header", "footer"]),
        ktorykolwiek(
            html_semantyczne(strona_get, ["main"]),
            html_semantyczne(strona_get, ["section"]),
            html_semantyczne(strona_get, ["article"]),
        ),
        html_element(b_gl1, "img"),
        html_element(b_gl2, "h2"),
        html_element(b_gl3, "form"),
    ),
)
kryterium(
    "R.2.5",
    "Nagłówki h1/h2 oraz w stopce dwa paragrafy (z numerem zdającego i odnośnikiem)",
    wszystkie(
        html_tekst(b_baner, "h1", "KupAuto! Internetowy Komis Samochodowy"),
        html_tekst(b_gl2, "h2", "Oferty Wyróżnione"),
        html_tekst(b_gl3, "h2", "Wybierz markę"),
        html_element(b_stopka, "p", min_ile=2),
        html_tekst(b_stopka, "p", "Stronę wykonał:"),
        html_element(b_stopka, "p a", min_ile=1),
    ),
)
kryterium(
    "R.2.6",
    "Fraza 'KupAuto!' zapisana w znaczniku <em>",
    html_tekst(b_baner, "em", "KupAuto!"),
)
kryterium(
    "R.2.7",
    "W 1. i 2. bloku głównym nazwa/model i cena w h4 oraz pozostałe dane w p",
    wszystkie(
        html_element(b_gl1, "h4", min_ile=2),
        html_element(b_gl1, "p", min_ile=1),
        html_element(b_gl2, "h4", min_ile=2),
        html_element(b_gl2, "p", min_ile=1),
    ),
)
kryterium(
    "R.2.8",
    "W 1. i 2. bloku głównym co najmniej jedno zdjęcie z tekstem alternatywnym",
    wszystkie(
        html_atrybut(b_gl1, "img", "alt"),
        html_atrybut(b_gl2, "img", "alt"),
    ),
)
kryterium(
    "R.2.9",
    "W 3. bloku głównym formularz z listą rozwijalną <select> i przyciskiem 'Wyszukaj'",
    wszystkie(
        html_element(b_gl3, "form select", min_ile=1),
        html_przycisk_submit(b_gl3, tekst="Wyszukaj"),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "W 2. lub 3. bloku głównym oferty umieszczone w osobnych blokach obok siebie",
    wszystkie(
        html_element(b_gl2, "img", dokladnie=4),
        ktorykolwiek(
            css_dla("styl.css", b_karta_wyr, "float", ("left", "right")),
            css_dla("styl.css", b_karta_wyr, "display", "inline-block"),
            css_dla("styl.css", b_gl2, "display", ("flex", "grid")),
            css_dla("styl.css", rodzic(b_karta_wyr), "display", ("flex", "grid")),
        ),
    ),
)
kryterium(
    "R.3.3",
    "W 1. bloku głównym obraz wyświetla się po lewej stronie tekstu (float: left lub flex)",
    ktorykolwiek(
        css_dla("styl.css", b_gl1, "float", "left", selektor_html="img"),
        css_dla("styl.css", b_gl1, "display", ("flex", "grid")),
    ),
)
kryterium(
    "R.3.4",
    "Odnośnik 'Znajdź nas także' prowadzi do 'http://firmy.pl/komis'",
    html_link(strona_get, href="http://firmy.pl/komis", tekst="Znajdź nas także"),
)
kryterium(
    "R.3.5",
    "Formularz wysyła dane metodą POST do skryptu",
    html_formularz(strona_get, metoda="post", ten_sam_plik=True),
)
kryterium(
    "R.3.6",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(strona_get, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Roboto, Serif (w tej kolejności)", css("styl.css", "*", "font-family", "Roboto, Serif"))
kryterium(
    "R.4.2",
    "Tło Crimson (baner, stopka) i MistyRose (1. blok główny)",
    wszystkie(
        css_dla("styl.css", b_baner, "background-color", "Crimson"),
        css_dla("styl.css", b_stopka, "background-color", "Crimson"),
        css_dla("styl.css", b_gl1, "background-color", "MistyRose"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki biały (baner, stopka, odnośnik) oraz Crimson dla selektora h4",
    wszystkie(
        css_dla("styl.css", b_baner, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white", selektor_html="a"),
        css("styl.css", "h4", "color", "Crimson"),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość 1. bloku głównego 300px oraz 100% jedynie dla obrazu z 1. bloku głównego",
    wszystkie(
        css_dla("styl.css", b_gl1, "height", "300px"),
        css_dla("styl.css", b_gl1, "height", "100%", selektor_html="img"),
        nie_(css_dla("styl.css", b_gl2, "height", "100%", selektor_html="img"), "height: 100% dotyczy też obrazów poza 1. blokiem głównym"),
    ),
)
kryterium(
    "R.4.5",
    "Baner: letter-spacing 5px, word-spacing 30px; h4: font-size 180%",
    wszystkie(
        css_dla("styl.css", b_baner, "letter-spacing", "5px"),
        css_dla("styl.css", b_baner, "word-spacing", "30px"),
        css("styl.css", "h4", "font-size", "180%"),
    ),
)
kryterium(
    "R.4.6",
    "text-align center dla banera i nagłówka h4",
    wszystkie(
        css_dla("styl.css", b_baner, "text-align", "center"),
        css("styl.css", "h4", "text-align", "center"),
    ),
)
kryterium(
    "R.4.7",
    "padding 10px (baner, 1. blok główny) oraz margin 10px 50px (1. blok główny)",
    wszystkie(
        css_dla("styl.css", b_baner, "padding", "10px"),
        css_dla("styl.css", b_gl1, "padding", "10px"),
        css_dla("styl.css", b_gl1, "margin-top", "10px"),
        css_dla("styl.css", b_gl1, "margin-bottom", "10px"),
        css_dla("styl.css", b_gl1, "margin-left", "50px"),
        css_dla("styl.css", b_gl1, "margin-right", "50px"),
    ),
)
kryterium(
    "R.4.8",
    "Bloki z ofertami (klasa, bez #id): tło Snow, 450px, 21%, margin 1%, center, border 1px solid Crimson",
    wszystkie(
        css_dla("styl.css", b_karta_wyr, "background-color", "Snow", zakaz_id=True),
        css_dla("styl.css", b_karta_wyr, "height", "450px", zakaz_id=True),
        css_dla("styl.css", b_karta_wyr, "width", "21%", zakaz_id=True),
        css_dla("styl.css", b_karta_wyr, "margin", "1%", zakaz_id=True),
        css_dla("styl.css", b_karta_wyr, "text-align", "center", zakaz_id=True),
        css_dla("styl.css", b_karta_wyr, "border", "1px solid Crimson", zakaz_id=True),
    ),
)
kryterium(
    "R.4.9",
    "Obramowanie 1. bloku głównego: 1px solid Crimson",
    css_dla("styl.css", b_gl1, "border", "1px solid Crimson"),
)
kryterium("R.4.10", "Selektor img: max-width 100%", css("styl.css", "img", "max-width", "100%"))

# R.5 Skrypt połączenia z bazą
kryterium(
    "R.5.1",
    "Skrypt PHP bez błędów wykonania, połączenie z bazą kupauto",
    wszystkie(php_ok(strona_get), php_ok(strona_opel), php_polaczenie("KupAuto.php", "kupauto")),
)
kryterium("R.5.2", "Zamknięcie połączenia z bazą", php_zamkniecie("KupAuto.php"))
kryterium(
    "R.5.3",
    "Skrypt 1 (zap. 2) lub skrypt 2 (zap. 3) lub skrypt 3 (zap. 1)",
    ktorykolwiek(
        kod_php("KupAuto.php", r"FROM\s+`?samochody`?.+id\s*(?:=|LIKE)\s*['\"]?10"),
        kod_php("KupAuto.php", r"wyrozniony\s*(?:=|LIKE)\s*['\"]?1.+LIMIT\s+4"),
        kod_php("KupAuto.php", r"SELECT\s+`?nazwa`?\s+FROM\s+`?marki`?"),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt 4 wysyła zmodyfikowane zapytanie 4 ze sprawdzaniem wybranej marki",
    wszystkie(
        kod_php("KupAuto.php", r"\$_POST"),
        ktorykolwiek(
            kod_php("KupAuto.php", r"FROM\s+`?samochody`?.+`?marki`?"),
            kod_php("KupAuto.php", r"FROM\s+`?marki`?.+`?samochody`?"),
        ),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 1 wyświetla w 1. bloku głównym: ToyotaYaris.jpg, Yaris, 2022, 0, Benzyna, 94000",
    wszystkie(
        html_atrybut(b_gl1, "img", "src", "ToyotaYaris.jpg"),
        html_atrybut(b_gl1, "img[src='ToyotaYaris.jpg']", "alt", "oferta dnia", tolerancyjnie=True),
        html_tekst(b_gl1, "h4", ["Oferta Dnia: Toyota Yaris", "Cena: 94000"]),
        html_tekst(b_gl1, "p", ["2022", "0", "Benzyna"]),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt 2 wyświetla w 2. bloku głównym 4 wyróżnione oferty (zdjęcie, marka, model, rocznik, cena)",
    wszystkie(
        html_element(b_gl2, "img", dokladnie=4),
        html_atrybut(b_gl2, "img", "src", "AudiA8.jpg"),
        html_atrybut(b_gl2, "img", "src", "OpelAstra.jpg"),
        html_atrybut(b_gl2, "img", "src", "OpelCorsa.jpg"),
        html_tekst(b_gl2, "h4", ["Audi A8 TDI QUattro", "Audi A8", "Opel Astra", "Opel Corsa", "18900", "11500", "20000"]),
        html_tekst(b_gl2, "p", ["2004", "2016", "2010", "2015"]),
    ),
)
kryterium(
    "R.5.7",
    "Skrypt 3 wypełnia <select> 9 nazwami marek jako <option>",
    wszystkie(
        html_element(b_gl3, "select option", dokladnie=9),
        html_tekst(b_gl3, "select option", ["Audi", "BMW", "Volkswagen", "Opel", "Ford", "Mercedes", "Toyota", "Fiat", "Jeep"]),
    ),
)
kryterium(
    "R.5.8",
    "Skrypt 4 wykonuje się tylko po wybraniu opcji (brak ofert w 3. bloku przy GET)",
    wszystkie(
        html_element(b_gl3, "img", dokladnie=0),
        html_element(b_gl3_opel, "img", min_ile=1),
    ),
)
kryterium(
    "R.5.9",
    "Skrypt 4 wyświetla w 3. bloku głównym oferty wybranej marki Opel (5 samochodów)",
    wszystkie(
        html_element(b_gl3_opel, "img", dokladnie=5),
        html_atrybut(b_gl3_opel, "img", "src", "OpelAstra.jpg"),
        html_atrybut(b_gl3_opel, "img", "src", "OpelCorsa.jpg"),
        html_atrybut(b_gl3_opel, "img", "src", "OpelVectra.jpg"),
        html_tekst(b_gl3_opel, "h4", ["Opel Astra", "Opel Corsa", "Opel Vectra", "11500", "21900", "29900", "23900", "20000"]),
    ),
)
recznie("R.5.10", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
