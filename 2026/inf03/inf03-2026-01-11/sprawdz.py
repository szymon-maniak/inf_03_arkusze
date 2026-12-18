import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-01-11", baza="kino")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy kino udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: 11 filmów o czasie trwania >= 100 min (id_filmu, tytul, rok_produkcji, czas_trwania)",
    zapytanie(1, wierszy=11, kolumn=4),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: imię, nazwisko, plik_awatara dla id_aktora = 3 (Jerzy, Pasek, awatar_3.jpg)",
    zapytanie(2, wierszy=1, kolumn=3, wszystkie_wiersze=[("Jerzy", "Pasek", "awatar_3.jpg")]),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: wszyscy aktorzy (>=10 rekordów) posortowani po nazwisku i imieniu",
    zapytanie(3, min_wierszy=10),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: 11 filmów z aktorem o id_aktora = 3 (id_filmu, tytul, rok_produkcji)",
    zapytanie(4, wierszy=11, kolumn=3),
)
kryterium(
    "R.1.7",
    "Zapytanie 5: liczba filmów na aktora (9 rekordów, alias liczba_filmow)",
    zapytanie(
        5,
        wierszy=9,
        kolumn=2,
        nazwy_kolumn={1: "liczba_filmow"},
        wszystkie_wiersze=[
            (1, 8), (2, 9), (3, 11), (4, 10), (5, 9),
            (6, 8), (7, 11), (9, 11), (10, 7),
        ],
        kolejnosc=False,
    ),
)

strona = pobierz_php("index.php")
strona_aktor3 = pobierz_php("aktor.php", get={"id": "3"})
strona_aktor8 = pobierz_php("aktor.php", get={"id": "8"})

