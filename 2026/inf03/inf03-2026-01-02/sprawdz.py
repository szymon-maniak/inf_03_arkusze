import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-01-02", baza="bazar", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy bazar udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: 10 pierwszych rekordów z tabeli towar (nazwa, plik)",
    zapytanie(
        1,
        wierszy=10,
        kolumn=2,
        warunek_wierszy=lambda w: (
            [normalizuj_tekst(r[0]) for r in w]
            == [
                normalizuj_tekst(n)
                for n in [
                    "gruszka", "jabłko", "banan", "ananas", "mango",
                    "winogrona", "jagody", "maliny", "pomarańcza", "cytryna",
                ]
            ],
            f"niezgodna lista towarów: {[r[0] for r in w]}",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: id i nazwa towarów (39 lub 40 rekordów)",
    zapytanie(
        2,
        kolumn=2,
        warunek_wierszy=lambda w: (len(w) in (39, 40), f"zwrócono {len(w)} wierszy, oczekiwano 39 lub 40"),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: rodzaj, nazwa, cena towaru dla id = 1 (owoc, gruszka, 5.00)",
    zapytanie(3, wierszy=1, kolumn=3, wszystkie_wiersze=[("owoc", "gruszka", 5.0)]),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: wstawienie do zamowienie (id_towar=9, id_sklep=2, liczba_kg=20)",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SELECT id_towar, id_sklep, liczba_kg FROM zamowienie WHERE id_towar = 9 AND id_sklep = 2 AND liczba_kg = 20",
            min_wierszy=1,
        ),
    ),
)

strona_get = pobierz_php("index.php")
strona_post = wyslij_formularz("index.php", ["1", "4"])
strona_post2 = wyslij_formularz("index.php", ["11", "3"])

