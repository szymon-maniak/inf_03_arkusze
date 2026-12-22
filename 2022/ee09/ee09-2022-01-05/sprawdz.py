import datetime
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2022-01-05", baza="portal", import_sql="baza.sql", bez_komentarzy=True)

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
    wszystkie(
        zapytanie(
            1,
            wierszy=1,
            kolumn=1,
            nazwy_kolumn=["haslo"],
            wartosc="a056c8d05ae9ac6ca180bc991b93b7ffe37563e0",
        ),
        # Justyna ma inny identyfikator: warunek ma dotyczyć loginu
        zapytanie_jak_wzor(
            1,
            "SELECT haslo FROM uzytkownicy WHERE login = 'Justyna'",
            przed="UPDATE uzytkownicy SET login = 'Ewa' WHERE id = 1; UPDATE uzytkownicy SET login = 'Justyna' WHERE id = 2",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: zliczenie wierszy w tabeli dane (11)",
    wszystkie(
        zapytanie(2, wierszy=1, kolumn=1, wartosc=11),
        # inna liczba wierszy w tabeli dane niż w tabeli uzytkownicy
        zapytanie_jak_wzor(
            2,
            "SELECT COUNT(*) FROM dane",
            przed="INSERT INTO dane (rok_urodz, przyjaciol, hobby, zdjecie) VALUES (1980, 5, 'szachy', 'o1.jpg'), (1981, 6, 'moda', 'o2.jpg')",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: login, rok_urodz, przyjaciol, hobby, zdjecie dla Justyny (relacja 1..1)",
    wszystkie(
        zapytanie(
            3,
            wierszy=1,
            kolumn=5,
            nazwy_kolumn=["login", "rok_urodz", "przyjaciol", "hobby", "zdjecie"],
            zawiera_wiersz=("Justyna", 1995, 10, "moda", "o6.jpg"),
        ),
        # Justyna ma inny identyfikator: bez relacji dane.id = uzytkownicy.id wynik się nie zgodzi
        zapytanie_jak_wzor(
            3,
            "SELECT login, rok_urodz, przyjaciol, hobby, zdjecie FROM dane JOIN uzytkownicy ON dane.id = uzytkownicy.id WHERE login = 'Justyna'",
            przed="UPDATE uzytkownicy SET login = 'Dawid' WHERE id = 1; UPDATE uzytkownicy SET login = 'Justyna' WHERE id = 10",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie kolumny tekstowej 'stanowisko' do tabeli dane",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SHOW COLUMNS FROM dane",
            warunek_wierszy=lambda w: (
                any(r[0].lower() == "stanowisko" and any(t in str(r[1]).lower() for t in ("text", "char")) for r in w),
                "brak kolumny stanowisko typu tekstowego",
            ),
        ),
        # pozostałe kolumny i dane bez zmian
        sql_sprawdz("SELECT id, rok_urodz, przyjaciol, hobby, zdjecie FROM dane", wierszy=11),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("uzytkownicy.php")
s_brak = wyslij_formularz("uzytkownicy.php", ["NieMaTakiego", "xxx"])
s_zle_haslo = wyslij_formularz("uzytkownicy.php", ["Heniek", "zlehaslo"])
s_ok = wyslij_formularz("uzytkownicy.php", ["Heniek", "iii"])

# Strona po dodaniu do bazy nowego użytkownika: skrypty mają korzystać z danych z bazy
wykonaj_sql("INSERT IGNORE INTO uzytkownicy (id, login, haslo) VALUES (99, 'NowyTest', SHA1('tajne123'))")
wykonaj_sql("INSERT IGNORE INTO dane (id, rok_urodz, przyjaciol, hobby, zdjecie) VALUES (99, 1985, 77, 'szachy', 'o5.jpg')")
s_nowy = wyslij_formularz("uzytkownicy.php", ["NowyTest", "tajne123"])
wykonaj_sql("DELETE FROM uzytkownicy WHERE id = 99")
wykonaj_sql("DELETE FROM dane WHERE id = 99")

b_baner_l = blok(s, zawiera_tekst="Nasze osiedle")
b_baner_p = blok(s, zawiera_tekst="Liczba użytkowników portalu")
b_lewy = blok(s, zawiera_tekst="Logowanie")
b_prawy = blok(s, zawiera_tekst="Wizytówka")
b_stopka = blok(s, selektor="footer")

b_baner_p_nowy = blok(s_nowy, zawiera_tekst="Liczba użytkowników portalu")
b_lewy_ok = blok(s_ok, zawiera_tekst="Logowanie")
b_prawy_ok = blok(s_ok, zawiera_tekst="Wizytówka")
b_wizytowka = blok(s_ok, zawiera_selektor="img[src='icon-on.png']")
b_wizytowka_nowy = blok(s_nowy, zawiera_selektor="img[src='icon-on.png']")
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
        (len({id(b.tag) for b in (b_baner_l, b_baner_p, b_lewy, b_prawy, b_stopka)}) == 5, "treść nie jest podzielona na pięć osobnych bloków"),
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
        html_wartosci(b_prawy_ok, "img", [None, "icon-on.png"], atrybut="src"),
        html_znacznik(b_prawy_ok, "img:not([src$='icon-on.png'])", {"alt": "osoba"}),
    ),
)

kryterium("R.2.9", "W stopce napis 'Stronę wykonał:' z numerem zdającego", html_podpis(b_stopka, None, "Stronę wykonał:"))

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik zawierający przycisk 'Więcej informacji' prowadzący do dane.html",
    wszystkie(
        plik_istnieje("dane.html"),
        html_element(b_wizytowka, "a[href$='dane.html']"),
        ktorykolwiek(
            html_tekst(b_wizytowka, "a[href$='dane.html'] button", "Więcej informacji"),
            html_atrybut(b_wizytowka, "a[href$='dane.html'] input", "value", "Więcej informacji", tolerancyjnie=True),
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
    "Tylko przycisk w wizytówce: tło #003d33, kolor white, width 100%, height 30px, bez obramowania",
    wszystkie(
        css_dla("styl5.css", b_wizytowka, "background-color", "#003d33", selektor_html=SEL_PRZYCISK_WIZ),
        css_dla("styl5.css", b_wizytowka, "color", "white", selektor_html=SEL_PRZYCISK_WIZ),
        css_dla("styl5.css", b_wizytowka, "width", "100%", selektor_html=SEL_PRZYCISK_WIZ),
        css_dla("styl5.css", b_wizytowka, "height", "30px", selektor_html=SEL_PRZYCISK_WIZ),
        css_dla("styl5.css", b_wizytowka, "border", ["none", "0", "0px"], selektor_html=SEL_PRZYCISK_WIZ),
        # przycisk logowania nie może mieć tego stylu
        nie_(css_dla("styl5.css", b_lewy_ok, "background-color", "#003d33", selektor_html=SEL_PRZYCISK_WIZ), "styl ma dotyczyć tylko przycisku w wizytówce, a ma go też przycisk logowania"),
        nie_(css_dla("styl5.css", b_lewy_ok, "width", "100%", selektor_html=SEL_PRZYCISK_WIZ), "szerokość 100% ma też przycisk logowania"),
    ),
)

kryterium(
    "R.4.10",
    "Tylko przycisk w wizytówce :hover: tło #004c40",
    wszystkie(
        css_dla("styl5.css", b_wizytowka, "background-color", "#004c40", selektor_html=SEL_PRZYCISK_WIZ, pseudoklasa=":hover"),
        nie_(css_dla("styl5.css", b_lewy_ok, "background-color", "#004c40", selektor_html=SEL_PRZYCISK_WIZ, pseudoklasa=":hover"), "styl :hover ma też przycisk logowania"),
    ),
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
        php_ok(s_nowy),
        php_polaczenie("uzytkownicy.php", "portal", wymagaj_localhost_root=True),
    ),
)

kryterium(
    "R.5.2",
    "Ostatnią operacją na bazie jest zamknięcie połączenia",
    wszystkie(
        php_zamkniecie("uzytkownicy.php"),
        # po ostatnim zamknięciu połączenia nie ma już zapytań ani odczytu wyników
        kod_php("uzytkownicy.php", r"(mysqli_close\s*\(|->\s*close\s*\(|=\s*null\s*;)(?!.*(mysqli_(query|fetch\w*)|->\s*(query|fetch\w*|execute))\s*\()"),
    ),
)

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
    "Skrypt 1 wyświetla 'Liczba użytkowników portalu: 11' (liczba pobrana z bazy)",
    wszystkie(
        html_tekst(b_baner_p, None, "Liczba użytkowników portalu: 11"),
        # po dodaniu użytkownika do bazy
        html_tekst(b_baner_p_nowy, None, "Liczba użytkowników portalu: 12"),
    ),
)

kryterium(
    "R.5.5",
    "Skrypt 2 wyświetla komunikat 'login nie istnieje' dla nieistniejącego loginu",
    wszystkie(
        html_tekst(b_prawy_brak, None, "login nie istnieje"),
        *(nie_(html_tekst(strona, None, "login nie istnieje"), "komunikat 'login nie istnieje' dla istniejącego loginu") for strona in (s_zle_haslo, s_ok)),
    ),
)

kryterium(
    "R.5.6",
    "Skrypt 2 porównuje hasło przez sha1() i wyświetla 'hasło nieprawidłowe' dla błędnego hasła",
    wszystkie(
        kod_php("uzytkownicy.php", r"\bsha1\s*\("),
        html_tekst(b_prawy_zle, None, "hasło nieprawidłowe"),
        nie_(html_tekst(s_ok, None, "hasło nieprawidłowe"), "komunikat 'hasło nieprawidłowe' dla poprawnego hasła"),
    ),
)

kryterium(
    "R.5.7",
    "Tylko po poprawnym zalogowaniu (Heniek/iii) wyświetlane są dane wizytówki: obraz o3.jpg, login, hobby, liczba przyjaciół",
    wszystkie(
        html_atrybut(b_wizytowka, "img", "src", "o3.jpg"),
        html_tekst(b_wizytowka, None, "Heniek"),
        html_tekst(b_wizytowka, None, "film"),
        html_tekst(b_wizytowka, None, re.compile(r"\b20\b")),
        # użytkownik dodany do bazy
        html_atrybut(b_wizytowka_nowy, "img", "src", "o5.jpg"),
        html_tekst(b_wizytowka_nowy, None, ["NowyTest", "szachy", re.compile(r"\b77\b")]),
        # przy złym haśle i nieistniejącym loginie danych nie ma
        *(nie_(html_element(strona, "img[src$='o3.jpg']"), "obraz użytkownika widoczny mimo złego loginu lub hasła") for strona in (s_zle_haslo, s_brak)),
        *(nie_(html_tekst(strona, None, re.compile(r"\bfilm\b")), "dane użytkownika widoczne mimo złego loginu lub hasła") for strona in (s_zle_haslo, s_brak)),
    ),
)

_ROK = datetime.date.today().year

kryterium(
    "R.5.8",
    "Skrypt 2 oblicza wiek z roku urodzenia (date('Y') lub 2022)",
    ktorykolwiek(
        *(
            wszystkie(html_tekst(b_wizytowka, "h4", f"({rok - 1990})"), html_tekst(b_wizytowka_nowy, "h4", f"({rok - 1985})"))
            for rok in (_ROK, 2022)
        ),
    ),
)

kryterium(
    "R.5.9",
    "Skrypt 1: komunikat w h5; skrypt 2: login w h4, hobby w p, liczba przyjaciół w h1",
    wszystkie(
        html_tekst(b_baner_p, "h5", "Liczba użytkowników portalu: 11"),
        html_tekst(b_wizytowka, "h4", "Heniek"),
        html_tekst(b_wizytowka, "p", "film"),
        html_tekst(b_wizytowka, "h1", re.compile(r"\b20\b")),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
