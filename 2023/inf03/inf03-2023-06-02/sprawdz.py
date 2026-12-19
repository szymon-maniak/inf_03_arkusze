import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2023-06-02", baza="sklep", import_sql="sklep.sql")

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel ze sklep.sql do bazy sklep udokumentowany plikiem import.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

def _sprawdz_q1(w):
    oczekiwane = [
        ("Zeszyt 60 kartek", 4.5),
        ("Zeszyt 32 kartki", 1.2),
        ("Cyrkiel", 12.4),
        ("Linijka 30 cm", 7.2),
    ]
    if len(w) != 4:
        return False
    return all(
        str(r[0]) == o[0] and abs(float(r[1]) - o[1]) < 0.01
        for r, o in zip(w, oczekiwane)
    )

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa i cena pierwszych 4 towarów z tabeli towary",
    zapytanie(
        1,
        wierszy=4,
        kolumn=2,
        nazwy_kolumn=["nazwa", "cena"],
        warunek_wierszy=_sprawdz_q1,
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: cena towaru Ekierka z tabeli towary (5.5)",
    zapytanie(
        2,
        wierszy=1,
        kolumn=1,
        nazwy_kolumn=["cena"],
        warunek_wierszy=lambda w: abs(float(w[0][0]) - 5.5) < 0.01,
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: aktualizacja nazwa='Artykuly szkolne' w tabeli dostawcy dla id=2",
    wszystkie(
        zapytanie(3),
        sql_sprawdz(
            "SELECT nazwa FROM dostawcy WHERE id = 2",
            wartosc="Artykuly szkolne",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: promocja i COUNT(*) AS podsumowanie grupowane po promocja",
    zapytanie(
        4,
        wierszy=2,
        kolumn=2,
        nazwy_kolumn=["promocja", "podsumowanie"],
        wszystkie_wiersze=[(0, 6), (1, 4)],
        kolejnosc=False,
    ),
)

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("index.php")
s_post_1 = wyslij_formularz("index.php", ["Zeszyt 32 kartki", "2"])
s_post_2 = wyslij_formularz("index.php", ["Cyrkiel", "3"])

b_baner = blok(s, zawiera_selektor="h1")
b_lewy = blok(s, zawiera_tekst="Nasze ceny")
b_srodkowy = blok(s, zawiera_tekst="Koszt zakupów")
b_prawy = blok(s, zawiera_tekst="Kontakt")
b_stopka = blok(s, selektor="footer")

b_srodkowy_post1 = blok(s_post_1, zawiera_tekst="Koszt zakupów")
b_srodkowy_post2 = blok(s_post_2, zawiera_tekst="Koszt zakupów")

kryterium(
    "R.2.1",
    "Obraz zakupy.png: 180×162 px (±5 px), tło przezroczyste, PNG",
    obraz("zakupy.png", szerokosc=180, wysokosc=162, tolerancja=5, przezroczyste=True, format="PNG"),
)

kryterium(
    "R.2.2",
    "Plik index.php, HTML5, język polski, kodowanie polskich znaków",
    wszystkie(plik_istnieje("index.php"), html5(s)),
)

kryterium("R.2.3", "Tytuł strony: Hurtownia szkolna", html_tytul(s, "Hurtownia szkolna"))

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
    "Nagłówki h1 w banerze, h2 w panelach, h4 w stopce oraz paragraf w panelu prawym",
    wszystkie(
        html_tekst(b_baner, "h1", "Hurtownia z najlepszymi cenami"),
        ktorykolwiek(
            html_tekst(b_lewy, "h2", "Nasze ceny"),
            html_tekst(b_srodkowy, "h2", "Koszt zakupów"),
            html_tekst(b_prawy, "h2", "Kontakt"),
        ),
        html_element(b_stopka, "h4"),
        html_element(b_prawy, "p"),
    ),
)

kryterium(
    "R.2.6",
    "W bloku lewym tabela o 2 kolumnach (<table>, <tr>, <td>)",
    html_tabela(b_lewy, kolumn=2, wymagaj_td=True),
)

kryterium(
    "R.2.7",
    "W bloku środkowym lista rozwijana <select>/<option> z 4 nazwami produktów",
    wszystkie(
        html_element(b_srodkowy, "select", dokladnie=1),
        html_tekst(b_srodkowy, "select option", "Zeszyt 60 kartek"),
        html_tekst(b_srodkowy, "select option", "Zeszyt 32 kartki"),
        html_tekst(b_srodkowy, "select option", "Cyrkiel"),
        html_tekst(b_srodkowy, "select option", "Linijka 30 cm"),
    ),
)

kryterium(
    "R.2.8",
    "W bloku środkowym pole edycyjne oraz przycisk OBLICZ",
    wszystkie(
        html_element(b_srodkowy, "form input:not([type='submit']):not([type='button']):not([type='reset'])"),
        html_przycisk_submit(b_srodkowy, tekst="OBLICZ"),
    ),
)

kryterium(
    "R.2.9",
    "W bloku prawym obraz zakupy.png z tekstem alternatywnym 'hurtownia'",
    wszystkie(
        html_atrybut(b_prawy, "img", "src", "zakupy.png"),
        html_atrybut(b_prawy, "img[src='zakupy.png']", "alt", "hurtownia"),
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
    "Pole edycyjne jest typu numerycznego (number)",
    html_element(b_srodkowy, "form input[type='number']"),
)

kryterium(
    "R.3.5",
    "Napis hurt@poczta2.pl jest odsyłaczem pocztowym mailto:hurt@poczta2.pl",
    html_link(b_prawy, tekst="hurt@poczta2.pl", href="mailto:hurt@poczta2.pl"),
)

kryterium(
    "R.3.6",
    "Zewnętrzny arkusz styl.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślne formatowanie (*): font-family Georgia i text-align center",
    wszystkie(
        css("styl.css", "*", "font-family", "Georgia"),
        css("styl.css", "*", "text-align", "center"),
    ),
)

kryterium(
    "R.4.2",
    "Tło: #4BA3C7 (baner, stopka), #EFEFEF (lewy, prawy), #90CAF9 (środkowy)",
    wszystkie(
        css_dla("styl.css", b_baner, "background-color", "#4BA3C7"),
        css_dla("styl.css", b_stopka, "background-color", "#4BA3C7"),
        css_dla("styl.css", b_lewy, "background-color", "#EFEFEF"),
        css_dla("styl.css", b_prawy, "background-color", "#EFEFEF"),
        css_dla("styl.css", b_srodkowy, "background-color", "#90CAF9"),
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
    "Wysokość: 80px (baner, stopka), 400px (trzy panele)",
    wszystkie(
        css_dla("styl.css", b_baner, "height", "80px"),
        css_dla("styl.css", b_stopka, "height", "80px"),
        css_dla("styl.css", b_lewy, "height", "400px"),
        css_dla("styl.css", b_srodkowy, "height", "400px"),
        css_dla("styl.css", b_prawy, "height", "400px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: 25% (lewy, prawy), 50% (środkowy)",
    wszystkie(
        css_dla("styl.css", b_lewy, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_srodkowy, "width", "50%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Rozmiar czcionki 120% dla banera i stopki",
    wszystkie(
        css_dla("styl.css", b_baner, "font-size", "120%"),
        css_dla("styl.css", b_stopka, "font-size", "120%"),
    ),
)

kryterium(
    "R.4.7",
    "Selektor table: margin-left 10px, width 90%; selektor td: padding 5px",
    wszystkie(
        css("styl.css", "table", "margin-left", "10px"),
        css("styl.css", "table", "width", "90%"),
        css("styl.css", "td", "padding", "5px"),
    ),
)

kryterium(
    "R.4.8",
    "Obramowanie tabeli i komórek tabeli: 1px solid #90CAF9",
    wszystkie(
        css("styl.css", "table", "border", "1px solid #90CAF9"),
        css("styl.css", "td", "border", "1px solid #90CAF9"),
    ),
)

kryterium(
    "R.4.9",
    "Wskazanie wiersza tabeli (tr:hover): zmiana koloru tekstu na #90CAF9",
    css("styl.css", "tr:hover", "color", "#90CAF9"),
)

kryterium(
    "R.4.10",
    "Selektor input: margin górny i dolny 15px",
    ktorykolwiek(
        wszystkie(
            css("styl.css", "input", "margin-top", "15px"),
            css("styl.css", "input", "margin-bottom", "15px"),
        ),
        css("styl.css", "input", "margin", ["15px 0", "15px 0px", "15px 0 15px 0", "15px 0px 15px 0px", "15px auto"]),
        css("styl.css", "input", "margin-block", "15px"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Połączenie z bazą sklep na localhost (root, bez hasła) i brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_ok(s_post_1),
        php_ok(s_post_2),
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
        r"SELECT\s+`?nazwa`?\s*,\s*`?cena`?\s+FROM\s+`?towary`?\s+LIMIT\s+4",
    ),
)

kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla 4 rekordy w tabeli, każdy w osobnym wierszu",
    wszystkie(
        html_tabela(b_lewy, wierszy=4, kolumn=2, wymagaj_td=True),
        html_tekst(b_lewy, "table", "Zeszyt 60 kartek"),
        html_tekst(b_lewy, "table", "4.5"),
        html_tekst(b_lewy, "table", "Zeszyt 32 kartki"),
        html_tekst(b_lewy, "table", "1.2"),
        html_tekst(b_lewy, "table", "Cyrkiel"),
        html_tekst(b_lewy, "table", "12.4"),
        html_tekst(b_lewy, "table", "Linijka 30 cm"),
        html_tekst(b_lewy, "table", "7.2"),
    ),
)

kryterium(
    "R.5.5",
    "Skrypt 2 pobiera dane z tablicy $_POST / $_GET / $_REQUEST",
    kod_php("index.php", r"\$_(?:POST|GET|REQUEST)\s*\["),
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
    "Skrypt 2 oblicza wartość zakupów (cena × liczba sztuk)",
    wszystkie(
        html_tekst(b_srodkowy_post1, None, "2.4"),
        html_tekst(b_srodkowy_post2, None, "37.2"),
    ),
)

kryterium(
    "R.5.8",
    "Kwota wyświetlana pod formularzem w formacie 'wartość zakupów: <kwota>'",
    wszystkie(
        html_tekst(b_srodkowy_post1, None, "wartość zakupów: 2.4"),
        html_tekst(b_srodkowy_post2, None, "wartość zakupów: 37.2"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