b_header = blok(strona_get, selektor="header")
b_nav = blok(strona_get, selektor="nav")
b_aside = blok(strona_get, selektor="main aside")
b_section = blok(strona_get, selektor="main section")
b_footer = blok(strona_get, selektor="footer")
b_section_post = blok(strona_post, selektor="main section")
b_section_post2 = blok(strona_post2, selektor="main section")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "Grafika jablko.png lub jabłko.png ma przezroczyste tło",
    ktorykolwiek(
        obraz("jablko.png", przezroczyste=True, format="PNG"),
        obraz("jabłko.png", przezroczyste=True, format="PNG"),
    ),
)
kryterium(
    "R.2.2",
    "Grafika market.png ma szerokość dokładnie 300 px i wysokość 378 px (±5 px)",
    wszystkie(
        obraz("market.png", szerokosc=300, format="PNG"),
        obraz("market.png", wysokosc=378, tolerancja=5, format="PNG"),
    ),
)
kryterium(
    "R.2.3",
    "index.php: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    wszystkie(plik_istnieje("index.php"), html5(strona_get, wymagaj_charset=False, wymagaj_head_body=False)),
)
kryterium(
    "R.2.4",
    "W head kodowanie polskich znaków i tytuł 'Zdrowy bazarek'",
    wszystkie(
        html5(strona_get, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
        html_tytul(strona_get, "Zdrowy bazarek"),
    ),
)
kryterium(
    "R.2.5",
    "Podział na bloki semantyczne: header, nav, main -> aside + section, footer",
    wszystkie(
        html_semantyczne(strona_get, ["header", "nav", "main", "aside", "section", "footer"]),
        html_element(strona_get, "main aside"),
        html_element(strona_get, "main section"),
    ),
)
kryterium(
    "R.2.6",
    "h1 'Zdrowy bazarek' w header, <p> 'Wybierz owoc...' w section, <p> z numerem zdającego w stopce",
    wszystkie(
        html_tekst(b_header, "h1", "Zdrowy bazarek"),
        html_tekst(b_section, "p", "Wybierz owoc lub warzywo i podaj jego wagę"),
        html_podpis(b_footer, "p", "Stronę opracował:"),
    ),
)
kryterium(
    "R.2.7",
    "W bloku bocznym obraz market.png z alt='bazarek'",
    wszystkie(
        html_atrybut(b_aside, "img", "src", "market.png"),
        html_atrybut(b_aside, "img[src='market.png']", "alt", "bazarek", tolerancyjnie=True),
    ),
)
kryterium("R.2.8", "W bloku sekcji umieszczony formularz", html_element(b_section, "form"))
kryterium(
    "R.2.9",
    "Lista rozwijana <select>/<option>, pole edycyjne i przycisk 'Zamów'",
    wszystkie(
        html_element(strona_get, "select"),
        html_element(strona_get, "select option", min_ile=1),
        html_element(strona_get, "form input"),
        html_przycisk_submit(strona_get, tekst="Zamów"),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(strona_get, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "Formularz wysyła dane metodą POST do tego samego pliku",
    html_formularz(strona_get, metoda="post", ten_sam_plik=True),
)
kryterium(
    "R.3.4",
    "Przycisk wysyła dane z formularza (submit)",
    html_przycisk_submit(strona_get, tekst="Zamów"),
)
kryterium(
    "R.3.5",
    "Pole edycyjne jest typu number",
    html_element(b_section, "form input[type='number']"),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Georgia, serif", css("styl.css", "*", "font-family", "Georgia, serif"))
kryterium(
    "R.4.2",
    "Tło: header i footer ForestGreen, nav DarkKhaki, aside i section Khaki",
    wszystkie(
        css_dla("styl.css", b_header, "background-color", "ForestGreen"),
        css_dla("styl.css", b_footer, "background-color", "ForestGreen"),
        css_dla("styl.css", b_nav, "background-color", "DarkKhaki"),
        css_dla("styl.css", b_aside, "background-color", "Khaki"),
        css_dla("styl.css", b_section, "background-color", "Khaki"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki biały dla header i footer",
    wszystkie(
        css_dla("styl.css", b_header, "color", "white"),
        css_dla("styl.css", b_footer, "color", "white"),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość: nav 150px, aside i section 400px",
    wszystkie(
        css_dla("styl.css", b_nav, "height", "150px"),
        css_dla("styl.css", b_aside, "height", "400px"),
        css_dla("styl.css", b_section, "height", "400px"),
    ),
)
kryterium(
    "R.4.5",
    "Szerokość: aside i section 50%",
    wszystkie(
        css_dla("styl.css", b_aside, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_section, "width", "50%", akceptuj_flex_grid=True),
    ),
)
kryterium(
    "R.4.6",
    "padding 2px dla header i footer",
    wszystkie(
        css_dla("styl.css", b_header, "padding", "2px"),
        css_dla("styl.css", b_footer, "padding", "2px"),
    ),
)
kryterium(
    "R.4.7",
    "text-align center dla header i footer",
    wszystkie(
        css_dla("styl.css", b_header, "text-align", "center"),
        css_dla("styl.css", b_footer, "text-align", "center"),
    ),
)
kryterium("R.4.8", "nav: overflow hidden", css_dla("styl.css", b_nav, "overflow", "hidden"))
kryterium(
    "R.4.9",
    "Jedynie obraz w aside: padding 2px, margin 10px, border 2px dotted ForestGreen, border-radius 40px",
    wszystkie(
        css_dla("styl.css", b_aside, "padding", "2px", selektor_html="img"),
        css_dla("styl.css", b_aside, "margin", "10px", selektor_html="img"),
        css_dla("styl.css", b_aside, "border", "2px dotted ForestGreen", selektor_html="img"),
        css_dla("styl.css", b_aside, "border-radius", "40px", selektor_html="img"),
        nie_(
            css_dla("styl.css", b_nav, "border-radius", "40px", selektor_html="img"),
            "styl obrazu z aside działa również na obrazy w nav",
        ),
    ),
)
kryterium(
    "R.4.10",
    "Selektor p: font-size 120%, font-style italic/oblique",
    wszystkie(
        css("styl.css", "p", "font-size", "120%"),
        css("styl.css", "p", "font-style", ("italic", "oblique")),
    ),
)

# R.5 Skrypt połączenia z bazą
kryterium(
    "R.5.1",
    "Połączenie z bazą bazar, zamknięcie połączenia oraz brak błędów PHP",
    wszystkie(
        php_ok(strona_get),
        php_ok(strona_post),
        php_polaczenie("index.php", "bazar", wymagaj_zamkniecia=True),
    ),
)
kryterium(
    "R.5.2",
    "Skrypt wysyła zapytanie 1 lub zapytanie 2",
    kod_php("index.php", r"FROM\s+`?towar`?"),
)
kryterium(
    "R.5.3",
    "Skrypt wysyła zmodyfikowane zapytanie 3 lub zapytanie 4",
    ktorykolwiek(
        kod_php("index.php", r"WHERE\s+[`\w.]*id`?\s*=[\s'\".{(]*[$?:]"),
        kod_php("index.php", r"INSERT\s+INTO\s+`?zamowienie`?[^;]*VALUES[^;]*[$?:]"),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla 10 obrazów z bazy (src=plik, alt=nazwa)",
    wszystkie(
        html_element(b_nav, "img", dokladnie=10),
        html_atrybut(b_nav, "img[src='gruszka.png']", "alt", "gruszka", tolerancyjnie=True),
        html_atrybut(b_nav, "img[src='banan.png']", "alt", "banan", tolerancyjnie=True),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 2 wypełnia <select> opcjami z bazy (value=id, tekst=nazwa)",
    wszystkie(
        html_element(b_section, "select option", min_ile=39),
        html_atrybut(b_section, "select option", "value", "1"),
        html_tekst(b_section, "select option[value='1']", "gruszka"),
    ),
)
kryterium("R.5.6", "Skrypt 3 stosuje tablicę $_POST", kod_php("index.php", r"\$_POST"))
kryterium(
    "R.5.7",
    "Skrypt 3 oblicza iloczyn ceny i liczby kilogramów (5.00 * 4 = 20, 4.20 * 3 = 12.6)",
    wszystkie(
        kod_php("index.php", r"\$[\w\[\]'\">-]+\s*\)?\s*\*|\*\s*[('\"{.\s]*\$"),
        html_tekst(b_section_post, None, re.compile(r"(?<![\d.,])20([.,]0+)?(?![\d.,])")),
        html_tekst(b_section_post2, None, re.compile(r"(?<![\d.,])12[.,]60?(?!\d)")),
    ),
)
kryterium(
    "R.5.8",
    "Skrypt 3 wyświetla '<rodzaj> <nazwa> wartość: <wartość> zł' (dla id=1, 4 kg -> 20 zł)",
    html_tekst(b_section_post, "p", "owoc gruszka wartość: 20 zł"),
)
kryterium(
    "R.5.9",
    "Skrypt 3 wstawia do tabeli zamowienie rekord z danymi z formularza (id_towar=1, liczba_kg=4)",
    sql_sprawdz(
        "SELECT id_towar, liczba_kg FROM zamowienie WHERE id_towar = 1 AND liczba_kg = 4",
        min_wierszy=1,
    ),
)
recznie("R.5.10", "Zastosowana zmienna oraz nazwy wszystkich zmiennych znaczące (PL lub EN)")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
