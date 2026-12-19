import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2023-06-07", baza="biblioteka", import_sql="biblioteka.sql")

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z biblioteka.sql do bazy biblioteka udokumentowany plikiem dane.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: dodanie czytelnika Ewelina Romanowska z kodem 56677 (AUTO_INCREMENT)",
    wszystkie(
        zapytanie(1),
        sql_sprawdz(
            "SELECT imie, nazwisko, kod FROM czytelnicy WHERE imie='Ewelina' AND nazwisko='Romanowska'",
            zawiera_wiersz=("Ewelina", "Romanowska", "56677"),
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: imie i nazwisko wszystkich czytelników posortowane rosnąco po nazwisku (min. 10 rekordów)",
    zapytanie(
        2,
        min_wierszy=10,
        kolumn=2,
        nazwy_kolumn=["imie", "nazwisko"],
        warunek_wierszy=lambda w: [str(r[1]).lower() for r in w] == sorted(str(r[1]).lower() for r in w),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: tytuły utworów autora o nazwisku Sienkiewicz (z relacją, nie id_autor=8)",
    zapytanie(
        3,
        wierszy=3,
        kolumn=1,
        nazwy_kolumn=["tytul"],
        wszystkie_wiersze=[
            ("Quo vadis",),
            ("Potop",),
            ("Ogniem i mieczem",),
        ],
        kolejnosc=False,
        sql_zawiera=r"Sienkiewicz",
    ),
)

_OCZEKIWANE_Q4_9 = {
    ("Brzechwa", 2),
    ("Chmielewska", 2),
    ("Fredro", 2),
    ("Gombrowicz", 3),
    ("Kasprowicz", 2),
    ("Kruczkowski", 2),
    ("Sienkiewicz", 3),
    ("Tuwim", 3),
    ("Witkiewicz", 2),
}
_OCZEKIWANE_Q4_10 = _OCZEKIWANE_Q4_9 | {("Korczak", 0)}

kryterium(
    "R.1.6",
    "Zapytanie 4: nazwisko autora i liczba tytułów (alias ile_tytulow)",
    zapytanie(
        4,
        kolumn=2,
        nazwy_kolumn=["nazwisko", "ile_tytulow"],
        warunek_wierszy=lambda w: {(str(r[0]), int(r[1])) for r in w} in (_OCZEKIWANE_Q4_9, _OCZEKIWANE_Q4_10)
        and len(w) in (9, 10),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("biblioteka.php")
s_post = wyslij_formularz("biblioteka.php", ["Monika", "Nowak", "123456"])

b_baner = blok(s, zawiera_selektor="h1")
b_lewy = blok(s, zawiera_tekst="Dodaj czytelnika")
b_srodkowy = blok(s, zawiera_selektor="h6")
b_prawy = blok(s, zawiera_tekst="Nasi czytelnicy")
b_stopka = blok(s, selektor="footer")

b_lewy_post = blok(s_post, zawiera_tekst="Dodaj czytelnika")

kryterium(
    "R.2.1",
    "Grafika biblioteka.png: skala szarości, 100×157 px (±5 px), PNG",
    obraz("biblioteka.png", szerokosc=100, wysokosc=157, tolerancja=5, skala_szarosci=True, format="PNG"),
)

kryterium(
    "R.2.2",
    "Plik biblioteka.php, HTML5, język polski, kodowanie polskich znaków",
    wszystkie(plik_istnieje("biblioteka.php"), html5(s)),
)

kryterium("R.2.3", "Tytuł strony: Biblioteka", html_tytul(s, "Biblioteka"))

kryterium(
    "R.2.4",
    "Podział strony na bloki: baner, lewy, środkowy, prawy oraz stopka",
    wszystkie(
        html_element(b_baner, "h1"),
        html_element(b_lewy, "h4"),
        html_element(b_srodkowy, "h6"),
        html_element(b_prawy, "h4"),
        html_element(b_stopka, "p"),
    ),
)

kryterium(
    "R.2.5",
    "Nagłówki h1 w banerze, h6 w środkowym, h4 w lewym/prawym oraz paragraf",
    wszystkie(
        html_tekst(b_baner, "h1", "Biblioteka w Książkowicach Małych"),
        html_tekst(b_srodkowy, "h6", "Czytelników"),
        ktorykolwiek(
            html_tekst(b_lewy, "h4", "Dodaj czytelnika"),
            html_tekst(b_prawy, "h4", "Nasi czytelnicy:"),
        ),
        html_element(s, "p", min_ile=1),
    ),
)

kryterium(
    "R.2.6",
    "W bloku prawym jedna lista numerowana <ol>, <li>",
    wszystkie(
        html_element(b_prawy, "ol", dokladnie=1),
        html_element(b_prawy, "ol li", min_ile=1),
    ),
)

kryterium(
    "R.2.7",
    "W bloku lewym formularz z 3 polami edycyjnymi i przyciskiem AKCEPTUJ",
    wszystkie(
        html_element(b_lewy, "form"),
        html_element(
            b_lewy,
            "form input:not([type='submit']):not([type='button']):not([type='reset'])",
            dokladnie=3,
        ),
        html_przycisk_submit(b_lewy, tekst="AKCEPTUJ"),
    ),
)

kryterium(
    "R.2.8",
    "W bloku środkowym obraz biblioteka.png z tekstem alternatywnym 'biblioteka'",
    wszystkie(
        html_atrybut(b_srodkowy, "img", "src", "biblioteka.png"),
        html_atrybut(b_srodkowy, "img[src='biblioteka.png']", "alt", "biblioteka"),
    ),
)

kryterium(
    "R.2.9",
    "Znak specjalny &nbsp; bez zwykłych spacji: Czytelników&nbsp;15",
    plik_zawiera("biblioteka.php", r"Czytelnik[oó]w&nbsp;15", regex=True),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Formularz przesyła dane metodą POST do tego samego pliku",
    html_formularz(b_lewy, metoda="post", ten_sam_plik=True),
)

kryterium(
    "R.3.3",
    "Przycisk w formularzu realizuje wysyłanie danych (submit)",
    html_przycisk_submit(b_lewy),
)

kryterium(
    "R.3.4",
    "Pole edycyjne do wpisania symbolu jest typu numerycznego (number)",
    html_element(b_lewy, "form input[type='number']"),
)

kryterium(
    "R.3.5",
    "Napis 'Czy masz jakieś uwagi?' jest odsyłaczem pocztowym mailto:biuro@bib.pl",
    html_link(b_srodkowy, tekst="Czy masz jakieś uwagi?", href="mailto:biuro@bib.pl"),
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
    "Domyślne formatowanie (*): krój czcionki Tahoma",
    css("style.css", "*", "font-family", "Tahoma"),
)

kryterium(
    "R.4.2",
    "Tło: SaddleBrown (baner, stopka), Tan (lewy, prawy), Wheat (środkowy)",
    wszystkie(
        css_dla("style.css", b_baner, "background-color", "SaddleBrown"),
        css_dla("style.css", b_stopka, "background-color", "SaddleBrown"),
        css_dla("style.css", b_lewy, "background-color", "Tan"),
        css_dla("style.css", b_prawy, "background-color", "Tan"),
        css_dla("style.css", b_srodkowy, "background-color", "Wheat"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera i stopki",
    wszystkie(
        css_dla("style.css", b_baner, "color", "white"),
        css_dla("style.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość 400px dla wszystkich trzech paneli",
    wszystkie(
        css_dla("style.css", b_lewy, "height", "400px"),
        css_dla("style.css", b_srodkowy, "height", "400px"),
        css_dla("style.css", b_prawy, "height", "400px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: 40% (lewy, prawy), 20% (środkowy)",
    wszystkie(
        css_dla("style.css", b_lewy, "width", "40%", akceptuj_flex_grid=True),
        css_dla("style.css", b_prawy, "width", "40%", akceptuj_flex_grid=True),
        css_dla("style.css", b_srodkowy, "width", "20%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka: baner, stopka i selektor elementu h4",
    wszystkie(
        css_dla("style.css", b_baner, "text-align", "center"),
        css_dla("style.css", b_stopka, "text-align", "center"),
        css("style.css", "h4", "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Padding 3px (baner, stopka), margin 5px (input), margin-right 20px (img)",
    wszystkie(
        css_dla("style.css", b_baner, "padding", "3px"),
        css_dla("style.css", b_stopka, "padding", "3px"),
        css("style.css", "input", "margin", "5px"),
        css("style.css", "img", "margin-right", "20px"),
    ),
)

kryterium(
    "R.4.8",
    "Dla obrazu opływanie tekstem z lewej strony (float: right)",
    css("style.css", "img", "float", "right"),
)

kryterium(
    "R.4.9",
    "Po najechaniu na element listy (li:hover): tło Sienna, kolor czcionki biały",
    wszystkie(
        css("style.css", "li:hover", "background-color", "Sienna"),
        css("style.css", "li:hover", "color", "white"),
    ),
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
    "Skrypt 1 wyświetla napis 'Dodano czytelnika <imie> <nazwisko>'",
    html_tekst(b_lewy_post, None, "Dodano czytelnika Monika Nowak"),
)

kryterium(
    "R.5.4",
    "Skrypt 1 dodaje do tabeli czytelnicy nowy rekord z danymi z formularza",
    sql_sprawdz(
        "SELECT imie, nazwisko, kod FROM czytelnicy WHERE imie='Monika' AND nazwisko='Nowak'",
        zawiera_wiersz=("Monika", "Nowak", "123456"),
    ),
)

kryterium(
    "R.5.5",
    "Skrypt 1 pobiera dane z tablicy $_POST / $_GET / $_REQUEST",
    kod_php("biblioteka.php", r"\$_(?:POST|GET|REQUEST)\s*\["),
)

kryterium(
    "R.5.6",
    "Skrypt 2 wyświetla imiona i nazwiska czytelników zwrócone zapytaniem 2",
    wszystkie(
        html_tekst(b_prawy, "ol", "Olga Domys"),
        html_tekst(b_prawy, "ol", "Jadwiga Kowal"),
        html_tekst(b_prawy, "ol", "Krzysztof Kowalski"),
        html_tekst(b_prawy, "ol", "Maciej Wysocki"),
    ),
)

kryterium(
    "R.5.7",
    "Skrypt 2 generuje rekordy jako elementy listy <ol><li> z wykorzystaniem pętli",
    wszystkie(
        html_element(b_prawy, "ol > li", min_ile=10),
        kod_php("biblioteka.php", r"\b(?:while|foreach|for)\s*\("),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
