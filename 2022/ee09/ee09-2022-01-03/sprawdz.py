import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2022-01-03", baza="ee09", import_sql="baza3.sql", uzytkownicy=["adam"], bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza3.sql do bazy ee09 udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: dodanie rekordu do ratownicy (20, Adam Nowak, Jan Kowalski, Anna Nowakowska)",
    wszystkie(
        zapytanie(1),
        sql_sprawdz(
            "SELECT nrKaretki, ratownik1, ratownik2, ratownik3 FROM ratownicy WHERE nrKaretki=20",
            zawiera_wiersz=(20, "Adam Nowak", "Jan Kowalski", "Anna Nowakowska"),
        ),
        # następny wolny klucz główny to 77: nie może być wpisany na stałe w zapytaniu
        zapytanie_jak_wzor(
            1,
            "INSERT INTO ratownicy VALUES (NULL, 20, 'Adam Nowak', 'Jan Kowalski', 'Anna Nowakowska')",
            przed="ALTER TABLE ratownicy AUTO_INCREMENT = 77",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: id, adres, ratownicy_id z tabeli zgloszenia dla dyspozytorzy_id=4 (3 rekordy: id 1, 2, 6)",
    wszystkie(
        zapytanie(
            2,
            wierszy=3,
            kolumn=3,
            nazwy_kolumn=["id", "adres", "ratownicy_id"],
            warunek_wierszy=lambda w: ({int(r[0]) for r in w} == {1, 2, 6}, "oczekiwano rekordów o id 1, 2, 6"),
        ),
        # dyspozytor nr 4 przyjął inne zgłoszenia
        zapytanie_jak_wzor(
            2,
            "SELECT id, adres, ratownicy_id FROM zgloszenia WHERE dyspozytorzy_id = 4",
            przed="UPDATE zgloszenia SET dyspozytorzy_id = 4 WHERE id = 3; UPDATE zgloszenia SET dyspozytorzy_id = 1 WHERE id = 2",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: utworzenie użytkownika adam (lub adam@localhost) z hasłem Adam6&",
    wszystkie(
        zapytanie(3, sql_zawiera=r"Adam6&"),
        sql_uzytkownik("adam"),
        ktorykolwiek(
            sql_haslo("adam", "Adam6&"),
            # konto 'adam'@'%': logowanie z localhost może blokować konto anonimowe, więc porównujemy skrót hasła
            sql_sprawdz("SELECT COUNT(*) FROM mysql.user WHERE User = 'adam' AND Host = '%' AND authentication_string = PASSWORD('Adam6&')", wartosc=1),
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: nadanie użytkownikowi adam praw CREATE, ALTER, DROP (lub INSERT, UPDATE, DELETE) do tabeli ratownicy",
    ktorykolwiek(
        sql_uprawnienia("adam", ["CREATE", "ALTER", "DROP"], tabela="ratownicy", host="%", tylko_te=True),
        sql_uprawnienia("adam", ["CREATE", "ALTER", "DROP"], tabela="ratownicy", host="localhost", tylko_te=True),
        sql_uprawnienia("adam", ["INSERT", "UPDATE", "DELETE"], tabela="ratownicy", host="%", tylko_te=True),
        sql_uprawnienia("adam", ["INSERT", "UPDATE", "DELETE"], tabela="ratownicy", host="localhost", tylko_te=True),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = "ratownicy.html"

b_baner_l = blok(s, zawiera_tekst="Dodanie zespołu ratowniczego")
b_baner_s = blok(s, zawiera_tekst="022 222 11 333")
b_baner_p = blok(s, zawiera_selektor="img[src='obraz.jpg']")
b_glowny = blok(s, zawiera_selektor="form")
b_stopka_l = blok(s, zawiera_tekst="Zobacz kwerendy")
b_stopka_s = blok(s, zawiera_tekst="Przypominamy numery alarmowe")
b_stopka_p = blok(s, zawiera_tekst="Autor")

kryterium(
    "R.2.1",
    "Plik obraz.jpg przeskalowany z zachowaniem proporcji: wysokość 100 px, szerokość 167 px (±5 px), JPEG",
    wszystkie(
        obraz("obraz.jpg", szerokosc=167, wysokosc=100, tolerancja_szer=5, format="JPEG"),
        obraz_z_oryginalu("obraz.jpg"),
    ),
)

kryterium(
    "R.2.2",
    "Plik ratownicy.html z deklaracją kodowania polskich znaków",
    wszystkie(plik_istnieje("ratownicy.html"), html5(s, wymagaj_lang=False)),
)

kryterium("R.2.3", "Tytuł strony: Zespoły ratownicze", html_tytul(s, "Zespoły ratownicze"))

kryterium(
    "R.2.4",
    "Podział strony na 3 bloki banera, blok główny oraz 3 bloki stopki",
    wszystkie(
        html_element(b_baner_l, "h2"),
        html_element(b_baner_s, "p"),
        html_element(b_baner_p, "img"),
        html_element(b_glowny, "form"),
        html_element(b_stopka_l, "a"),
        html_element(b_stopka_s, "ol"),
        html_element(b_stopka_p, "p"),
        (len({id(b.tag) for b in (b_baner_l, b_baner_s, b_baner_p, b_glowny, b_stopka_l, b_stopka_s, b_stopka_p)}) == 7, "treść nie jest podzielona na siedem osobnych bloków"),
    ),
)

kryterium(
    "R.2.5",
    "Nagłówki h2 (lewy baner), h3 (główny), h5 (środkowa stopka) oraz przynajmniej jeden paragraf",
    wszystkie(
        html_tekst(b_baner_l, "h2", "Dodanie zespołu ratowniczego"),
        html_tekst(b_glowny, "h3", "Dodaj nowy zespół"),
        html_tekst(b_stopka_s, "h5", "Przypominamy numery alarmowe"),
        html_tekst(s, "p", re.compile(r"\w")),
    ),
)

kryterium(
    "R.2.6",
    "W środkowym bloku stopki lista numerowana <ol> z 2 elementami <li>: 112, 999",
    html_wartosci(b_stopka_s, "ol > li", ["112", "999"]),
)

kryterium(
    "R.2.7",
    "W prawym bloku banera obraz obraz.jpg z alt='Ratownicy'",
    html_znacznik(b_baner_p, "img", {"src": "obraz.jpg", "alt": "Ratownicy"}),
)

POLA = "form input:not([type='submit']):not([type='button']):not([type='reset'])"
_pola = b_glowny.tag.select(POLA) if b_glowny.tag is not None else []

kryterium(
    "R.2.8",
    "W bloku głównym formularz z 4 polami edycyjnymi oraz przyciskami CZYŚĆ i DODAJ",
    wszystkie(
        html_element(b_glowny, "form"),
        html_element(b_glowny, POLA, dokladnie=4),
        ktorykolwiek(
            html_atrybut(b_glowny, "form input[type='reset']", "value", "CZYŚĆ"),
            html_tekst(b_glowny, "form button[type='reset']", "CZYŚĆ"),
        ),
        html_przycisk_submit(b_glowny, tekst="DODAJ"),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'Zobacz kwerendy' otwierający/pobierający plik kwerendy.txt",
    html_link(b_stopka_l, tekst="Zobacz kwerendy", href="kwerendy.txt"),
)

kryterium(
    "R.3.3",
    "Pierwsze pole typu number, pierwszy przycisk reset, drugi przycisk submit",
    wszystkie(
        (bool(_pola) and (_pola[0].get("type") or "").lower() == "number", "pierwsze pole formularza nie jest typu number"),
        html_element(b_glowny, "form input[type='reset'], form button[type='reset']"),
        html_przycisk_submit(b_glowny),
        html_kolejnosc(
            b_glowny,
            [
                "form input[type='number']",
                "form input[type='reset'], form button[type='reset']",
                "form input[type='submit'], form button[type='submit'], form button:not([type])",
            ],
        ),
    ),
)

kryterium(
    "R.3.4",
    "Formularz wysyła dane metodą POST do pliku dodanie.php",
    html_znacznik(b_glowny, "form", {"method": "post", "action": "dodanie.php"}),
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
    "Domyślny krój czcionki dla całej strony: Arial",
    css("styl3.css", ["*", "body", "html"], "font-family", "Arial"),
)

kryterium(
    "R.4.2",
    "Tło SaddleBrown dla wszystkich bloków banera i stopki oraz Snow dla bloku głównego",
    wszystkie(
        css_dla("styl3.css", b_baner_l, "background-color", "SaddleBrown"),
        css_dla("styl3.css", b_baner_s, "background-color", "SaddleBrown"),
        css_dla("styl3.css", b_baner_p, "background-color", "SaddleBrown"),
        css_dla("styl3.css", b_stopka_l, "background-color", "SaddleBrown"),
        css_dla("styl3.css", b_stopka_s, "background-color", "SaddleBrown"),
        css_dla("styl3.css", b_stopka_p, "background-color", "SaddleBrown"),
        css_dla("styl3.css", b_glowny, "background-color", "Snow"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla wszystkich bloków banera i stopki",
    wszystkie(
        css_dla("styl3.css", b_baner_l, "color", "white"),
        css_dla("styl3.css", b_baner_s, "color", "white"),
        css_dla("styl3.css", b_baner_p, "color", "white"),
        css_dla("styl3.css", b_stopka_l, "color", "white"),
        css_dla("styl3.css", b_stopka_s, "color", "white"),
        css_dla("styl3.css", b_stopka_p, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość 100px dla wszystkich bloków banera i stopki",
    wszystkie(
        css_dla("styl3.css", b_baner_l, "height", "100px"),
        css_dla("styl3.css", b_baner_s, "height", "100px"),
        css_dla("styl3.css", b_baner_p, "height", "100px"),
        css_dla("styl3.css", b_stopka_l, "height", "100px"),
        css_dla("styl3.css", b_stopka_s, "height", "100px"),
        css_dla("styl3.css", b_stopka_p, "height", "100px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość bloków banera i stopki: lewe 55%, środkowe 25%, prawe 20%",
    wszystkie(
        css_dla("styl3.css", b_baner_l, "width", "55%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_stopka_l, "width", "55%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_baner_s, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_stopka_s, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_baner_p, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_stopka_p, "width", "20%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do prawej dla prawych bloków banera i stopki",
    wszystkie(
        css_dla("styl3.css", b_baner_p, "text-align", "right"),
        css_dla("styl3.css", b_stopka_p, "text-align", "right"),
    ),
)

kryterium("R.4.7", "Padding 70px dla bloku głównego", css_dla("styl3.css", b_glowny, "padding", "70px"))

kryterium(
    "R.4.8",
    "Rozmiar czcionki 120% dla lewych bloków banera i stopki",
    wszystkie(
        css_dla("styl3.css", b_baner_l, "font-size", "120%"),
        css_dla("styl3.css", b_stopka_l, "font-size", "120%"),
    ),
)

kryterium(
    "R.4.9",
    "Styl odnośnika: border 2px dotted SaddleBrown, tło Snow, kolor SaddleBrown, padding 20px, line-height 100px",
    wszystkie(
        css_dla("styl3.css", b_stopka_l, "border", "2px dotted SaddleBrown", selektor_html="a"),
        css_dla("styl3.css", b_stopka_l, "background-color", "Snow", selektor_html="a"),
        css_dla("styl3.css", b_stopka_l, "color", "SaddleBrown", selektor_html="a"),
        css_dla("styl3.css", b_stopka_l, "padding", "20px", selektor_html="a"),
        css_dla("styl3.css", b_stopka_l, "line-height", "100px", selektor_html="a"),
    ),
)

kryterium(
    "R.4.10",
    "Styl listy numerowanej: małe litery (lower-alpha / lower-latin)",
    ktorykolwiek(
        css_dla("styl3.css", b_stopka_s, "list-style-type", ["lower-alpha", "lower-latin"], selektor_html="ol"),
        css_dla("styl3.css", b_stopka_s, "list-style", ["lower-alpha", "lower-latin"], selektor_html="ol"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt (dodanie.php)
# ---------------------------------------------------------------------------

s_post = wyslij_formularz("ratownicy.html", ["99", "Marek Test", "Ewa Test", "Piotr Test"])

kryterium(
    "R.5.1",
    "Połączenie z bazą ee09 w dodanie.php i brak błędów PHP",
    wszystkie(
        plik_istnieje("dodanie.php"),
        php_ok(s_post),
        php_polaczenie("dodanie.php", "ee09", wymagaj_localhost_root=True),
    ),
)

kryterium(
    "R.5.2",
    "Ostatnią operacją na bazie jest zamknięcie połączenia",
    wszystkie(
        php_zamkniecie("dodanie.php"),
        # po ostatnim zamknięciu połączenia nie ma już zapytań ani odczytu wyników
        kod_php("dodanie.php", r"(mysqli_close\s*\(|->\s*close\s*\(|=\s*null\s*;)(?!.*(mysqli_(query|fetch\w*)|->\s*(query|fetch\w*|execute))\s*\()"),
    ),
)

kryterium(
    "R.5.3",
    "Skrypt pobiera dane z tablicy $_POST (lub $_REQUEST po sprawdzeniu REQUEST_METHOD)",
    ktorykolwiek(
        kod_php("dodanie.php", r"\$_POST\s*\["),
        wszystkie(
            kod_php("dodanie.php", r"\$_REQUEST\s*\["),
            kod_php("dodanie.php", r"REQUEST_METHOD['\"]?\s*\]\s*={2,3}\s*['\"]POST['\"]"),
        ),
    ),
)

kryterium(
    "R.5.4",
    "Skrypt wstawia do tabeli ratownicy rekord z danymi z formularza",
    sql_sprawdz(
        "SELECT nrKaretki, ratownik1, ratownik2, ratownik3 FROM ratownicy WHERE nrKaretki=99",
        wszystkie_wiersze=[(99, "Marek Test", "Ewa Test", "Piotr Test")],
    ),
)

kryterium(
    "R.5.5",
    "Skrypt wyświetla tekst 'Do bazy zostało wysłane zapytanie: <zapytanie>'",
    wszystkie(
        html_tekst(s_post, None, "Do bazy zostało wysłane zapytanie:"),
        # za tekstem cała treść wysłanego zapytania, a nie np. samo nazwisko
        html_tekst(s_post, None, re.compile(r"zapytanie\W+INSERT\s+INTO\s+`?ratownicy`?(?=.*VALUES)(?=.*\b99\b)(?=.*Marek Test)(?=.*Ewa Test)(?=.*Piotr Test)", re.I | re.S)),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
