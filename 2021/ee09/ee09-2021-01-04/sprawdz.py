import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2021-01-04", baza="egzamin", import_sql="egzamin.sql", bez_komentarzy=True)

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
    "Zapytanie 1: dodanie do tabeli wynik rekordu (bmi_id=1, data_pomiaru='2020-05-20', wynik=15)",
    wszystkie(
        zapytanie(1),
        sql_sprawdz(
            "SELECT bmi_id, CAST(data_pomiaru AS CHAR), wynik FROM wynik WHERE bmi_id=1 AND data_pomiaru='2020-05-20' AND wynik=15",
            min_wierszy=1,
        ),
        # klucz główny ma nadać baza - w tabeli są już inne rekordy
        zapytanie_jak_wzor(
            1,
            "INSERT INTO wynik (bmi_id, data_pomiaru, wynik) VALUES (1, '2020-05-20', 15)",
            przed="INSERT INTO wynik VALUES (2, 4, '2020-05-25', 35), (50, 1, '2020-05-26', 17)",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: id, informacja, wart_min z tabeli bmi (4 rekordy)",
    wszystkie(
        zapytanie(
            2,
            wierszy=4,
            kolumn=3,
            nazwy_kolumn=["id", "informacja", "wart_min"],
            wszystkie_wiersze=[
                (1, "niedowaga", 0),
                (2, "waga prawidlowa", 19),
                (3, "nadwaga", 26),
                (4, "otylosc", 31),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT id, informacja, wart_min FROM bmi",
            przed="INSERT INTO bmi (wart_min, wart_max, informacja) VALUES (101, 200, 'blad pomiaru')",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: wynik z tabeli wynik oraz informacja z tabeli bmi (relacja)",
    wszystkie(
        zapytanie(
            3,
            min_wierszy=1,
            kolumn=2,
            nazwy_kolumn=["wynik", "informacja"],
            zawiera_wiersz=(20, "waga prawidlowa"),
            warunek_wierszy=lambda w: (len(w) <= 2, f"zwrócono {len(w)} wierszy (możliwy brak warunku złączenia)"),
        ),
        # pomiary z innych przedziałów BMI
        zapytanie_jak_wzor(
            3,
            "SELECT wynik, bmi.informacja FROM wynik JOIN bmi ON wynik.bmi_id = bmi.id",
            przed="UPDATE wynik SET bmi_id = 1; INSERT INTO wynik (bmi_id, data_pomiaru, wynik) VALUES (4, '2020-05-25', 35), (2, '2020-05-26', 22)",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: wart_min i wart_max z tabeli bmi dla niedowagi (0, 18)",
    wszystkie(
        zapytanie(
            4,
            wierszy=1,
            kolumn=2,
            nazwy_kolumn=["wart_min", "wart_max"],
            pierwszy_wiersz=(0, 18),
        ),
        # warunek ma dotyczyć pola informacja, a nie id
        zapytanie_jak_wzor(
            4,
            "SELECT wart_min, wart_max FROM bmi WHERE informacja = 'niedowaga'",
            przed="UPDATE bmi SET informacja = 'otylosc' WHERE informacja = 'niedowaga'; UPDATE bmi SET informacja = 'niedowaga' WHERE id = 2",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("waga.php")

b_baner = blok(s, zawiera_tekst="Oblicz wskaźnik BMI")
b_logo = blok(s, zawiera_selektor="img[src='wzor.png']")
b_lewy = blok(s, zawiera_selektor="img[src='rys1.png']")
b_prawy = blok(s, zawiera_selektor="form")
b_glowny = blok(s, zawiera_selektor="table")
b_stopka = blok(s, zawiera_tekst="Autor:")
b_kontener = rodzic(b_baner, "kontener całej strony")

kryterium(
    "R.2.1",
    "Plik rys1.png przeskalowany z zachowaniem proporcji: wysokość 300 px, szerokość 364 px (±5 px), przezroczystość",
    wszystkie(
        obraz("rys1.png", wysokosc=300, tolerancja=0, przezroczyste=True, format="PNG"),
        obraz("rys1.png", szerokosc=364, tolerancja=5),
    ),
)

kryterium(
    "R.2.2",
    "Plik waga.php z właściwym standardem kodowania polskich znaków",
    wszystkie(plik_istnieje("waga.php"), html5(s, wymagaj_lang=False)),
)

kryterium("R.2.3", "Tytuł strony: Twój wskaźnik BMI", html_tytul(s, "Twój wskaźnik BMI"))


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.4",
    "Podział strony na bloki (znaczniki sekcji): baner, logo, lewy, prawy, główny, stopka",
    wszystkie(
        _rozne_bloki(b_baner, b_logo, b_lewy, b_prawy, b_glowny, b_stopka),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=6),
    ),
)

kryterium(
    "R.2.5",
    "Nagłówek h2 'Oblicz wskaźnik BMI' w banerze i h1 'Podaj dane' w bloku prawym",
    wszystkie(
        html_tekst(b_baner, "h2", "Oblicz wskaźnik BMI"),
        html_tekst(b_prawy, "h1", "Podaj dane"),
    ),
)

kryterium(
    "R.2.6",
    "Obrazy wzor.png (logo) i rys1.png (lewy); przynajmniej jeden ma alt ('liczymy BMI' lub 'zrzuć kalorie!')",
    wszystkie(
        html_atrybut(b_logo, "img", "src", "wzor.png"),
        html_atrybut(b_lewy, "img", "src", "rys1.png"),
        ktorykolwiek(
            html_atrybut(b_logo, "img[src='wzor.png']", "alt", "liczymy BMI"),
            html_atrybut(b_lewy, "img[src='rys1.png']", "alt", "zrzuć kalorie!"),
        ),
    ),
)

kryterium("R.2.7", "W bloku prawym umieszczono formularz <form>", html_element(b_prawy, "form"))

kryterium(
    "R.2.8",
    "W formularzu dwa pola edycyjne oraz przycisk 'Licz BMI i zapisz wynik'",
    wszystkie(
        html_element(b_prawy, "form input:not([type='submit']):not([type='button']):not([type='reset'])", dokladnie=2),
        html_przycisk_submit(b_prawy, tekst="Licz BMI i zapisz wynik"),
    ),
)

kryterium(
    "R.2.9",
    "W bloku głównym tabela o 3 kolumnach i min. 1 wierszu (<table>, <tr>, <td>)",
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
        html_przycisk_submit(b_prawy),
        html_element(b_prawy, "form input[type='number']", min_ile=1),
    ),
)

kryterium(
    "R.3.3",
    "Formularz wysyła dane metodą POST do tego samego pliku",
    html_formularz(b_prawy, metoda="post", ten_sam_plik=True),
)

kryterium(
    "R.3.4",
    "Kliknięcie odsyłacza otwiera plik ze zrzutem ekranu (np. kw2.jpg)",
    # adres względny do obrazu innego niż grafiki strony
    html_znacznik(s, "a", {"href": re.compile(r"^(?![a-z]+:|[/\\]|(?:wzor|rys1)\.).+\.(?:jpe?g|png)$", re.I)}),
)

kryterium(
    "R.3.5",
    "Zewnętrzny arkusz styl4.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl4.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

_ZOLTE = ["yellow", "gold", "lightyellow", "khaki", "lemonchiffon", "palegoldenrod", "goldenrod", "#ffff00", "#ff0"]

kryterium(
    "R.4.1",
    "Krój czcionki Helvetica dla body lub kontenera całej strony",
    ktorykolwiek(
        css("styl4.css", ["body", "html", "*"], "font-family", "Helvetica"),
        css_dla("styl4.css", b_kontener, "font-family", "Helvetica"),
    ),
)

kryterium(
    "R.4.2",
    "Tło #FFE4B5 (body lub kontener) oraz #4B0082 (baner, główny, stopka)",
    wszystkie(
        ktorykolwiek(
            css("styl4.css", ["body", "html"], "background-color", "#FFE4B5"),
            css_dla("styl4.css", b_kontener, "background-color", "#FFE4B5"),
        ),
        css_dla("styl4.css", b_baner, "background-color", "#4B0082"),
        css_dla("styl4.css", b_glowny, "background-color", "#4B0082"),
        css_dla("styl4.css", b_stopka, "background-color", "#4B0082"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera, stopki i znacznika tabeli",
    wszystkie(
        css_dla("styl4.css", b_baner, "color", "white"),
        css_dla("styl4.css", b_stopka, "color", "white"),
        css_dla("styl4.css", b_glowny, "color", "white", selektor_html="table"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość: logo i baner 100px, blok lewy i prawy 300px",
    wszystkie(
        css_dla("styl4.css", b_logo, "height", "100px"),
        css_dla("styl4.css", b_baner, "height", "100px"),
        css_dla("styl4.css", b_lewy, "height", "300px"),
        css_dla("styl4.css", b_prawy, "height", "300px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: logo 25%, baner 75%, lewy 45%, prawy 55%, table 90%",
    wszystkie(
        css_dla("styl4.css", b_logo, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_baner, "width", "75%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_lewy, "width", "45%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_prawy, "width", "55%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_glowny, "width", "90%", selektor_html="table"),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla banera, bloku prawego i znacznika tabeli",
    wszystkie(
        css_dla("styl4.css", b_baner, "text-align", "center"),
        css_dla("styl4.css", b_prawy, "text-align", "center"),
        css_dla("styl4.css", b_glowny, "text-align", "center", selektor_html="table"),
    ),
)

kryterium(
    "R.4.7",
    "Padding 60px (główny), 40px (stopka) oraz margin 40px (form)",
    wszystkie(
        css_dla("styl4.css", b_glowny, "padding", "60px"),
        css_dla("styl4.css", b_stopka, "padding", "40px"),
        css_dla("styl4.css", b_prawy, "margin", "40px", selektor_html="form"),
    ),
)

kryterium(
    "R.4.8",
    "Obramowanie 1px dashed żółte (dowolny odcień) dla znacznika tabeli",
    css_dla("styl4.css", b_glowny, "border", [f"1px dashed {k}" for k in _ZOLTE], selektor_html="table"),
)

kryterium(
    "R.4.9",
    "Po najechaniu kursorem (:hover) na wiersz tabeli (tr): tło #9370DB, czcionka żółta",
    wszystkie(
        css_dla("styl4.css", b_glowny, "background-color", "#9370DB", selektor_html="table tr", pseudoklasa=":hover"),
        css_dla("styl4.css", b_glowny, "color", _ZOLTE, selektor_html="table tr", pseudoklasa=":hover"),
    ),
)

kryterium(
    "R.4.10",
    "Rozmiar czcionki 150% dla banera",
    css_dla("styl4.css", b_baner, "font-size", "150%"),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

wykonaj_sql("DELETE FROM wynik")
s_pusty = wyslij_formularz("waga.php", ["", ""])
s_niedowaga = wyslij_formularz("waga.php", ["50", "180"])   # BMI = 15.43 -> id 1
s_prawidlowa = wyslij_formularz("waga.php", ["70", "170"])  # BMI = 24.22 -> id 2
s_nadwaga = wyslij_formularz("waga.php", ["85", "175"])     # BMI = 27.76 -> id 3
s_otylosc = wyslij_formularz("waga.php", ["110", "170"])    # BMI = 38.06 -> id 4

b_prawy_praw = blok(s_prawidlowa, zawiera_selektor="form")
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
        kod_php("waga.php", r"\S+"),
    ),
)

kryterium(
    "R.5.2",
    "Połączenie z serwerem bazy danych i wybór bazy egzamin",
    php_polaczenie("waga.php", "egzamin"),
)

kryterium("R.5.3", "Zamknięcie połączenia z bazą danych", php_zamkniecie("waga.php"))

kryterium(
    "R.5.4",
    "W skrypcie obsługującym formularz zastosowano tablicę $_POST",
    kod_php("waga.php", r"\$_POST\s*\["),
)

kryterium(
    "R.5.5",
    "Skrypt 1 wysyła zmodyfikowane zapytanie 1 (INSERT do wynik) lub Skrypt 2 wysyła zapytanie 2",
    ktorykolwiek(
        kod_php("waga.php", r"INSERT\s+INTO\s+`?wynik`?[^;]*?(?:\$|\?|:\w+)"),
        kod_php("waga.php", r"SELECT.+id.+informacja.+wart_min.+FROM\s+`?bmi`?"),
    ),
)

kryterium(
    "R.5.6",
    "Skrypt 1 oblicza wskaźnik BMI ze wzoru waga / (wzrost * wzrost) * 10000 (dla 70 kg, 170 cm -> ~24.22)",
    ktorykolwiek(
        html_tekst(b_prawy_praw, None, "24.22"),
        html_tekst(b_prawy_praw, None, "24,22"),
    ),
)

kryterium(
    "R.5.7",
    "Skrypt 1 wyświetla wynik wg wzoru: 'Twoja waga: <waga>; Twój wzrost: <wzrost> BMI wynosi: <wynik>'",
    wszystkie(
        html_tekst(b_prawy_praw, None, "Twoja waga: 70"),
        html_tekst(b_prawy_praw, None, "Twój wzrost: 170"),
        html_tekst(b_prawy_praw, None, "BMI wynosi: 24.22"),
    ),
)

kryterium(
    "R.5.8",
    "Skrypt 1 wyznacza przedział BMI (1 niedowaga, 2 prawidłowa, 3 nadwaga, 4 otyłość) i zapisuje do tabeli wynik",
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

kryterium(
    "R.5.9",
    "Skrypt 2 wyświetla dane w komórkach tabeli (4 wiersze danych z tabeli bmi: id, informacja, wart_min)",
    wszystkie(
        html_tabela(b_glowny, wierszy=5, kolumn=3, wymagaj_td=True),
        html_wiersze_tabeli(
            b_glowny,
            [("1", "niedowaga", "0"), ("2", "waga prawidlowa", "19"), ("3", "nadwaga", "26"), ("4", "otylosc", "31")],
        ),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
