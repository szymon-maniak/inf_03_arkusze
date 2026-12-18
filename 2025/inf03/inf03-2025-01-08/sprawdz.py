import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *


def _kolo_na_calym_obrazie(nazwa):
    """Favicon: przezroczyste tło (narożniki), kolorowe koło wypełniające cały obraz (środki krawędzi nieprzezroczyste)."""
    ok, powod = plik_istnieje(nazwa)
    if not ok:
        return False, powod
    im = Image.open(sprawdzarka._stan.folder_rozwiazania / nazwa).convert("RGBA")
    w, h = im.size
    narozniki = [im.getpixel(p)[3] for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))]
    srodki = [im.getpixel(p)[3] for p in ((w // 2, 1), (w // 2, h - 2), (1, h // 2), (w - 2, h // 2))]
    if max(narozniki) != 0:
        return False, f"{nazwa}: narożniki nie są przezroczyste (tło powinno być przezroczyste)"
    if min(srodki) < 200:
        return False, f"{nazwa}: koło nie wypełnia całego obrazu (przy krawędziach brak koloru)"
    return True, ""


start("inf03-2025-01-08", baza="mieszalnia")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy mieszalnia udokumentowany w pliku import.jpg (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium("R.1.3", "Zapytanie 1: liczba klientów mieszalni (wartość 17)", zapytanie(1, wartosc=17))
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwisko, imię, id zamówienia, kod koloru, pojemność, data odbioru rosnąco po dacie (23 wiersze)",
    zapytanie(
        2,
        wierszy=23,
        kolumn=6,
        sql_zawiera=r"ORDER\s+BY\s+`?data_odbioru`?",
        warunek_wierszy=lambda w: ([str(r[5]) for r in w] == sorted(str(r[5]) for r in w), "wiersze nie są posortowane rosnąco po dacie odbioru"),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: zamówienia z datą odbioru od 5 do 7 listopada 2021 (2 rekordy: id 7, 1)",
    zapytanie(
        3,
        wierszy=2,
        kolumn=6,
        warunek_wierszy=lambda w: ([int(r[2]) for r in w] == [7, 1], f"id zamówień: {[r[2] for r in w]}, oczekiwano 7, 1"),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: imiona i nazwiska klientek (5 wierszy: Joanna, Katarzyna, Karolina, Wiktoria, Ilona)",
    zapytanie(
        4,
        wierszy=5,
        kolumn=2,
        warunek_wierszy=lambda w: ({r[0] for r in w} == {"Joanna", "Katarzyna", "Karolina", "Wiktoria", "Ilona"}, f"imiona: {[r[0] for r in w]}"),
    ),
)

# Strona index.php
I = "index.php"
s_get = pobierz_php(I)
s_post = wyslij_formularz(I, wartosci={"data_od": "2021-11-05", "data_do": "2021-11-07"})
b_header = blok(s_get, selektor="header")
b_main = blok(s_get, selektor="main")
b_footer = blok(s_get, selektor="footer")
b_form = blok(s_get, selektor="form")
b_form_blok = rodzic(b_form)
_style_poza_td = [e.name for e in s_get.soup.find_all(style=True) if e.name != "td"]

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "baner.png 1000x270 px; fav.png 64x64 px", wszystkie(obraz("baner.png", 1000, 270), obraz("fav.png", 64, 64)))
recznie("R.2.2", "Baner: tło z pliku tlo.jpg wypełnia cały obraz, na pierwszym planie widoczny w całości napis z pliku nazwa.png")
kryterium("R.2.3", "Favicon fav.png: przezroczyste tło, kolorowe koło wypełniające cały obraz", _kolo_na_calym_obrazie("fav.png"))
kryterium("R.2.4", "index.php: HTML5, lang='pl', kodowanie, head i body", wszystkie(plik_istnieje(I), html5(s_get)))
kryterium("R.2.5", "Favicon (fav.png) podpięty do strony i tytuł 'Mieszalnia farb'", wszystkie(html_favicon(s_get, "fav.png"), html_tytul(s_get, "Mieszalnia farb")))
kryterium(
    "R.2.6",
    "Semantyczny podział: header, blok formularza (lub formularz), main, footer",
    wszystkie(html_semantyczne(s_get, ["header", "main", "footer"]), html_element(s_get, "form")),
)
kryterium("R.2.7", "W bloku nagłówkowym obraz banera z alt='Mieszalnia farb'", html_atrybut(b_header, "img[src='baner.png']", "alt", "Mieszalnia farb"))
kryterium(
    "R.2.8",
    "Formularz zawiera dwa pola edycyjne i przycisk (form)",
    wszystkie(html_element(s_get, "form input:not([type=submit]):not([type=button])", dokladnie=2), html_przycisk_submit(s_get)),
)
kryterium(
    "R.2.9",
    "W bloku głównym tabela o 6 kolumnach z wierszem nagłówkowym (th) i przynajmniej jednym wierszem danych (td)",
    html_tabela(b_main, kolumn=6, min_wierszy=2, wymagaj_th=True, wymagaj_td=True),
)
kryterium("R.2.10", "W stopce h3 'Egzamin INF.03' i paragraf z numerem zdającego", wszystkie(html_tekst(b_footer, "h3", "Egzamin INF.03"), html_element(b_footer, "p")))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 4 w arkuszu")
kryterium("R.3.2", "Formularz wysyła dane metodą POST do tego samego pliku", html_formularz(s_get, metoda="post", ten_sam_plik=True, plik_strony=I))
kryterium(
    "R.3.3",
    "Przycisk realizuje funkcję wysłania danych (submit); przynajmniej jedno pole edycyjne typu date",
    wszystkie(html_przycisk_submit(s_get), html_element(s_get, "form input[type=date]")),
)
kryterium(
    "R.3.4",
    "Działające połączenie z style.css, formatowanie jedynie z tego arkusza (poza stylem generowanym skryptem dla komórek koloru)",
    wszystkie(
        html_arkusz_css(s_get, "style.css", tylko_zewnetrzny=False, sprawdz_selektory=True),
        (s_get.soup.find("style") is None, "znaleziono znacznik <style>"),
        (not _style_poza_td, f"styl inline na elementach: {', '.join(_style_poza_td)}"),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "Ciało strony: font-family Georgia, text-align center, tło LightSteelBlue",
    wszystkie(
        css("style.css", "body", "font-family", "Georgia"),
        css("style.css", "body", "text-align", "center"),
        css("style.css", "body", "background-color", "LightSteelBlue"),
    ),
)
kryterium("R.4.2", "Stopka: tło Orange", css_dla("style.css", b_footer, "background-color", "Orange"))
kryterium("R.4.3", "Selektor img: width 80%; selektor table: width 70%", wszystkie(css("style.css", "img", "width", "80%"), css("style.css", "table", "width", "70%")))
kryterium("R.4.4", "Blok główny: height 400px", css_dla("style.css", b_main, "height", "400px"))
kryterium(
    "R.4.5",
    "Padding: blok główny 30px, stopka 10px; jedynie górny 20px dla bloku formularza lub formularza",
    wszystkie(
        css_dla("style.css", b_main, "padding", "30px"),
        css_dla("style.css", b_footer, "padding", "10px"),
        ktorykolwiek(css_dla("style.css", b_form, "padding-top", "20px"), css_dla("style.css", b_form_blok, "padding-top", "20px")),
    ),
)
kryterium("R.4.6", "Tabela: margin auto", css("style.css", "table", "margin", "auto"))
kryterium("R.4.7", "Blok główny: overflow auto", ktorykolwiek(css_dla("style.css", b_main, "overflow", "auto"), css_dla("style.css", b_main, "overflow-y", "auto")))
kryterium("R.4.8", "Tabela: obramowanie 1px dotted Maroon", css("style.css", "table", "border", "1px dotted Maroon"))
kryterium(
    "R.4.9",
    "Wiersz tabeli po najechaniu: tło SteelBlue, kolor czcionki biały",
    wszystkie(css("style.css", "tr:hover", "background-color", "SteelBlue"), css("style.css", "tr:hover", "color", "white")),
)

# R.5 Skrypty PHP
kryterium("R.5.1", "Skrypt PHP działa bez błędów i zawiera instrukcję zgodną z treścią zadania", wszystkie(php_ok(s_get), php_ok(s_post), kod_php(I, r"mysqli_query|->query\(|->prepare\(")))
kryterium("R.5.2", "Połączenie z serwerem i wybór bazy mieszalnia", php_polaczenie(I, "mieszalnia"))
kryterium("R.5.3", "Ostatnią operacją na bazie jest jej zamknięcie", php_zamkniecie(I))
kryterium(
    "R.5.4",
    "Zapytanie 2 bez wypełnionego formularza, zmodyfikowane zapytanie 3 z datami z formularza (po wysłaniu: 2 rekordy)",
    wszystkie(
        kod_php(I, r"SELECT\s+.*FROM\s+`?klienci`?\s+JOIN\s+`?zamowienia`?.*ORDER\s+BY\s+`?data_odbioru`?"),
        kod_php(I, r"data_odbioru\s*>=\s*['\"]?\s*[\$']|data_odbioru\s+BETWEEN\s+['\"]?\s*[\$']"),
        html_element(s_get, "main table tr", dokladnie=24),
        html_element(s_post, "main table tr", dokladnie=3),
        (
            [tr.find_all("td")[0].get_text(strip=True) for tr in s_post.soup.select("main table tr")[1:]] == ["7", "1"],
            "po wysłaniu formularza (2021-11-05 - 2021-11-07) w tabeli powinny być zamówienia o id 7 i 1",
        ),
    ),
)
kryterium("R.5.5", "Dane pobierane z tablicy globalnej ($_POST, $_GET lub $_REQUEST)", kod_php(I, r"\$_(POST|GET|REQUEST)\s*\["))
kryterium(
    "R.5.6",
    "W komórkach wierszy tabeli wartości pobrane z bazy (nr zamówienia, nazwisko, imię, kolor, pojemność, data odbioru)",
    wszystkie(
        html_element(s_get, "main table tr td", min_ile=23 * 6),
        (
            all(len(tr.find_all("td")) == 6 for tr in s_get.soup.select("main table tr")[1:]),
            "nie każdy wiersz danych ma 6 komórek",
        ),
    ),
)
kryterium(
    "R.5.7",
    "Komórki kolumny z kolorem mają tło ustawione na podstawie kodu koloru z bazy (style='background-color: #kod')",
    wszystkie(
        kod_php(I, r"background-color\s*:\s*#"),
        html_element(s_get, "main table td[style*='background-color']", min_ile=23),
    ),
)
kryterium("R.5.8", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(I))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
