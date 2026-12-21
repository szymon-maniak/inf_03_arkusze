import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2021-06-02", baza="dane2", import_sql="dane.sql", uzytkownicy=["anna"])

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z dane.sql do bazy dane2 udokumentowany plikiem egzamin.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa, ilosc, opis, cena, zdjecie z tabeli produkty dla Rodzaje_id 1 lub 2 (8 wierszy)",
    zapytanie(
        1,
        wierszy=8,
        kolumn=5,
        nazwy_kolumn=["nazwa", "ilosc", "opis", "cena", "zdjecie"],
        zawiera_wiersz=[
            ("gruszka", 20, "Klaps", 2.56, "gruszka.jpg"),
            ("arbuz", 2, "czerwony", 2.56, "arbuz.jpg"),
            ("papryka", 50, "zielona", 10.99, "papryka.jpg"),
        ],
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa produktu i nazwa producenta dla ilosc < 10 i Rodzaje_id = 1 (arbuz FruitFarm, papaja Owoce-rolnik)",
    zapytanie(
        2,
        wierszy=2,
        kolumn=2,
        wszystkie_wiersze=[
            ("arbuz", "FruitFarm"),
            ("papaja", "Owoce-rolnik"),
        ],
        kolejnosc=False,
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: utworzenie użytkownika anna z hasłem @nna23",
    wszystkie(
        zapytanie(3, sql_zawiera=r"@nna23"),
        sql_uzytkownik("anna"),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie do tabeli produkty rekordu (1, 4, 'owoc1', 10, '', 9.99, 'owoce.jpg')",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SELECT Rodzaje_id, Producenci_id, nazwa, ilosc, opis, cena, zdjecie FROM produkty WHERE nazwa='owoc1'",
            zawiera_wiersz=(1, 4, "owoc1", 10, "", 9.99, "owoce.jpg"),
        ),
    ),
)

# Usuwamy wiersz dodany przez zapytanie 4, aby przetestować sklep.php na czystych 8 produktach
wykonaj_sql("DELETE FROM produkty WHERE nazwa='owoc1'")

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("sklep.php")

b_baner_lewy = blok(s, zawiera_tekst="Internetowy sklep z eko-warzywami")
b_baner_prawy = blok(s, zawiera_selektor="ol")
b_produkt = blok(s, zawiera_selektor="h5")
b_glowny = rodzic(b_produkt, "blok główny")
b_stopka = blok(s, zawiera_selektor="form")
b_kontener = rodzic(b_baner_lewy, "kontener całej strony")

kryterium(
    "R.2.1",
    "Plik arbuz.jpg przeskalowany do 300×200 px (±2 px), JPEG",
    obraz("arbuz.jpg", szerokosc=300, wysokosc=200, tolerancja=2, format="JPEG"),
)

kryterium("R.2.2", "Witrynę zapisano w pliku sklep.php", plik_istnieje("sklep.php"))

kryterium("R.2.3", "Zastosowano właściwy standard kodowania polskich znaków", html5(s, wymagaj_lang=False))

kryterium("R.2.4", "Tytuł strony: Warzywniak", html_tytul(s, "Warzywniak"))


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.5",
    "Podział strony na bloki (znaczniki sekcji): dwa bloki banera, główny i stopka",
    wszystkie(
        _rozne_bloki(b_baner_lewy, b_baner_prawy, b_glowny, b_stopka),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=5),
    ),
)

kryterium(
    "R.2.6",
    "W banerze lewym nagłówek h1 'Internetowy sklep z eko-warzywami'",
    html_tekst(b_baner_lewy, "h1", "Internetowy sklep z eko-warzywami"),
)

kryterium(
    "R.2.7",
    "W banerze prawym lista numerowana <ol> z 3 elementami (warzywa, owoce, soki)",
    wszystkie(
        html_element(b_baner_prawy, "ol li", dokladnie=3),
        html_tekst(b_baner_prawy, "ol li", ["warzywa", "owoce", "soki"]),
    ),
)

kryterium(
    "R.2.8",
    "Przynajmniej jeden obraz ma tekst alternatywny 'warzywniak'",
    html_atrybut(s, "img", "alt", "warzywniak"),
)

