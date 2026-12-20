import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2022-01-01", baza="wedkowanie", import_sql="baza.sql", uzytkownicy=["anna"])

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza.sql do bazy wedkowanie udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: dodanie rekordu Grzegorz Niemczyk (Gdynia, Batorego 14/5; 2018-02-23; 0 pkt) z AUTO_INCREMENT",
    wszystkie(
        zapytanie(1),
        sql_sprawdz(
            "SELECT imie, nazwisko, adres, CAST(data_zezwolenia AS CHAR), punkty FROM karty_wedkarskie WHERE imie='Grzegorz' AND nazwisko='Niemczyk'",
            zawiera_wiersz=("Grzegorz", "Niemczyk", "Gdynia, Batorego 14/5", "2018-02-23", 0),
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: imie i nazwisko wędkarzy z punktami > 20 (Jan Kowalski)",
    zapytanie(
        2,
        wierszy=1,
        kolumn=2,
        nazwy_kolumn=["imie", "nazwisko"],
        zawiera_wiersz=("Jan", "Kowalski"),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: akwen dla łowisk, gdzie sędzią jest Krzysztof Dobrowolski (Zalew Wegrowski)",
    zapytanie(
        3,
        wierszy=1,
        kolumn=1,
        nazwy_kolumn=["akwen"],
        wartosc="Zalew Wegrowski",
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: utworzenie użytkownika anna@localhost z hasłem anna123",
    wszystkie(
        zapytanie(4, sql_zawiera=r"anna123"),
        sql_uzytkownik("anna", host="localhost"),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = "karta.html"

b_baner = blok(s, zawiera_tekst="Zgłoszenie na kartę wędkarską")
b_glowny = blok(s, zawiera_selektor="form")
b_lewy = blok(s, zawiera_selektor="ul")
b_srodkowy = blok(s, zawiera_selektor="img[src='wedka.jpg']")
b_prawy = blok(s, zawiera_selektor="a[href*='kartawedkarska.pl']")

kryterium(
    "R.2.1",
    "Plik wedka.jpg przeskalowany z zachowaniem proporcji: 330×220 px (±5 px), JPEG",
    obraz("wedka.jpg", szerokosc=330, wysokosc=220, tolerancja=5, format="JPEG"),
)

kryterium(
    "R.2.2",
    "Plik karta.html z deklaracją standardu kodowania polskich znaków",
    wszystkie(plik_istnieje("karta.html"), html5(s, wymagaj_lang=False)),
)

kryterium("R.2.3", "Tytuł strony: Karty wędkarskie", html_tytul(s, "Karty wędkarskie"))

kryterium(
    "R.2.4",
    "Podział strony na bloki: baner, główny, lewy, środkowy i prawy",
    wszystkie(
        html_element(b_baner, "h2"),
        html_element(b_glowny, "form"),
        html_element(b_lewy, "ul"),
        html_element(b_srodkowy, "img"),
        html_element(b_prawy, "p"),
    ),
)

kryterium(
    "R.2.5",
    "Nagłówek h2 w banerze, h4 w głównym lub lewym oraz paragraf w bloku prawym",
    wszystkie(
        html_tekst(b_baner, "h2", "Zgłoszenie na kartę wędkarską"),
        ktorykolwiek(
            html_tekst(b_glowny, "h4", "Formularz - karta wędkarska"),
            html_tekst(b_lewy, "h4", "Typy łowisk"),
        ),
        html_element(b_prawy, "p"),
    ),
)

kryterium(
    "R.2.6",
    "W bloku lewym lista punktowana <ul> z 4 elementami: Zalewy, Stawy, Jeziora, Rzeki",
    wszystkie(
        html_element(b_lewy, "ul > li", dokladnie=4),
        html_tekst(b_lewy, "ul", "Zalewy"),
        html_tekst(b_lewy, "ul", "Stawy"),
        html_tekst(b_lewy, "ul", "Jeziora"),
        html_tekst(b_lewy, "ul", "Rzeki"),
    ),
)

kryterium(
    "R.2.7",
    "W bloku środkowym obraz wedka.jpg z alt='karta wędkarska'",
    wszystkie(
        html_atrybut(b_srodkowy, "img", "src", "wedka.jpg"),
        html_atrybut(b_srodkowy, "img[src='wedka.jpg']", "alt", "karta wędkarska"),
    ),
)

kryterium(
    "R.2.8",
    "W bloku głównym formularz z 3 polami (adres rozmiar 30) i przyciskami CZYŚĆ i ZAPISZ",
    wszystkie(
        html_element(b_glowny, "form"),
        html_element(
            b_glowny,
            "form input:not([type='submit']):not([type='button']):not([type='reset'])",
            dokladnie=3,
        ),
        ktorykolwiek(
            html_atrybut(b_glowny, "form input", "size", "30"),
            html_atrybut(b_glowny, "form input", "maxlength", "30"),
        ),
        ktorykolwiek(
            html_atrybut(b_glowny, "form input[type='reset']", "value", "CZYŚĆ"),
            html_tekst(b_glowny, "form button[type='reset']", "CZYŚĆ"),
        ),
        html_przycisk_submit(b_glowny, tekst="ZAPISZ"),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'Karta wędkarska' do http://www.kartawedkarska.pl/",
    wszystkie(
        html_tekst(b_prawy, "a[href*='kartawedkarska.pl']", "Karta wędkarska"),
        html_element(b_prawy, "a[href*='kartawedkarska.pl']"),
    ),
)

kryterium(
    "R.3.3",
    "Pierwszy przycisk czyści formularz (reset), drugi wysyła dane (submit)",
    wszystkie(
        html_element(b_glowny, "form input[type='reset'], form button[type='reset']"),
        html_przycisk_submit(b_glowny),
        html_kolejnosc(
            b_glowny,
            [
                "form input[type='reset'], form button[type='reset']",
                "form input[type='submit'], form button[type='submit'], form button:not([type])",
            ],
        ),
    ),
)

kryterium(
    "R.3.4",
    "Formularz wysyła dane metodą POST do pliku zapisz.php",
    wszystkie(
        html_formularz(b_glowny, metoda="post"),
        html_atrybut(b_glowny, "form", "action", "zapisz.php", zawiera=True),
    ),
)

kryterium(
    "R.3.5",
    "Zewnętrzny arkusz styl_1.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl_1.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Georgia",
    css("styl_1.css", ["*", "body", "html"], "font-family", "Georgia"),
)

kryterium(
    "R.4.2",
    "Kolor tła DodgerBlue (baner i 3 bloki dolne) oraz LightBlue (blok główny)",
    wszystkie(
        css_dla("styl_1.css", b_baner, "background-color", "DodgerBlue"),
        css_dla("styl_1.css", b_lewy, "background-color", "DodgerBlue"),
        css_dla("styl_1.css", b_srodkowy, "background-color", "DodgerBlue"),
        css_dla("styl_1.css", b_prawy, "background-color", "DodgerBlue"),
        css_dla("styl_1.css", b_glowny, "background-color", "LightBlue"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera i trzech bloków dolnych",
    wszystkie(
        css_dla("styl_1.css", b_baner, "color", "white"),
        css_dla("styl_1.css", b_lewy, "color", "white"),
        css_dla("styl_1.css", b_srodkowy, "color", "white"),
        css_dla("styl_1.css", b_prawy, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość 220px dla trzech bloków dolnych",
    wszystkie(
        css_dla("styl_1.css", b_lewy, "height", "220px"),
        css_dla("styl_1.css", b_srodkowy, "height", "220px"),
        css_dla("styl_1.css", b_prawy, "height", "220px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość bloków dolnych: lewy 20%, środkowy i prawy 40%",
    wszystkie(
        css_dla("styl_1.css", b_lewy, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl_1.css", b_srodkowy, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl_1.css", b_prawy, "width", "40%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla banera, bloku środkowego i prawego",
    wszystkie(
        css_dla("styl_1.css", b_baner, "text-align", "center"),
        css_dla("styl_1.css", b_srodkowy, "text-align", "center"),
        css_dla("styl_1.css", b_prawy, "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Padding 10px dla banera i 100px dla bloku głównego",
    wszystkie(
        css_dla("styl_1.css", b_baner, "padding", "10px"),
        css_dla("styl_1.css", b_glowny, "padding", "100px"),
    ),
)

kryterium(
    "R.4.8",
    "Styl odnośnika: border 1px dashed DimGray, tło Gold, kolor DarkRed, padding 10px",
    wszystkie(
        css_dla("styl_1.css", b_prawy, "border", "1px dashed DimGray", selektor_html="a"),
        css_dla("styl_1.css", b_prawy, "background-color", "Gold", selektor_html="a"),
        css_dla("styl_1.css", b_prawy, "color", "DarkRed", selektor_html="a"),
        css_dla("styl_1.css", b_prawy, "padding", "10px", selektor_html="a"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt (zapisz.php)
# ---------------------------------------------------------------------------

s_post = wyslij_formularz("karta.html", ["Tomasz", "Testowy", "Krakow, Rynek 1"])

kryterium(
    "R.5.1",
    "Połączenie z bazą wedkowanie w zapisz.php i brak błędów PHP",
    wszystkie(
        plik_istnieje("zapisz.php"),
        php_ok(s_post),
        php_polaczenie("zapisz.php", "wedkowanie"),
    ),
)

kryterium("R.5.2", "Zamknięcie połączenia z bazą danych", php_zamkniecie("zapisz.php"))

kryterium(
    "R.5.3",
    "Skrypt pobiera dane z tablicy $_POST",
    kod_php("zapisz.php", r"\$_POST\s*\["),
)

kryterium(
    "R.5.4",
    "Skrypt wstawia do tabeli karty_wedkarskie rekord z formularza (data_zezwolenia=NULL, punkty=NULL)",
    sql_sprawdz(
        "SELECT imie, nazwisko, adres, data_zezwolenia, punkty FROM karty_wedkarskie WHERE imie='Tomasz' AND nazwisko='Testowy'",
        zawiera_wiersz=("Tomasz", "Testowy", "Krakow, Rynek 1", None, None),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
