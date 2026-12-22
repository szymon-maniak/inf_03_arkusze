import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2022-01-01", baza="wedkowanie", import_sql="baza.sql", uzytkownicy=["anna"], bez_komentarzy=True)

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
        # następny wolny klucz główny to 77: nie może być wpisany na stałe w zapytaniu
        zapytanie_jak_wzor(
            1,
            "INSERT INTO karty_wedkarskie VALUES (NULL, 'Grzegorz', 'Niemczyk', 'Gdynia, Batorego 14/5', '2018-02-23', 0)",
            przed="ALTER TABLE karty_wedkarskie AUTO_INCREMENT = 77",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: imie i nazwisko wędkarzy z punktami > 20 (Jan Kowalski)",
    wszystkie(
        zapytanie(
            2,
            wierszy=1,
            kolumn=2,
            nazwy_kolumn=["imie", "nazwisko"],
            zawiera_wiersz=("Jan", "Kowalski"),
        ),
        # punkty na granicy warunku: 20 (nie) i 21 (tak)
        zapytanie_jak_wzor(
            2,
            "SELECT imie, nazwisko FROM karty_wedkarskie WHERE punkty > 20",
            przed="UPDATE karty_wedkarskie SET punkty = 20 WHERE id = 1; UPDATE karty_wedkarskie SET punkty = 21 WHERE id = 2",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: akwen dla łowisk, gdzie sędzią jest Krzysztof Dobrowolski (Zalew Wegrowski)",
    wszystkie(
        zapytanie(
            3,
            wierszy=1,
            kolumn=1,
            nazwy_kolumn=["akwen"],
            wartosc="Zalew Wegrowski",
        ),
        # sędzia prowadzi zawody na innych łowiskach: bez relacji wynik się nie zgodzi
        zapytanie_jak_wzor(
            3,
            "SELECT akwen FROM lowisko JOIN zawody_wedkarskie ON lowisko.id = zawody_wedkarskie.Lowisko_id WHERE sedzia = 'Krzysztof Dobrowolski'",
            przed="UPDATE zawody_wedkarskie SET Lowisko_id = 6 WHERE id = 4; UPDATE zawody_wedkarskie SET sedzia = 'Krzysztof Dobrowolski' WHERE id = 2",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: utworzenie użytkownika anna@localhost z hasłem anna123",
    wszystkie(
        zapytanie(4, sql_zawiera=r"anna123"),
        sql_uzytkownik("anna", host="localhost"),
        sql_haslo("anna", "anna123", host="localhost"),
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
    "Plik wedka.jpg przeskalowany z zachowaniem proporcji: wysokość 220 px, szerokość 330 px (±5 px), JPEG",
    wszystkie(
        obraz("wedka.jpg", szerokosc=330, wysokosc=220, tolerancja_szer=5, format="JPEG"),
        obraz_z_oryginalu("wedka.jpg"),
    ),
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
        (len({id(b.tag) for b in (b_baner, b_glowny, b_lewy, b_srodkowy, b_prawy)}) == 5, "treść nie jest podzielona na pięć osobnych bloków"),
    ),
)

kryterium(
    "R.2.5",
    "Nagłówek h2 w banerze, h4 w głównym lub lewym oraz paragraf z numerem zdającego w bloku prawym",
    wszystkie(
        html_tekst(b_baner, "h2", "Zgłoszenie na kartę wędkarską"),
        ktorykolwiek(
            html_tekst(b_glowny, "h4", "Formularz - karta wędkarska"),
            html_tekst(b_lewy, "h4", "Typy łowisk"),
        ),
        html_podpis(b_prawy, "p", "Stronę przygotował:"),
    ),
)

kryterium(
    "R.2.6",
    "W bloku lewym lista punktowana <ul> z 4 elementami: Zalewy, Stawy, Jeziora, Rzeki",
    html_wartosci(b_lewy, "ul > li", ["Zalewy", "Stawy", "Jeziora", "Rzeki"], kolejnosc=False),
)

kryterium(
    "R.2.7",
    "W bloku środkowym obraz wedka.jpg z alt='karta wędkarska'",
    html_znacznik(b_srodkowy, "img", {"src": "wedka.jpg", "alt": "karta wędkarska"}),
)

# trzecie pole formularza: adres
POLA = "form input:not([type='submit']):not([type='button']):not([type='reset'])"
_pola = b_glowny.tag.select(POLA) if b_glowny.tag is not None else []
b_adres = ElementRef(b_glowny.strona, _pola[2] if len(_pola) == 3 else None, "pole adres")

kryterium(
    "R.2.8",
    "W bloku głównym formularz z 3 polami (adres rozmiar 30) i przyciskami CZYŚĆ i ZAPISZ",
    wszystkie(
        html_element(b_glowny, "form"),
        html_element(b_glowny, POLA, dokladnie=3),
        ktorykolwiek(
            *((b_adres.tag is not None and b_adres.tag.get(atrybut, "").strip() == "30", "pole adres nie ma rozmiaru 30") for atrybut in ("size", "maxlength", "width")),
            *(css_dla("styl_1.css", b_adres, "width", f"30{jednostka}") for jednostka in ("px", "ch", "em", "rem", "%")),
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
    "Odnośnik 'Karta wędkarska' do http://www.kartawedkarska.pl/ (lub https)",
    html_link_zewnetrzny(b_prawy, "www.kartawedkarska.pl", tekst="Karta wędkarska"),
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
    html_znacznik(b_glowny, "form", {"method": "post", "action": "zapisz.php"}),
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
        php_polaczenie("zapisz.php", "wedkowanie", wymagaj_localhost_root=True),
    ),
)

kryterium(
    "R.5.2",
    "Ostatnią operacją na bazie jest zamknięcie połączenia",
    wszystkie(
        php_zamkniecie("zapisz.php"),
        # po ostatnim zamknięciu połączenia nie ma już zapytań ani odczytu wyników
        kod_php("zapisz.php", r"(mysqli_close\s*\(|->\s*close\s*\(|=\s*null\s*;)(?!.*(mysqli_(query|fetch\w*)|->\s*(query|fetch\w*|execute))\s*\()"),
    ),
)

kryterium(
    "R.5.3",
    "Skrypt pobiera dane z tablicy $_POST (lub $_REQUEST po sprawdzeniu REQUEST_METHOD)",
    ktorykolwiek(
        kod_php("zapisz.php", r"\$_POST\s*\["),
        wszystkie(
            kod_php("zapisz.php", r"\$_REQUEST\s*\["),
            kod_php("zapisz.php", r"REQUEST_METHOD['\"]?\s*\]\s*={2,3}\s*['\"]POST['\"]"),
        ),
    ),
)

kryterium(
    "R.5.4",
    "Skrypt wstawia do tabeli karty_wedkarskie rekord z formularza (data_zezwolenia=NULL, punkty=NULL)",
    sql_sprawdz(
        "SELECT imie, nazwisko, adres, data_zezwolenia, punkty FROM karty_wedkarskie WHERE imie IN ('Tomasz', 'Testowy')",
        wszystkie_wiersze=[("Tomasz", "Testowy", "Krakow, Rynek 1", SQL_NULL, SQL_NULL)],
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
