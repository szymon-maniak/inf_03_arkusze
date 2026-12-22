import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-01-06", baza="podroze", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy podroze udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: nazwaPliku i podpis z tabeli zdjecia rosnąco po podpisie (9 rekordów, kolejne nazwy plików 8, 3, 5, 1, 9, 7, 6, 4, 2)",
    wszystkie(
        zapytanie(
            1,
            wierszy=9,
            kolumn=2,
            nazwy_kolumn=["nazwaPliku", "podpis"],
            sql_zawiera=r"ORDER\s+BY\s+`?podpis`?",
            warunek_wierszy=lambda w: ([str(r[0]).replace(".jpg", "") for r in w] == ["8", "3", "5", "1", "9", "7", "6", "4", "2"], f"nazwy plików: {[r[0] for r in w]}"),
        ),
        zapytanie_jak_wzor(
            1,
            "SELECT nazwaPliku, podpis FROM zdjecia ORDER BY podpis",
            przed="INSERT INTO zdjecia (id, nazwaPliku, podpis) VALUES (10, '10.jpg', 'Zakopane'), (11, '11.jpg', 'Ateny')",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: cel i dataWyjazdu wycieczek niedostępnych (3 rekordy: Francja Paryz 2019-07-14; Hiszpania Barcelona 2019-07-14; Hiszpania Barcelona 2019-08-14)",
    wszystkie(
        zapytanie(
            2,
            wierszy=3,
            kolumn=2,
            warunek_wierszy=lambda w: (sorted((r[0], str(r[1])) for r in w) == sorted([("Francja, Paryz", "2019-07-14"), ("Hiszpania, Barcelona", "2019-07-14"), ("Hiszpania, Barcelona", "2019-08-14")]), f"rekordy: {w}"),
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT cel, dataWyjazdu FROM wycieczki WHERE dostepna = 0",
            przed="UPDATE wycieczki SET dostepna = 0 WHERE id = 3; UPDATE wycieczki SET dostepna = 1 WHERE id = 5",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: cel, cena, podpis dla wycieczek droższych niż 1300 zł (4 rekordy)",
    wszystkie(
        zapytanie(
            3,
            wierszy=4,
            kolumn=3,
            warunek_wierszy=lambda w: (sorted((r[0], float(r[1]), r[2]) for r in w) == sorted([("Francja, Paryz", 1350, "Paryz"), ("Hiszpania, Barcelona", 1500, "Barcelona"), ("Hiszpania, Barcelona", 1500, "Barcelona"), ("Hiszpania, Barcelona", 1400, "Barcelona")]), f"rekordy: {w}"),
        ),
        zapytanie_jak_wzor(
            3,
            "SELECT cel, cena, podpis FROM wycieczki JOIN zdjecia ON zdjecia.id = zdjecia_id WHERE cena > 1300",
            przed="UPDATE wycieczki SET cena = 1301 WHERE id = 3; UPDATE zdjecia SET podpis = 'Luwr' WHERE id = 6",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: usunięta tabela uzytkownik",
    wszystkie(
        zapytanie(4, sql_zawiera=r"DROP\s+TABLE\s+(IF\s+EXISTS\s+)?`?uzytkownik`?"),
        zapytanie_jak_wzor(4, "DROP TABLE uzytkownik"),
        sql_sprawdz("SELECT COUNT(*) FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'uzytkownik'", wartosc=0),
    ),
)

# Strona biuro.php
S = "biuro.php"
s_get = pobierz_php(S)
b_baner = blok(s_get, selektor="header")
b_lewy = blok(s_get, selektor="body > section", indeks=0)
b_srodek = blok(s_get, selektor="body > section", indeks=1)
b_prawy = blok(s_get, selektor="body > section", indeks=2)
b_dane = blok(s_get, selektor="body > section", indeks=3)
b_stopka = blok(s_get, selektor="footer")
ZDJECIA = sql_wiersze("SELECT nazwaPliku, podpis FROM zdjecia ORDER BY podpis")
NIEDOSTEPNE = sql_wiersze("SELECT cel, dataWyjazdu FROM wycieczki WHERE dostepna = 0")


def _nazwy_znaczace():
    """Odrzuca nazwy zmiennych i funkcji PHP typu $a, $x, $x1 (dozwolone: licznik pętli i wyjątek)."""
    nazwy = re.findall(r"\$(\w+)|\bfunction\s+(\w+)", sprawdzarka._wyciagnij_kod_php(S) or "")
    zle = sorted({n for para in nazwy for n in para if re.fullmatch(r"[A-Za-z_]\d*", n)} - set("ijke"))
    return not zle, f"nic nieznaczące nazwy: {', '.join(zle)}"


# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Witryna zapisana w pliku PHP o nazwie biuro", plik_istnieje(S))
kryterium("R.2.2", "<!DOCTYPE html>, lang='pl', jawne kodowanie polskich znaków", html5(s_get))
kryterium("R.2.3", "Tytuł strony 'Poznaj Europę'", html_tytul(s_get, "Poznaj Europę"))
kryterium(
    "R.2.4",
    "Układ: baner, blok lewy, środkowy, prawy, dane i stopka (znaczniki sekcji)",
    wszystkie(*((b.tag is not None, "brak jednego z bloków (baner, lewy, środkowy, prawy, dane, stopka)") for b in (b_baner, b_lewy, b_srodek, b_prawy, b_dane, b_stopka))),
)
kryterium(
    "R.2.5",
    "h1 'BIURO PODRÓŻY' w banerze; h2 'Promocje' / 'W tym roku jedziemy do...' / 'Kontakt' w blokach lewym, środkowym i prawym; h3 'W poprzednich latach byliśmy...' w bloku dane; przynajmniej jeden paragraf",
    wszystkie(
        html_tekst(b_baner, "h1", "BIURO PODRÓŻY"),
        html_tekst(b_lewy, "h2", "Promocje"),
        html_tekst(b_srodek, "h2", "W tym roku jedziemy do..."),
        html_tekst(b_prawy, "h2", "Kontakt"),
        html_tekst(b_dane, "h3", "W poprzednich latach byliśmy..."),
        html_element(s_get, "p"),
    ),
)
kryterium("R.2.6", "W bloku z danymi jedna lista numerowana (ol, li)", wszystkie(html_element(b_dane, "ol", dokladnie=1), html_element(b_dane, "ol li")))
kryterium("R.2.7", "W bloku lewym tabela o 2 kolumnach i 3 wierszach", html_tabela(b_lewy, wierszy=3, kolumn=2, wymagaj_td=True))
kryterium("R.2.8", "W bloku środkowym przynajmniej jeden obraz z tekstem alternatywnym", html_znacznik(b_srodek, "img", {"alt": None}))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium("R.3.2", "Odnośnik 'napisz do nas' z adresem mailto:biuro@wycieczki.pl", html_link(s_get, href="mailto:biuro@wycieczki.pl", tekst="napisz do nas"))
kryterium("R.3.3", "Działające połączenie z styl9.css, formatowanie jedynie z tego arkusza", html_arkusz_css(s_get, "styl9.css", tylko_zewnetrzny=True, sprawdz_selektory=True))

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Georgia, text-align center", wszystkie(css("styl9.css", "*", "font-family", "Georgia"), css("styl9.css", "*", "text-align", "center")))
kryterium(
    "R.4.2",
    "Tło: baner i stopka #BA6B6C; lewy i prawy #EF9A9A; dane i środkowy MistyRose",
    wszystkie(
        css_dla("styl9.css", b_baner, "background-color", "#BA6B6C"),
        css_dla("styl9.css", b_stopka, "background-color", "#BA6B6C"),
        css_dla("styl9.css", b_lewy, "background-color", "#EF9A9A"),
        css_dla("styl9.css", b_prawy, "background-color", "#EF9A9A"),
        css_dla("styl9.css", b_dane, "background-color", "MistyRose"),
        css_dla("styl9.css", b_srodek, "background-color", "MistyRose"),
    ),
)
kryterium("R.4.3", "Biały kolor czcionki: baner i stopka", wszystkie(css_dla("styl9.css", b_baner, "color", "white"), css_dla("styl9.css", b_stopka, "color", "white")))
kryterium(
    "R.4.4",
    "Szerokość: lewy i prawy 20%, środkowy 60%, selektor table 80%",
    wszystkie(css_dla("styl9.css", b_lewy, "width", "20%", akceptuj_flex_grid=True), css_dla("styl9.css", b_prawy, "width", "20%", akceptuj_flex_grid=True), css_dla("styl9.css", b_srodek, "width", "60%", akceptuj_flex_grid=True), css("styl9.css", "table", "width", "80%")),
)
kryterium(
    "R.4.5",
    "Wysokość: bloki lewy, środkowy i prawy 500px; selektor img 120px",
    wszystkie(css_dla("styl9.css", b_lewy, "height", "500px"), css_dla("styl9.css", b_srodek, "height", "500px"), css_dla("styl9.css", b_prawy, "height", "500px"), css("styl9.css", "img", "height", "120px")),
)
kryterium(
    "R.4.6",
    "Padding: baner i stopka 7px, blok z danymi 50px; margin: obraz 7px, tabela auto",
    wszystkie(css_dla("styl9.css", b_baner, "padding", "7px"), css_dla("styl9.css", b_stopka, "padding", "7px"), css_dla("styl9.css", b_dane, "padding", "50px"), css("styl9.css", "img", "margin", "7px"), css("styl9.css", "table", "margin", ["auto", "0 auto"])),
)
kryterium("R.4.7", "ol: list-style-type upper-roman; li: text-align left", wszystkie(ktorykolwiek(css("styl9.css", "ol", "list-style-type", "upper-roman"), css("styl9.css", "ol", "list-style", "upper-roman")), css("styl9.css", "li", "text-align", "left")))
kryterium("R.4.8", "Tabela: obramowanie 1px solid Maroon", css("styl9.css", "table", "border", "1px solid Maroon"))
kryterium("R.4.9", "Obraz: box-shadow 7px 7px 7px DimGray", css("styl9.css", "img", "box-shadow", "7px 7px 7px DimGray"))
kryterium("R.4.10", "h2::first-letter: font-size 170%, kolor Maroon", wszystkie(css("styl9.css", "h2::first-letter", "font-size", "170%"), css("styl9.css", "h2::first-letter", "color", "Maroon")))

# R.5 Skrypty PHP
kryterium("R.5.1", "Połączenie z serwerem bazy danych i wybór bazy podroze", php_polaczenie(S, "podroze"))
kryterium("R.5.2", "Ostatnią operacją na bazie jest zamknięcie połączenia", php_zamkniecie(S))
kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 1 lub skrypt 2 wysyła zapytanie 2",
    wszystkie(
        php_ok(s_get),
        ktorykolwiek(
            kod_php(S, r"SELECT\s+`?nazwaPliku`?\s*,\s*`?podpis`?\s+FROM\s+`?zdjecia`?"),
            kod_php(S, r"SELECT\s+`?cel`?\s*,\s*`?dataWyjazdu`?\s+FROM\s+`?wycieczki`?\s+WHERE\s+`?dostepna`?"),
        ),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla obrazy: pole nazwaPliku jest źródłem obrazu, pole podpis tekstem alternatywnym (9 obrazów)",
    wszystkie(
        html_element(b_srodek, "img", dokladnie=9),
        html_wartosci(b_srodek, "img", [nazwa for nazwa, _ in ZDJECIA], atrybut="src"),
        html_wartosci(b_srodek, "img", [podpis for _, podpis in ZDJECIA], atrybut="alt"),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 1 definiuje atrybut title każdego obrazu z tekstem z pola podpis",
    wszystkie(html_element(b_srodek, "img", dokladnie=9), html_wartosci(b_srodek, "img", [podpis for _, podpis in ZDJECIA], atrybut="title")),
)
kryterium(
    "R.5.6",
    "Skrypt 2 wyświetla każdy zwrócony wiersz w elemencie listy: 'Dnia <data> pojechaliśmy do <cel>' (3 elementy)",
    wszystkie(
        html_element(b_dane, "ol li", dokladnie=3),
        html_wartosci(b_dane, "ol li", [f"Dnia {data} pojechaliśmy do {cel}" for cel, data in NIEDOSTEPNE], kolejnosc=False),
    ),
)
kryterium("R.5.7", "Zastosowana zmienna oraz znaczące nazewnictwo (nazwy typu $a, $x są błędem)", wszystkie(php_zmienna(S), _nazwy_znaczace()))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
