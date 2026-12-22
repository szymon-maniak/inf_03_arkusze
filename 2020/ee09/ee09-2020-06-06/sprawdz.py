import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("ee09-2020-06-06", baza="egzamin4", import_sql="egzamin3.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z egzamin3.sql do bazy egzamin4 udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: id, cel, cena z wycieczki dla niedostępnych wycieczek (3 rekordy: id 5, 7, 8)",
    wszystkie(
        zapytanie(
            1,
            wierszy=3,
            kolumn=3,
            nazwy_kolumn=["id", "cel", "cena"],
            wszystkie_wiersze=[
                (5, "Francja, Paryz", 1350),
                (7, "Hiszpania, Barcelona", 1500),
                (8, "Hiszpania, Barcelona", 1500),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            1,
            "SELECT id, cel, cena FROM wycieczki WHERE dostepna = 0",
            przed="UPDATE wycieczki SET dostepna = 0 WHERE id = 2; UPDATE wycieczki SET dostepna = 1 WHERE id = 7",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: nazwaPliku i podpis z tabeli zdjecia posortowane malejąco wg podpis (9 rekordów)",
    zapytanie(
        2,
        wierszy=9,
        kolumn=2,
        nazwy_kolumn=["nazwaPliku", "podpis"],
        wszystkie_wiersze=[
            ("2.jpg", "Wenecja"),
            ("4.jpg", "Warszawa"),
            ("6.jpg", "Paryz"),
            ("7.jpg", "Nowy Jork"),
            ("9.jpg", "Moskwa"),
            ("1.jpg", "Londyn"),
            ("5.jpg", "Budapeszt"),
            ("3.jpg", "Berlin"),
            ("8.jpg", "Barcelona"),
        ],
        kolejnosc=True,
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: podpis, cena i cel z tabel zdjecia i wycieczki (relacja) dla cena < 1200 (1 rekord: Warszawa)",
    wszystkie(
        ktorykolwiek(
            zapytanie(
                3,
                wierszy=1,
                kolumn=3,
                nazwy_kolumn=["podpis", "cena", "cel"],
                wszystkie_wiersze=[("Warszawa", 640, "Polska, Warszawa")],
                kolejnosc=False,
                sql_zawiera=[r"zdjecia", r"wycieczki", r"zdjecia_id"],
            ),
            zapytanie(
                3,
                wierszy=1,
                kolumn=3,
                nazwy_kolumn=["podpis", "cel", "cena"],
                wszystkie_wiersze=[("Warszawa", "Polska, Warszawa", 640)],
                kolejnosc=False,
                sql_zawiera=[r"zdjecia", r"wycieczki", r"zdjecia_id"],
            ),
        ),
        # ceny 1199 i 1200 dla innych wycieczek niż w danych z arkusza
        zapytanie_jak_wzor(
            3,
            [
                "SELECT podpis, cena, cel FROM zdjecia JOIN wycieczki ON zdjecia.id = wycieczki.zdjecia_id WHERE cena < 1200",
                "SELECT podpis, cel, cena FROM zdjecia JOIN wycieczki ON zdjecia.id = wycieczki.zdjecia_id WHERE cena < 1200",
            ],
            przed="UPDATE wycieczki SET cena = 1199 WHERE id = 7; UPDATE wycieczki SET cena = 1200 WHERE id = 3",
        ),
    ),
)


def _brak_kolumny_data_wyjazdu(wiersze):
    nazwy = [r[0].lower() for r in wiersze]
    if "datawyjazdu" in nazwy:
        return False, "kolumna dataWyjazdu nadal istnieje w tabeli wycieczki"
    return True, ""


kryterium(
    "R.1.6",
    "Zapytanie 4: usunięcie kolumny dataWyjazdu z tabeli wycieczki",
    wszystkie(
        zapytanie(
            4,
            sql_zawiera=[
                r"ALTER\s+TABLE\s+`?wycieczki`?",
                r"DROP(?:\s+COLUMN)?\s+`?dataWyjazdu`?",
            ],
        ),
        sql_sprawdz("SHOW COLUMNS FROM wycieczki", warunek_wierszy=_brak_kolumny_data_wyjazdu),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("biuro.php")

b_baner = blok(s, zawiera_tekst="WITAMY W BIURZE PODRÓŻY")
b_dane = blok(s, zawiera_tekst="ARCHIWUM WYCIECZEK")
b_lewy = blok(s, zawiera_tekst="NAJTANIEJ...")
b_srodkowy = blok(s, zawiera_tekst="TU BYLIŚMY")
b_prawy = blok(s, zawiera_tekst="SKONTAKTUJ SIĘ")
b_stopka = blok(s, zawiera_tekst="Stronę wykonał")
b_kontener = rodzic(b_baner, "kontener całej strony")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


def _tabela_najtaniej():
    if b_lewy.tag is None:
        return False, "brak bloku lewego"
    tab = b_lewy.tag.find("table")
    if not tab:
        return False, "brak tabeli <table> w bloku lewym"
    tr_list = tab.find_all("tr")
    if len(tr_list) != 3:
        return False, f"tabela ma {len(tr_list)} wierszy, oczekiwano 3"
    oczekiwane = [
        ["Włochy", "od 1200 zł"],
        ["Francja", "od 1200 zł"],
        ["Hiszpania", "od 1400 zł"],
    ]
    for nr, (tr, ocz_wiersz) in enumerate(zip(tr_list, oczekiwane), start=1):
        komorki = tr.find_all("td", recursive=False)
        if len(komorki) != 2:
            return False, f"wiersz {nr} tabeli ma {len(komorki)} komórek <td>, oczekiwano 2"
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
    "Witryna internetowa zapisana w pliku biuro.php",
    plik_istnieje("biuro.php"),
)

kryterium(
    "R.2.2",
    "Właściwy standard kodowania polskich znaków dla witryny",
    html5(s, wymagaj_lang=False),
)

kryterium("R.2.3", "Tytuł strony: Wycieczki krajoznawcze", html_tytul(s, "Wycieczki krajoznawcze"))

kryterium(
    "R.2.4",
    "Podział strony na bloki (znaczniki sekcji): baner, dane, lewy, środkowy, prawy, stopka",
    wszystkie(
        _rozne_bloki(b_baner, b_dane, b_lewy, b_srodkowy, b_prawy, b_stopka),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=6),
    ),
)

kryterium(
    "R.2.5",
    "Nagłówki h1 'WITAMY W BIURZE PODRÓŻY', h3 'ARCHIWUM WYCIECZEK', min. jeden h3 z lewy/środkowy/prawy oraz <p>",
    wszystkie(
        html_tekst(b_baner, "h1", "WITAMY W BIURZE PODRÓŻY"),
        html_tekst(b_dane, "h3", "ARCHIWUM WYCIECZEK"),
        ktorykolwiek(
            html_tekst(b_lewy, "h3", "NAJTANIEJ..."),
            html_tekst(b_srodkowy, "h3", "TU BYLIŚMY"),
            html_tekst(b_prawy, "h3", "SKONTAKTUJ SIĘ"),
        ),
        html_element(s, "p", min_ile=1),
    ),
)

kryterium(
    "R.2.6",
    "W bloku lewym tabela 2x3 (Włochy od 1200 zł, Francja od 1200 zł, Hiszpania od 1400 zł) ze znacznikami table, tr, td",
    _tabela_najtaniej(),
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
    "Odnośnik 'napisz do nas' łączący z adresem e-mail mailto:wycieczki@wycieczki.pl",
    html_link(s, href="mailto:wycieczki@wycieczki.pl", tekst="napisz do nas"),
)

kryterium(
    "R.3.3",
    "Połączenie z zewnętrznym arkuszem styl4.css jako jedynym źródłem formatowania, poprawne selektory",
    html_arkusz_css(s, "styl4.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------


def _h3_pierwsza_litera_zielona():
    reguly, _, blad = sprawdzarka._parsuj_css("styl4.css")
    if blad:
        return False, blad
    for sel, dekl in reguly.items():
        if sel.lower() in ("h3::first-letter", "h3:first-letter"):
            kolor_str = dekl.get("color")
            if not kolor_str:
                continue
            rgb = sprawdzarka._parsuj_kolor(kolor_str)
            if rgb is not None and len(rgb) >= 3:
                r, g, b = rgb[0], rgb[1], rgb[2]
                if g > r and g > b:
                    return True, ""
    return False, "w styl4.css w selektorze 'h3::first-letter' brak zielonego koloru czcionki"


kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Tahoma",
    ktorykolwiek(
        css("styl4.css", ["*", "body", "html"], "font-family", "Tahoma"),
        css_dla("styl4.css", b_kontener, "font-family", "Tahoma"),
    ),
)

kryterium(
    "R.4.2",
    "Kolory tła: baner i stopka rgb(107, 142, 35), dane rgb(255, 218, 185), lewy/środkowy/prawy rgb(255, 239, 213)",
    wszystkie(
        css_dla("styl4.css", b_baner, "background-color", "rgb(107, 142, 35)"),
        css_dla("styl4.css", b_stopka, "background-color", "rgb(107, 142, 35)"),
        css_dla("styl4.css", b_dane, "background-color", "rgb(255, 218, 185)"),
        css_dla("styl4.css", b_lewy, "background-color", "rgb(255, 239, 213)"),
        css_dla("styl4.css", b_srodkowy, "background-color", "rgb(255, 239, 213)"),
        css_dla("styl4.css", b_prawy, "background-color", "rgb(255, 239, 213)"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera i stopki",
    wszystkie(
        css_dla("styl4.css", b_baner, "color", "white"),
        css_dla("styl4.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość bloków lewego, środkowego i prawego: 550px",
    wszystkie(
        css_dla("styl4.css", b_lewy, "height", "550px"),
        css_dla("styl4.css", b_srodkowy, "height", "550px"),
        css_dla("styl4.css", b_prawy, "height", "550px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość bloków: lewy i prawy 27%, środkowy 46%",
    wszystkie(
        css_dla("styl4.css", b_lewy, "width", "27%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_prawy, "width", "27%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_srodkowy, "width", "46%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla banera, stopki oraz znacznika h3",
    wszystkie(
        css_dla("styl4.css", b_baner, "text-align", "center"),
        css_dla("styl4.css", b_stopka, "text-align", "center"),
        ktorykolwiek(
            css("styl4.css", "h3", "text-align", "center"),
            css_dla("styl4.css", s, "text-align", "center", selektor_html="h3", wszystkie=True),
        ),
    ),
)

kryterium(
    "R.4.7",
    "Marginesy wewnętrzne (padding) 3px dla banera, stopki oraz bloku z danymi",
    wszystkie(
        css_dla("styl4.css", b_baner, "padding", "3px"),
        css_dla("styl4.css", b_stopka, "padding", "3px"),
        css_dla("styl4.css", b_dane, "padding", "3px"),
    ),
)

kryterium(
    "R.4.8",
    "Styl pierwszej litery znacznika h3 (first-letter): zielony kolor czcionki (dowolny odcień)",
    _h3_pierwsza_litera_zielona(),
)

kryterium(
    "R.4.9",
    "Styl obrazu: wysokość 90px, marginesy wewnętrzne (padding) 7px",
    wszystkie(
        ktorykolwiek(
            css("styl4.css", "img", "height", "90px"),
            css_dla("styl4.css", b_srodkowy, "height", "90px", selektor_html="img", wszystkie=True),
        ),
        ktorykolwiek(
            css("styl4.css", "img", "padding", "7px"),
            css_dla("styl4.css", b_srodkowy, "padding", "7px", selektor_html="img", wszystkie=True),
        ),
    ),
)

kryterium(
    "R.4.10",
    "Styl obrazu z pseudoklasą hover: kolor tła rgb(255, 218, 185)",
    ktorykolwiek(
        css("styl4.css", "img:hover", "background-color", "rgb(255, 218, 185)"),
        css_dla("styl4.css", b_srodkowy, "background-color", "rgb(255, 218, 185)", selektor_html="img", pseudoklasa="hover", wszystkie=True),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------


def _archiwum_wycieczek_z_bazy():
    if b_dane.tag is None:
        return False, "brak bloku z danymi"
    oczekiwane = [
        "5. Francja, Paryz, cena: 1350",
        "7. Hiszpania, Barcelona, cena: 1500",
        "8. Hiszpania, Barcelona, cena: 1500",
    ]
    html_bloku = str(b_dane.tag)
    segmenty = re.split(r"<br\s*/?>|</(?:p|div|li|tr|h\d)>", html_bloku, flags=re.I)
    linie = [normalizuj_tekst(re.sub(r"<[^>]+>", " ", seg)) for seg in segmenty]
    linie = [ln for ln in linie if ln]
    dopasowane_indeksy = []
    for ocz in oczekiwane:
        ocz_n = normalizuj_tekst(ocz)
        idx = next((i for i, ln in enumerate(linie) if ocz_n in ln), None)
        if idx is None:
            return False, f"w bloku z danymi brak linii {ocz!r}"
        dopasowane_indeksy.append(idx)
    if len(set(dopasowane_indeksy)) != len(oczekiwane):
        return False, "wiersze wycieczek nie są wyświetlane w osobnych liniach"
    return True, ""


def _galeria_z_bazy():
    if b_srodkowy.tag is None:
        return False, "brak bloku środkowego"
    imgs = b_srodkowy.tag.find_all("img")
    oczekiwane = [
        ("2.jpg", "Wenecja"),
        ("4.jpg", "Warszawa"),
        ("6.jpg", "Paryz"),
        ("7.jpg", "Nowy Jork"),
        ("9.jpg", "Moskwa"),
        ("1.jpg", "Londyn"),
        ("5.jpg", "Budapeszt"),
        ("3.jpg", "Berlin"),
        ("8.jpg", "Barcelona"),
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


kryterium(
    "R.5.1",
    "Skrypt PHP działa bez błędów, łączy się z bazą danych i wybiera bazę egzamin4",
    wszystkie(
        php_ok(s),
        php_polaczenie("biuro.php", "egzamin4"),
    ),
)

kryterium(
    "R.5.2",
    "Po wykonaniu operacji na bazie zastosowano funkcję zamknięcia bazy",
    php_zamkniecie("biuro.php"),
)

kryterium(
    "R.5.3",
    "Skrypt 1 wysyła do bazy danych zapytanie 1",
    kod_php("biuro.php", r"SELECT.+id.+cel.+cena.+FROM\s+`?wycieczki`?.+dostepna\s*=\s*(?:0|false)"),
)

kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla 3 wiersze w osobnych liniach wg wzoru '<id>. <cel>, cena: <cena>'",
    _archiwum_wycieczek_z_bazy(),
)

kryterium(
    "R.5.5",
    "Skrypt 2 wysyła do bazy danych zapytanie 2",
    kod_php("biuro.php", r"SELECT.+nazwaPliku.+podpis.+FROM\s+`?zdjecia`?.+ORDER\s+BY\s+podpis\s+DESC"),
)

kryterium(
    "R.5.6",
    "Skrypt 2 wyświetla 9 obrazów (nazwaPliku jako src, podpis jako alt) wg zapytania 2",
    _galeria_z_bazy(),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
