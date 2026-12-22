"""Sprawdzarka e14-2019-01-01."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-01-01", baza="dane", import_sql="dane.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel do bazy dane udokumentowany zrzutem import.png (cały ekran z paskiem zadań)")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z zapytaniami SQL (4 zapytania)",
    kwerendy_istnieja(4),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: wstawienie do tabeli filmy rekordu: 'Suburbicon', 2017, gatunek komedia (5), ocena 5",
    wszystkie(
        zapytanie(1, sql_zawiera=[r"INSERT\s+INTO\s+`?filmy`?", r"Suburbicon"]),
        sql_sprawdz(
            "SELECT gatunki_id, tytul, rok, ocena FROM filmy WHERE tytul = 'Suburbicon'",
            wierszy=1,
            zawiera_wiersz=(5, "Suburbicon", 2017, 5),
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: tytul i nazwa (relacja filmy-gatunki) dla ocena = 6 (Milczenie, W starym, dobrym stylu)",
    wszystkie(
        zapytanie(
            2,
            wierszy=2,
            kolumn=2,
            nazwy_kolumn=["tytul", "nazwa"],
            zawiera_wiersz=[("Milczenie", "dramat"), ("W starym, dobrym stylu", "komedia")],
        ),
        # w danych z arkusza 6 to najwyższa ocena
        zapytanie_jak_wzor(
            2,
            "SELECT tytul, nazwa FROM filmy JOIN gatunki ON filmy.gatunki_id = gatunki.id WHERE ocena = 6",
            przed="INSERT INTO filmy (id, gatunki_id, rezyserzy_id, tytul, rok, ocena) VALUES "
            "(20, 1, 2, 'Test A', 2016, 7), (21, 4, 1, 'Test B', 2015, 6), (22, 5, 6, 'Test C', 2017, 16)",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: tytul i rok dla dramatów (gatunki_id = 3) o ocenie 5 (Sully, 2016)",
    wszystkie(
        zapytanie(
            3,
            wierszy=1,
            kolumn=2,
            nazwy_kolumn=["tytul", "rok"],
            zawiera_wiersz=[("Sully", 2016)],
        ),
        # w danych z arkusza są tylko dwa dramaty, z ocenami 5 i 6
        zapytanie_jak_wzor(
            3,
            "SELECT tytul, rok FROM filmy WHERE gatunki_id = 3 AND ocena = 5",
            przed="INSERT INTO filmy (id, gatunki_id, rezyserzy_id, tytul, rok, ocena) VALUES "
            "(20, 3, 1, 'Test A', 2016, 4), (21, 3, 2, 'Test B', 2015, 5), (22, 2, 3, 'Test C', 2016, 5)",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: utworzenie tabeli aktorzy (id numeryczne NOT NULL, imie tekst, nazwisko tekst)",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"CREATE\s+TABLE\s+`?aktorzy`?", r"\bid\b.+NOT\s+NULL"]),
        sql_tabela_istnieje("aktorzy", kolumny={"id": "int", "imie": "tekst", "nazwisko": "tekst"}),
        sql_sprawdz(
            "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() "
            "AND TABLE_NAME = 'aktorzy' AND COLUMN_NAME = 'id' AND IS_NULLABLE = 'NO'",
            wierszy=1,
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

b_lewy = blok("index.html", zawiera_selektor="ol")
b_p1 = blok("index.html", zawiera_selektor="h1")
b_p2 = blok("index.html", zawiera_selektor="form")
b_p3 = blok("index.html", zawiera_selektor="img[src='kadr.jpg']")
b_stopka = blok("index.html", zawiera_tekst="Autor strony")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 5 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Witryna w pliku index.html z kodowaniem polskich znaków",
    wszystkie(
        plik_istnieje("index.html"),
        html5("index.html", wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False),
    ),
)

kryterium("R.2.2", "Tytuł strony: 'Filmy'", html_tytul("index.html", "Filmy"))

_ok_b, _pow_b = _rozne_bloki(b_lewy, b_p1, b_p2, b_p3, b_stopka)
if _ok_b:
    recznie("R.2.3", "Podział na bloki: panel lewy, trzy panele po prawej jeden pod drugim, stopka pod wszystkimi (znaczniki sekcji)")
else:
    kryterium("R.2.3", "Podział na bloki: panel lewy, trzy panele po prawej jeden pod drugim, stopka pod wszystkimi (znaczniki sekcji)", (False, _pow_b))

kryterium(
    "R.2.4",
    "Panel lewy: h3 'Dostępne gatunki filmu'; prawy pierwszy: h1 'FILMOTEKA'; paragraf (odnośnik w lewym lub tekst w stopce)",
    wszystkie(
        html_tekst(b_lewy, "h3", "Dostępne gatunki filmu"),
        html_tekst(b_p1, "h1", "FILMOTEKA"),
        ktorykolwiek(html_element(b_lewy, "p a", min_ile=1), html_element(b_stopka, "p", min_ile=1)),
    ),
)

kryterium(
    "R.2.5",
    "Panel lewy: lista numerowana ol/li: Sci-Fi, animacja, dramat, horror, komedia",
    wszystkie(
        html_element(b_lewy, "ol li", dokladnie=5),
        html_tekst(b_lewy, "ol li", ["Sci-Fi", "animacja", "dramat", "horror", "komedia"]),
    ),
)


def _przyciski_form():
    if b_p2.tag is None:
        return False, "nie znaleziono drugiego panelu prawego"
    pola = [el for el in b_p2.tag.select("input, select, textarea") if (el.get("type") or "text").lower() not in ("submit", "button", "reset", "image")]
    if len(pola) != 4:
        return False, f"formularz ma {len(pola)} pól do wprowadzania danych, oczekiwano 4"
    etykiety = []
    for el in b_p2.tag.select("button, input[type='submit'], input[type='reset'], input[type='button']"):
        etykiety.append(normalizuj_tekst(el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)))
    for ocz in ("czysc", "dodaj"):
        if ocz not in etykiety:
            return False, f"brak przycisku '{ocz.upper()}' (są: {etykiety})"
    return True, ""


kryterium(
    "R.2.6",
    "Panel prawy drugi: formularz z czterema polami i dwoma przyciskami: CZYŚĆ i DODAJ",
    wszystkie(html_element(b_p2, "form", dokladnie=1), _przyciski_form()),
)

kryterium(
    "R.2.7",
    "Panel prawy trzeci: obraz kadr.jpg z alt 'zdjęcia filmowe'",
    wszystkie(
        html_atrybut(b_p3, "img", "src", "kadr.jpg"),
        html_atrybut(b_p3, "img[src='kadr.jpg']", "alt", "zdjęcia filmowe"),
    ),
)

recznie("R.2.8", "Obraz kadr.jpg skadrowany do obszaru pomiędzy dwiema czarnymi liniami (linie niewidoczne)")

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Formularz wysyła dane metodą POST do dodaj.php",
    wszystkie(
        html_formularz(b_p2, metoda="post"),
        html_atrybut(b_p2, "form", "action", "dodaj.php"),
        plik_istnieje("dodaj.php"),
    ),
)


def _przycisk(napis, selektor):
    """Czy przycisk z podanym napisem pasuje do selektora (ma właściwy typ)?"""
    if b_p2.tag is None:
        return False, "nie znaleziono drugiego panelu prawego"
    for el in b_p2.tag.select(selektor):
        tekst = el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(tekst) == normalizuj_tekst(napis):
            return True, ""
    return False, f"przycisk {napis} nie ma właściwego typu"


kryterium(
    "R.3.3",
    "Przycisk CZYŚĆ (reset) czyści formularz, przycisk DODAJ jest typu submit",
    wszystkie(
        ktorykolwiek(
            _przycisk("CZYŚĆ", "input[type='reset'], button[type='reset']"),
            _przycisk("CZYŚĆ", "input[type='button'][onclick], button[type='button'][onclick]"),
        ),
        _przycisk("DODAJ", "input[type='submit'], button[type='submit'], button:not([type])"),
    ),
)

kryterium(
    "R.3.4",
    "Przynajmniej jedno pole wprowadzania danych jest typu number",
    html_element(b_p2, "input[type='number']", min_ile=1),
)

kryterium(
    "R.3.5",
    "Odnośniki: 'Pobierz obraz' -> kadr.jpg oraz 'Sprawdź repertuar kin' -> repertuar-kin.pl",
    wszystkie(
        html_link(b_lewy, href="kadr.jpg", tekst="Pobierz obraz", wzgledna=True),
        html_link_zewnetrzny(b_lewy, "repertuar-kin.pl", "Sprawdź repertuar kin"),
        plik_istnieje("kadr.jpg"),
    ),
)

kryterium(
    "R.3.6",
    "Strona repertuar-kin.pl otwierana w osobnym oknie/zakładce (target=_blank)",
    html_atrybut(b_lewy, "a[href*='repertuar-kin.pl']", "target", "_blank"),
)

kryterium(
    "R.3.7",
    "Połączenie z arkuszem styl1.css, formatowanie jedynie z CSS",
    html_arkusz_css("index.html", "styl1.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium("R.4.1", "Domyślny (*) krój czcionki Helvetica", css("styl1.css", "*", "font-family", "Helvetica"))

kryterium(
    "R.4.2",
    "Tło: lewy Navy; prawy pierwszy i trzeci RoyalBlue; prawy drugi i stopka SteelBlue",
    wszystkie(
        css_dla("styl1.css", b_lewy, "background-color", "navy"),
        css_dla("styl1.css", b_p1, "background-color", "royalblue"),
        css_dla("styl1.css", b_p3, "background-color", "royalblue"),
        css_dla("styl1.css", b_p2, "background-color", "steelblue"),
        css_dla("styl1.css", b_stopka, "background-color", "steelblue"),
    ),
)

kryterium("R.4.3", "Biały kolor czcionki dla panelu lewego", css_dla("styl1.css", b_lewy, "color", "white"))

kryterium(
    "R.4.4",
    "Wysokość: lewy 700px, prawe: 100px, 300px, 300px",
    wszystkie(
        css_dla("styl1.css", b_lewy, "height", "700px"),
        css_dla("styl1.css", b_p1, "height", "100px"),
        css_dla("styl1.css", b_p2, "height", "300px"),
        css_dla("styl1.css", b_p3, "height", "300px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: lewy 25%, prawe 75%",
    wszystkie(
        css_dla("styl1.css", b_lewy, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl1.css", b_p1, "width", "75%", akceptuj_flex_grid=True),
        css_dla("styl1.css", b_p2, "width", "75%", akceptuj_flex_grid=True),
        css_dla("styl1.css", b_p3, "width", "75%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka: prawy pierwszy, prawy trzeci i stopka",
    wszystkie(
        css_dla("styl1.css", b_p1, "text-align", "center"),
        css_dla("styl1.css", b_p3, "text-align", "center"),
        css_dla("styl1.css", b_stopka, "text-align", "center"),
    ),
)

kryterium("R.4.7", "Margines wewnętrzny 20px dla stopki", css_dla("styl1.css", b_stopka, "padding", "20px"))

kryterium(
    "R.4.8",
    "Nagłówek h1: odległość między literami 5px",
    css_dla("styl1.css", b_p1, "letter-spacing", "5px", selektor_html="h1"),
)

kryterium(
    "R.4.9",
    "Formularz: marginesy zewnętrzne 30px, wysokość linii 3",
    wszystkie(
        css_dla("styl1.css", b_p2, "margin", "30px", selektor_html="form"),
        css_dla("styl1.css", b_p2, "line-height", ("3", "300%", "3em"), selektor_html="form"),
    ),
)

kryterium(
    "R.4.10",
    "Najechanie na formularz zmienia tło na DeepSkyBlue (:hover lub skrypt)",
    ktorykolwiek(
        css_dla("styl1.css", b_p2, "background-color", "deepskyblue", selektor_html="form", pseudoklasa="hover"),
        css_dla("styl1.css", b_p2, "background-color", "deepskyblue", pseudoklasa="hover"),
        wszystkie(
            html_zdarzenie(b_p2, "form", "onmouseover"),
            js_zawiera("index.html", r"deepskyblue", regex=True, bez_wielkosci=True),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą (dodaj.php)
# ---------------------------------------------------------------------------

# Kolumna filmy.rezyserzy_id jest NOT NULL bez wartości domyślnej, a INSERT z arkusza jej nie podaje.
# Na egzaminie (XAMPP, tryb niestrict) wstawia się 0; tu serwer jest w trybie strict, więc odtwarzamy to domyślną wartością.
wykonaj_sql("ALTER TABLE filmy ALTER rezyserzy_id SET DEFAULT 0")

s_post = wyslij_formularz("index.html", ["Film Testowy", "3", "2018", "4"])

kryterium(
    "R.5.1",
    "Skrypt PHP w pliku dodaj.php działa bez błędów PHP",
    wszystkie(plik_istnieje("dodaj.php"), php_ok(s_post), kod_php("dodaj.php", r";")),
)

kryterium(
    "R.5.2",
    "Połączenie z serwerem bazy danych i wybór bazy dane",
    php_polaczenie("dodaj.php", "dane"),
)

kryterium("R.5.3", "Zamknięcie połączenia z bazą po wykonaniu operacji", php_zamkniecie("dodaj.php"))

kryterium("R.5.4", "Skrypt pobiera dane z formularza za pomocą $_POST", kod_php("dodaj.php", r"\$_POST\s*\["))

kryterium(
    "R.5.5",
    "Skrypt wstawia do tabeli filmy rekord zgodnie z formularzem",
    sql_sprawdz(
        "SELECT gatunki_id, tytul, rok, ocena FROM filmy WHERE tytul = 'Film Testowy'",
        zawiera_wiersz=(3, "Film Testowy", 2018, 4),
    ),
)

kryterium(
    "R.5.6",
    "Skrypt wypisuje tekst 'Film <tytul> został dodany do bazy'",
    html_tekst(s_post, None, "Film Film Testowy został dodany do bazy"),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
