import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2022-01-02", baza="prognoza", import_sql="baza2.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza2.sql do bazy prognoza udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: wszystkie pola z tabeli pogoda dla miasta_id=1, rosnąco wg data_prognozy (9 rekordów)",
    wszystkie(
        zapytanie(
            1,
            wierszy=9,
            kolumn=7,
            warunek_wierszy=lambda w: ([int(r[0]) for r in w] == [2, 3, 4, 5, 6, 7, 8, 9, 1], "zła kolejność lub zły wybór rekordów (id kolejno: 2, 3, 4, 5, 6, 7, 8, 9, 1)"),
        ),
        # rekord innego miasta przypisany do miasta nr 1 i data wymagająca sortowania
        zapytanie_jak_wzor(
            1,
            "SELECT * FROM pogoda WHERE miasta_id = 1 ORDER BY data_prognozy",
            przed="UPDATE pogoda SET miasta_id = 1, data_prognozy = '2019-04-01' WHERE id = 17; UPDATE pogoda SET miasta_id = 2 WHERE id = 3",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: id i data_prognozy z tabeli pogoda dla opady > 30 (id: 1, 7, 8)",
    wszystkie(
        zapytanie(
            2,
            wierszy=3,
            kolumn=2,
            nazwy_kolumn=["id", "data_prognozy"],
            wszystkie_wiersze=[(1, "2019-05-31"), (7, "2019-05-15"), (8, "2019-05-16")],
            kolejnosc=False,
        ),
        # opady na granicy warunku: 30 (nie) i 31 (tak)
        zapytanie_jak_wzor(
            2,
            "SELECT id, data_prognozy FROM pogoda WHERE opady > 30",
            przed="UPDATE pogoda SET opady = 31 WHERE id = 10; UPDATE pogoda SET opady = 30 WHERE id = 7",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: data_prognozy, temperatura_noc i nazwa miasta dla temperatura_noc < 6",
    wszystkie(
        zapytanie(
            3,
            wierszy=3,
            kolumn=3,
            nazwy_kolumn=["data_prognozy", "temperatura_noc", "nazwa"],
            wszystkie_wiersze=[
                ("2019-05-14", 5, "Wroclaw"),
                ("2019-05-12", 5, "Poznan"),
                ("2019-05-13", 5, "Poznan"),
            ],
            kolejnosc=False,
        ),
        # inne miasta oraz temperatury na granicy warunku: 6 (nie) i 4 (tak)
        zapytanie_jak_wzor(
            3,
            "SELECT data_prognozy, temperatura_noc, nazwa FROM pogoda JOIN miasta ON miasta.id = pogoda.miasta_id WHERE temperatura_noc < 6",
            przed="UPDATE pogoda SET miasta_id = 6 WHERE id = 11; UPDATE pogoda SET temperatura_noc = 6 WHERE id = 12; UPDATE pogoda SET temperatura_noc = 4 WHERE id = 1",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie kolumny tekstowej 'wojewodztwo' do tabeli miasta",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SHOW COLUMNS FROM miasta",
            warunek_wierszy=lambda w: (
                any(r[0].lower() == "wojewodztwo" and any(t in str(r[1]).lower() for t in ("text", "char")) for r in w),
                "brak kolumny wojewodztwo typu tekstowego",
            ),
        ),
        # pozostałe kolumny i dane bez zmian
        sql_sprawdz("SELECT id, nazwa FROM miasta", wierszy=15),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("pogoda.php")

b_baner_l = blok(s, zawiera_selektor="img[src='logo.png']")
b_baner_s = blok(s, zawiera_selektor="h1")
b_baner_p = blok(s, zawiera_tekst="maj, 2019")
b_glowny = blok(s, zawiera_selektor="table")
b_lewy = blok(s, zawiera_selektor="img[src='obraz.jpg']")
b_prawy = blok(s, zawiera_tekst="Pobierz kwerendy")
b_stopka = blok(s, selektor="footer")

kryterium(
    "R.2.1",
    "Plik logo.png przeskalowany z zachowaniem proporcji: wysokość 80 px, szerokość 84 px (±5 px), PNG",
    wszystkie(
        obraz("logo.png", szerokosc=84, wysokosc=80, tolerancja_szer=5, format="PNG"),
        obraz_z_oryginalu("logo.png"),
    ),
)

kryterium(
    "R.2.2",
    "Plik obraz.jpg przeskalowany z zachowaniem proporcji: wysokość 200 px, szerokość 200 px (±5 px), JPEG",
    wszystkie(
        obraz("obraz.jpg", szerokosc=200, wysokosc=200, tolerancja_szer=5, format="JPEG"),
        obraz_z_oryginalu("obraz.jpg"),
    ),
)

kryterium("R.2.3", "Plik logo.png ma przezroczyste tło", obraz("logo.png", przezroczyste=True))

kryterium(
    "R.2.4",
    "Plik pogoda.php z deklaracją kodowania polskich znaków",
    wszystkie(plik_istnieje("pogoda.php"), html5(s, wymagaj_lang=False)),
)

kryterium("R.2.5", "Tytuł strony: Prognoza pogody Wrocław", html_tytul(s, "Prognoza pogody Wrocław"))

kryterium(
    "R.2.6",
    "Podział na 3 bloki banera, blok główny, bloki lewy i prawy oraz stopkę",
    wszystkie(
        html_element(b_baner_l, "img"),
        html_element(b_baner_s, "h1"),
        html_element(b_baner_p, "p"),
        html_element(b_glowny, "table"),
        html_element(b_lewy, "img"),
        html_element(b_prawy, "a"),
        html_element(b_stopka, "p"),
        (len({id(b.tag) for b in (b_baner_l, b_baner_s, b_baner_p, b_glowny, b_lewy, b_prawy, b_stopka)}) == 7, "treść nie jest podzielona na siedem osobnych bloków"),
    ),
)

kryterium(
    "R.2.7",
    "Nagłówek h1 'Prognoza dla Wrocławia', paragraf 'maj, 2019 r.' oraz 'Stronę wykonał:' z numerem zdającego w stopce",
    wszystkie(
        html_tekst(b_baner_s, "h1", "Prognoza dla Wrocławia"),
        html_tekst(b_baner_p, "p", "maj, 2019 r."),
        html_podpis(b_stopka, "p", "Stronę wykonał:"),
    ),
)

kryterium(
    "R.2.8",
    "W bloku głównym tabela o 5 kolumnach (<table>, <tr>, <td>)",
    html_tabela(b_glowny, kolumn=5, wymagaj_td=True),
)

kryterium(
    "R.2.9",
    "Wiersz nagłówkowy tabeli (<tr>, <th>): DATA, TEMPERATURA W NOCY, TEMPERATURA W DZIEŃ, OPADY [mm/h], CIŚNIENIE [hPa]",
    html_wartosci(b_glowny, "table tr > th", ["DATA", "TEMPERATURA W NOCY", "TEMPERATURA W DZIEŃ", "OPADY [mm/h]", "CIŚNIENIE [hPa]"]),
)

kryterium(
    "R.2.10",
    "Obrazy: logo.png (alt='meteo') w lewym banerze oraz obraz.jpg (alt='Polska, Wrocław') w bloku lewym",
    wszystkie(
        html_znacznik(b_baner_l, "img", {"src": "logo.png", "alt": "meteo"}),
        html_znacznik(b_lewy, "img", {"src": "obraz.jpg", "alt": "Polska, Wrocław"}),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'Pobierz kwerendy' otwierający/pobierający plik kwerendy.txt",
    html_link(b_prawy, tekst="Pobierz kwerendy", href="kwerendy.txt"),
)

kryterium(
    "R.3.3",
    "Zewnętrzny arkusz styl2.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl2.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

_NIEBIESKIE = [
    "blue",
    "darkblue",
    "mediumblue",
    "navy",
    "royalblue",
    "dodgerblue",
    "steelblue",
    "deepskyblue",
    "cornflowerblue",
    "cadetblue",
    "skyblue",
    "lightblue",
    "midnightblue",
    "slateblue",
    "rgb(0, 0, 255)",
    "rgb(70, 130, 180)",
    "#0000ff",
    "#00f",
    "#4682b4",
]
_OBRAM_NIEBIESKIE = [f"1px solid {k}" for k in _NIEBIESKIE]

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Helvetica",
    css("styl2.css", ["*", "body", "html"], "font-family", "Helvetica"),
)

kryterium(
    "R.4.2",
    "Tło: rgb(70, 130, 180) dla banera, lewego i prawego; rgb(224, 255, 255) dla głównego i stopki",
    wszystkie(
        css_dla("styl2.css", b_baner_l, "background-color", "rgb(70, 130, 180)"),
        css_dla("styl2.css", b_baner_s, "background-color", "rgb(70, 130, 180)"),
        css_dla("styl2.css", b_baner_p, "background-color", "rgb(70, 130, 180)"),
        css_dla("styl2.css", b_lewy, "background-color", "rgb(70, 130, 180)"),
        css_dla("styl2.css", b_prawy, "background-color", "rgb(70, 130, 180)"),
        css_dla("styl2.css", b_glowny, "background-color", "rgb(224, 255, 255)"),
        css_dla("styl2.css", b_stopka, "background-color", "rgb(224, 255, 255)"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla wszystkich bloków banera",
    wszystkie(
        css_dla("styl2.css", b_baner_l, "color", "white"),
        css_dla("styl2.css", b_baner_s, "color", "white"),
        css_dla("styl2.css", b_baner_p, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość: 80px dla wszystkich bloków banera oraz 200px dla lewego i prawego",
    wszystkie(
        css_dla("styl2.css", b_baner_l, "height", "80px"),
        css_dla("styl2.css", b_baner_s, "height", "80px"),
        css_dla("styl2.css", b_baner_p, "height", "80px"),
        css_dla("styl2.css", b_lewy, "height", "200px"),
        css_dla("styl2.css", b_prawy, "height", "200px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: baner lewy i prawy 25%; baner środkowy, blok lewy i prawy 50%",
    wszystkie(
        css_dla("styl2.css", b_baner_l, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_baner_p, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_baner_s, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_lewy, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_prawy, "width", "50%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla środkowego banera, bloku lewego i prawego",
    wszystkie(
        css_dla("styl2.css", b_baner_s, "text-align", "center"),
        css_dla("styl2.css", b_lewy, "text-align", "center"),
        css_dla("styl2.css", b_prawy, "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Padding 40px dla bloku głównego",
    css_dla("styl2.css", b_glowny, "padding", "40px"),
)

kryterium(
    "R.4.8",
    "Tabela: width 100%, border-collapse collapse, obramowanie 1px solid niebieskie",
    wszystkie(
        css_dla("styl2.css", b_glowny, "width", "100%", selektor_html="table"),
        css_dla("styl2.css", b_glowny, "border-collapse", "collapse", selektor_html="table"),
        css_dla("styl2.css", b_glowny, "border", _OBRAM_NIEBIESKIE, selektor_html="table"),
    ),
)

kryterium(
    "R.4.9",
    "Komórki danych (td): obramowanie 1px solid niebieskie",
    css_dla("styl2.css", b_glowny, "border", _OBRAM_NIEBIESKIE, selektor_html="td", wszystkie=True),
)

kryterium(
    "R.4.10",
    "Nagłówki tabeli (th): niebieskie tło, biały kolor czcionki, obramowanie 1px solid niebieskie",
    wszystkie(
        css_dla("styl2.css", b_glowny, "background-color", _NIEBIESKIE, selektor_html="th", wszystkie=True),
        css_dla("styl2.css", b_glowny, "color", "white", selektor_html="th", wszystkie=True),
        css_dla("styl2.css", b_glowny, "border", _OBRAM_NIEBIESKIE, selektor_html="th", wszystkie=True),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt
# ---------------------------------------------------------------------------

POGODA = "SELECT data_prognozy, temperatura_noc, temperatura_dzien, opady, cisnienie FROM pogoda WHERE miasta_id = 1 ORDER BY data_prognozy"
PROGNOZA = [tuple(map(str, wiersz)) for wiersz in sql_wiersze(POGODA)]

# Druga strona po zmianie danych w bazie: skrypt ma wypisywać dane z bazy, w kolejności dat
wykonaj_sql("UPDATE pogoda SET data_prognozy = '2019-06-15', opady = 44 WHERE id = 2")
wykonaj_sql("UPDATE pogoda SET miasta_id = 1 WHERE id = 17")
PROGNOZA2 = [tuple(map(str, wiersz)) for wiersz in sql_wiersze(POGODA)]
s2 = pobierz_php("pogoda.php")
b_glowny2 = blok(s2, zawiera_selektor="table")
wykonaj_sql("UPDATE pogoda SET data_prognozy = '2019-05-10', opady = 0 WHERE id = 2")
wykonaj_sql("UPDATE pogoda SET miasta_id = 2 WHERE id = 17")

kryterium(
    "R.5.1",
    "Połączenie z bazą prognoza i brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_ok(s2),
        php_polaczenie("pogoda.php", "prognoza", wymagaj_localhost_root=True),
    ),
)

kryterium(
    "R.5.2",
    "Ostatnią operacją na bazie jest zamknięcie połączenia",
    wszystkie(
        php_zamkniecie("pogoda.php"),
        # po ostatnim zamknięciu połączenia nie ma już zapytań ani odczytu wyników
        kod_php("pogoda.php", r"(mysqli_close\s*\(|->\s*close\s*\(|=\s*null\s*;)(?!.*(mysqli_(query|fetch\w*)|->\s*(query|fetch\w*|execute))\s*\()"),
    ),
)

kryterium(
    "R.5.3",
    "Skrypt wysyła do bazy danych zapytanie 1",
    kod_php(
        "pogoda.php",
        r"SELECT\s+.*FROM\s+`?pogoda`?\s+WHERE\s+`?miasta_id`?\s*(?:=|LIKE)\s*'?1'?\s+ORDER\s+BY\s+`?data_prognozy`?(?!\s+DESC)",
    ),
)

kryterium(
    "R.5.4",
    "Skrypt wyświetla 9 rekordów prognozy w osobnych wierszach i w odpowiednich kolumnach tabeli w bloku głównym",
    wszystkie(
        html_tabela(b_glowny, wierszy=10, kolumn=5, wymagaj_td=True),
        html_wiersze_tabeli(b_glowny, PROGNOZA),
        # po zmianie danych w bazie: 10 rekordów w kolejności dat
        html_tabela(b_glowny2, wierszy=11, kolumn=5, wymagaj_td=True),
        html_wiersze_tabeli(b_glowny2, PROGNOZA2),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
