import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2022-01-05", baza="portal", import_sql="baza.sql")

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza.sql do bazy portal udokumentowany plikiem egzamin.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: haslo z tabeli uzytkownicy dla loginu Justyna",
    zapytanie(
        1,
        wierszy=1,
        kolumn=1,
        nazwy_kolumn=["haslo"],
        wartosc="a056c8d05ae9ac6ca180bc991b93b7ffe37563e0",
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: zliczenie wierszy w tabeli dane (11)",
    zapytanie(2, wierszy=1, kolumn=1, wartosc=11),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: login, rok_urodz, przyjaciol, hobby, zdjecie dla Justyny (relacja 1..1)",
    zapytanie(
        3,
        wierszy=1,
        kolumn=5,
        nazwy_kolumn=["login", "rok_urodz", "przyjaciol", "hobby", "zdjecie"],
        zawiera_wiersz=("Justyna", 1995, 10, "moda", "o6.jpg"),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie kolumny tekstowej 'stanowisko' do tabeli dane",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SHOW COLUMNS FROM dane",
            warunek_wierszy=lambda w: any(
                r[0].lower() == "stanowisko"
                and any(t in str(r[1]).lower() for t in ("text", "char"))
                for r in w
            ),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("uzytkownicy.php")
s_brak = wyslij_formularz("uzytkownicy.php", ["NieMaTakiego", "xxx"])
s_zle_haslo = wyslij_formularz("uzytkownicy.php", ["Heniek", "zlehaslo"])
s_ok = wyslij_formularz("uzytkownicy.php", ["Heniek", "iii"])

b_baner_l = blok(s, zawiera_tekst="Nasze osiedle")
b_baner_p = blok(s, zawiera_tekst="Liczba użytkowników portalu")
b_lewy = blok(s, zawiera_tekst="Logowanie")
b_prawy = blok(s, zawiera_tekst="Wizytówka")
b_stopka = blok(s, selektor="footer")

b_prawy_ok = blok(s_ok, zawiera_tekst="Wizytówka")
b_wizytowka = blok(s_ok, zawiera_selektor="img[src='icon-on.png']")
b_prawy_brak = blok(s_brak, zawiera_tekst="Wizytówka")
b_prawy_zle = blok(s_zle_haslo, zawiera_tekst="Wizytówka")

SEL_PRZYCISK_WIZ = "button, input[type='button'], input[type='submit']"

kryterium(
    "R.2.1",
    "Obraz o1.jpg: dokładnie 400×200 px, JPEG",
    obraz("o1.jpg", szerokosc=400, wysokosc=200, tolerancja=0, format="JPEG"),
)

kryterium("R.2.2", "Witrynę zapisano w pliku uzytkownicy.php", plik_istnieje("uzytkownicy.php"))

kryterium("R.2.3", "Standard kodowania polskich znaków w uzytkownicy.php", html5(s, wymagaj_lang=False))

kryterium("R.2.4", "Tytuł strony: Portal społecznościowy", html_tytul(s, "Portal społecznościowy"))

kryterium(
    "R.2.5",
    "Podział na bloki: dwa bloki banera, blok lewy i prawy, stopka",
    wszystkie(
        html_element(b_baner_l, "h2"),
        html_element(b_baner_p, "h5"),
        html_element(b_lewy, "form"),
        html_element(b_prawy, "h3"),
        html_tekst(b_stopka, None, "Stronę wykonał:"),
    ),
)

kryterium(
    "R.2.6",
    "Nagłówki h2 'Nasze osiedle' (lewy baner), h3 'Logowanie' (lewy), h3 'Wizytówka' (prawy)",
    wszystkie(
        html_tekst(b_baner_l, "h2", "Nasze osiedle"),
        html_tekst(b_lewy, "h3", "Logowanie"),
        html_tekst(b_prawy, "h3", "Wizytówka"),
    ),
)

kryterium(
    "R.2.7",
    "W bloku lewym formularz z 2 polami edycyjnymi i przyciskiem",
    wszystkie(
        html_element(b_lewy, "form"),
        html_element(
            b_lewy,
            "form input:not([type='submit']):not([type='button']):not([type='reset'])",
            dokladnie=2,
        ),
        html_przycisk_submit(b_lewy),
    ),
)

kryterium(
    "R.2.8",
    "W bloku prawym dwa obrazy: pierwszy alt='osoba', drugi serce (icon-on.png)",
    wszystkie(
        html_element(b_prawy_ok, "img", dokladnie=2),
        html_atrybut(b_prawy_ok, "img", "alt", "osoba"),
        html_atrybut(b_prawy_ok, "img", "src", "icon-on.png"),
    ),
)

kryterium("R.2.9", "W stopce napis 'Stronę wykonał:'", html_tekst(b_stopka, None, "Stronę wykonał:"))

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik zawierający przycisk 'Więcej informacji' prowadzący do dane.html",
    wszystkie(
        plik_istnieje("dane.html"),
        ktorykolwiek(
            html_link(b_wizytowka, tekst="Więcej informacji", href="dane.html"),
            wszystkie(
                html_element(b_wizytowka, "a[href='dane.html']"),
                ktorykolwiek(
                    html_tekst(b_wizytowka, "a[href='dane.html'] button", "Więcej informacji"),
                    html_atrybut(b_wizytowka, "a[href='dane.html'] input", "value", "Więcej informacji"),
                ),
            ),
        ),
    ),
)

kryterium(
    "R.3.3",
    "Formularz wysyła dane metodą POST do tego samego pliku",
    html_formularz(b_lewy, metoda="post", ten_sam_plik=True),
)

kryterium(
    "R.3.4",
    "Pole hasła jest typu password oraz przycisk wysyła dane (submit)",
    wszystkie(
        html_element(b_lewy, "form input[type='password']", min_ile=1),
        html_przycisk_submit(b_lewy),
    ),
)

kryterium(
    "R.3.5",
    "Zewnętrzny arkusz styl5.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s_ok, "styl5.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Tahoma",
    css("styl5.css", ["*", "body", "html"], "font-family", "Tahoma"),
)

kryterium(
    "R.4.2",
    "Tło #003d33 (oba banery i stopka) oraz #26a69a (lewy i prawy)",
    wszystkie(
        css_dla("styl5.css", b_baner_l, "background-color", "#003d33"),
        css_dla("styl5.css", b_baner_p, "background-color", "#003d33"),
        css_dla("styl5.css", b_stopka, "background-color", "#003d33"),
        css_dla("styl5.css", b_lewy, "background-color", "#26a69a"),
        css_dla("styl5.css", b_prawy, "background-color", "#26a69a"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla obu bloków banera i stopki",
    wszystkie(
        css_dla("styl5.css", b_baner_l, "color", "white"),
        css_dla("styl5.css", b_baner_p, "color", "white"),
        css_dla("styl5.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość bloków: 50px (oba banery) oraz 550px (lewy i prawy)",
    wszystkie(
        css_dla("styl5.css", b_baner_l, "height", "50px"),
        css_dla("styl5.css", b_baner_p, "height", "50px"),
        css_dla("styl5.css", b_lewy, "height", "550px"),
        css_dla("styl5.css", b_prawy, "height", "550px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: baner lewy i blok prawy 70%, baner prawy i blok lewy 30%",
    wszystkie(
        css_dla("styl5.css", b_baner_l, "width", "70%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_prawy, "width", "70%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_baner_p, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_lewy, "width", "30%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla obu bloków banera i bloku wizytówki",
    wszystkie(
        css_dla("styl5.css", b_baner_l, "text-align", "center"),
        css_dla("styl5.css", b_baner_p, "text-align", "center"),
        css_dla("styl5.css", b_wizytowka, "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Margin 30px dla bloku wizytówki",
    css_dla("styl5.css", b_wizytowka, "margin", "30px"),
)

kryterium(
    "R.4.8",
    "Blok wizytówki: szerokość 400px, obramowanie 1px solid #003d33",
    wszystkie(
        css_dla("styl5.css", b_wizytowka, "width", "400px"),
        css_dla("styl5.css", b_wizytowka, "border", "1px solid #003d33"),
    ),
)

kryterium(
    "R.4.9",
    "Przycisk w wizytówce: tło #003d33, kolor white, width 100%, height 30px, bez obramowania",
    wszystkie(
        css_dla("styl5.css", b_wizytowka, "background-color", "#003d33", selektor_html=SEL_PRZYCISK_WIZ),
        css_dla("styl5.css", b_wizytowka, "color", "white", selektor_html=SEL_PRZYCISK_WIZ),
        css_dla("styl5.css", b_wizytowka, "width", "100%", selektor_html=SEL_PRZYCISK_WIZ),
        css_dla("styl5.css", b_wizytowka, "height", "30px", selektor_html=SEL_PRZYCISK_WIZ),
        css_dla("styl5.css", b_wizytowka, "border", ["none", "0", "0px"], selektor_html=SEL_PRZYCISK_WIZ),
    ),
)

kryterium(
    "R.4.10",
    "Przycisk w wizytówce :hover: tło #004c40",
    css_dla("styl5.css", b_wizytowka, "background-color", "#004c40", selektor_html=SEL_PRZYCISK_WIZ, pseudoklasa=":hover"),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Połączenie z bazą portal i brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_ok(s_brak),
        php_ok(s_zle_haslo),
        php_ok(s_ok),
        php_polaczenie("uzytkownicy.php", "portal"),
    ),
)

kryterium("R.5.2", "Zamknięcie połączenia z bazą danych", php_zamkniecie("uzytkownicy.php"))

kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 2 lub skrypt 2 wysyła zmodyfikowane zapytania 1 i 3",
    ktorykolwiek(
        kod_php("uzytkownicy.php", r"SELECT\s+COUNT\s*\(.*\)\s+FROM\s+`?dane`?"),
        wszystkie(
            kod_php("uzytkownicy.php", r"SELECT\s+`?haslo`?\s+FROM\s+`?uzytkownicy`?\s+WHERE"),
            kod_php("uzytkownicy.php", r"FROM\s+`?(?:dane|uzytkownicy)`?.*`?(?:uzytkownicy|dane)`?"),
        ),
    ),
)

kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla 'Liczba użytkowników portalu: 11'",
    html_tekst(b_baner_p, None, "Liczba użytkowników portalu: 11"),
)

kryterium(
    "R.5.5",
    "Skrypt 2 wyświetla komunikat 'login nie istnieje' dla nieistniejącego loginu",
    html_tekst(b_prawy_brak, None, "login nie istnieje"),
)

kryterium(
    "R.5.6",
    "Skrypt 2 porównuje hasło przez sha1() i wyświetla 'hasło nieprawidłowe' dla błędnego hasła",
    wszystkie(
        kod_php("uzytkownicy.php", r"\bsha1\s*\("),
        html_tekst(b_prawy_zle, None, "hasło nieprawidłowe"),
    ),
)

kryterium(
    "R.5.7",
    "Po poprawnym zalogowaniu (Heniek/iii) wyświetlane są dane wizytówki: obraz o3.jpg, login, hobby, liczba przyjaciół",
    wszystkie(
        html_atrybut(b_wizytowka, "img", "src", "o3.jpg"),
        html_tekst(b_wizytowka, None, "Heniek"),
        html_tekst(b_wizytowka, None, "film"),
        html_tekst(b_wizytowka, None, "20"),
    ),
)

_WIEK_TERAZ = str(datetime.date.today().year - 1990)

kryterium(
    "R.5.8",
    "Skrypt 2 oblicza wiek z roku urodzenia (date('Y') lub 2022)",
    ktorykolwiek(
        html_tekst(b_wizytowka, "h4", f"({_WIEK_TERAZ})"),
        html_tekst(b_wizytowka, "h4", "(32)"),
        html_tekst(b_wizytowka, "h4", "(29)"),
    ),
)

kryterium(
    "R.5.9",
    "Skrypt 1: komunikat w h5; skrypt 2: login w h4, hobby w p, liczba przyjaciół w h1",
    wszystkie(
        html_tekst(b_baner_p, "h5", "Liczba użytkowników portalu: 11"),
        html_tekst(b_wizytowka, "h4", "Heniek"),
        html_tekst(b_wizytowka, "p", "film"),
        html_tekst(b_wizytowka, "h1", "20"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
