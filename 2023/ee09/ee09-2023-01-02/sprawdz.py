import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("ee09-2023-01-02", baza="gory", import_sql="szczyty.sql", uzytkownicy=["leon"])

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z szczyty.sql do bazy gory udokumentowany plikiem import.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa i pasmo szczytów wyższych niż 1500 m (3 rekordy)",
    zapytanie(
        1,
        wierszy=3,
        kolumn=2,
        nazwy_kolumn=["nazwa", "pasmo"],
        wszystkie_wiersze=[
            ("Babia Góra (Diablak)", "Beskid Żywiecki"),
            ("Śnieżka", "Karkonosze"),
            ("Rysy", "Tatry"),
        ],
        kolejnosc=False,
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa najwyższego szczytu w tabeli szczyty (Rysy)",
    zapytanie(2, wierszy=1, kolumn=1, wartosc="Rysy"),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: utworzenie użytkownika leon@localhost z hasłem Leon%Zawodowiec",
    wszystkie(
        zapytanie(3, sql_zawiera=r"Leon%Zawodowiec"),
        sql_uzytkownik("leon", host="localhost"),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: nadanie użytkownikowi leon@localhost praw DML (INSERT, UPDATE, DELETE; opcjonalnie SELECT) do bazy gory",
    ktorykolwiek(
        sql_uprawnienia("leon", ["INSERT", "UPDATE", "DELETE"], tylko_te=True),
        sql_uprawnienia("leon", ["SELECT", "INSERT", "UPDATE", "DELETE"], tylko_te=True),
        sql_uprawnienia("leon", ["INSERT", "UPDATE", "DELETE"], tabela="szczyty", tylko_te=True),
        sql_uprawnienia("leon", ["SELECT", "INSERT", "UPDATE", "DELETE"], tabela="szczyty", tylko_te=True),
    ),
)

recznie("R.1.7", "Plik grants.png z przydzielonymi prawami dla użytkownika leon")

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = "galeria.html"
SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"

b_baner = blok(s, zawiera_selektor="h1")
b_lewy = blok(s, zawiera_tekst="Zdjęcia opublikowali")
b_prawy = blok(s, zawiera_selektor="img[alt='galeria']")
b_stopka = blok(s, selektor="footer")

def _sprawdz_zdjecie_pionowe():
    ok, powod = obraz("zdjecie.jpg", format="JPEG")
    if not ok:
        return False, powod
    im = Image.open(sprawdzarka._sciezka_rozwiazania("zdjecie.jpg"))
    w, h = im.size
    if h <= w:
        return False, f"zdjecie.jpg ma wymiary {w}×{h} px (nie ma orientacji pionowej)"
    return True, ""

kryterium(
    "R.2.1",
    "Plik zdjecie.jpg wykadrowany w orientacji pionowej (JPEG; zamek i góry – wizualnie)",
    _sprawdz_zdjecie_pionowe(),
)

kryterium("R.2.2", "Witrynę zapisano w pliku galeria.html", plik_istnieje("galeria.html"))

kryterium("R.2.3", "HTML5, kodowanie polskich znaków, język polski", html5(s))

kryterium("R.2.4", "Tytuł strony: Galeria", html_tytul(s, "Galeria"))

kryterium(
    "R.2.5",
    "Podział strony na bloki: baner, lewy, prawy i stopka ze znacznikami sekcji",
    wszystkie(
        html_element(b_baner, "h1"),
        html_element(b_lewy, "h3"),
        html_element(b_prawy, "img"),
        html_element(b_stopka, "p"),
    ),
)

kryterium(
    "R.2.6",
    "Nagłówki h1 'Galeria obrazów', h3 'Zdjęcia opublikowali' oraz paragraf 'Galerię wykonał:' w stopce",
    wszystkie(
        html_tekst(b_baner, "h1", "Galeria obrazów"),
        html_tekst(b_lewy, "h3", "Zdjęcia opublikowali"),
        html_tekst(b_stopka, "p", "Galerię wykonał:"),
    ),
)

kryterium(
    "R.2.7",
    "W bloku lewym tabela 3×2 (<table>, <tr>, <td>)",
    html_tabela(b_lewy, wierszy=3, kolumn=2, wymagaj_td=True),
)

kryterium(
    "R.2.8",
    "Obraz zdjecie.jpg (alt='zdjęcie dnia') w lewym oraz 1.jpg (alt='galeria') w prawym",
    wszystkie(
        html_atrybut(b_lewy, "img", "src", "zdjecie.jpg"),
        html_atrybut(b_lewy, "img[src='zdjecie.jpg']", "alt", "zdjęcie dnia"),
        html_atrybut(b_prawy, "img", "src", "1.jpg"),
        html_atrybut(b_prawy, "img[src='1.jpg']", "alt", "galeria"),
    ),
)

kryterium(
    "R.2.9",
    "W bloku prawym pięć miniatur 1.jpg–5.jpg, przynajmniej jedna z alt='miniatura'",
    wszystkie(
        html_element(b_prawy, "img[src='1.jpg']", min_ile=2),
        html_element(b_prawy, "img[src='2.jpg']", min_ile=1),
        html_element(b_prawy, "img[src='3.jpg']", min_ile=1),
        html_element(b_prawy, "img[src='4.jpg']", min_ile=1),
        html_element(b_prawy, "img[src='5.jpg']", min_ile=1),
        html_atrybut(b_prawy, "img", "alt", "miniatura"),
    ),
)

kryterium(
    "R.2.10",
    "W bloku prawym dwa przyciski opisane 'prev' i 'next'",
    wszystkie(
        ktorykolwiek(
            html_tekst(b_prawy, "button", "prev"),
            html_atrybut(b_prawy, "input", "value", "prev"),
        ),
        ktorykolwiek(
            html_tekst(b_prawy, "button", "next"),
            html_atrybut(b_prawy, "input", "value", "next"),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik do https://pixabay.com otwierany w nowej karcie przeglądarki",
    wszystkie(
        html_element(s, "a[href*='pixabay.com']"),
        html_atrybut(s, "a[href*='pixabay.com']", "target", "_blank"),
    ),
)

kryterium(
    "R.3.3",
    "Dla przycisku zdefiniowano obsługę zdarzenia kliknięcia",
    html_zdarzenie(s, SEL_PRZYCISK, "onclick"),
)

kryterium(
    "R.3.4",
    "Dla miniatury zdefiniowano obsługę zdarzenia kliknięcia",
    html_zdarzenie(s, "img[alt='miniatura']", "onclick"),
)

kryterium(
    "R.3.5",
    "Zewnętrzny arkusz styl2.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl2.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślne formatowanie (*): Garamond, wyrównanie tekstu do środka",
    wszystkie(
        css("styl2.css", "*", "font-family", "Garamond"),
        css("styl2.css", "*", "text-align", "center"),
    ),
)

kryterium(
    "R.4.2",
    "Domyślne formatowanie (*): tło MistyRose, kolor czcionki rgb(62, 39, 35)",
    wszystkie(
        css("styl2.css", "*", "background-color", "MistyRose"),
        css("styl2.css", "*", "color", ["rgb(62, 39, 35)", "rgb(62,39,35)", "#3e2723"]),
    ),
)

kryterium(
    "R.4.3",
    "Wysokość 600px dla bloku lewego i prawego",
    wszystkie(
        css_dla("styl2.css", b_lewy, "height", "600px"),
        css_dla("styl2.css", b_prawy, "height", "600px"),
    ),
)

kryterium(
    "R.4.4",
    "Szerokość: lewy 20%, prawy 65%",
    wszystkie(
        css_dla("styl2.css", b_lewy, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_prawy, "width", "65%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.5",
    "Margin 30px (lewy i duży obraz w prawym) oraz padding 2px (miniatury)",
    wszystkie(
        css_dla("styl2.css", b_lewy, "margin", "30px"),
        css_dla("styl2.css", b_prawy, "margin", "30px", selektor_html="img[alt='galeria']"),
        css_dla("styl2.css", b_prawy, "padding", "2px", selektor_html="img[alt='miniatura']"),
    ),
)

_CIEN_DIMGRAY = [
    "15px 15px 10px DimGray",
    "15px 15px 10px 0 DimGray",
    "15px 15px 10px 0px DimGray",
    "15px 15px 10px #696969",
]

kryterium(
    "R.4.6",
    "Cień 15px 15px 10px DimGray dla bloku lewego lub dużego obrazu w prawym",
    ktorykolwiek(
        css_dla("styl2.css", b_lewy, "box-shadow", _CIEN_DIMGRAY),
        css_dla("styl2.css", b_prawy, "box-shadow", _CIEN_DIMGRAY, selektor_html="img[alt='galeria']"),
    ),
)

kryterium(
    "R.4.7",
    "Szerokość: 100% (img tylko w lewym), 500px (duży obraz w prawym), 140px (miniatury)",
    wszystkie(
        css_dla("styl2.css", b_lewy, "width", "100%", selektor_html="img"),
        css_dla("styl2.css", b_prawy, "width", "500px", selektor_html="img[alt='galeria']"),
        css_dla("styl2.css", b_prawy, "width", "140px", selektor_html="img[alt='miniatura']"),
    ),
)

kryterium(
    "R.4.8",
    "Zaokrąglenie rogów 5% jedynie dla miniatur oraz overflow: auto dla bloku lewego",
    wszystkie(
        css_dla("styl2.css", b_prawy, "border-radius", "5%", selektor_html="img[alt='miniatura']"),
        nie_(css_dla("styl2.css", b_lewy, "border-radius", "5%", selektor_html="img"), "border-radius 5% ma dotyczyć tylko miniatur"),
        css_dla("styl2.css", b_lewy, "overflow", "auto"),
    ),
)

kryterium(
    "R.4.9",
    "Pseudoklasa :hover dla miniatur: ramka 1px dotted black",
    css_dla("styl2.css", b_prawy, "border", "1px dotted black", selektor_html="img[alt='miniatura']", pseudoklasa=":hover"),
)

kryterium(
    "R.4.10",
    "Selektor table: obramowanie 1px dashed black oraz szerokość 100%",
    wszystkie(
        css("styl2.css", "table", "border", "1px dashed black"),
        css("styl2.css", "table", "width", "100%"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt JavaScript
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt JavaScript istnieje i zawiera instrukcje JS",
    wszystkie(html_skrypt(s), js_istnieje(s)),
)

kryterium(
    "R.5.2",
    "Funkcja JS zmieniająca atrybut .src dużego zdjęcia (getElementBy... / querySelector)",
    wszystkie(
        js_zawiera(s, r"\bfunction\s+\w+|=>", regex=True),
        js_zawiera(s, r"getElementBy|querySelector", regex=True),
        js_zawiera(s, r"\.src\b|setAttribute\s*\(\s*['\"]src['\"]", regex=True),
    ),
)

kryterium(
    "R.5.3",
    "Zmienna numeru zdjęcia modyfikowana przy next (5->1 / ++), prev (1->5 / --) i kliknięciu miniatury",
    wszystkie(
        js_zawiera(s, r"\b(?:let|var)\s+\w+", regex=True),
        js_zawiera(s, r"(\+\+|\+=\s*1|\+\s*1)", regex=True),
        js_zawiera(s, r"(--|-=\s*1|-\s*1)", regex=True),
    ),
)

recznie("R.5.4", "Kliknięcie przycisku prev zmienia duże zdjęcie na poprzednie (z 1 na 5)")
recznie("R.5.5", "Kliknięcie przycisku next zmienia duże zdjęcie na następne (z 5 na 1)")
recznie("R.5.6", "Kliknięcie miniatury zmienia duże zdjęcie i utrzymuje kontekst nawigacji z przyciskami")

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
