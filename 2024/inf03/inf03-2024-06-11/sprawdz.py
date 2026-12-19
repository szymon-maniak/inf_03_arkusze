import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2024-06-11", baza="hodowla")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy hodowla udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: imie i miot dla świnek urodzonych w lipcu (Ed C4, Tikka C4, Frania C4)",
    zapytanie(
        1,
        wierszy=3,
        kolumn=2,
        nazwy_kolumn=["imie", "miot"],
        wszystkie_wiersze=[
            ("Ed", "C4"),
            ("Tikka", "C4"),
            ("Frania", "C4"),
        ],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: unikalne data_ur, miot, rasa dla id rasy = 1 (2022-06-02, I5, peruwianka)",
    zapytanie(
        2,
        wierszy=1,
        kolumn=3,
        nazwy_kolumn=["data_ur", "miot", "rasa"],
        wszystkie_wiersze=[("2022-06-02", "I5", "peruwianka")],
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: imie, cena, opis świnek dla rasy_id = 1 (4 wiersze: Cindy, Wendy, Mała, Lola)",
    zapytanie(
        3,
        wierszy=4,
        kolumn=3,
        nazwy_kolumn=["imie", "cena", "opis"],
        zawiera_wiersz=[
            ("Cindy", 200, None),
            ("Wendy", 200, None),
            ("Mała", 250, None),
            ("Lola", 200, None),
        ],
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: wszystkie 13 nazw ras z tabeli rasy",
    zapytanie(
        4,
        wierszy=13,
        kolumn=1,
        nazwy_kolumn=["rasa"],
        zawiera_wiersz=[("peruwianka",), ("american",), ("crested",), ("skinny",)],
    ),
)

# Pobranie trzech podstron PHP
s_per = pobierz_php("peruwianka.php")
s_ame = pobierz_php("american.php")
s_cre = pobierz_php("crested.php")

# Bloki strony peruwianka.php
b_baner = blok(s_per, selektor="header")
b_stopka = blok(s_per, selektor="footer")
b_menu = blok(s_per, zawiera_tekst="Rasa Peruwianka")
b_glowny = blok(s_per, zawiera_tekst="Świnki w tym miocie")
b_prawy = blok(s_per, zawiera_tekst="Poznaj wszystkie rasy")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "crested.jpg skadrowano do dokładnych wymiarów 500x330 px (format JPG)",
    obraz("crested.jpg", 500, 330, format="JPG"),
)
kryterium(
    "R.2.2",
    "peruwianka.php: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(plik_istnieje("peruwianka.php"), html5(s_per)),
)
kryterium("R.2.3", "Tytuł strony 'Hodowla świnek morskich'", html_tytul(s_per, "Hodowla świnek morskich"))
kryterium(
    "R.2.4",
    "Podział strony na baner, menu, główny, prawy i stopkę ze znacznikami semantycznymi HTML5",
    wszystkie(
        html_semantyczne(s_per, ["header", "footer"]),
        ktorykolwiek(
            html_semantyczne(s_per, ["nav"]),
            html_semantyczne(s_per, ["main"]),
            html_semantyczne(s_per, ["section"]),
            html_semantyczne(s_per, ["aside"]),
        ),
        html_element(b_menu, "a", min_ile=3),
        html_element(b_glowny, "img"),
        html_element(b_prawy, "ol"),
    ),
)
kryterium(
    "R.2.5",
    "Nagłówki h1/h2/h3 oraz paragraf z numerem zdającego w stopce",
    wszystkie(
        html_tekst(b_baner, "h1", "Hodowla świnek morskich - zamów świnkowe maluszki"),
        html_tekst(b_glowny, "h2", "Świnki w tym miocie"),
        html_tekst(b_prawy, "h3", "Poznaj wszystkie rasy świnek morskich"),
        html_tekst(b_stopka, "p", "Stronę wykonał:"),
    ),
)
kryterium(
    "R.2.6",
    "W prawym bloku jedna lista numerowana <ol> z elementami <li>",
    wszystkie(
        html_element(b_prawy, "ol", dokladnie=1),
        html_element(b_prawy, "ol > li", min_ile=1),
    ),
)
kryterium(
    "R.2.7",
    "W bloku głównym obraz peruwianka.jpg z alt='Świnka morska rasy peruwianka'",
    wszystkie(
        html_atrybut(b_glowny, "img", "src", "peruwianka.jpg"),
        html_atrybut(b_glowny, "img[src='peruwianka.jpg']", "alt", "Świnka morska rasy peruwianka", tolerancyjnie=True),
    ),
)
kryterium("R.2.8", "W bloku głównym umieszczono linię poziomą <hr>", html_element(b_glowny, "hr", min_ile=1))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "Odnośnik 'Rasa Peruwianka' prowadzi do peruwianka.php",
    html_link(s_per, href="peruwianka.php", tekst="Rasa Peruwianka"),
)
kryterium(
    "R.3.3",
    "Odnośnik 'Rasa American' -> american.php lub 'Rasa Crested' -> crested.php",
    ktorykolwiek(
        html_link(s_per, href="american.php", tekst="Rasa American"),
        html_link(s_per, href="crested.php", tekst="Rasa Crested"),
    ),
)
kryterium(
    "R.3.4",
    "Na american.php obraz american.jpg (alt='Świnka morska rasy american') i dane rasy american",
    wszystkie(
        plik_istnieje("american.php"),
        html_atrybut(s_ame, "img", "src", "american.jpg"),
        html_atrybut(s_ame, "img[src='american.jpg']", "alt", "Świnka morska rasy american", tolerancyjnie=True),
        html_tekst(s_ame, None, ["Rasa: american", "H4", "Crejzy", "Biała", "Lucy"]),
    ),
)
kryterium(
    "R.3.5",
    "Na crested.php obraz crested.jpg (alt='Świnka morska rasy crested') i dane rasy crested",
    wszystkie(
        plik_istnieje("crested.php"),
        html_atrybut(s_cre, "img", "src", "crested.jpg"),
        html_atrybut(s_cre, "img[src='crested.jpg']", "alt", "Świnka morska rasy crested", tolerancyjnie=True),
        html_tekst(s_cre, None, ["Rasa: crested", "G3", "Bąbelek", "Lulu"]),
    ),
)
kryterium(
    "R.3.6",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_per, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Helvetica", css("styl.css", "*", "font-family", "Helvetica"))
kryterium(
    "R.4.2",
    "Tło SaddleBrown (baner, stopka) oraz Peru (menu, blok prawy)",
    wszystkie(
        css_dla("styl.css", b_baner, "background-color", "SaddleBrown"),
        css_dla("styl.css", b_stopka, "background-color", "SaddleBrown"),
        css_dla("styl.css", b_menu, "background-color", "Peru"),
        css_dla("styl.css", b_prawy, "background-color", "Peru"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki white (baner, stopka, blok prawy) oraz #DDD dla selektora a",
    wszystkie(
        css_dla("styl.css", b_baner, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white"),
        css_dla("styl.css", b_prawy, "color", "white"),
        css("styl.css", "a", "color", "#DDD"),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość: menu 40px, główny 700px, prawy 760px",
    wszystkie(
        css_dla("styl.css", b_menu, "height", "40px"),
        css_dla("styl.css", b_glowny, "height", "700px"),
        css_dla("styl.css", b_prawy, "height", "760px"),
    ),
)
kryterium(
    "R.4.5",
    "Szerokość: główny i menu 80%, prawy 20%",
    wszystkie(
        css_dla("styl.css", b_glowny, "width", "80%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_menu, "width", "80%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "width", "20%", akceptuj_flex_grid=True),
    ),
)
kryterium(
    "R.4.6",
    "text-align center (baner, stopka), font-size 120% (główny), 140% i text-decoration none (a)",
    wszystkie(
        css_dla("styl.css", b_baner, "text-align", "center"),
        css_dla("styl.css", b_stopka, "text-align", "center"),
        css_dla("styl.css", b_glowny, "font-size", "120%"),
        css("styl.css", "a", "font-size", "140%"),
        css("styl.css", "a", "text-decoration", "none"),
    ),
)
kryterium(
    "R.4.7",
    "padding 7px (baner, stopka), padding-top 20px (menu), padding-left 90px (a), margin 30px (img)",
    wszystkie(
        css_dla("styl.css", b_baner, "padding", "7px"),
        css_dla("styl.css", b_stopka, "padding", "7px"),
        css_dla("styl.css", b_menu, "padding-top", "20px"),
        css("styl.css", "a", "padding-left", "90px"),
        css("styl.css", "img", "margin", "30px"),
    ),
)
kryterium(
    "R.4.8",
    "Blok główny: overflow auto lub scroll",
    css_dla("styl.css", b_glowny, "overflow", ("auto", "scroll")),
)
kryterium("R.4.9", "Selektor img: float left", css("styl.css", "img", "float", "left"))
kryterium(
    "R.4.10",
    "a:hover: color white",
    css("styl.css", ["a:hover", "nav a:hover"], "color", "white"),
)

# R.5 Skrypt połączenia z bazą
kryterium(
    "R.5.1",
    "Skrypty PHP bez błędów wykonania, połączenie z bazą hodowla",
    wszystkie(
        php_ok(s_per),
        php_ok(s_ame),
        php_ok(s_cre),
        php_polaczenie("peruwianka.php", "hodowla"),
    ),
)
kryterium("R.5.2", "Zamknięcie połączenia z bazą", php_zamkniecie("peruwianka.php"))
kryterium(
    "R.5.3",
    "Skrypt 1 (zap. 4) lub skrypt 2 (zap. 2) lub skrypt 3 (zap. 3)",
    ktorykolwiek(
        kod_php("peruwianka.php", r"SELECT\s+`?rasa`?\s+FROM\s+`?rasy`?"),
        kod_php("peruwianka.php", r"DISTINCT.+data_ur.+miot.+rasa"),
        kod_php("peruwianka.php", r"SELECT.+imie.+cena.+opis.+FROM\s+`?swinki`?"),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla w bloku prawym 13 ras świnek morskich",
    wszystkie(
        html_element(b_prawy, "ol li", dokladnie=13),
        html_tekst(b_prawy, "ol li", ["peruwianka", "szetlandzka", "american", "crested", "skinny"]),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 2 wyświetla w bloku głównym rasę świnki ('Rasa: peruwianka')",
    html_tekst(b_glowny, "h2", "Rasa: peruwianka"),
)
kryterium(
    "R.5.6",
    "Skrypt 2 wyświetla datę urodzenia i oznaczenie miotu (2022-06-02, I5)",
    wszystkie(
        html_tekst(b_glowny, "p", "Data urodzenia: 2022-06-02"),
        html_tekst(b_glowny, "p", "Oznaczenie miotu: I5"),
    ),
)
kryterium(
    "R.5.7",
    "Skrypt 3 wyświetla w bloku głównym imię i cenę 4 świnek (Cindy, Wendy, Mała, Lola)",
    html_tekst(b_glowny, "h3", ["Cindy - 200 zł", "Wendy - 200 zł", "Mała - 250 zł", "Lola - 200 zł"]),
)
kryterium(
    "R.5.8",
    "Skrypt 3 wyświetla opis każdej świnki z bazy",
    html_tekst(b_glowny, "p", ["Biała z lekko płowymi włoskami", "Czarno - biała"]),
)
kryterium(
    "R.5.9",
    "Skrypt 1 lub 3 zapisano w oparciu o pętlę (while/for/foreach)",
    kod_php("peruwianka.php", r"\b(while|for|foreach)\s*\("),
)
recznie("R.5.10", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
