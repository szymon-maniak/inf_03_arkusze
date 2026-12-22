import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2025-01-07", baza="wykaz", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy wykaz udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: 16 nazw województw małymi literami",
    wszystkie(
        zapytanie(1, wierszy=16, kolumn=1, tylko_male=True),
        zapytanie_jak_wzor(1, "SELECT LOWER(nazwa) FROM wojewodztwa"),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: liczba miast dla id_wojewodztwa = 1 (jedynie wartość 91)",
    wszystkie(
        zapytanie(2, wierszy=1, kolumn=1, wartosc=91),
        zapytanie_jak_wzor(
            2, "SELECT COUNT(nazwa) FROM miasta WHERE id_wojewodztwa = 1", przed="DELETE FROM miasta WHERE nazwa = 'Lubin'"
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: 15 miast zaczynających się od 'Lu' i ich województwa, posortowane",
    wszystkie(
        zapytanie(3, wierszy=15, kolumn=2),
        zapytanie_jak_wzor(
            3,
            "SELECT miasta.nazwa, wojewodztwa.nazwa FROM miasta JOIN wojewodztwa ON wojewodztwa.id = id_wojewodztwa "
            "WHERE miasta.nazwa LIKE 'Lu%' ORDER BY miasta.nazwa",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: 16 województw z liczbą miast, alias 'Liczba miast'",
    wszystkie(
        zapytanie(
            4,
            wierszy=16,
            kolumn=2,
            nazwy_kolumn={1: "Liczba miast"},
            zawiera_wiersz=[("DOLNOŚLĄSKIE", 91), ("KUJAWSKO-POMORSKIE", 52)],
        ),
        zapytanie_jak_wzor(
            4,
            "SELECT wojewodztwa.nazwa, COUNT(miasta.nazwa) FROM wojewodztwa JOIN miasta "
            "ON wojewodztwa.id = miasta.id_wojewodztwa GROUP BY wojewodztwa.nazwa",
        ),
    ),
)

# Przygotowanie bloków strony (GET i POST)
strona_get = pobierz_php("index.php")
strona_lu = wyslij_formularz("index.php", "Lu")
strona_po = wyslij_formularz("index.php", "Po")

b_lewy_gorny = blok(strona_get, zawiera_selektor="form")
b_prawy = blok(strona_get, zawiera_selektor="h1")
b_lewy_dolny = blok(strona_get, zawiera_tekst="Egzamin INF.03")
b_prawy_lu = blok(strona_lu, zawiera_selektor="h1")
b_prawy_po = blok(strona_po, zawiera_selektor="h1")


def _miasta(fraza):
    """Miasta zaczynające się od frazy i ich województwa - w kolejności z zapytania 3."""
    return sql_wiersze(
        "SELECT miasta.nazwa, wojewodztwa.nazwa FROM miasta JOIN wojewodztwa ON wojewodztwa.id = id_wojewodztwa "
        f"WHERE miasta.nazwa LIKE '{fraza}%' ORDER BY miasta.nazwa"
    )


def _wiersze_ok(b, fraza, z_wojewodztwami):
    """Czy w tabeli są - po wierszu nagłówkowym - dokładnie miasta na podaną frazę (we właściwej kolejności)?"""
    wiersze = [(miasto, woj if z_wojewodztwami else None) for miasto, woj in _miasta(fraza)]
    return wszystkie(
        (bool(wiersze), f"brak danych w bazie dla frazy {fraza!r}"),
        html_wiersze_tabeli(b, [(None, None), *wiersze], tylko_te=True),
    )


# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "baner.jpg: górna część mapy (Morze Bałtyckie), dokładnie 1406x270 px (format JPG)",
    wszystkie(
        obraz("baner.jpg", 1406, 270, format="JPG"),
        obraz_z_oryginalu("baner.jpg", "mapa_polski.jpg", kadr=(0, 0, 1406, 270)),
    ),
)
kryterium(
    "R.2.2",
    "fav.png ma dokładnie 192x192 px oraz przezroczyste tło",
    obraz("fav.png", 192, 192, przezroczyste=True, format="PNG"),
)
recznie("R.2.3", "Na fav.png czerwona litera M czcionką szeryfową wypełniająca min. 90% w jednej osi")
kryterium(
    "R.2.4",
    "index.php: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(plik_istnieje("index.php"), html5(strona_get)),
)
kryterium(
    "R.2.5",
    "Favicon fav.png i tytuł strony 'Wyszukiwarka miast'",
    wszystkie(html_favicon(strona_get, "fav.png"), html_tytul(strona_get, "Wyszukiwarka miast")),
)
kryterium(
    "R.2.6",
    "Podział strony na bloki (header, dwa lewe, prawy) ze znacznikami semantycznymi HTML5",
    wszystkie(
        html_semantyczne(strona_get, ["header"]),
        ktorykolwiek(
            html_semantyczne(strona_get, ["main"]),
            html_semantyczne(strona_get, ["section"]),
            html_semantyczne(strona_get, ["aside"]),
        ),
        html_element(b_lewy_gorny, "h4"),
        html_element(b_prawy, "h1"),
        html_element(b_lewy_dolny, "p"),
    ),
)
kryterium(
    "R.2.7",
    "Nagłówki h4/h1 oraz dwa paragrafy w bloku lewym dolnym ('Egzamin INF.03' i autor)",
    wszystkie(
        html_tekst(b_lewy_gorny, "h4", "Podaj początek nazwy miasta"),
        html_tekst(b_prawy, "h1", "Wyniki wyszukiwania miast z uwzględnieniem filtra:"),
        html_tekst(b_lewy_dolny, "p", "Egzamin INF.03"),
        html_element(b_lewy_dolny, "p", min_ile=2),
        html_podpis(b_lewy_dolny, "p", "Autor:"),
    ),
)
kryterium(
    "R.2.8",
    "W bloku prawym tabela o 2 kolumnach; pierwszy wiersz z komórkami nagłówkowymi th, pozostałe z td",
    wszystkie(
        html_tabela(b_prawy_lu, kolumn=2, wymagaj_th=True, wymagaj_td=True),
        (
            b_prawy_lu.tag is not None
            and b_prawy_lu.tag.find("tr") is not None
            and [k.name for k in b_prawy_lu.tag.find("tr").find_all(["th", "td"])] == ["th", "th"],
            "pierwszy wiersz tabeli nie składa się z dwóch komórek th",
        ),
    ),
)
kryterium(
    "R.2.9",
    "W header obraz baner.jpg z alt='Polska'",
    wszystkie(
        html_atrybut(strona_get, "header img", "src", "baner.jpg"),
        html_atrybut(strona_get, "header img", "alt", "Polska", tolerancyjnie=True),
    ),
)
kryterium(
    "R.2.10",
    "W bloku lewym górnym formularz z polem edycyjnym i przyciskiem 'Szukaj'",
    wszystkie(
        html_element(b_lewy_gorny, "form"),
        ktorykolwiek(
            html_element(b_lewy_gorny, "form input[type='text']"),
            html_element(b_lewy_gorny, "form input:not([type])"),
            html_element(b_lewy_gorny, "form input[type='search']"),
        ),
        html_przycisk_submit(b_lewy_gorny, tekst="Szukaj"),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 4 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z style.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(strona_get, "style.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "Formularz wysyła dane metodą POST do tego samego pliku",
    html_formularz(strona_get, metoda="post", ten_sam_plik=True),
)
kryterium(
    "R.3.4",
    "Przycisk wysyła formularz (input/button submit lub button bez typu)",
    html_przycisk_submit(strona_get, tekst="Szukaj"),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Helvetica", css("style.css", "*", "font-family", "Helvetica"))
kryterium(
    "R.4.2",
    "Tło LightSalmon dla body, DarkSalmon dla lewego-dolnego i prawego",
    wszystkie(
        css("style.css", "body", "background-color", "LightSalmon"),
        css_dla("style.css", b_lewy_dolny, "background-color", "DarkSalmon"),
        css_dla("style.css", b_prawy, "background-color", "DarkSalmon"),
    ),
)
kryterium(
    "R.4.3",
    "Wysokość: lewy-górny 400px, lewy-dolny 100px, prawy 500px",
    wszystkie(
        css_dla("style.css", b_lewy_gorny, "height", "400px"),
        css_dla("style.css", b_lewy_dolny, "height", "100px"),
        css_dla("style.css", b_prawy, "height", "500px"),
    ),
)
kryterium(
    "R.4.4",
    "Szerokość: lewe 30%, prawy 70%, selektor img 100%, selektor table 70%",
    wszystkie(
        css_dla("style.css", b_lewy_gorny, "width", "30%", akceptuj_flex_grid=True),
        css_dla("style.css", b_lewy_dolny, "width", "30%", akceptuj_flex_grid=True),
        css_dla("style.css", b_prawy, "width", "70%", akceptuj_flex_grid=True),
        css("style.css", "img", "width", "100%"),
        css("style.css", "table", "width", "70%"),
    ),
)
kryterium("R.4.5", "body: text-align center", css("style.css", "body", "text-align", "center"))
kryterium("R.4.6", "table: margin auto", css("style.css", "table", "margin", "auto"))
kryterium(
    "R.4.7",
    "Blok prawy: overflow auto",
    ktorykolwiek(css_dla("style.css", b_prawy, "overflow", "auto"), css_dla("style.css", b_prawy, "overflow-y", "auto")),
)
kryterium(
    "R.4.8",
    "table i td: border 1px dotted Maroon",
    wszystkie(
        css("style.css", "table", "border", "1px dotted Maroon"),
        css("style.css", "td", "border", "1px dotted Maroon"),
    ),
)

p_filtra = blok(strona_lu, selektor="p", zawiera_tekst="Lu")
kryterium(
    "R.4.9",
    "Styl jedynie dla paragrafu filtra: italic, font-size 200%, padding 10px",
    wszystkie(
        css_tylko_dla("style.css", p_filtra, "font-style", ("italic", "oblique")),
        css_tylko_dla("style.css", p_filtra, "font-size", "200%"),
        css_tylko_dla("style.css", p_filtra, "padding", "10px"),
    ),
)
kryterium(
    "R.4.10",
    "Paragraf filtra :hover: color GhostWhite",
    css_dla("style.css", p_filtra, "color", "GhostWhite", pseudoklasa="hover"),
)

# R.5 Skrypt połączenia z bazą
kryterium(
    "R.5.1",
    "Skrypt PHP w index.php bez błędów wykonania",
    wszystkie(php_ok(strona_get), php_ok(strona_lu), php_ok(strona_po), kod_php("index.php", r";")),
)
kryterium("R.5.2", "Połączenie z serwerem bazy i wybór bazy wykaz", php_polaczenie("index.php", "wykaz"))
kryterium("R.5.3", "Zamknięcie połączenia z bazą", php_zamkniecie("index.php"))
kryterium(
    "R.5.4",
    "Warunek sprawdzający wysłanie formularza (bez POST brak wyników)",
    wszystkie(
        kod_php("index.php", r"\bif\s*\(.*(\$_POST|\$_SERVER|isset|empty)"),
        html_element(strona_get, "table", dokladnie=0),
    ),
)
kryterium(
    "R.5.5",
    "Zmodyfikowane zapytanie 3: miasta rozpoczynające się od przesłanej frazy ('Lu', 'Po'), alfabetycznie",
    wszystkie(
        kod_php("index.php", r"LIKE"),
        _wiersze_ok(b_prawy_lu, "Lu", z_wojewodztwami=False),
        _wiersze_ok(b_prawy_po, "Po", z_wojewodztwami=False),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt wyświetla w paragrafie frazę pobraną z formularza",
    wszystkie(
        html_tekst(b_prawy_lu, "p", re.compile(r"(?<!\w)Lu(?!\w)")),
        html_tekst(b_prawy_po, "p", re.compile(r"(?<!\w)Po(?!\w)")),
    ),
)
kryterium(
    "R.5.7",
    "Skrypt wyświetla zwrócone miasta i województwa w osobnych wierszach tabeli",
    wszystkie(
        html_tabela(b_prawy_lu, wierszy=16, kolumn=2, wymagaj_th=True, wymagaj_td=True),
        _wiersze_ok(b_prawy_lu, "Lu", z_wojewodztwami=True),
        _wiersze_ok(b_prawy_po, "Po", z_wojewodztwami=True),
    ),
)
recznie("R.5.8", "Zastosowane zmienne/funkcje o znaczących nazwach w języku polskim lub angielskim")

# Dodatkowe wymaganie z arkusza
kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
