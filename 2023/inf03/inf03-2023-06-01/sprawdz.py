import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2023-06-01", baza="sklep", import_sql="sklep.sql")

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel ze sklep.sql do bazy sklep udokumentowany plikiem baza.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: pole nazwa z tabeli towary dla towarów objętych promocją",
    zapytanie(
        1,
        wierszy=4,
        kolumn=1,
        nazwy_kolumn=["nazwa"],
        wszystkie_wiersze=[
            ("Gumka do mazania",),
            ("Cienkopis",),
            ("Pisaki 60 szt.",),
            ("Markery 4 szt.",),
        ],
        kolejnosc=False,
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: pole cena z tabeli towary dla towaru 'Markery 4 szt.' (22.4)",
    zapytanie(
        2,
        wierszy=1,
        kolumn=1,
        nazwy_kolumn=["cena"],
        warunek_wierszy=lambda w: abs(float(w[0][0]) - 22.4) < 0.01,
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: id, nazwa dostawcy i liczba_towarow (alias)",
    zapytanie(
        3,
        wierszy=3,
        kolumn=3,
        nazwy_kolumn=["id", "nazwa", "liczba_towarow"],
        wszystkie_wiersze=[
            (1, "Papiernictwo", 4),
            (2, "Art. szkolne", 4),
            (3, "Wszystko dla ucznia", 2),
        ],
        kolejnosc=False,
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie kolumny tekstowej 'informacje' do tabeli dostawcy",
    sql_sprawdz(
        "SHOW COLUMNS FROM dostawcy",
        warunek_wierszy=lambda w: any(
            r[0].lower() == "informacje"
            and any(t in str(r[1]).lower() for t in ("text", "char"))
            for r in w
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("index.php")
s_post_gumka = wyslij_formularz("index.php", "Gumka do mazania")
s_post_markery = wyslij_formularz("index.php", "Markery 4 szt.")

b_baner = blok(s, zawiera_selektor="h1")
b_lewy = blok(s, zawiera_tekst="Taniej o 30%")
b_srodkowy = blok(s, zawiera_tekst="Sprawdź cenę")
b_prawy = blok(s, zawiera_tekst="Kontakt")
b_stopka = blok(s, selektor="footer")

b_wynik_gumka = blok(s_post_gumka, zawiera_tekst="cena regularna")
b_wynik_markery = blok(s_post_markery, zawiera_tekst="cena regularna")

kryterium(
    "R.2.1",
    "Obraz promocja.png: 180×162 px (±5 px), tło przezroczyste, PNG",
    obraz("promocja.png", szerokosc=180, wysokosc=162, tolerancja=5, przezroczyste=True, format="PNG"),
)

kryterium(
    "R.2.2",
    "Plik index.php, HTML5, język polski, kodowanie polskich znaków",
    wszystkie(plik_istnieje("index.php"), html5(s)),
)

kryterium("R.2.3", "Tytuł strony: Sklep dla uczniów", html_tytul(s, "Sklep dla uczniów"))

kryterium(
    "R.2.4",
    "Podział strony na bloki: baner, lewy, środkowy, prawy, stopka",
    wszystkie(
        html_element(b_baner, "h1"),
        html_element(b_lewy, "h2"),
        html_element(b_srodkowy, "h2"),
        html_element(b_prawy, "h2"),
        html_element(b_stopka, "h4"),
    ),
)

kryterium(
    "R.2.5",
    "Nagłówki h1 w banerze, h2 w panelach, h4 w stopce oraz paragraf z e-mailem w panelu prawym",
    wszystkie(
        html_tekst(b_baner, "h1", "Dzisiejsze promocje naszego sklepu"),
        ktorykolwiek(
            html_tekst(b_lewy, "h2", "Taniej o 30%"),
            html_tekst(b_srodkowy, "h2", "Sprawdź cenę"),
            html_tekst(b_prawy, "h2", "Kontakt"),
        ),
        html_element(b_stopka, "h4"),
        html_tekst(b_prawy, "p", "bok@sklep.pl"),
    ),
)

kryterium(
    "R.2.6",
    "W bloku lewym jedna lista numerowana <ol>, <li>",
    wszystkie(
        html_element(b_lewy, "ol", dokladnie=1),
        html_element(b_lewy, "ol li", min_ile=1),
    ),
)

kryterium(
    "R.2.7",
    "W bloku środkowym lista rozwijana <select>/<option> z 4 nazwami towarów",
    wszystkie(
        html_element(b_srodkowy, "select"),
        html_tekst(b_srodkowy, "select option", "Gumka do mazania"),
        html_tekst(b_srodkowy, "select option", "Cienkopis"),
        html_tekst(b_srodkowy, "select option", "Pisaki 60 szt."),
        html_tekst(b_srodkowy, "select option", "Markery 4 szt."),
    ),
)

kryterium(
    "R.2.8",
    "W bloku środkowym przycisk SPRAWDŹ",
    html_przycisk_submit(b_srodkowy, tekst="SPRAWDŹ"),
)

kryterium(
    "R.2.9",
    "W bloku prawym obraz promocja.png z tekstem alternatywnym 'promocja'",
    wszystkie(
        html_atrybut(b_prawy, "img", "src", "promocja.png"),
        html_atrybut(b_prawy, "img[src='promocja.png']", "alt", "promocja"),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Formularz przesyła dane metodą POST do tego samego pliku",
    html_formularz(b_srodkowy, metoda="post", ten_sam_plik=True),
)

kryterium(
    "R.3.3",
    "Przycisk w formularzu realizuje wysyłanie danych (submit)",
    html_przycisk_submit(b_srodkowy),
)

kryterium(
    "R.3.4",
    "Napis bok@sklep.pl jest odsyłaczem pocztowym mailto:bok@sklep.pl",
    html_link(b_prawy, tekst="bok@sklep.pl", href="mailto:bok@sklep.pl"),
)

kryterium(
    "R.3.5",
    "Zewnętrzny arkusz styl.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślne formatowanie (*): font-family Garamond i text-align center",
    wszystkie(
        css("styl.css", "*", "font-family", "Garamond"),
        css("styl.css", "*", "text-align", "center"),
    ),
)

kryterium(
    "R.4.2",
    "Tło: #8C7B75 (baner, stopka), #BCAAA4 (lewy, prawy), #EFDCD5 (środkowy)",
    wszystkie(
        css_dla("styl.css", b_baner, "background-color", "#8C7B75"),
        css_dla("styl.css", b_stopka, "background-color", "#8C7B75"),
        css_dla("styl.css", b_lewy, "background-color", "#BCAAA4"),
        css_dla("styl.css", b_prawy, "background-color", "#BCAAA4"),
        css_dla("styl.css", b_srodkowy, "background-color", "#EFDCD5"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera i stopki",
    wszystkie(
        css_dla("styl.css", b_baner, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość: 70px (baner, stopka), 400px (trzy panele)",
    wszystkie(
        css_dla("styl.css", b_baner, "height", "70px"),
        css_dla("styl.css", b_stopka, "height", "70px"),
        css_dla("styl.css", b_lewy, "height", "400px"),
        css_dla("styl.css", b_srodkowy, "height", "400px"),
        css_dla("styl.css", b_prawy, "height", "400px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: 35% (lewy, prawy), 30% (środkowy)",
    wszystkie(
        css_dla("styl.css", b_lewy, "width", "35%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "width", "35%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_srodkowy, "width", "30%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Rozmiar czcionki 150% dla banera i stopki",
    wszystkie(
        css_dla("styl.css", b_baner, "font-size", "150%"),
        css_dla("styl.css", b_stopka, "font-size", "150%"),
    ),
)

kryterium(
    "R.4.7",
    "Selektor ol: lower-alpha/lower-latin oraz selektor li: text-align left",
    wszystkie(
        ktorykolwiek(
            css("styl.css", "ol", "list-style-type", ["lower-alpha", "lower-latin"]),
            css("styl.css", "ol", "list-style", ["lower-alpha", "lower-latin"]),
        ),
        css("styl.css", "li", "text-align", "left"),
    ),
)

kryterium(
    "R.4.8",
    "Obramowanie: img (1px dashed #8C7B75) oraz blok wyniku skryptu 2 (1px solid #8C7B75)",
    wszystkie(
        css("styl.css", "img", "border", "1px dashed #8C7B75"),
        css_dla("styl.css", b_wynik_gumka, "border", "1px solid #8C7B75"),
    ),
)

kryterium(
    "R.4.9",
    "Padding 5px dla img oraz margin-top 100px dla bloku z wynikiem skryptu 2",
    wszystkie(
        css("styl.css", "img", "padding", "5px"),
        css_dla("styl.css", b_wynik_gumka, "margin-top", "100px"),
    ),
)

kryterium(
    "R.4.10",
    "Zaokrąglenie obramowania obrazu: border-radius 10%",
    css("styl.css", "img", "border-radius", "10%"),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Połączenie z bazą sklep na localhost (root, bez hasła) i brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_ok(s_post_gumka),
        php_ok(s_post_markery),
        php_polaczenie("index.php", "sklep"),
    ),
)

kryterium(
    "R.5.2",
    "Zamknięcie połączenia z bazą danych",
    php_zamkniecie("index.php"),
)

kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 1",
    kod_php(
        "index.php",
        r"SELECT\s+`?nazwa`?\s+FROM\s+`?towary`?\s+WHERE\s+`?promocja`?\s*(?:=|LIKE)\s*(?:1|TRUE|'1')",
    ),
)

kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla nazwy 4 towarów objętych promocją",
    wszystkie(
        html_tekst(b_lewy, "ol", "Gumka do mazania"),
        html_tekst(b_lewy, "ol", "Cienkopis"),
        html_tekst(b_lewy, "ol", "Pisaki 60 szt."),
        html_tekst(b_lewy, "ol", "Markery 4 szt."),
    ),
)

kryterium(
    "R.5.5",
    "Wyświetlane nazwy towarów są elementami listy numerowanej (<ol><li>)",
    html_element(b_lewy, "ol > li", dokladnie=4),
)

kryterium(
    "R.5.6",
    "Skrypt 2 wysyła zmodyfikowane zapytanie 2 zgodne z wyborem z listy rozwijanej",
    kod_php(
        "index.php",
        r"SELECT\s+`?cena`?\s+FROM\s+`?towary`?\s+WHERE\s+`?nazwa`?\s*(?:=|LIKE)",
    ),
)

kryterium(
    "R.5.7",
    "Skrypt 2 oblicza cenę promocyjną obniżoną o 30%",
    wszystkie(
        html_tekst(b_wynik_gumka, None, "2.24"),
        html_tekst(b_wynik_markery, None, "15.68"),
    ),
)

kryterium(
    "R.5.8",
    "Skrypt 2 wyświetla wynik w bloku pod formularzem w formacie 'cena regularna: ...' i 'cena w promocji 30%: ...'",
    wszystkie(
        html_tekst(b_wynik_gumka, None, "cena regularna: 3.2"),
        html_tekst(b_wynik_gumka, None, "cena w promocji 30%: 2.24"),
        html_tekst(b_wynik_markery, None, "cena regularna: 22.4"),
        html_tekst(b_wynik_markery, None, "cena w promocji 30%: 15.68"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
