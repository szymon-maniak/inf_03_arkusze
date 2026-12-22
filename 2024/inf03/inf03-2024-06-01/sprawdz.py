import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2024-06-01", baza="motory", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy motory udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: nazwy wycieczek z początkiem w Muszynie lub Wieliczce (2 rekordy)",
    wszystkie(
        zapytanie(
            1,
            wierszy=2,
            kolumn=1,
            wszystkie_wiersze=[
                ("Dolina Popradu",),
                ("Alter-Zakopianka",),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            1,
            "SELECT nazwa FROM wycieczki WHERE poczatek IN ('Muszyna', 'Wieliczka')",
            przed="INSERT INTO wycieczki (zdjecia_id, nazwa, opis, poczatek, koniec) VALUES (2, 'Solna', 'Test', 'Wieliczka', 'Bochnia'), (5, 'Tatry', 'Test', 'Zakopane', 'Bochnia')",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa, opis, poczatek z wycieczki i zrodlo ze zdjecia (10 rekordów)",
    wszystkie(
        zapytanie(
            2,
            wierszy=10,
            kolumn=4,
            nazwy_kolumn=["nazwa", "opis", "poczatek", "zrodlo"],
            zawiera_wiersz=[
                ("Pętla Bieszczadzka", None, "Lesko", "droga1"),
                ("Szlak Orlich Gniazd", None, "Olkusz", "droga5"),
            ],
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT nazwa, opis, poczatek, zrodlo FROM wycieczki JOIN zdjecia ON zdjecia.id = zdjecia_id",
            przed="INSERT INTO wycieczki (zdjecia_id, nazwa, opis, poczatek, koniec) VALUES (2, 'Solna', 'Test', 'Wieliczka', 'Bochnia'), (5, 'Tatry', 'Test', 'Zakopane', 'Bochnia')",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: liczba wycieczek w tabeli wycieczki (wartość 10)",
    wszystkie(
        zapytanie(3, wartosc=10),
        zapytanie_jak_wzor(3, "SELECT COUNT(*) FROM wycieczki", przed="DELETE FROM wycieczki WHERE id = 3"),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie kolumny ocena typu całkowitego do tabeli wycieczki",
    wszystkie(
        zapytanie(4),
        sql_tabela_istnieje("wycieczki", kolumny={"ocena": "int"}),
    ),
)

# Bloki strony
strona = pobierz_php("motor.php")
b_baner = blok(strona, selektor="header")
b_stopka = blok(strona, selektor="footer")
b_lewy = blok(strona, zawiera_tekst="Gdzie pojechać")
b_prawy1 = blok(strona, zawiera_tekst="Co kupić")
b_prawy2 = blok(strona, zawiera_tekst="Statystyki")
WYCIECZKI = sql_wiersze("SELECT nazwa, opis, poczatek, zrodlo FROM wycieczki JOIN zdjecia ON zdjecia.id = zdjecia_id")
MOTOR = "img[src='motor.png']"
SEMANTYCZNE = ["main", "section", "article", "aside", "nav"]


def _blok_semantyczny(b):
    """Czy blok jest semantycznym znacznikiem HTML5 albo blokiem div zagnieżdżonym w takim znaczniku?"""
    ok = b.tag is not None and (b.tag.name in SEMANTYCZNE or b.tag.find_parent(SEMANTYCZNE) is not None)
    return ok, f"blok nie jest semantycznym znacznikiem sekcji: {b.opis}"


# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "droga1.jpg przeskalowano do szerokości 640 px i wysokości 480 px (± 5 px)",
    wszystkie(
        obraz("droga1.jpg", szerokosc=640, format="JPG"),
        obraz("droga1.jpg", wysokosc=480, tolerancja=5),
    ),
)
kryterium(
    "R.2.2",
    "motor.php: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(plik_istnieje("motor.php"), html5(strona)),
)
kryterium("R.2.3", "Tytuł strony 'Motocykle'", html_tytul(strona, "Motocykle"))
kryterium(
    "R.2.4",
    "Podział strony na bloki (baner, lewy, dwa prawe, stopka) ze znacznikami semantycznymi HTML5",
    wszystkie(
        html_semantyczne(strona, ["header", "footer"]),
        *(_blok_semantyczny(b) for b in (b_lewy, b_prawy1, b_prawy2)),
        html_element(b_lewy, "h2"),
        html_element(b_prawy1, "h2"),
        html_element(b_prawy2, "h2"),
    ),
)
kryterium(
    "R.2.5",
    "Nagłówki h1/h2, trzy paragrafy w drugim bloku prawym i paragraf z numerem zdającego w stopce",
    wszystkie(
        html_tekst(b_baner, "h1", "Motocykle - moja pasja"),
        html_tekst(b_lewy, "h2", "Gdzie pojechać"),
        html_tekst(b_prawy1, "h2", "Co kupić"),
        html_tekst(b_prawy2, "h2", "Statystyki"),
        html_element(b_prawy2, "p", min_ile=3),
        html_podpis(b_stopka, "p", "Stronę wykonał:"),
    ),
)
kryterium(
    "R.2.6",
    "W bloku lewym lista definicji <dl> z co najmniej jednym <dt> i <dd>",
    wszystkie(
        html_element(b_lewy, "dl", min_ile=1),
        html_element(b_lewy, "dl dt", min_ile=1),
        html_element(b_lewy, "dl dd", min_ile=1),
    ),
)
kryterium(
    "R.2.7",
    "W pierwszym bloku prawym jedna lista numerowana <ol> z pięcioma elementami <li>",
    wszystkie(
        html_element(b_prawy1, "ol", dokladnie=1),
        html_element(b_prawy1, "ol > li", dokladnie=5),
    ),
)
kryterium(
    "R.2.8",
    "W body poza blokami obraz motor.png z tekstem alternatywnym 'motocykl'",
    wszystkie(
        html_atrybut(strona, "body > img", "src", "motor.png"),
        html_atrybut(strona, "body > img[src='motor.png']", "alt", "motocykl", tolerancyjnie=True),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "Co najmniej jeden odnośnik 'zobacz zdjęcie' prowadzący do droga1.jpg ÷ droga5.jpg",
    ktorykolwiek(*(html_link(strona, href=f"droga{i}.jpg", tekst="zobacz zdjęcie") for i in range(1, 6))),
)
kryterium(
    "R.3.3",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(strona, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Verdana", css("styl.css", "*", "font-family", "Verdana"))


def _tlo_rgba_lub_opacity(el, rgba, rgb, op):
    return ktorykolwiek(
        css_dla("styl.css", el, "background-color", rgba),
        wszystkie(
            css_dla("styl.css", el, "background-color", rgb),
            css_dla("styl.css", el, "opacity", (str(op), str(op).lstrip("0"))),
        ),
    )


kryterium(
    "R.4.2",
    "Tło rgba(60,120,160,0.9) (baner, stopka), rgba(0,100,0,0.6) (lewy, prawe), kolor biały (baner, stopka, a)",
    wszystkie(
        _tlo_rgba_lub_opacity(b_baner, "rgba(60, 120, 160, 0.9)", "rgb(60, 120, 160)", 0.9),
        _tlo_rgba_lub_opacity(b_stopka, "rgba(60, 120, 160, 0.9)", "rgb(60, 120, 160)", 0.9),
        _tlo_rgba_lub_opacity(b_lewy, "rgba(0, 100, 0, 0.6)", "rgb(0, 100, 0)", 0.6),
        _tlo_rgba_lub_opacity(b_prawy1, "rgba(0, 100, 0, 0.6)", "rgb(0, 100, 0)", 0.6),
        _tlo_rgba_lub_opacity(b_prawy2, "rgba(0, 100, 0, 0.6)", "rgb(0, 100, 0)", 0.6),
        css_dla("styl.css", b_baner, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white"),
        css_dla("styl.css", strona, "color", "white", selektor_html="a", wszystkie=True),
    ),
)
kryterium(
    "R.4.3",
    "Wysokość: blok lewy 600px, oba prawe 300px",
    wszystkie(
        css_dla("styl.css", b_lewy, "height", "600px"),
        css_dla("styl.css", b_prawy1, "height", "300px"),
        css_dla("styl.css", b_prawy2, "height", "300px"),
    ),
)
kryterium(
    "R.4.4",
    "Szerokość: lewy 75%, oba prawe 15%, jedynie obraz motor.png 70%",
    wszystkie(
        css_dla("styl.css", b_lewy, "width", "75%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy1, "width", "15%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy2, "width", "15%", akceptuj_flex_grid=True),
        css_tylko_dla("styl.css", strona, "width", "70%", selektor_html=MOTOR, poza="img"),
    ),
)
kryterium(
    "R.4.5",
    "Selektory h1 i h2: text-align center, font-style italic",
    wszystkie(
        css("styl.css", "h1", "text-align", "center"),
        css("styl.css", "h1", "font-style", ("italic", "oblique")),
        css("styl.css", "h2", "text-align", "center"),
        css("styl.css", "h2", "font-style", ("italic", "oblique")),
    ),
)
kryterium(
    "R.4.6",
    "padding 10px (baner, stopka), margin 2% (lewy), margin 1% (oba prawe)",
    wszystkie(
        css_dla("styl.css", b_baner, "padding", "10px"),
        css_dla("styl.css", b_stopka, "padding", "10px"),
        css_dla("styl.css", b_lewy, "margin", "2%"),
        css_dla("styl.css", b_prawy1, "margin", "1%"),
        css_dla("styl.css", b_prawy2, "margin", "1%"),
    ),
)
kryterium(
    "R.4.7",
    "Blok lewy overflow auto/scroll, font-size 150% (baner) i 120% (lewy)",
    wszystkie(
        css_dla("styl.css", b_lewy, "overflow", ("auto", "scroll")),
        css_dla("styl.css", b_baner, "font-size", "150%"),
        css_dla("styl.css", b_lewy, "font-size", "120%"),
    ),
)
kryterium(
    "R.4.8",
    "Obraz motor.png: display block, position absolute, left 15% oraz za blokami (ujemny z-index)",
    wszystkie(
        css_dla("styl.css", strona, "display", "block", selektor_html="img[src='motor.png']"),
        css_dla("styl.css", strona, "position", "absolute", selektor_html="img[src='motor.png']"),
        css_dla("styl.css", strona, "left", "15%", selektor_html="img[src='motor.png']"),
        css_dla(
            "styl.css",
            strona,
            "z-index",
            ("-1", "-2", "-5", "-10", "-99", "-100", "-999", "-1000"),
            selektor_html="img[src='motor.png']",
        ),
    ),
)
kryterium(
    "R.4.9",
    "Cień bloku (box-shadow: 10px 10px 7px DimGray) dla lewego lub prawego bloku",
    ktorykolwiek(
        css_dla("styl.css", b_lewy, "box-shadow", "10px 10px 7px DimGray"),
        css_dla("styl.css", b_prawy1, "box-shadow", "10px 10px 7px DimGray"),
        css_dla("styl.css", b_prawy2, "box-shadow", "10px 10px 7px DimGray"),
    ),
)
kryterium(
    "R.4.10",
    "dt: color white, dd: padding 1%, dd:hover: background-color LightGreen",
    wszystkie(
        css_dla("styl.css", b_lewy, "color", "white", selektor_html="dt", wszystkie=True),
        css_dla("styl.css", b_lewy, "padding", "1%", selektor_html="dd", wszystkie=True),
        css_dla("styl.css", b_lewy, "background-color", "LightGreen", selektor_html="dd", pseudoklasa="hover", wszystkie=True),
    ),
)

# R.5 Skrypt połączenia z bazą
kryterium(
    "R.5.1",
    "Skrypt PHP bez błędów wykonania, połączenie z bazą motory",
    wszystkie(php_ok(strona), php_polaczenie("motor.php", "motory")),
)
kryterium("R.5.2", "Zamknięcie połączenia z bazą", php_zamkniecie("motor.php"))
kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 2 lub skrypt 2 zapytanie 3",
    ktorykolwiek(
        kod_php("motor.php", r"SELECT[^;]+FROM\s+`?wycieczki`?[^;]*JOIN\s+`?zdjecia"),
        kod_php("motor.php", r"SELECT[^;]+FROM\s+`?(wycieczki|zdjecia)`?\s*,\s*`?(wycieczki|zdjecia)`?\s+WHERE"),
        kod_php("motor.php", r"SELECT\s+COUNT\s*\([^;]+FROM\s+`?wycieczki"),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla '<nazwa>, rozpoczyna się w <poczatek>,' z bazy",
    wszystkie(
        html_element(b_lewy, "dl dt", dokladnie=10),
        html_wartosci(b_lewy, "dl dt", [f"{nazwa}, rozpoczyna się w {poczatek}," for nazwa, _, poczatek, _ in WYCIECZKI], dokladnie=False, kolejnosc=False),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 1 wyświetla odnośnik do zdjęcia pobranego z bazy z dopisanym .jpg",
    wszystkie(
        kod_php("motor.php", r"\.jpg"),
        html_element(b_lewy, "dl dt a", dokladnie=10),
        html_wartosci(b_lewy, "dl dt a", [f"{zrodlo}.jpg" for *_, zrodlo in WYCIECZKI], atrybut="href", kolejnosc=False),
        html_tekst(b_lewy, "dl dt a", "zobacz zdjęcie", wszystkie=True),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt 1 wyświetla opis pobrany z bazy",
    wszystkie(
        html_element(b_lewy, "dl dd", dokladnie=10),
        html_wartosci(b_lewy, "dl dd", [opis for _, opis, _, _ in WYCIECZKI], kolejnosc=False),
    ),
)
kryterium(
    "R.5.7",
    "Skrypt 2 wyświetla 'Wpisanych wycieczek:' i wartość pobraną zapytaniem (10)",
    html_tekst(b_prawy2, "p", re.compile(r"Wpisanych wycieczek:?\s*10(?!\d)", re.I)),
)
recznie("R.5.8", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
