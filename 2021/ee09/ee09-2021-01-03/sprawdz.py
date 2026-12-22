import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2021-01-03", baza="egzamin", import_sql="egzamin.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z egzamin.sql do bazy egzamin udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: informacja, wart_min, wart_max z tabeli bmi (4 rekordy)",
    wszystkie(
        zapytanie(
            1,
            wierszy=4,
            kolumn=3,
            nazwy_kolumn=["informacja", "wart_min", "wart_max"],
            wszystkie_wiersze=[
                ("niedowaga", 0, 18),
                ("waga prawidlowa", 19, 25),
                ("nadwaga", 26, 30),
                ("otylosc", 31, 100),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            1,
            "SELECT informacja, wart_min, wart_max FROM bmi",
            przed="INSERT INTO bmi (wart_min, wart_max, informacja) VALUES (101, 200, 'blad pomiaru')",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: dodanie do tabeli wynik rekordu (bmi_id=3, data_pomiaru='2020-05-10', wynik=27)",
    wszystkie(
        zapytanie(2),
        sql_sprawdz(
            "SELECT bmi_id, CAST(data_pomiaru AS CHAR), wynik FROM wynik WHERE bmi_id=3 AND data_pomiaru='2020-05-10' AND wynik=27",
            min_wierszy=1,
        ),
        # klucz główny ma nadać baza - w tabeli są już inne rekordy
        zapytanie_jak_wzor(
            2,
            "INSERT INTO wynik (bmi_id, data_pomiaru, wynik) VALUES (3, '2020-05-10', 27)",
            przed="INSERT INTO wynik VALUES (2, 4, '2020-05-25', 35), (50, 1, '2020-05-26', 17)",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: wynik, data_pomiaru z tabeli wynik oraz informacja z tabeli bmi (relacja 1..n)",
    wszystkie(
        zapytanie(
            3,
            min_wierszy=1,
            kolumn=3,
            nazwy_kolumn=["wynik", "data_pomiaru", "informacja"],
            zawiera_wiersz=(20, "2020-05-24", "waga prawidlowa"),
            warunek_wierszy=lambda w: (len(w) <= 2, f"zwrócono {len(w)} wierszy (możliwy brak warunku złączenia)"),
        ),
        # pomiary z innych przedziałów BMI
        zapytanie_jak_wzor(
            3,
            "SELECT wynik, data_pomiaru, bmi.informacja FROM wynik JOIN bmi ON wynik.bmi_id = bmi.id",
            przed="UPDATE wynik SET bmi_id = 1; INSERT INTO wynik (bmi_id, data_pomiaru, wynik) VALUES (4, '2020-05-25', 35), (2, '2020-05-26', 22)",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: wart_min i wart_max z tabeli bmi dla nadwagi (26, 30)",
    wszystkie(
        zapytanie(
            4,
            wierszy=1,
            kolumn=2,
            nazwy_kolumn=["wart_min", "wart_max"],
            pierwszy_wiersz=(26, 30),
        ),
        # warunek ma dotyczyć pola informacja, a nie id
        zapytanie_jak_wzor(
            4,
            "SELECT wart_min, wart_max FROM bmi WHERE informacja = 'nadwaga'",
            przed="UPDATE bmi SET informacja = 'otylosc' WHERE informacja = 'nadwaga'; UPDATE bmi SET informacja = 'nadwaga' WHERE id = 2",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("bmi.php")

b_logo = blok(s, zawiera_selektor="img[src='wzor.png']")
b_baner = blok(s, zawiera_tekst="Oblicz swoje BMI")
b_glowny = blok(s, zawiera_selektor="table")
b_lewy = blok(s, zawiera_selektor="form")
b_prawy = blok(s, zawiera_selektor="img[src='rys1.png']")
b_stopka = blok(s, zawiera_selektor="a[href*='kwerendy.txt']")
b_kontener = rodzic(b_logo, "kontener całej strony")

kryterium(
    "R.2.1",
    "Plik rys1.png przeskalowany z zachowaniem proporcji: wysokość 400 px, szerokość 330 px (±5 px), przezroczystość",
    wszystkie(
        obraz("rys1.png", wysokosc=400, tolerancja=0, przezroczyste=True, format="PNG"),
        obraz("rys1.png", szerokosc=330, tolerancja=5),
    ),
)

kryterium(
    "R.2.2",
    "Plik bmi.php z właściwym standardem kodowania polskich znaków",
    wszystkie(plik_istnieje("bmi.php"), html5(s, wymagaj_lang=False)),
)

kryterium("R.2.3", "Tytuł strony: Twoje BMI", html_tytul(s, "Twoje BMI"))


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.4",
    "Podział strony na bloki (znaczniki sekcji): logo, baner, główny, lewy, prawy, stopka",
    wszystkie(
        _rozne_bloki(b_logo, b_baner, b_glowny, b_lewy, b_prawy, b_stopka),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=6),
    ),
)

kryterium(
    "R.2.5",
    "Nagłówek h1 'Oblicz swoje BMI' w banerze i h2 'Podaj wagę i wzrost' w bloku lewym",
    wszystkie(
        html_tekst(b_baner, "h1", "Oblicz swoje BMI"),
        html_tekst(b_lewy, "h2", "Podaj wagę i wzrost"),
    ),
)

kryterium(
    "R.2.6",
    "Obrazy wzor.png (logo) i rys1.png (prawy); przynajmniej jeden ma alt ('wzór BMI' lub 'ćwiczenia')",
    wszystkie(
        html_atrybut(b_logo, "img", "src", "wzor.png"),
        html_atrybut(b_prawy, "img", "src", "rys1.png"),
        ktorykolwiek(
            html_atrybut(b_logo, "img[src='wzor.png']", "alt", "wzór BMI"),
            html_atrybut(b_prawy, "img[src='rys1.png']", "alt", "ćwiczenia"),
        ),
    ),
)

kryterium("R.2.7", "W bloku lewym umieszczono formularz <form>", html_element(b_lewy, "form"))

kryterium(
    "R.2.8",
    "W formularzu dwa pola edycyjne oraz przycisk 'Oblicz i zapamiętaj wynik'",
    wszystkie(
        html_element(b_lewy, "form input:not([type='submit']):not([type='button']):not([type='reset'])", dokladnie=2),
        html_przycisk_submit(b_lewy, tekst="Oblicz i zapamiętaj wynik"),
    ),
)

kryterium(
    "R.2.9",
    "W bloku głównym tabela o 3 kolumnach i min. 1 wierszu danych (<table>, <tr>, <td>)",
    html_tabela(b_glowny, min_wierszy=2, kolumn=3, wymagaj_td=True),
)

kryterium(
    "R.2.10",
    "Pierwszy wiersz tabeli jest wierszem nagłówkowym (<th> lub <thead><td>)",
    ktorykolwiek(
        html_element(b_glowny, "table tr:first-of-type th", dokladnie=3),
        html_element(b_glowny, "table thead tr td", dokladnie=3),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Przycisk wysyła dane z formularza (submit) oraz przynajmniej jedno pole jest typu liczbowego (number)",
    wszystkie(
        html_przycisk_submit(b_lewy),
        html_element(b_lewy, "form input[type='number']", min_ile=1),
    ),
)

kryterium(
    "R.3.3",
    "Formularz wysyła dane metodą POST do tego samego pliku",
    html_formularz(b_lewy, metoda="post", ten_sam_plik=True),
)

kryterium(
    "R.3.4",
    "Kliknięcie odsyłacza otwiera plik kwerendy.txt",
    html_link(s, href="kwerendy.txt", wzgledna=True),
)

kryterium(
    "R.3.5",
    "Zewnętrzny arkusz styl3.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl3.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Krój czcionki Georgia dla body lub kontenera całej strony",
    ktorykolwiek(
        css("styl3.css", ["body", "html", "*"], "font-family", "Georgia"),
        css_dla("styl3.css", b_kontener, "font-family", "Georgia"),
    ),
)

kryterium(
    "R.4.2",
    "Tło #FFFAFA (body lub kontener) oraz #FF7F50 (logo, baner, główny, stopka)",
    wszystkie(
        ktorykolwiek(
            css("styl3.css", ["body", "html"], "background-color", "#FFFAFA"),
            css_dla("styl3.css", b_kontener, "background-color", "#FFFAFA"),
        ),
        css_dla("styl3.css", b_logo, "background-color", "#FF7F50"),
        css_dla("styl3.css", b_baner, "background-color", "#FF7F50"),
        css_dla("styl3.css", b_glowny, "background-color", "#FF7F50"),
        css_dla("styl3.css", b_stopka, "background-color", "#FF7F50"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla znacznika tabeli",
    css_dla("styl3.css", b_glowny, "color", "white", selektor_html="table"),
)

kryterium(
    "R.4.4",
    "Wysokość: logo i baner 100px, blok lewy i prawy 400px",
    wszystkie(
        css_dla("styl3.css", b_logo, "height", "100px"),
        css_dla("styl3.css", b_baner, "height", "100px"),
        css_dla("styl3.css", b_lewy, "height", "400px"),
        css_dla("styl3.css", b_prawy, "height", "400px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: logo 25%, baner 75%, lewy 40%, prawy 60%, table 80%",
    wszystkie(
        css_dla("styl3.css", b_logo, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_baner, "width", "75%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_lewy, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_prawy, "width", "60%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_glowny, "width", "80%", selektor_html="table"),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka (baner, table) oraz do prawej (blok prawy)",
    wszystkie(
        css_dla("styl3.css", b_baner, "text-align", "center"),
        css_dla("styl3.css", b_glowny, "text-align", "center", selektor_html="table"),
        css_dla("styl3.css", b_prawy, "text-align", "right"),
    ),
)

kryterium(
    "R.4.7",
    "Padding 70px (główny), 20px (stopka) oraz margin 80px (form)",
    wszystkie(
        css_dla("styl3.css", b_glowny, "padding", "70px"),
        css_dla("styl3.css", b_stopka, "padding", "20px"),
        css_dla("styl3.css", b_lewy, "margin", "80px", selektor_html="form"),
    ),
)

kryterium(
    "R.4.8",
    "Obramowanie 1px dotted white dla znacznika tabeli",
    css_dla("styl3.css", b_glowny, "border", "1px dotted white", selektor_html="table"),
)

kryterium(
    "R.4.9",
    "Po najechaniu kursorem (:hover) na wiersz tabeli (tr): tło #D3D3D3, czcionka czarna",
    wszystkie(
        css_dla("styl3.css", b_glowny, "background-color", "#D3D3D3", selektor_html="table tr", pseudoklasa=":hover"),
        css_dla("styl3.css", b_glowny, "color", "black", selektor_html="table tr", pseudoklasa=":hover"),
    ),
)

kryterium(
    "R.4.10",
    "Rozmiar czcionki 130% dla banera",
    css_dla("styl3.css", b_baner, "font-size", "130%"),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

wykonaj_sql("DELETE FROM wynik")
s_pusty = wyslij_formularz("bmi.php", ["", ""])
s_niedowaga = wyslij_formularz("bmi.php", ["50", "180"])   # BMI = 15.43 -> id 1
s_prawidlowa = wyslij_formularz("bmi.php", ["60", "170"])  # BMI = 20.76 -> id 2
s_nadwaga = wyslij_formularz("bmi.php", ["85", "175"])     # BMI = 27.76 -> id 3
s_otylosc = wyslij_formularz("bmi.php", ["110", "170"])    # BMI = 38.06 -> id 4

b_lewy_praw = blok(s_prawidlowa, zawiera_selektor="form")
dzis = date.today().isoformat()

kryterium(
    "R.5.1",
    "Skrypt napisano w języku PHP i działa bez błędów/ostrzeżeń",
    wszystkie(
        php_ok(s),
        php_ok(s_pusty),
        php_ok(s_niedowaga),
        php_ok(s_prawidlowa),
        php_ok(s_nadwaga),
        php_ok(s_otylosc),
        kod_php("bmi.php", r"\S+"),
    ),
)

kryterium(
    "R.5.2",
    "Połączenie z serwerem bazy danych i wybór bazy egzamin",
    php_polaczenie("bmi.php", "egzamin"),
)

kryterium("R.5.3", "Zamknięcie połączenia z bazą danych", php_zamkniecie("bmi.php"))

kryterium(
    "R.5.4",
    "W skrypcie obsługującym formularz zastosowano tablicę $_POST",
    kod_php("bmi.php", r"\$_POST\s*\["),
)

kryterium(
    "R.5.5",
    "Skrypt 1 wysyła zapytanie 1 lub Skrypt 2 wysyła zmodyfikowane zapytanie 2 (INSERT do wynik)",
    ktorykolwiek(
        kod_php("bmi.php", r"SELECT.+informacja.+wart_min.+wart_max.+FROM\s+`?bmi`?"),
        kod_php("bmi.php", r"INSERT\s+INTO\s+`?wynik`?[^;]*?(?:\$|\?|:\w+)"),
    ),
)

kryterium(
    "R.5.6",
    "Skrypt 1 wyświetla dane w komórkach tabeli (4 wiersze danych z tabeli bmi)",
    wszystkie(
        html_tabela(b_glowny, wierszy=5, kolumn=3, wymagaj_td=True),
        html_wiersze_tabeli(
            b_glowny,
            [("niedowaga", "0", "18"), ("waga prawidlowa", "19", "25"), ("nadwaga", "26", "30"), ("otylosc", "31", "100")],
        ),
    ),
)

kryterium(
    "R.5.7",
    "Skrypt 2 oblicza wskaźnik BMI ze wzoru waga / (wzrost * wzrost) * 10000 (dla 60 kg, 170 cm -> ~20.76)",
    ktorykolwiek(
        html_tekst(b_lewy_praw, None, "20.76"),
        html_tekst(b_lewy_praw, None, "20,76"),
    ),
)

kryterium(
    "R.5.8",
    "Skrypt 2 wyświetla wynik wg wzoru: 'Twoja waga: <waga>; Twój wzrost: <wzrost> BMI wynosi: <wynik>'",
    wszystkie(
        html_tekst(b_lewy_praw, None, "Twoja waga: 60"),
        html_tekst(b_lewy_praw, None, "Twój wzrost: 170"),
        html_tekst(b_lewy_praw, None, "BMI wynosi: 20.76"),
    ),
)

kryterium(
    "R.5.9",
    "Skrypt 2 wyznacza przedział BMI (1 niedowaga, 2 prawidłowa, 3 nadwaga, 4 otyłość) i zapisuje do tabeli wynik",
    # kolejne pomiary: niedowaga, waga prawidłowa, nadwaga, otyłość
    sql_sprawdz(
        f"SELECT bmi_id FROM wynik WHERE data_pomiaru='{dzis}' ORDER BY id",
        wierszy=4,
        warunek_wierszy=lambda w: (
            [int(r[0]) for r in w] == [1, 2, 3, 4],
            f"zapisane bmi_id dla niedowagi, wagi prawidłowej, nadwagi i otyłości: {[r[0] for r in w]}, oczekiwano [1, 2, 3, 4]",
        ),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
