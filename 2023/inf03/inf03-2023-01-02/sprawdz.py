import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2023-01-02", baza="wynajem", uzytkownicy=["najemca"])

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy wynajem udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: wszystkie wiersze z tabeli pokoje (3 rekordy: id, nazwa, cena)",
    zapytanie(
        1,
        wierszy=3,
        kolumn=3,
        nazwy_kolumn=["id", "nazwa", "cena"],
        wszystkie_wiersze=[
            (1, "jednoosobowy", 100),
            (2, "dwuosobowy", 170),
            (3, "trzyosobowy", 210),
        ],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: id_pok i sezon dla rezerwacji o liczbie dni > 7 (3 rekordy)",
    zapytanie(
        2,
        wierszy=3,
        kolumn=2,
        nazwy_kolumn=["id_pok", "sezon"],
        wszystkie_wiersze=[
            (1, "lato"),
            (3, "zima"),
            (1, "zima"),
        ],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: suma dni rezerwacji zimą (wartość 25 lub 27)",
    ktorykolwiek(zapytanie(3, wartosc=25), zapytanie(3, wartosc=27)),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: aktualizacja liczba_dn na 4 tam, gdzie liczba_dn < 4",
    wszystkie(
        zapytanie(4),
        sql_sprawdz("SELECT COUNT(*) FROM rezerwacje WHERE liczba_dn < 4", wartosc=0),
        sql_sprawdz("SELECT COUNT(*) FROM rezerwacje WHERE liczba_dn = 4", wartosc=4),
    ),
)
kryterium(
    "R.1.7",
    "Zapytanie 5: utworzenie użytkownika najemca z hasłem n@JEM1@!",
    wszystkie(
        zapytanie(5, sql_zawiera=r"n@JEM1@!"),
        sql_uzytkownik("najemca"),
    ),
)

# Pobranie strony cennik.php i bloki stron
s_cen = pobierz_php("cennik.php")
b_baner = blok("index.html", selektor="header")
b_stopka = blok("index.html", selektor="footer")
b_lewy = blok("index.html", zawiera_tekst="GŁÓWNA")
b_srodkowy = blok("index.html", zawiera_tekst="CENNIK")
b_prawy = blok("index.html", zawiera_tekst="KALKULATOR")
b_srodkowy_c = blok(s_cen, zawiera_tekst="CENNIK")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "Przynajmniej jeden obraz (1.jpg, 2.jpg lub 3.jpg) w formacie JPEG, odcieniach szarości i 300x300 px",
    ktorykolwiek(*(obraz(f"{i}.jpg", 300, 300, skala_szarosci=True, format="JPG") for i in (1, 2, 3))),
)
kryterium(
    "R.2.2",
    "index.html i cennik.php: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(
        plik_istnieje("index.html"),
        plik_istnieje("cennik.php"),
        ktorykolwiek(html5("index.html"), html5(s_cen)),
    ),
)
kryterium(
    "R.2.3",
    "Tytuł strony 'Wynajem pokoi'",
    ktorykolwiek(html_tytul("index.html", "Wynajem pokoi"), html_tytul(s_cen, "Wynajem pokoi")),
)
kryterium(
    "R.2.4",
    "Podział strony na baner, lewy, środkowy, prawy i stopkę ze znacznikami sekcji",
    wszystkie(
        html_element(b_baner, "h1"),
        html_element(b_lewy, "a"),
        html_element(b_srodkowy, "a"),
        html_element(b_prawy, "a"),
        html_element(b_stopka, "p"),
    ),
)
kryterium(
    "R.2.5",
    "W banerze h1 ('Pensjonat pod dobrym humorem') oraz paragraf w stopce",
    wszystkie(
        html_tekst(b_baner, "h1", "Pensjonat pod dobrym humorem"),
        html_element(b_stopka, "p", min_ile=1),
    ),
)
kryterium(
    "R.2.6",
    "Na cennik.php w bloku środkowym tabela o 3 kolumnach (<table>, <tr>, <td>)",
    html_tabela(b_srodkowy_c, kolumn=3, wymagaj_td=True),
)
kryterium(
    "R.2.7",
    "Na index.html w blokach lewym, środkowym i prawym grafiki 1, 2, 3 (JPG/BMP) z alt='pokoje'",
    wszystkie(
        ktorykolwiek(html_atrybut(b_lewy, "img", "src", "1.jpg"), html_atrybut(b_lewy, "img", "src", "1.bmp")),
        html_atrybut(b_lewy, "img", "alt", "pokoje", tolerancyjnie=True),
        ktorykolwiek(html_atrybut(b_srodkowy, "img", "src", "2.jpg"), html_atrybut(b_srodkowy, "img", "src", "2.bmp")),
        html_atrybut(b_srodkowy, "img", "alt", "pokoje", tolerancyjnie=True),
        ktorykolwiek(html_atrybut(b_prawy, "img", "src", "3.jpg"), html_atrybut(b_prawy, "img", "src", "3.bmp")),
        html_atrybut(b_prawy, "img", "alt", "pokoje", tolerancyjnie=True),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "Odnośnik 'GŁÓWNA' otwiera index.html",
    ktorykolwiek(
        html_link("index.html", href="index.html", tekst="GŁÓWNA"),
        html_link(s_cen, href="index.html", tekst="GŁÓWNA"),
    ),
)
kryterium(
    "R.3.3",
    "Odnośnik 'CENNIK' otwiera cennik.php",
    ktorykolwiek(
        html_link("index.html", href="cennik.php", tekst="CENNIK"),
        html_link(s_cen, href="cennik.php", tekst="CENNIK"),
    ),
)
kryterium(
    "R.3.4",
    "Odnośnik 'KALKULATOR' otwiera kalkulator.html",
    wszystkie(
        plik_istnieje("kalkulator.html"),
        ktorykolwiek(
            html_link("index.html", href="kalkulator.html", tekst="KALKULATOR"),
            html_link(s_cen, href="kalkulator.html", tekst="KALKULATOR"),
        ),
    ),
)
kryterium(
    "R.3.5",
    "Działające połączenie z styl2.css, formatowanie jedynie z tego arkusza",
    ktorykolwiek(
        html_arkusz_css("index.html", "styl2.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(s_cen, "styl2.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "*: font-family Garamond i text-align center",
    wszystkie(
        css("styl2.css", "*", "font-family", "Garamond"),
        css("styl2.css", "*", "text-align", "center"),
    ),
)
kryterium(
    "R.4.2",
    "Tło Lavender (selektor body), #AF8EB5 (baner, stopka), #E1BEE7 (lewy, środkowy, prawy)",
    wszystkie(
        css("styl2.css", "body", "background-color", "Lavender"),
        css_dla("styl2.css", b_baner, "background-color", "#AF8EB5"),
        css_dla("styl2.css", b_stopka, "background-color", "#AF8EB5"),
        css_dla("styl2.css", b_lewy, "background-color", "#E1BEE7"),
        css_dla("styl2.css", b_srodkowy, "background-color", "#E1BEE7"),
        css_dla("styl2.css", b_prawy, "background-color", "#E1BEE7"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki white (baner, stopka) oraz Indigo (selektor a)",
    wszystkie(
        css_dla("styl2.css", b_baner, "color", "white"),
        css_dla("styl2.css", b_stopka, "color", "white"),
        css("styl2.css", "a", "color", "Indigo"),
    ),
)
kryterium(
    "R.4.4",
    "Szerokość: lewy/środkowy/prawy 30%, selektory table i img 80%",
    wszystkie(
        css_dla("styl2.css", b_lewy, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_srodkowy, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_prawy, "width", "30%", akceptuj_flex_grid=True),
        css("styl2.css", "table", "width", "80%"),
        css("styl2.css", "img", "width", "80%"),
    ),
)
kryterium(
    "R.4.5",
    "Wysokość 500px dla bloków lewego, środkowego i prawego",
    wszystkie(
        css_dla("styl2.css", b_lewy, "height", "500px"),
        css_dla("styl2.css", b_srodkowy, "height", "500px"),
        css_dla("styl2.css", b_prawy, "height", "500px"),
    ),
)
kryterium(
    "R.4.6",
    "padding 10px (baner, stopka, a), padding-top 40px i margin 15px (lewy, środkowy, prawy)",
    wszystkie(
        css_dla("styl2.css", b_baner, "padding", "10px"),
        css_dla("styl2.css", b_stopka, "padding", "10px"),
        css("styl2.css", "a", "padding", "10px"),
        css_dla("styl2.css", b_lewy, "padding-top", "40px"),
        css_dla("styl2.css", b_srodkowy, "padding-top", "40px"),
        css_dla("styl2.css", b_prawy, "padding-top", "40px"),
        css_dla("styl2.css", b_lewy, "margin", "15px"),
        css_dla("styl2.css", b_srodkowy, "margin", "15px"),
        css_dla("styl2.css", b_prawy, "margin", "15px"),
    ),
)
kryterium(
    "R.4.7",
    "img i table: border 1px solid oraz margin 40px auto",
    wszystkie(
        css("styl2.css", "img", "border", "1px solid"),
        css("styl2.css", "table", "border", "1px solid"),
        css("styl2.css", "img", "margin-top", "40px"),
        css("styl2.css", "img", "margin-bottom", "40px"),
        css("styl2.css", "img", "margin-left", "auto"),
        css("styl2.css", "img", "margin-right", "auto"),
        css("styl2.css", "table", "margin-top", "40px"),
        css("styl2.css", "table", "margin-bottom", "40px"),
        css("styl2.css", "table", "margin-left", "auto"),
        css("styl2.css", "table", "margin-right", "auto"),
    ),
)
kryterium(
    "R.4.8",
    "Selektor a: font-size 150%, font-weight bold",
    wszystkie(
        css("styl2.css", "a", "font-size", "150%"),
        css("styl2.css", "a", "font-weight", "bold"),
    ),
)
kryterium(
    "R.4.9",
    "Cień bloków lewego, środkowego i prawego: box-shadow 10px 10px 10px DimGray",
    wszystkie(
        css_dla("styl2.css", b_lewy, "box-shadow", ("10px 10px 10px DimGray", "10px 10px 10px 0 DimGray")),
        css_dla("styl2.css", b_srodkowy, "box-shadow", ("10px 10px 10px DimGray", "10px 10px 10px 0 DimGray")),
        css_dla("styl2.css", b_prawy, "box-shadow", ("10px 10px 10px DimGray", "10px 10px 10px 0 DimGray")),
    ),
)
kryterium(
    "R.4.10",
    "a:hover: background-color Indigo i color white",
    wszystkie(
        css("styl2.css", "a:hover", "background-color", "Indigo"),
        css("styl2.css", "a:hover", "color", "white"),
    ),
)

# R.5 Skrypt połączenia z bazą
kryterium(
    "R.5.1",
    "Skrypt PHP bez błędów wykonania, połączenie z bazą wynajem",
    wszystkie(php_ok(s_cen), php_polaczenie("cennik.php", "wynajem")),
)
kryterium("R.5.2", "Zamknięcie połączenia z bazą", php_zamkniecie("cennik.php"))
kryterium(
    "R.5.3",
    "Skrypt wysyła do bazy zapytanie 1 (SELECT ... FROM pokoje)",
    kod_php("cennik.php", r"SELECT.+FROM\s+`?pokoje`?"),
)
kryterium(
    "R.5.4",
    "Skrypt wyświetla 3 wiersze pokoi w tabeli z wykorzystaniem pętli",
    wszystkie(
        kod_php("cennik.php", r"\b(while|for|foreach)\s*\("),
        html_tabela(b_srodkowy_c, wierszy=3, kolumn=3, wymagaj_td=True),
        html_tekst(b_srodkowy_c, "table td", ["jednoosobowy", "100", "dwuosobowy", "170", "trzyosobowy", "210"]),
    ),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
