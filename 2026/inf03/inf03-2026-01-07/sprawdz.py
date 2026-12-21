import difflib
import re
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-01-07", baza="pogoda", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy pogoda udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: średnia temperatura dla id_miesiac = 7 zaokrąglona do 2 miejsc (29.33)",
    zapytanie(1, wartosc=29.33),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: wstawienie do miejscowosc ('Kijów', 'Ukraina')",
    wszystkie(
        zapytanie(2),
        sql_sprawdz(
            "SELECT nazwa, kraj FROM miejscowosc WHERE nazwa = 'Kijów' AND kraj = 'Ukraina'",
            min_wierszy=1,
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: 6 miast z krajami i temperaturami dla id_miesiac = 7",
    zapytanie(
        3,
        wierszy=6,
        kolumn=3,
        wszystkie_wiersze=[
            ("Warszawa", "Polska", 25),
            ("Ostrawa", "Czechy", 30),
            ("Gdańsk", "Polska", 33),
            ("Brno", "Czechy", 21),
            ("Praga", "Czechy", 32),
            ("Hamburg", "Niemcy", 35),
        ],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: 12 miesięcy ze średnimi temperaturami",
    zapytanie(4, wierszy=12, kolumn=2),
)

strona_get = pobierz_php("index.php")

MIESIACE = [
    "Styczeń", "Luty", "Marzec", "Kwiecień", "Maj", "Czerwiec",
    "Lipiec", "Sierpień", "Wrzesień", "Październik", "Listopad", "Grudzień",
]


def _podobne(tekst, wzor):
    """Porównanie nazw miesięcy z tolerancją na literówki."""
    return difflib.SequenceMatcher(None, normalizuj_tekst(tekst), normalizuj_tekst(wzor)).ratio() >= 0.75


def _parametry_miesiaca(nr):
    """Parametry GET z odnośnika do miesiąca (nazwa parametru nie jest narzucona) albo None."""
    for a in strona_get.soup.select("main a"):
        adres = urllib.parse.urlparse(a.get("href") or "")
        if _podobne(a.get_text(), MIESIACE[nr - 1]) and adres.path.removeprefix("./") in ("", "index.php") and adres.query:
            return dict(urllib.parse.parse_qsl(adres.query))
    return None


strona_lipiec = pobierz_php("index.php", get=_parametry_miesiaca(7) or {"id": "7"})
strona_styczen = pobierz_php("index.php", get=_parametry_miesiaca(1) or {"id": "1"})

b_nagl1 = blok(strona_get, selektor="header", indeks=0)
b_nagl2 = blok(strona_get, selektor="header", indeks=1)
b_lewa = blok(strona_get, selektor="main > section", indeks=0)
b_prawa = blok(strona_get, selektor="main > section", indeks=1)
b_footer = blok(strona_get, selektor="footer")
b_prawa_lip = blok(strona_lipiec, selektor="main > section", indeks=1)
b_prawa_sty = blok(strona_styczen, selektor="main > section", indeks=1)

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "Przynajmniej jedna z grafik slonce.png / chmury.png / deszcz.png ma 100x100 px i przezroczyste tło",
    ktorykolwiek(
        obraz("slonce.png", 100, 100, przezroczyste=True, format="PNG"),
        obraz("chmury.png", 100, 100, przezroczyste=True, format="PNG"),
        obraz("deszcz.png", 100, 100, przezroczyste=True, format="PNG"),
    ),
)
recznie("R.2.2", "Przynajmniej jedna z grafik pogody przycięta dokładnie do kształtu bez pustej przestrzeni")
kryterium(
    "R.2.3",
    "index.php: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    wszystkie(plik_istnieje("index.php"), html5(strona_get, wymagaj_charset=False, wymagaj_head_body=False)),
)
kryterium(
    "R.2.4",
    "W head kodowanie polskich znaków i tytuł 'Pogoda'",
    wszystkie(
        html5(strona_get, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
        html_tytul(strona_get, "Pogoda"),
    ),
)
kryterium(
    "R.2.5",
    "Podział strony: 2x header, main -> 2x section, footer",
    wszystkie(
        html_element(strona_get, "header", min_ile=2),
        html_semantyczne(strona_get, ["header", "main", "section", "footer"]),
        html_element(strona_get, "main section", min_ile=2),
    ),
)
kryterium(
    "R.2.6",
    "h1 'Pogoda w Europie', h2 w sekcjach, <p> w sekcji prawej i <p> z numerem zdającego w stopce",
    wszystkie(
        html_tekst(b_nagl2, "h1", "Pogoda w Europie"),
        html_tekst(b_lewa, "h2", "Temperatury w lipcu"),
        html_tekst(b_prawa, "h2", "Średnie temperatury w roku"),
        html_tekst(b_prawa, "p", "Średnia temperatura dla wybranego miesiąca wynosi"),
        html_podpis(b_footer, "p", "Numer zdającego:"),
    ),
)
kryterium(
    "R.2.7",
    "W pierwszym header grafika slonce.png z alt='Słonecznie'",
    wszystkie(
        html_atrybut(b_nagl1, "img", "src", "slonce.png"),
        html_atrybut(b_nagl1, "img[src='slonce.png']", "alt", "Słonecznie", tolerancyjnie=True),
    ),
)
kryterium(
    "R.2.8",
    "W sekcji lewej tabela o 4 kolumnach (table, tr, td)",
    html_tabela(b_lewa, kolumn=4, wymagaj_td=True),
)
kryterium(
    "R.2.9",
    "Pierwszy wiersz tabeli zawiera <th>: 'Miasto', 'Kraj', 'Temperatura', 'Pogoda'",
    html_wartosci(b_lewa, "table tr:first-child th", ["Miasto", "Kraj", "Temperatura", "Pogoda"]),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 4 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(strona_get, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)


def _odnosniki_miesiecy():
    teksty = [a.get_text(" ", strip=True) for a in b_prawa.tag.find_all("a")] if b_prawa.tag else []
    if len(teksty) != 12:
        return False, f"w sekcji prawej jest {len(teksty)} odnośników, oczekiwano 12"
    zle = [f"{t!r} zamiast {m}" for t, m in zip(teksty, MIESIACE) if not _podobne(t, m)]
    return not zle, f"nazwy miesięcy w odnośnikach: {', '.join(zle)}"


kryterium("R.3.3", "Utworzono 12 odnośników z nazwami miesięcy (Styczeń ... Grudzień)", _odnosniki_miesiecy())
kryterium(
    "R.3.4",
    "Przynajmniej jeden odnośnik wysyła identyfikator miesiąca (styczeń: 1, luty: 2 itd.) metodą GET do index.php",
    (
        any(str(nr) in (_parametry_miesiaca(nr) or {}).values() for nr in range(1, 13)),
        "żaden odnośnik nie wysyła do index.php identyfikatora zgodnego z nazwą miesiąca",
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "body: font-family Georgia, text-align center",
    wszystkie(
        css("styl.css", "body", "font-family", "Georgia"),
        css("styl.css", "body", "text-align", "center"),
    ),
)
kryterium(
    "R.4.2",
    "Tło: oba header i footer #388E3C, obie sekcje #DCE775",
    wszystkie(
        css_dla("styl.css", b_nagl1, "background-color", "#388E3C"),
        css_dla("styl.css", b_nagl2, "background-color", "#388E3C"),
        css_dla("styl.css", b_footer, "background-color", "#388E3C"),
        css_dla("styl.css", b_lewa, "background-color", "#DCE775"),
        css_dla("styl.css", b_prawa, "background-color", "#DCE775"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki: oba header i footer biały, selektor a #388E3C",
    wszystkie(
        css_dla("styl.css", b_nagl1, "color", "white"),
        css_dla("styl.css", b_nagl2, "color", "white"),
        css_dla("styl.css", b_footer, "color", "white"),
        css("styl.css", "a", "color", "#388E3C"),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość: oba header 100px, obie sekcje 600px",
    wszystkie(
        css_dla("styl.css", b_nagl1, "height", "100px"),
        css_dla("styl.css", b_nagl2, "height", "100px"),
        css_dla("styl.css", b_lewa, "height", "600px"),
        css_dla("styl.css", b_prawa, "height", "600px"),
    ),
)
kryterium(
    "R.4.5",
    "Szerokość: header1 20%, header2 80%, obie sekcje 50%, selektor table 80%",
    wszystkie(
        css_dla("styl.css", b_nagl1, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_nagl2, "width", "80%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_lewa, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawa, "width", "50%", akceptuj_flex_grid=True),
        css("styl.css", "table", "width", "80%"),
    ),
)
kryterium(
    "R.4.6",
    "margin: table auto, selektor a 20px, selektor p 0",
    wszystkie(
        css("styl.css", "table", "margin", "auto"),
        css("styl.css", "a", "margin", "20px"),
        css("styl.css", "p", "margin", "0"),
    ),
)
kryterium("R.4.7", "table: border 2px dashed #388E3C", css("styl.css", "table", "border", "2px dashed #388E3C"))
kryterium(
    "R.4.8",
    "Wysokość jedynie dla obrazów w tabeli: 70px",
    wszystkie(
        css_dla("styl.css", b_lewa, "height", "70px", selektor_html="table img"),
        nie_(
            css_dla("styl.css", b_nagl1, "height", "70px", selektor_html="img"),
            "height: 70px dotyczy również obrazu w nagłówku",
        ),
    ),
)
kryterium(
    "R.4.9",
    "Selektor a: italic/oblique i font-size 200%",
    wszystkie(
        css("styl.css", "a", "font-style", ("italic", "oblique")),
        css("styl.css", "a", "font-size", "200%"),
    ),
)
kryterium(
    "R.4.10",
    "a:hover: background-color #388E3C, color #DCE775",
    wszystkie(
        css("styl.css", "a:hover", "background-color", "#388E3C"),
        css("styl.css", "a:hover", "color", "#DCE775"),
    ),
)

# R.5 Skrypt połączenia z bazą
kryterium(
    "R.5.1",
    "Połączenie z serwerem bazy i wybór bazy pogoda (bez błędów PHP)",
    wszystkie(php_ok(strona_get), php_ok(strona_lipiec), php_ok(strona_styczen), php_polaczenie("index.php", "pogoda")),
)
kryterium("R.5.2", "Zamknięcie połączenia z bazą", php_zamkniecie("index.php"))
kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 3 (miejscowosc + pomiary dla id_miesiac = 7)",
    wszystkie(
        kod_php("index.php", r"(mysqli_query|->\s*(query|prepare))\s*\("),
        kod_php("index.php", r"SELECT\b[^;]*\bmiejscowosc\b[^;]*\bWHERE\b[^;]*\bid_miesiac`?\s*=\s*['\"]?7\b"),
        kod_php("index.php", r"\bpomiary\b"),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla w trzech pierwszych kolumnach miasto, kraj i temperaturę dla wszystkich 6 rekordów z lipca",
    wszystkie(
        html_tabela(b_lewa, wierszy=7, kolumn=4, wymagaj_th=True, wymagaj_td=True),
        html_wiersze_tabeli(
            b_lewa,
            [
                (miasto, kraj, re.compile(rf"^{temp}\b"), None)
                for miasto, kraj, temp in (
                    ("Warszawa", "Polska", 25), ("Ostrawa", "Czechy", 30), ("Gdańsk", "Polska", 33),
                    ("Brno", "Czechy", 21), ("Praga", "Czechy", 32), ("Hamburg", "Niemcy", 35),
                )
            ],
            kolejnosc=False,
        ),
    ),
)


def _sprawdz_ikony_pogody():
    if b_lewa.tag is None:
        return False, "brak sekcji lewej"
    wiersze = [tr for tr in b_lewa.tag.select("table tr") if tr.find("td")]
    if len(wiersze) != 6:
        return False, f"oczekiwano 6 wierszy danych, znaleziono {len(wiersze)}"
    for tr in wiersze:
        tds = tr.find_all("td")
        if len(tds) < 4:
            return False, "wiersz ma mniej niż 4 kolumny"
        try:
            temp = float(re.sub(r"[^\d.-]", "", tds[2].get_text()))
        except ValueError:
            return False, f"nieprawidłowa temperatura: {tds[2].get_text()!r}"
        img = tds[3].find("img")
        src = (img.get("src") or "").lower() if img else ""
        if temp > 30 and "slonce" not in src:
            return False, f"dla temp={temp} oczekiwano slonce.png, jest {src!r}"
        if temp < 26 and "deszcz" not in src:
            return False, f"dla temp={temp} oczekiwano deszcz.png, jest {src!r}"
        if 26 <= temp <= 30 and "chmur" not in src:
            return False, f"dla temp={temp} oczekiwano chmury.png, jest {src!r}"
    return True, ""


kryterium(
    "R.5.5",
    "Skrypt 1 dobiera ikonę: >30 slonce.png, <26 deszcz.png, pozostałe chmury.png",
    _sprawdz_ikony_pogody(),
)
kryterium(
    "R.5.6",
    "Skrypt 2 wykonywany tylko gdy przesłano dane (bez GET brak 'stopni')",
    wszystkie(
        kod_php("index.php", r"\bif\s*\(.*(isset|empty|\$_GET)"),
        nie_(html_tekst(b_prawa, None, "stopni"), "bez parametru GET wyświetlono już 'stopni'"),
    ),
)
kryterium(
    "R.5.7",
    "Skrypt 2 wysyła zmodyfikowane zapytanie 1 z parametrem $_GET (dla stycznia wynik 0.50)",
    wszystkie(
        kod_php("index.php", r"\$_GET"),
        kod_php("index.php", r"AVG\s*\("),
        html_tekst(b_prawa_sty, None, re.compile(r"(?<![\d.,])0[.,]50? ?stopni", re.I)),
    ),
)
kryterium(
    "R.5.8",
    "Skrypt 2 wyświetla w <h3> wynik w postaci '<temp> stopni' (dla lipca: 29.33 stopni)",
    html_tekst(b_prawa_lip, "h3", re.compile(r"^29[.,]33 ?stopni", re.I)),
)
recznie("R.5.9", "Zastosowana zmienna oraz nazwy wszystkich zmiennych znaczące (PL lub EN)")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