kryterium(
    "R.2.9",
    "W stopce formularz <form> z 2 polami edycyjnymi i przyciskiem",
    wszystkie(
        html_element(b_stopka, "form"),
        html_element(b_stopka, "form input:not([type='submit']):not([type='button']):not([type='reset'])", dokladnie=2),
        html_element(b_stopka, "form button, form input[type='submit'], form input[type='button']", min_ile=1),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z Obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik do https://terapiasokami.pl/ otwierany w nowym oknie (target='_blank')",
    wszystkie(
        html_element(s, "a[href^='https://terapiasokami.pl']"),
        html_atrybut(s, "a[href*='terapiasokami.pl']", "target", "_blank"),
    ),
)

kryterium("R.3.3", "Formularz wysyła dane metodą POST", html_formularz(b_stopka, metoda="post"))

kryterium("R.3.4", "Przycisk wysyła dane do skryptu (submit)", html_przycisk_submit(b_stopka))

kryterium(
    "R.3.5",
    "Zewnętrzny arkusz styl2.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl2.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki Garamond dla całej strony (*, body, html lub kontener)",
    ktorykolwiek(
        css("styl2.css", ["*", "body", "html"], "font-family", "Garamond"),
        css_dla("styl2.css", b_kontener, "font-family", "Garamond"),
    ),
)

kryterium(
    "R.4.2",
    "Tło #00600F (oba bloki banera i stopka) oraz #C8E6C9 (blok główny)",
    wszystkie(
        css_dla("styl2.css", b_baner_lewy, "background-color", "#00600F"),
        css_dla("styl2.css", b_baner_prawy, "background-color", "#00600F"),
        css_dla("styl2.css", b_stopka, "background-color", "#00600F"),
        css_dla("styl2.css", b_glowny, "background-color", "#C8E6C9"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla obu bloków banera i stopki",
    wszystkie(
        css_dla("styl2.css", b_baner_lewy, "color", "white"),
        css_dla("styl2.css", b_baner_prawy, "color", "white"),
        css_dla("styl2.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość: oba bloki banera 90px, blok główny 600px",
    wszystkie(
        css_dla("styl2.css", b_baner_lewy, "height", "90px"),
        css_dla("styl2.css", b_baner_prawy, "height", "90px"),
        css_dla("styl2.css", b_glowny, "height", "600px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: baner lewy 75%, baner prawy 25%",
    wszystkie(
        css_dla("styl2.css", b_baner_lewy, "width", "75%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_baner_prawy, "width", "25%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla banera lewego",
    css_dla("styl2.css", b_baner_lewy, "text-align", "center"),
)

kryterium(
    "R.4.7",
    "Przynajmniej jeden pasek przewijania dla bloku głównego (overflow: scroll lub auto)",
    ktorykolwiek(
        css_dla("styl2.css", b_glowny, "overflow", ["scroll", "auto"]),
        css_dla("styl2.css", b_glowny, "overflow-y", ["scroll", "auto"]),
        css_dla("styl2.css", b_glowny, "overflow-x", ["scroll", "auto"]),
    ),
)

kryterium(
    "R.4.8",
    "Selektor h5: tło #00600F, kolor biały, font-size 200%, text-align center, margin 0",
    wszystkie(
        css("styl2.css", "h5", "background-color", "#00600F"),
        css("styl2.css", "h5", "color", "white"),
        css("styl2.css", "h5", "font-size", "200%"),
        css("styl2.css", "h5", "text-align", "center"),
        css("styl2.css", "h5", "margin", "0"),
    ),
)

kryterium(
    "R.4.9",
    "Selektor h2: wyrównanie tekstu do prawej",
    css("styl2.css", "h2", "text-align", "right"),
)

kryterium(
    "R.4.10",
    "Blok produktu: margin 10px, border 1px solid #00600F, szerokość 300px",
    wszystkie(
        css_dla("styl2.css", b_produkt, "margin", "10px"),
        css_dla("styl2.css", b_produkt, "border", "1px solid #00600F"),
        css_dla("styl2.css", b_produkt, "width", "300px"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt
# ---------------------------------------------------------------------------

s_post = wyslij_formularz("sklep.php", ["TestOwoc", "12.50"])

kryterium(
    "R.5.1",
    "Połączenie z serwerem bazy danych i wybór bazy dane2; brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_ok(s_post),
        php_polaczenie("sklep.php", "dane2"),
    ),
)

kryterium("R.5.2", "Zamknięcie połączenia z bazą danych", php_zamkniecie("sklep.php"))

kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 1 lub Skrypt 2 wysyła zapytanie 4",
    ktorykolwiek(
        kod_php("sklep.php", r"SELECT.+nazwa.+ilosc.+opis.+cena.+zdjecie.+FROM\s+`?produkty`?"),
        kod_php("sklep.php", r"INSERT\s+INTO\s+`?produkty`?"),
    ),
)


def _bloki_produktow():
    if b_glowny.tag is None:
        return []
    return [h5.parent for h5 in b_glowny.tag.select("h5")]


_bp = _bloki_produktow()

kryterium(
    "R.5.4",
    "Skrypt 1 tworzy blok produktu: obraz, h5 (nazwa), osobne paragrafy 'opis: <opis>' i 'na stanie: <ilosc>', h2 '<cena> zł'",
    wszystkie(
        (
            len(_bp) >= 1 and all(
                b.select_one("img") and b.select_one("h5") and len(b.select("p")) >= 2 and b.select_one("h2")
                for b in _bp
            ),
            "blok produktu nie zawiera wymaganych elementów (img, h5, 2×p, h2)",
        ),
        html_atrybut(b_glowny, "img", "src", "gruszka.jpg"),
        html_tekst(b_glowny, "h5", ["gruszka", "morela", "arbuz"]),
        html_tekst(b_glowny, "p", ["opis: Klaps", "na stanie: 20"]),
        html_tekst(b_glowny, "h2", ["2.56 zł", "5.78 zł"]),
    ),
)

kryterium(
    "R.5.5",
    "Skrypt 1 wyświetla wszystkie 8 bloków produktów w oparciu o pętlę",
    wszystkie(
        kod_php("sklep.php", r"\b(?:while|foreach|for)\s*\("),
        (
            len(_bp) == 8 and len({id(b) for b in _bp}) == 8,
            f"znaleziono {len(_bp)} bloków produktów, oczekiwano 8 osobnych",
        ),
    ),
)

kryterium(
    "R.5.6",
    "Skrypt 2 wysyła zmodyfikowane zapytanie 4 (nazwa i cena z formularza) i dodaje wiersz do tabeli produkty",
    sql_sprawdz(
        "SELECT Rodzaje_id, Producenci_id, nazwa, ilosc, opis, cena, zdjecie FROM produkty WHERE nazwa='TestOwoc'",
        zawiera_wiersz=(1, 4, "TestOwoc", 10, "", 12.5, "owoce.jpg"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
