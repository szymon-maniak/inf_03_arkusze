import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2020-06-02", baza="egzamin3", import_sql="egzamin3.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z egzamin3.sql do bazy egzamin3 udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: id, dataWyjazdu, cel, cena z wycieczki dla dostępnych wycieczek (6 rekordów: id 1, 2, 3, 4, 6, 9)",
    wszystkie(
        zapytanie(
            1,
            wierszy=6,
            kolumn=4,
            nazwy_kolumn=["id", "dataWyjazdu", "cel", "cena"],
            wszystkie_wiersze=[
                (1, "2019-09-08", "Wlochy, Wenecja", 1200),
                (2, "2019-09-14", "Wlochy, Wenecja", 1200),
                (3, "2019-08-14", "Polska, Warszawa", 640),
                (4, "2019-08-14", "Francja, Paryz", 1300),
                (6, "2019-09-14", "Francja, Paryz", 1200),
                (9, "2019-09-14", "Hiszpania, Barcelona", 1400),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            1,
            "SELECT id, dataWyjazdu, cel, cena FROM wycieczki WHERE dostepna = 1",
            przed="UPDATE wycieczki SET dostepna = 0 WHERE id = 2; UPDATE wycieczki SET dostepna = 1 WHERE id = 7",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: nazwaPliku i podpis z tabeli zdjecia posortowane rosnąco wg podpis (9 rekordów)",
    zapytanie(
        2,
        wierszy=9,
        kolumn=2,
        nazwy_kolumn=["nazwaPliku", "podpis"],
        wszystkie_wiersze=[
            ("8.jpg", "Barcelona"),
            ("3.jpg", "Berlin"),
            ("5.jpg", "Budapeszt"),
            ("1.jpg", "Londyn"),
            ("9.jpg", "Moskwa"),
            ("7.jpg", "Nowy Jork"),
            ("6.jpg", "Paryz"),
            ("4.jpg", "Warszawa"),
            ("2.jpg", "Wenecja"),
        ],
        kolejnosc=True,
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: nazwaPliku i cel z tabel zdjecia i wycieczki (relacja) dla cena > 1000 (8 rekordów)",
    wszystkie(
        zapytanie(
            3,
            wierszy=8,
            kolumn=2,
            nazwy_kolumn=["nazwaPliku", "cel"],
            wszystkie_wiersze=[
                ("2.jpg", "Wlochy, Wenecja"),
                ("2.jpg", "Wlochy, Wenecja"),
                ("6.jpg", "Francja, Paryz"),
                ("6.jpg", "Francja, Paryz"),
                ("6.jpg", "Francja, Paryz"),
                ("8.jpg", "Hiszpania, Barcelona"),
                ("8.jpg", "Hiszpania, Barcelona"),
                ("8.jpg", "Hiszpania, Barcelona"),
            ],
            kolejnosc=False,
            sql_zawiera=[r"zdjecia", r"wycieczki", r"zdjecia_id"],
        ),
        # ceny 1000 i 1001, których nie ma w danych z arkusza
        zapytanie_jak_wzor(
            3,
            "SELECT nazwaPliku, cel FROM zdjecia JOIN wycieczki ON zdjecia.id = wycieczki.zdjecia_id WHERE cena > 1000",
            przed="UPDATE wycieczki SET cena = 1000 WHERE id = 1; UPDATE wycieczki SET cena = 1001 WHERE id = 3",
        ),
    ),
)


def _kolumna_data_przyjazdu_po_wyjazdu(wiersze):
    nazwy = [r[0].lower() for r in wiersze]
    typy = {r[0].lower(): r[1].lower() for r in wiersze}
    if "dataprzyjazdu" not in typy:
        return False, "w tabeli wycieczki brak kolumny dataPrzyjazdu"
    if "date" not in typy["dataprzyjazdu"]:
        return False, f"kolumna dataPrzyjazdu ma typ {typy['dataprzyjazdu']!r}, oczekiwano DATE"
    if "datawyjazdu" in nazwy:
        idx_wyj = nazwy.index("datawyjazdu")
        idx_przyj = nazwy.index("dataprzyjazdu")
        if idx_przyj != idx_wyj + 1:
            return False, "kolumna dataPrzyjazdu nie znajduje się bezpośrednio po dataWyjazdu"
    return True, ""


kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie do tabeli wycieczki kolumny dataPrzyjazdu typu DATE po polu dataWyjazdu",
    wszystkie(
        zapytanie(
            4,
            sql_zawiera=[
                r"ALTER\s+TABLE\s+`?wycieczki`?",
                r"ADD(?:\s+COLUMN)?\s+`?dataPrzyjazdu`?",
                r"\bDATE\b",
                r"AFTER\s+`?dataWyjazdu`?",
            ],
        ),
        sql_sprawdz("SHOW COLUMNS FROM wycieczki", warunek_wierszy=_kolumna_data_przyjazdu_po_wyjazdu),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("wycieczki.php")

b_baner = blok(s, zawiera_tekst="BIURO PODRÓŻY")
b_lewy = blok(s, zawiera_tekst="KONTAKT")
b_srodkowy = blok(s, zawiera_tekst="GALERIA")
b_prawy = blok(s, zawiera_tekst="PROMOCJE")
b_dane = blok(s, zawiera_tekst="LISTA WYCIECZEK")
b_stopka = blok(s, zawiera_tekst="Stronę wykonał")
b_kontener = rodzic(b_baner, "kontener całej strony")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


def _tabela_promocji():
    if b_prawy.tag is None:
        return False, "brak bloku prawego"
    tab = b_prawy.tag.find("table")
    if not tab:
        return False, "brak tabeli <table> w bloku prawym"
    tr_list = tab.find_all("tr")
    if len(tr_list) != 2:
        return False, f"tabela ma {len(tr_list)} wierszy, oczekiwano 2"
    oczekiwane = [
        ["Jesień", "Grupa 4+", "Grupa 10+"],
        ["5%", "10%", "15%"],
    ]
    for nr, (tr, ocz_wiersz) in enumerate(zip(tr_list, oczekiwane), start=1):
        komorki = tr.find_all("td", recursive=False)
        if len(komorki) != 3:
            return False, f"wiersz {nr} tabeli ma {len(komorki)} komórek <td>, oczekiwano 3"
        for k, ocz in zip(komorki, ocz_wiersz):
            if normalizuj_tekst(k.get_text(" ", strip=True)) != normalizuj_tekst(ocz):
                return False, f"wiersz {nr} tabeli ma {k.get_text(' ', strip=True)!r}, oczekiwano {ocz!r}"
    return True, ""


def _obraz_z_alt_w_srodkowym():
    if b_srodkowy.tag is None:
        return False, "brak bloku środkowego"
    imgs = b_srodkowy.tag.find_all("img")
    if not imgs:
        return False, "w bloku środkowym brak znaczników <img>"
    if not any((img.get("alt") or "").strip() for img in imgs):
        return False, "obrazy w bloku środkowym nie mają niepustego atrybutu alt"
    return True, ""


kryterium(
    "R.2.1",
    "Witryna internetowa zapisana w pliku wycieczki.php",
    plik_istnieje("wycieczki.php"),
)

kryterium(
    "R.2.2",
    "Właściwy standard kodowania polskich znaków dla witryny",
    html5(s, wymagaj_lang=False),
)

kryterium("R.2.3", "Tytuł strony: Wycieczki i urlopy", html_tytul(s, "Wycieczki i urlopy"))

kryterium(
    "R.2.4",
    "Podział strony na bloki (znaczniki sekcji): baner, lewy, środkowy, prawy, dane, stopka",
    wszystkie(
        _rozne_bloki(b_baner, b_lewy, b_srodkowy, b_prawy, b_dane, b_stopka),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=6),
    ),
)

kryterium(
    "R.2.5",
    "Nagłówki h1 'BIURO PODRÓŻY', h2 'KONTAKT', 'GALERIA', 'PROMOCJE', 'LISTA WYCIECZEK' oraz paragraf <p>",
    wszystkie(
        html_tekst(b_baner, "h1", "BIURO PODRÓŻY"),
        html_tekst(b_lewy, "h2", "KONTAKT"),
        html_tekst(b_srodkowy, "h2", "GALERIA"),
        html_tekst(b_prawy, "h2", "PROMOCJE"),
        html_tekst(b_dane, "h2", "LISTA WYCIECZEK"),
        html_element(s, "p", min_ile=1),
    ),
)

kryterium(
    "R.2.6",
    "W bloku prawym tabela 3x2 (Jesień, Grupa 4+, Grupa 10+ / 5%, 10%, 15%) ze znacznikami table, tr, td",
    _tabela_promocji(),
)

kryterium(
    "R.2.7",
    "W bloku środkowym przynajmniej jeden obraz z tekstem alternatywnym",
    _obraz_z_alt_w_srodkowym(),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu strony w przeglądarce w pełni zgodny z Obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'napisz do nas' łączący z adresem e-mail mailto:biuro@wycieczki.pl",
    html_link(s, href="mailto:biuro@wycieczki.pl", tekst="napisz do nas"),
)

kryterium(
    "R.3.3",
    "Połączenie z zewnętrznym arkuszem styl3.css jako jedynym źródłem formatowania, poprawne selektory",
    html_arkusz_css(s, "styl3.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Verdana",
    ktorykolwiek(
        css("styl3.css", ["*", "body", "html"], "font-family", "Verdana"),
        css_dla("styl3.css", b_kontener, "font-family", "Verdana"),
    ),
)

kryterium(
    "R.4.2",
    "Kolory tła: baner i stopka rgb(205, 92, 92), lewy/środkowy/prawy rgb(250, 235, 215), dane rgb(210, 180, 140)",
    wszystkie(
        css_dla("styl3.css", b_baner, "background-color", "rgb(205, 92, 92)"),
        css_dla("styl3.css", b_stopka, "background-color", "rgb(205, 92, 92)"),
        css_dla("styl3.css", b_lewy, "background-color", "rgb(250, 235, 215)"),
        css_dla("styl3.css", b_srodkowy, "background-color", "rgb(250, 235, 215)"),
        css_dla("styl3.css", b_prawy, "background-color", "rgb(250, 235, 215)"),
        css_dla("styl3.css", b_dane, "background-color", "rgb(210, 180, 140)"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera, stopki i bloku z danymi",
    wszystkie(
        css_dla("styl3.css", b_baner, "color", "white"),
        css_dla("styl3.css", b_stopka, "color", "white"),
        css_dla("styl3.css", b_dane, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość bloku lewego, środkowego i prawego: 500px",
    wszystkie(
        css_dla("styl3.css", b_lewy, "height", "500px"),
        css_dla("styl3.css", b_srodkowy, "height", "500px"),
        css_dla("styl3.css", b_prawy, "height", "500px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: lewy i prawy 25%, środkowy 50%",
    wszystkie(
        css_dla("styl3.css", b_lewy, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_prawy, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_srodkowy, "width", "50%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla banera, stopki oraz znacznika h2",
    wszystkie(
        css_dla("styl3.css", b_baner, "text-align", "center"),
        css_dla("styl3.css", b_stopka, "text-align", "center"),
        css("styl3.css", "h2", "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Marginesy wewnętrzne (padding) dla banera i stopki: 5px",
    wszystkie(
        css_dla("styl3.css", b_baner, "padding", "5px"),
        css_dla("styl3.css", b_stopka, "padding", "5px"),
    ),
)

kryterium(
    "R.4.8",
    "Styl pierwszej litery znacznika h2 (first-letter): rozmiar czcionki 150%",
    css("styl3.css", ["h2::first-letter", "h2:first-letter"], "font-size", "150%"),
)

kryterium(
    "R.4.9",
    "Styl obrazu: wysokość 100px, marginesy wewnętrzne (padding) 7px",
    wszystkie(
        ktorykolwiek(
            css("styl3.css", "img", "height", "100px"),
            css_dla("styl3.css", b_srodkowy, "height", "100px", selektor_html="img", wszystkie=True),
        ),
        ktorykolwiek(
            css("styl3.css", "img", "padding", "7px"),
            css_dla("styl3.css", b_srodkowy, "padding", "7px", selektor_html="img", wszystkie=True),
        ),
    ),
)

kryterium(
    "R.4.10",
    "Styl obrazu z pseudoklasą hover: kolor tła rgb(210, 180, 140)",
    ktorykolwiek(
        css("styl3.css", "img:hover", "background-color", "rgb(210, 180, 140)"),
        css_dla("styl3.css", b_srodkowy, "background-color", "rgb(210, 180, 140)", selektor_html="img", pseudoklasa="hover", wszystkie=True),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------


def _galeria_z_bazy():
    if b_srodkowy.tag is None:
        return False, "brak bloku środkowego"
    imgs = b_srodkowy.tag.find_all("img")
    oczekiwane = [
        ("8.jpg", "Barcelona"),
        ("3.jpg", "Berlin"),
        ("5.jpg", "Budapeszt"),
        ("1.jpg", "Londyn"),
        ("9.jpg", "Moskwa"),
        ("7.jpg", "Nowy Jork"),
        ("6.jpg", "Paryz"),
        ("4.jpg", "Warszawa"),
        ("2.jpg", "Wenecja"),
    ]
    if len(imgs) != 9:
        return False, f"znaleziono {len(imgs)} obrazów w bloku środkowym, oczekiwano 9"
    aktualne = [
        ((img.get("src") or "").strip().lstrip("./"), normalizuj_tekst(img.get("alt") or ""))
        for img in imgs
    ]
    oczekiwane_norm = [(src, normalizuj_tekst(alt)) for src, alt in oczekiwane]
    if aktualne != oczekiwane_norm:
        return False, f"obrazy w galerii nie odpowiadają wynikom zapytania 2: {aktualne[:3]}..."
    return True, ""


def _lista_wycieczek_z_bazy():
    if b_dane.tag is None:
        return False, "brak bloku z danymi"
    oczekiwane = [
        "1. 2019-09-08, Wlochy, Wenecja, cena: 1200",
        "2. 2019-09-14, Wlochy, Wenecja, cena: 1200",
        "3. 2019-08-14, Polska, Warszawa, cena: 640",
        "4. 2019-08-14, Francja, Paryz, cena: 1300",
        "6. 2019-09-14, Francja, Paryz, cena: 1200",
        "9. 2019-09-14, Hiszpania, Barcelona, cena: 1400",
    ]
    html_bloku = str(b_dane.tag)
    segmenty = re.split(r"<br\s*/?>|</(?:p|div|li|tr|h\d)>", html_bloku, flags=re.I)
    linie = [normalizuj_tekst(re.sub(r"<[^>]+>", " ", seg)) for seg in segmenty]
    linie = [ln for ln in linie if ln]
    for ocz in oczekiwane:
        ocz_n = normalizuj_tekst(ocz)
        if not any(ocz_n in ln for ln in linie):
            return False, f"w bloku z danymi brak linii {ocz!r}"
    # Sprawdź, czy każdy wpis jest w osobnej linii (nie wszystkie sklejone w jedną linię)
    dopasowane_indeksy = []
    for ocz in oczekiwane:
        ocz_n = normalizuj_tekst(ocz)
        idx = next((i for i, ln in enumerate(linie) if ocz_n in ln), None)
        dopasowane_indeksy.append(idx)
    if len(set(dopasowane_indeksy)) != len(oczekiwane):
        return False, "wiersze wycieczek nie są wyświetlane w osobnych liniach"
    return True, ""


kryterium(
    "R.5.1",
    "Skrypt PHP działa bez błędów, łączy się z bazą danych i wybiera bazę egzamin3",
    wszystkie(
        php_ok(s),
        php_polaczenie("wycieczki.php", "egzamin3"),
    ),
)

kryterium(
    "R.5.2",
    "Ostatnią operacją na bazie jest jej zamknięcie",
    php_zamkniecie("wycieczki.php"),
)

kryterium(
    "R.5.3",
    "Skrypt 1 wysyła do bazy danych zapytanie 2",
    kod_php("wycieczki.php", r"SELECT.+nazwaPliku.+podpis.+FROM\s+`?zdjecia`?.+ORDER\s+BY\s+podpis"),
)

kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla 9 obrazów (nazwaPliku jako src, podpis jako alt) wg zapytania 2",
    _galeria_z_bazy(),
)

kryterium(
    "R.5.5",
    "Skrypt 2 wysyła do bazy danych zapytanie 1",
    kod_php("wycieczki.php", r"SELECT.+id.+dataWyjazdu.+cel.+cena.+FROM\s+`?wycieczki`?.+dostepna\s*=\s*(?:1|true)"),
)

kryterium(
    "R.5.6",
    "Skrypt 2 wyświetla 6 wierszy w osobnych liniach wg wzoru '<id>. <dataWyjazdu>, <cel>, cena: <cena>'",
    _lista_wycieczek_z_bazy(),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
