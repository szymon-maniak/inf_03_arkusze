import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2025-01-05", baza="firma", bez_komentarzy=True)


def _gradient_banera(nazwa):
    """Tło baneru: gradient od czarnego (lewa) do białego (prawa) - sprawdzany w górnym wierszu pikseli."""
    ok, powod = plik_istnieje(nazwa)
    if not ok:
        return False, powod
    im = Image.open(sprawdzarka._stan.folder_rozwiazania / nazwa).convert("L")
    w, _ = im.size
    wiersz = [im.getpixel((x, 1)) for x in range(w // 20, w, max(1, w // 20))]
    if wiersz[0] > 70 or wiersz[-1] < 190:
        return False, f"{nazwa}: gradient nie biegnie od czarnego (lewa) do białego (prawa): {wiersz[0]} ... {wiersz[-1]}"
    if any(b < a - 12 for a, b in zip(wiersz, wiersz[1:])):
        return False, f"{nazwa}: jasność tła nie rośnie jednostajnie od lewej do prawej"
    return True, ""


# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy firma udokumentowany w pliku import.jpg (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: daty i tematy szkoleń rosnąco po dacie (18 rekordów, pierwszy 2021-09-20 Podstawy języka C++)",
    wszystkie(
        zapytanie(1, wierszy=18, kolumn=2, pierwszy_wiersz=("2021-09-20", "Podstawy języka C++")),
        zapytanie_jak_wzor(1, "SELECT Data, Temat FROM szkolenia ORDER BY Data"),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: data, temat, nazwisko i imię trenera (18 rekordów)",
    wszystkie(
        zapytanie(2, wierszy=18, kolumn=4),
        zapytanie_jak_wzor(
            2, "SELECT Data, Temat, Nazwisko, Imie FROM szkolenia JOIN trenerzy ON trenerzy.Id = szkolenia.Id_trenera"
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: imię, nazwisko trenera i liczba szkoleń (Duda 2, Kossakowski 3, Królik 3, Przepiórkowska 5, Ptak 3, Stopyra 2)",
    zapytanie(
        3,
        wierszy=6,
        kolumn=3,
        wszystkie_wiersze=[
            ("Tomasz", "Duda", 2), ("Mateusz", "Kossakowski", 3), ("Sebastian", "Królik", 3),
            ("Maria", "Przepiórkowska", 5), ("Nikodem", "Ptak", 3), ("Kinga", "Stopyra", 2),
        ],
        kolejnosc=False,
        sql_zawiera=r"GROUP\s+BY",
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: w tabeli zapisy kolumna Id_klienta zmieniona na Id_sluchacza",
    wszystkie(
        zapytanie(4, sql_zawiera=r"ALTER\s+TABLE\s+`?zapisy`?"),
        sql_sprawdz(
            "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'zapisy'",
            warunek_wierszy=lambda w: (
                "id_sluchacza" in {r[0].lower() for r in w} and "id_klienta" not in {r[0].lower() for r in w},
                f"kolumny tabeli zapisy: {[r[0] for r in w]}",
            ),
        ),
        zapytanie_jak_wzor(4, "ALTER TABLE zapisy CHANGE COLUMN Id_klienta Id_sluchacza INT"),
    ),
)

# Strony
I, S = "index.html", "szkolenia.php"
_plik_harmonogram = sprawdzarka._stan.folder_rozwiazania / "harmonogram.txt"
_poprzedni = _plik_harmonogram.read_bytes() if _plik_harmonogram.exists() else None
_plik_harmonogram.unlink(missing_ok=True)  # sprawdzany jest plik utworzony przez skrypt, a nie wcześniejszy
s_szk = pobierz_php(S)
_linie_harmonogramu = sprawdzarka._czytaj_tekst(_plik_harmonogram).splitlines() if _plik_harmonogram.exists() else None
# przywracamy stan sprzed uruchomienia skryptu, aby nie zmieniać rozwiązania
_plik_harmonogram.unlink(missing_ok=True)
if _poprzedni is not None:
    _plik_harmonogram.write_bytes(_poprzedni)
SZKOLENIA = [(str(data), temat) for data, temat in sql_wiersze("SELECT Data, Temat FROM szkolenia ORDER BY Data")]


def _harmonogram_ok():
    """Czy skrypt zapisał w harmonogram.txt wszystkie szkolenia (data i temat) w osobnych liniach, rosnąco po dacie?"""
    if _linie_harmonogramu is None:
        return False, "plik harmonogram.txt nie powstał po uruchomieniu skryptu"
    linie = [linia for linia in _linie_harmonogramu if linia.strip()]
    if len(linie) != len(SZKOLENIA):
        return False, f"plik harmonogram.txt ma {len(linie)} linii, oczekiwano {len(SZKOLENIA)}"
    for nr, (linia, (data, temat)) in enumerate(zip(linie, SZKOLENIA), start=1):
        if data not in linia or normalizuj_tekst(temat) not in normalizuj_tekst(linia):
            return False, f"linia {nr} pliku harmonogram.txt to {linia.strip()!r}, oczekiwano '{data} {temat}'"
    return True, ""


b_header = blok(I, selektor="header")
b_nav = blok(I, selektor="nav")
b_main = blok(I, selektor="main")
b_footer = blok(I, selektor="footer")
b_main_s = blok(s_szk, selektor="main")
b_kontener = blok(I, selektor="body > div")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "baner.jpg: 1000x150 px, tło - gradient od czarnego (lewa) do białego (prawa)",
    wszystkie(obraz("baner.jpg", 1000, 150, format="JPG"), _gradient_banera("baner.jpg")),
)
recznie("R.2.2", "Na banerze po lewej fragment kodu (dwie sekcje case), transponowany z perspektywą")
recznie("R.2.3", "Na banerze po prawej napis 'Firma szkoleniowa' w czarnym kolorze")
kryterium(
    "R.2.4",
    "index.html i szkolenia.php: HTML5, lang='pl', kodowanie, head i body",
    wszystkie(pliki_istnieja(I, S), html5(I), html5(s_szk)),
)
kryterium("R.2.5", "Tytuł strony 'Firma szkoleniowa'", ktorykolwiek(html_tytul(I, "Firma szkoleniowa"), html_tytul(s_szk, "Firma szkoleniowa")))
kryterium(
    "R.2.6",
    "Semantyczny podział: header, menu (nav), main, footer",
    ktorykolwiek(html_semantyczne(I, ["header", "nav", "main", "footer"]), html_semantyczne(s_szk, ["header", "nav", "main", "footer"])),
)
kryterium(
    "R.2.7",
    "W stopce h2 'Firma szkoleniowa, ul. Główna 1, 23-456 Warszawa' i paragraf z numerem; na głównej h1 'Zapraszamy do udziału w szkoleniach z branży IT' z dwoma łamaniami wiersza",
    wszystkie(
        html_tekst(b_footer, "h2", "Firma szkoleniowa, ul. Główna 1, 23-456 Warszawa"),
        html_podpis(b_footer, "p", "Autor:"),
        html_tekst(b_main, "h1", "Zapraszamy do udziału w szkoleniach z branży IT"),
        html_element(b_main, "h1 br", dokladnie=2),
    ),
)
kryterium("R.2.8", "W bloku nagłówkowym obraz banera (baner.jpg) z alt='Szkolenia'", html_atrybut(b_header, "img[src='baner.jpg']", "alt", "Szkolenia"))
kryterium("R.2.9", "W bloku menu jedna lista punktowana z dwoma elementami", wszystkie(html_element(b_nav, "ul", dokladnie=1), html_element(b_nav, "ul li", dokladnie=2)))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 2 w arkuszu")
kryterium("R.3.2", "Odnośnik 'Szkolenia' otwiera szkolenia.php", html_link(I, href="szkolenia.php", tekst="Szkolenia"))
kryterium("R.3.3", "Odnośnik 'Strona główna' otwiera index.html", html_link(I, href="index.html", tekst="Strona główna"))
kryterium(
    "R.3.4",
    "Działające połączenie z style.css, formatowanie jedynie z tego arkusza",
    ktorykolwiek(
        html_arkusz_css(I, "style.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(s_szk, "style.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Tahoma", css("style.css", "*", "font-family", "Tahoma"))
kryterium(
    "R.4.2",
    "Tło #FB8E02: kontener strony i selektor li; #232323: menu; #AEC6E6: blok główny",
    wszystkie(
        ktorykolwiek(css_dla("style.css", b_kontener, "background-color", "#FB8E02"), css("style.css", "body", "background-color", "#FB8E02")),
        css("style.css", "li", "background-color", "#FB8E02"),
        css_dla("style.css", b_nav, "background-color", "#232323"),
        css_dla("style.css", b_main, "background-color", "#AEC6E6"),
    ),
)
kryterium("R.4.3", "Kolor czcionki: selektor h1 Maroon, selektor a #232323", wszystkie(css("style.css", "h1", "color", "Maroon"), css("style.css", "a", "color", "#232323")))
kryterium(
    "R.4.4",
    "Szerokość: menu 20%, główny 80%, img 100%, li 95%",
    wszystkie(
        css_dla("style.css", b_nav, "width", "20%", akceptuj_flex_grid=True),
        css_dla("style.css", b_main, "width", "80%", akceptuj_flex_grid=True),
        css("style.css", "img", "width", "100%"),
        css("style.css", "li", "width", "95%"),
    ),
)
kryterium("R.4.5", "Wysokość 450px: menu i blok główny", wszystkie(css_dla("style.css", b_nav, "height", "450px"), css_dla("style.css", b_main, "height", "450px")))
kryterium(
    "R.4.6",
    "Padding: stopka 2px, h1 50px, li 5px; margin-top li 10px",
    wszystkie(
        css_dla("style.css", b_footer, "padding", "2px"),
        css("style.css", "h1", "padding", "50px"),
        css("style.css", "li", "padding", "5px"),
        css("style.css", "li", "margin-top", "10px"),
    ),
)
kryterium("R.4.7", "Stopka: text-align right", css_dla("style.css", b_footer, "text-align", "right"))
kryterium("R.4.8", "Blok główny: overflow scroll", ktorykolwiek(css_dla("style.css", b_main, "overflow", "scroll"), css_dla("style.css", b_main, "overflow-y", "scroll")))
kryterium(
    "R.4.9",
    "Lista bez punktorów; odnośnik: bez podkreślenia, font-size 110%",
    wszystkie(
        ktorykolwiek(css("style.css", "ul", "list-style-type", "none"), css("style.css", "ul", "list-style", "none"), css("style.css", "li", "list-style-type", "none"), css("style.css", "li", "list-style", "none")),
        css("style.css", "a", "text-decoration", ["none", "underline none"]),
        css("style.css", "a", "font-size", "110%"),
    ),
)
kryterium("R.4.10", "li:hover: tło #B36501", css("style.css", "li:hover", "background-color", "#B36501"))

# R.5 Skrypty PHP
kryterium("R.5.1", "szkolenia.php: skrypt PHP działa bez błędów i zawiera instrukcję zgodną z treścią zadania", wszystkie(php_ok(s_szk), kod_php(S, r"mysqli_query|->query\(|->prepare\(")))
kryterium("R.5.2", "Połączenie z serwerem i wybór bazy firma", php_polaczenie(S, "firma"))
kryterium("R.5.3", "Ostatnią operacją na bazie jest jej zamknięcie", php_zamkniecie(S))
kryterium(
    "R.5.4",
    "Skrypt zawiera zapytanie 1 (daty i tematy szkoleń rosnąco po dacie)",
    kod_php(S, r"SELECT\s+[`\w.]*Data`?\s*,\s*[`\w.]*Temat`?\s+FROM\s+`?szkolenia`?\s+ORDER\s+BY\s+[`\w.]*Data\b(?!`?\s+DESC)"),
)
kryterium(
    "R.5.5",
    "Data i temat szkolenia w kolejnych paragrafach w bloku głównym (18 rekordów rosnąco po dacie, pierwszy 2021-09-20 Podstawy języka C++)",
    html_wartosci(b_main_s, "p", [f"{data} {temat}" for data, temat in SZKOLENIA]),
)
kryterium("R.5.6", "Skrypt tworzy / otwiera do zapisu plik harmonogram.txt", (_linie_harmonogramu is not None, "plik harmonogram.txt nie powstał po uruchomieniu skryptu"))
kryterium(
    "R.5.7",
    "Rekordy zapisane jako osobne linie w pliku harmonogram.txt (18 linii z datą i tematem)",
    _harmonogram_ok(),
)
kryterium("R.5.8", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