b_nagl1 = blok(strona, selektor="header", indeks=0)
b_nagl2 = blok(strona, selektor="header", indeks=1)
b_main = blok(strona, selektor="main")
b_footer = blok(strona, selektor="footer")
b_aktor1 = blok(strona, zawiera_tekst="Jerzy Pasek")
b_aktorzy = rodzic(b_aktor1, "blok wszystkich aktorów")
b_aktor_strona = blok(strona_aktor3, zawiera_tekst="Jerzy Pasek")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "index.php lub aktor.php: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    ktorykolwiek(
        html5(strona, wymagaj_charset=False, wymagaj_head_body=False),
        html5(strona_aktor3, wymagaj_charset=False, wymagaj_head_body=False),
    ),
)
kryterium(
    "R.2.2",
    "W head kodowanie polskich znaków i tytuł 'Lista aktorów | KinoTEKA' lub 'Informacje o aktorze | KinoTEKA'",
    ktorykolwiek(
        wszystkie(
            html5(strona, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
            html_tytul(strona, "Lista aktorów | KinoTEKA"),
        ),
        wszystkie(
            html5(strona_aktor3, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
            html_tytul(strona_aktor3, "Informacje o aktorze | KinoTEKA"),
        ),
    ),
)
kryterium(
    "R.2.3",
    "Podział strony: 2x header, main, footer",
    wszystkie(
        html_element(strona, "header", min_ile=2),
        html_semantyczne(strona, ["header", "main", "footer"]),
    ),
)
kryterium(
    "R.2.4",
    "W main na index.php <h1> 'Najlepsi aktorzy tylko w naszym kinie'",
    html_tekst(b_main, "h1", "Najlepsi aktorzy tylko w naszym kinie"),
)
kryterium(
    "R.2.5",
    "W header1 <h2> 'KinoTEKA', w header2 <p> 'W naszej bazie znajdują się najlepsi aktorzy'",
    wszystkie(
        html_tekst(b_nagl1, "h2", "KinoTEKA"),
        html_tekst(b_nagl2, "p", "W naszej bazie znajdują się najlepsi aktorzy"),
    ),
)
kryterium("R.2.6", "W stopce <p> o treści 'Autor:' z numerem zdającego", html_tekst(b_footer, "p", "Autor:"))
kryterium(
    "R.2.7",
    "W header2 znacznik semantyczny <em>, w stopce <strong>",
    wszystkie(html_element(b_nagl2, "em"), html_element(b_footer, "strong")),
)
kryterium("R.2.8", "W main na index.php utworzony blok wszystkich aktorów", (b_aktorzy.tag is not None, "brak bloku wszystkich aktorów"))
kryterium(
    "R.2.9",
    "W bloku wszystkich aktorów co najmniej jeden blok pojedynczego aktora z <img> i <p>",
    wszystkie(html_element(b_aktor1, "img"), html_element(b_aktor1, "p")),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    ktorykolwiek(
        html_arkusz_css(strona, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(strona_aktor3, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)
kryterium("R.3.3", "Blok nagłówkowy 1 zawiera odnośnik do index.php", html_link(b_nagl1, href="index.php"))
kryterium(
    "R.3.4",
    "Kliknięcie bloku aktora otwiera aktor.php?id=... (sprawdzone dla 2 aktorów: id=3 i id=8)",
    wszystkie(
        html_link(b_main, href="aktor.php?id=3"),
        html_link(b_main, href="aktor.php?id=8"),
        php_ok(strona_aktor3),
        php_ok(strona_aktor8),
    ),
)
kryterium(
    "R.3.5",
    "Obrazy w blokach aktorów na index.php mają ustawione atrybuty alt i title",
    wszystkie(
        html_atrybut(b_aktor1, "img", "alt"),
        html_atrybut(b_aktor1, "img", "title"),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "*: font-family 'Gill Sans MT', 'Calibri'",
    css("styl.css", "*", "font-family", "Gill Sans MT, Calibri"),
)


def _sprawdz_r42():
    cechy = [
        css("styl.css", "body", "width", "90%"),
        css_dla("styl.css", b_nagl1, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_nagl2, "width", "60%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_aktor1, "width", "15em"),
        css_dla("styl.css", b_aktor_strona, "width", "25em"),
        css("styl.css", "img", "width", "90%"),
    ]
    ile = sum(1 for ok, _ in cechy if ok)
    if ile >= 4:
        return True, ""
    return False, f"spełniono tylko {ile}/6 ustawień szerokości (wymagane min. 4)"


kryterium("R.4.2", "Szerokości elementów (min. 4 z 6: body 90%, h1 40%, h2 60%, aktor 15em/25em, img 90%)", _sprawdz_r42())
kryterium(
    "R.4.3",
    "body lub blok wszystkich aktorów: margin 0 auto",
    ktorykolwiek(
        wszystkie(
            css("styl.css", "body", "margin-top", "0"),
            css("styl.css", "body", "margin-bottom", "0"),
            css("styl.css", "body", "margin-left", "auto"),
            css("styl.css", "body", "margin-right", "auto"),
        ),
        wszystkie(
            css_dla("styl.css", b_aktorzy, "margin-top", "0"),
            css_dla("styl.css", b_aktorzy, "margin-bottom", "0"),
            css_dla("styl.css", b_aktorzy, "margin-left", "auto"),
            css_dla("styl.css", b_aktorzy, "margin-right", "auto"),
        ),
    ),
)
kryterium("R.4.4", "Blok pojedynczego aktora: text-align center", css_dla("styl.css", b_aktor1, "text-align", "center"))
kryterium(
    "R.4.5",
    "Bloki pojedynczych aktorów ustawione obok siebie (float / inline-block / flex / grid)",
    ktorykolwiek(
        css_dla("styl.css", b_aktor1, "float", ("left", "right")),
        css_dla("styl.css", b_aktor1, "display", "inline-block"),
        css_dla("styl.css", b_aktorzy, "display", ("flex", "grid")),
    ),
)
kryterium("R.4.6", "Blok nagłówkowy 2: text-align right", css_dla("styl.css", b_nagl2, "text-align", "right"))
kryterium(
    "R.4.7",
    "Paragraf <p> wyłącznie w bloku pojedynczego aktora: font-size 125%",
    wszystkie(
        css_dla("styl.css", b_aktor1, "font-size", "125%", selektor_html="p"),
        nie_(
            css_dla("styl.css", b_footer, "font-size", "125%", selektor_html="p"),
            "font-size: 125% dotyczy również <p> w stopce",
        ),
    ),
)
kryterium("R.4.8", "Obraz: border-radius 50%", css("styl.css", "img", "border-radius", "50%"))
kryterium(
    "R.4.9",
    "Selektor a: color black i text-decoration none",
    wszystkie(
        css("styl.css", "a", "color", "black"),
        css("styl.css", "a", "text-decoration", "none"),
    ),
)
kryterium("R.4.10", "a:hover: color #E30613", css("styl.css", "a:hover", "color", "#E30613"))

# R.5 Skrypt połączenia z bazą
kryterium(
    "R.5.1",
    "Połączenie z bazą kino, zamknięcie połączenia oraz brak błędów PHP",
    wszystkie(
        php_ok(strona),
        php_ok(strona_aktor3),
        php_ok(strona_aktor8),
        ktorykolwiek(
            php_polaczenie("index.php", "kino", wymagaj_zamkniecia=True),
            php_polaczenie("aktor.php", "kino", wymagaj_zamkniecia=True),
        ),
    ),
)
kryterium("R.5.2", "Skrypt 1 wysyła zapytanie 3 (aktorzy posortowani po nazwisku i imieniu)", kod_php("index.php", r"FROM\s+`?aktorzy`?"))
kryterium(
    "R.5.3",
    "Skrypt 1 wyświetla obrazy oraz imiona i nazwiska wszystkich aktorów (>=10)",
    wszystkie(
        html_element(b_main, "img", min_ile=10),
        html_tekst(b_main, None, ["Jerzy Pasek", "Lorenzo Di Romano"]),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt 2 lub 3 na aktor.php filtruje zapytanie po $_GET['id']",
    wszystkie(kod_php("aktor.php", r"\$_GET"), kod_php("aktor.php", r"WHERE")),
)
kryterium(
    "R.5.5",
    "Skrypt 2 wyświetla na aktor.php pojedynczy blok aktora z obrazem i danymi",
    wszystkie(
        html_atrybut(strona_aktor3, "main img", "src", "awatar_3.jpg", zawiera=True),
        html_tekst(strona_aktor3, "main", "Jerzy Pasek"),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt 3: komunikat dla 0 filmów (Lorenzo) oraz dla >0 filmów (Jerzy)",
    wszystkie(
        html_tekst(strona_aktor8, "main", "Lorenzo nie znajduje się na listach obsady znanych nam produkcji."),
        html_tekst(strona_aktor3, "main", "Jerzy znajduje się na listach obsady 11 znanych nam produkcji."),
    ),
)
kryterium(
    "R.5.7",
    "Skrypt 3 wyświetla dokładną liczbę rekordów (11 dla Jerzego Paska)",
    html_tekst(strona_aktor3, "main", "11 znanych nam produkcji"),
)
recznie("R.5.8", "Zastosowana zmienna oraz nazwy wszystkich zmiennych znaczące (PL lub EN)")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
