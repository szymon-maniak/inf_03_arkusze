import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2023-06-04", baza="biblioteka", import_sql="biblioteka.sql")

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z biblioteka.sql do bazy biblioteka udokumentowany plikiem import.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: imie i nazwisko wszystkich autorów posortowane rosnąco po nazwisku (10 rekordów)",
    zapytanie(
        1,
        wierszy=10,
        kolumn=2,
        nazwy_kolumn=["imie", "nazwisko"],
        wszystkie_wiersze=[
            ("Jan", "Brzechwa"),
            ("Joanna", "Chmielewska"),
            ("Aleksander", "Fredro"),
            ("Witold", "Gombrowicz"),
            ("Jan", "Kasprowicz"),
            ("Janusz", "Korczak"),
            ("Leon", "Kruczkowski"),
            ("Henryk", "Sienkiewicz"),
            ("Julian", "Tuwim"),
            ("Magdalena", "Witkiewicz"),
        ],
        kolejnosc=True,
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: dodanie czytelnika Ewa Kowalska z kodem 145321 (AUTO_INCREMENT)",
    wszystkie(
        zapytanie(2),
        sql_sprawdz(
            "SELECT imie, nazwisko, kod FROM czytelnicy WHERE imie='Ewa' AND nazwisko='Kowalska'",
            zawiera_wiersz=("Ewa", "Kowalska", "145321"),
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: tytuły książek z kategorii dramat (4 rekordy)",
    zapytanie(
        3,
        wierszy=4,
        kolumn=1,
        nazwy_kolumn=["tytul"],
        wszystkie_wiersze=[
            ("Zemsta",),
            ("Pan Jowialski",),
            ("Niemcy",),
            ("Odwiedziny",),
        ],
        kolejnosc=False,
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: tytuły książek wypożyczonych przez czytelnika o id=2",
    zapytanie(
        4,
        wierszy=2,
        kolumn=1,
        nazwy_kolumn=["tytul"],
        wszystkie_wiersze=[
            ("Zemsta",),
            ("Brzechwa dzieciom",),
        ],
        kolejnosc=False,
    ),
)

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("biblioteka.php")
s_post = wyslij_formularz("biblioteka.php", ["Anna", "Nowakowska", "654321"])

b_baner = blok(s, zawiera_selektor="h1")
b_lewy = blok(s, zawiera_tekst="Polecamy dzieła autorów")
b_srodkowy = blok(s, zawiera_tekst="Czytelnicza")
b_prawy_gorny = blok(s, zawiera_tekst="Dodaj czytelnika")
b_prawy_dolny = blok(s_post, zawiera_tekst="Anna Nowakowska")
b_stopka = blok(s, selektor="footer")

kryterium(
    "R.2.1",
    "Grafika biblioteka.png: dokładnie 300×235 px, PNG (dwa stosy książek – wizualnie)",
    obraz("biblioteka.png", szerokosc=300, wysokosc=235, tolerancja=0, format="PNG"),
)

kryterium(
    "R.2.2",
    "Plik biblioteka.php, HTML5, język polski, kodowanie polskich znaków",
    wszystkie(plik_istnieje("biblioteka.php"), html5(s)),
)

kryterium("R.2.3", "Tytuł strony: Biblioteka publiczna", html_tytul(s, "Biblioteka publiczna"))

kryterium(
    "R.2.4",
    "Podział strony na bloki: baner, lewy, środkowy, prawy górny, prawy dolny i stopka",
    wszystkie(
        html_element(b_baner, "h1"),
        html_element(b_lewy, "h3"),
        html_element(b_srodkowy, "h3"),
        html_element(b_prawy_gorny, "h3"),
        html_tekst(b_prawy_dolny, None, "Anna Nowakowska"),
        html_element(b_stopka, "p"),
    ),
)

kryterium(
    "R.2.5",
    "Nagłówek h1 w banerze, h3 w panelach oraz przynajmniej jeden paragraf",
    wszystkie(
        html_tekst(b_baner, "h1", "Biblioteka w Książkowicach Wielkich"),
        ktorykolwiek(
            html_tekst(b_lewy, "h3", "Polecamy dzieła autorów:"),
            html_tekst(b_srodkowy, "h3", "ul. Czytelnicza 25"),
            html_tekst(b_prawy_gorny, "h3", "Dodaj czytelnika"),
        ),
        html_element(s, "p", min_ile=1),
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
    "W bloku prawym górnym formularz z 3 polami edycyjnymi i przyciskiem DODAJ",
    wszystkie(
        html_element(b_prawy_gorny, "form"),
        html_element(
            b_prawy_gorny,
            "form input:not([type='submit']):not([type='button']):not([type='reset'])",
            dokladnie=3,
        ),
        html_przycisk_submit(b_prawy_gorny, tekst="DODAJ"),
    ),
)

kryterium(
    "R.2.8",
    "W bloku środkowym obraz biblioteka.png z tekstem alternatywnym 'książki'",
    wszystkie(
        html_atrybut(b_srodkowy, "img", "src", "biblioteka.png"),
        html_atrybut(b_srodkowy, "img[src='biblioteka.png']", "alt", "książki"),
    ),
)

kryterium(
    "R.2.9",
    "Znak specjalny &nbsp; bez zwykłych spacji: Książkowice&nbsp;Wielkie",
    plik_zawiera("biblioteka.php", r"Ksi[aą][zż]kowice&nbsp;Wielkie", regex=True),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Formularz przesyła dane metodą POST do tego samego pliku",
    html_formularz(b_prawy_gorny, metoda="post", ten_sam_plik=True),
)

kryterium(
    "R.3.3",
    "Przycisk w formularzu realizuje wysyłanie danych (submit)",
    html_przycisk_submit(b_prawy_gorny),
)

kryterium(
    "R.3.4",
    "Pole edycyjne do wpisania symbolu jest typu numerycznego (number)",
    html_element(b_prawy_gorny, "form input[type='number']"),
)

kryterium(
    "R.3.5",
    "Napis 'Napisz do nas' jest odsyłaczem pocztowym mailto:sekretariat@biblioteka.pl",
    html_link(b_srodkowy, tekst="Napisz do nas", href="mailto:sekretariat@biblioteka.pl"),
)

kryterium(
    "R.3.6",
    "Zewnętrzny arkusz style.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "style.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślne formatowanie (*): krój czcionki Verdana",
    css("style.css", "*", "font-family", "Verdana"),
)

kryterium(
    "R.4.2",
    "Tło: #004D40 (baner, stopka), #80CBC4 (lewy), #E0F2F1 (środkowy, prawy górny), #B2DFDB (prawy dolny)",
    wszystkie(
        css_dla("style.css", b_baner, "background-color", "#004D40"),
        css_dla("style.css", b_stopka, "background-color", "#004D40"),
        css_dla("style.css", b_lewy, "background-color", "#80CBC4"),
        css_dla("style.css", b_srodkowy, "background-color", "#E0F2F1"),
        css_dla("style.css", b_prawy_gorny, "background-color", "#E0F2F1"),
        css_dla("style.css", b_prawy_dolny, "background-color", "#B2DFDB"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera, stopki i panelu lewego",
    wszystkie(
        css_dla("style.css", b_baner, "color", "white"),
        css_dla("style.css", b_stopka, "color", "white"),
        css_dla("style.css", b_lewy, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość: 500px (lewy, środkowy), 250px (prawy górny, dolny), 150px dla selektora img",
    wszystkie(
        css_dla("style.css", b_lewy, "height", "500px"),
        css_dla("style.css", b_srodkowy, "height", "500px"),
        css_dla("style.css", b_prawy_gorny, "height", "250px"),
        css_dla("style.css", b_prawy_dolny, "height", "250px"),
        css("style.css", "img", "height", "150px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: 30% (lewy, środkowy) oraz 40% (oba panele prawe)",
    wszystkie(
        css_dla("style.css", b_lewy, "width", "30%", akceptuj_flex_grid=True),
        css_dla("style.css", b_srodkowy, "width", "30%", akceptuj_flex_grid=True),
        ktorykolwiek(
            wszystkie(
                css_dla("style.css", b_prawy_gorny, "width", "40%", akceptuj_flex_grid=True),
                css_dla("style.css", b_prawy_dolny, "width", "40%", akceptuj_flex_grid=True),
            ),
            css_dla("style.css", rodzic(b_prawy_gorny), "width", "40%", akceptuj_flex_grid=True),
        ),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka: baner, stopka, środkowy, selektor elementu h3",
    wszystkie(
        css_dla("style.css", b_baner, "text-align", "center"),
        css_dla("style.css", b_stopka, "text-align", "center"),
        css_dla("style.css", b_srodkowy, "text-align", "center"),
        css("style.css", "h3", "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Padding: 10px (baner, stopka), 5px (img) oraz margin 10px (selektor elementu input)",
    wszystkie(
        css_dla("style.css", b_baner, "padding", "10px"),
        css_dla("style.css", b_stopka, "padding", "10px"),
        css("style.css", "img", "padding", "5px"),
        css("style.css", "input", "margin", "10px"),
    ),
)

kryterium(
    "R.4.8",
    "Obramowanie obrazu: 1px dotted #004D40",
    css("style.css", "img", "border", "1px dotted #004D40"),
)

kryterium(
    "R.4.9",
    "Zaokrąglenie rogów obrazu: border-radius 5px",
    css("style.css", "img", "border-radius", "5px"),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Połączenie z bazą biblioteka na localhost (root, bez hasła) i brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_ok(s_post),
        php_polaczenie("biblioteka.php", "biblioteka"),
    ),
)

kryterium(
    "R.5.2",
    "Zamknięcie połączenia z bazą danych",
    php_zamkniecie("biblioteka.php"),
)

kryterium(
    "R.5.3",
    "Skrypt 1 wyświetla imiona i nazwiska autorów zwrócone zapytaniem 1",
    wszystkie(
        html_tekst(b_lewy, "ol", "Jan Brzechwa"),
        html_tekst(b_lewy, "ol", "Joanna Chmielewska"),
        html_tekst(b_lewy, "ol", "Aleksander Fredro"),
        html_tekst(b_lewy, "ol", "Henryk Sienkiewicz"),
        html_tekst(b_lewy, "ol", "Magdalena Witkiewicz"),
    ),
)

kryterium(
    "R.5.4",
    "Skrypt 1 generuje 10 elementów listy z wykorzystaniem pętli",
    wszystkie(
        html_element(b_lewy, "ol > li", dokladnie=10),
        kod_php("biblioteka.php", r"\b(?:while|foreach|for)\s*\("),
    ),
)

kryterium(
    "R.5.5",
    "Skrypt 2 wyświetla 'Czytelnik <imie> <nazwisko> został(a) dodany do bazy danych'",
    html_tekst(b_prawy_dolny, None, "Czytelnik Anna Nowakowska został(a) dodany do bazy danych"),
)

kryterium(
    "R.5.6",
    "Skrypt 2 pobiera dane z tablicy $_POST / $_GET / $_REQUEST",
    kod_php("biblioteka.php", r"\$_(?:POST|GET|REQUEST)\s*\["),
)

kryterium(
    "R.5.7",
    "Skrypt 2 dodaje do tabeli czytelnicy nowy rekord z danymi z formularza",
    sql_sprawdz(
        "SELECT imie, nazwisko, kod FROM czytelnicy WHERE imie='Anna' AND nazwisko='Nowakowska'",
        zawiera_wiersz=("Anna", "Nowakowska", "654321"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
