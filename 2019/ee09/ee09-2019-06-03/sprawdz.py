import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2019-06-03", baza="wedkarstwo", import_sql="baza.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza.sql do bazy wedkarstwo udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: INSERT do zawody_wedkarskie (Karty_wedkarskie_id=2, Lowisko_id=4, 2018-09-28, Tomasz Kowal, auto id)",
    wszystkie(
        zapytanie(1, sql_zawiera=[r"INSERT\s+INTO\s+`?zawody_wedkarskie`?"]),
        sql_sprawdz(
            "SELECT id, Karty_wedkarskie_id, Lowisko_id, DATE_FORMAT(data_zawodow, '%Y-%m-%d'), sedzia "
            "FROM zawody_wedkarskie "
            "WHERE Karty_wedkarskie_id = 2 AND Lowisko_id = 4 AND data_zawodow = '2018-09-28' AND sedzia = 'Tomasz Kowal'",
            wierszy=1,
            zawiera_wiersz=(5, 2, 4, "2018-09-28", "Tomasz Kowal"),
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: data_zawodow z zawody_wedkarskie dla sędziego Jan Kowalewski (3 rekordy)",
    zapytanie(
        2,
        wierszy=3,
        kolumn=1,
        nazwy_kolumn=["data_zawodow"],
        wszystkie_wiersze=[
            ("2018-04-12",),
            ("2018-05-01",),
            ("2018-06-01",),
        ],
        kolejnosc=False,
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: imie i nazwisko z karty_wedkarskie dla zwycięzcy zawodów id = 3 (relacja, Jan Kowalski)",
    wszystkie(
        zapytanie(
            3,
            wierszy=1,
            kolumn=2,
            nazwy_kolumn=["imie", "nazwisko"],
            wszystkie_wiersze=[("Jan", "Kowalski")],
            sql_zawiera=r"\b(?:JOIN|,)\s*`?zawody_wedkarskie`?\b|\b(?:JOIN|,)\s*`?karty_wedkarskie`?\b",
        ),
        # w danych z arkusza ten sam wędkarz wygrał zawody 1, 2 i 3
        zapytanie_jak_wzor(
            3,
            "SELECT imie, nazwisko FROM karty_wedkarskie "
            "JOIN zawody_wedkarskie ON karty_wedkarskie.id = zawody_wedkarskie.Karty_wedkarskie_id "
            "WHERE zawody_wedkarskie.id = 3",
            przed="UPDATE zawody_wedkarskie SET Karty_wedkarskie_id = 2 WHERE id = 3",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: UPDATE karty_wedkarskie SET punkty = 10 WHERE id = 2",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"UPDATE\s+`?karty_wedkarskie`?\s+SET\s+`?punkty`?\s*=\s*['\"]?10['\"]?"]),
        sql_sprawdz("SELECT punkty FROM karty_wedkarskie WHERE id = 2", wartosc=10),
        # punkty pozostałych wędkarzy bez zmian
        zapytanie_jak_wzor(4, "UPDATE karty_wedkarskie SET punkty = 10 WHERE id = 2"),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = "zawody.html"
b_lewy = blok(s, zawiera_selektor="img[src='zawody.jpg']")
b_srodkowy = blok(s, zawiera_tekst="Zawody Wędkarskie")
b_prawy = blok(s, zawiera_tekst="Pobierz plik")
b_glowny = blok(s, zawiera_tekst="Dodaj nowe zawody wędkarskie")
b_stopka = blok(s, zawiera_tekst="Stronę przygotował")
b_kontener = rodzic(b_lewy, "kontener całej strony")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


def _przycisk_typ(el_ref, typ_ocz, tekst_ocz):
    if el_ref.tag is None:
        return False, f"brak bloku ({el_ref.opis})"
    for el in el_ref.tag.select("form button, form input"):
        if el.name == "input":
            t = (el.get("type") or "text").strip().lower()
            etyk = el.get("value") or ""
        else:
            t = (el.get("type") or "submit").strip().lower()
            etyk = el.get_text(" ", strip=True)
        if (typ_ocz is None or t == typ_ocz) and normalizuj_tekst(etyk) == normalizuj_tekst(tekst_ocz):
            return True, ""
    opis_t = f" typu {typ_ocz}" if typ_ocz else ""
    return False, f"brak przycisku '{tekst_ocz}'{opis_t}"


kryterium(
    "R.2.1",
    "Plik zawody.jpg przeskalowany z zachowaniem proporcji: wysokość 200 px, szerokość 201 px (±5 px)",
    wszystkie(
        obraz("zawody.jpg", wysokosc=200, tolerancja=0),
        obraz("zawody.jpg", szerokosc=201, tolerancja=5),
    ),
)

kryterium(
    "R.2.2",
    "Plik zawody.html oraz zastosowany standard kodowania polskich znaków",
    wszystkie(plik_istnieje(s), html5(s, wymagaj_lang=False)),
)

kryterium("R.2.3", "Tytuł strony: Wędkowanie - moje hobby", html_tytul(s, "Wędkowanie - moje hobby"))

kryterium(
    "R.2.4",
    "Podział strony na bloki (znaczniki sekcji): lewy, środkowy, prawy, główny, stopka",
    wszystkie(
        _rozne_bloki(b_lewy, b_srodkowy, b_prawy, b_glowny, b_stopka),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=5),
    ),
)

kryterium(
    "R.2.5",
    "h1 'Zawody Wędkarskie' (środkowy), h2 'Dodaj nowe zawody wędkarskie' i 'Łowiska' (główny), paragraf z PESEL (stopka)",
    wszystkie(
        html_tekst(b_srodkowy, "h1", "Zawody Wędkarskie"),
        html_tekst(b_glowny, "h2", "Dodaj nowe zawody wędkarskie"),
        html_tekst(b_glowny, "h2", "Łowiska"),
        html_podpis(b_stopka, "p", "Stronę przygotował:"),
    ),
)

kryterium(
    "R.2.6",
    "W bloku głównym lista numerowana <ol>, <li> z czterema elementami",
    wszystkie(
        html_element(b_glowny, "ol", min_ile=1),
        html_element(b_glowny, "ol li", dokladnie=4),
        html_tekst(
            b_glowny,
            "ol li",
            ["Zalew Węgrowski", "Zbiornik Bukówka", "Jeziorko Bartbetowskie", "Warta-Obrzycko"],
        ),
    ),
)

kryterium(
    "R.2.7",
    "W bloku lewym obraz zawody.jpg z tekstem alternatywnym 'zawody wędkarskie'",
    wszystkie(
        html_atrybut(b_lewy, "img", "src", "zawody.jpg"),
        html_atrybut(b_lewy, "img[src='zawody.jpg']", "alt", "zawody wędkarskie"),
    ),
)

kryterium(
    "R.2.8",
    "W bloku głównym formularz z trzema polami edycyjnymi oraz przyciskami 'WYCZYŚĆ' i 'DODAJ'",
    wszystkie(
        html_element(b_glowny, "form"),
        html_element(b_glowny, "form input:not([type='submit']):not([type='reset']):not([type='button'])", dokladnie=3),
        _przycisk_typ(b_glowny, None, "WYCZYŚĆ"),
        _przycisk_typ(b_glowny, None, "DODAJ"),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu strony w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'Pobierz plik' do pliku kwerendy.txt",
    html_link(s, href="kwerendy.txt", tekst="Pobierz plik", wzgledna=True),
)

kryterium(
    "R.3.3",
    "Pierwsze pole typu number, 'WYCZYŚĆ' typu reset, 'DODAJ' typu submit",
    wszystkie(
        (
            b_glowny.tag is not None
            and (
                (pola := b_glowny.tag.select("form input:not([type='submit']):not([type='reset']):not([type='button'])"))
                and (pola[0].get("type") or "").strip().lower() == "number"
            ),
            "pierwsze pole formularza nie jest typu number",
        ),
        _przycisk_typ(b_glowny, "reset", "WYCZYŚĆ"),
        _przycisk_typ(b_glowny, "submit", "DODAJ"),
    ),
)

kryterium(
    "R.3.4",
    "Formularz wysyła dane metodą POST do pliku zgloszenie.php",
    wszystkie(
        html_formularz(b_glowny, metoda="post"),
        html_atrybut(b_glowny, "form", "action", "zgloszenie.php"),
    ),
)

kryterium(
    "R.3.5",
    "Połączenie z zewnętrznym arkuszem styl5.css jako jedynym źródłem formatowania",
    html_arkusz_css(s, "styl5.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Tahoma",
    ktorykolwiek(
        css("styl5.css", ["*", "body", "html"], "font-family", "Tahoma"),
        css_dla("styl5.css", b_kontener, "font-family", "Tahoma"),
    ),
)

kryterium(
    "R.4.2",
    "Tło RosyBrown dla trzech bloków górnych i stopki oraz Wheat dla bloku głównego",
    wszystkie(
        css_dla("styl5.css", b_lewy, "background-color", "RosyBrown"),
        css_dla("styl5.css", b_srodkowy, "background-color", "RosyBrown"),
        css_dla("styl5.css", b_prawy, "background-color", "RosyBrown"),
        css_dla("styl5.css", b_stopka, "background-color", "RosyBrown"),
        css_dla("styl5.css", b_glowny, "background-color", "Wheat"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla trzech bloków górnych i stopki",
    wszystkie(
        css_dla("styl5.css", b_lewy, "color", "white"),
        css_dla("styl5.css", b_srodkowy, "color", "white"),
        css_dla("styl5.css", b_prawy, "color", "white"),
        css_dla("styl5.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość trzech górnych bloków na 200px",
    wszystkie(
        css_dla("styl5.css", b_lewy, "height", "200px"),
        css_dla("styl5.css", b_srodkowy, "height", "200px"),
        css_dla("styl5.css", b_prawy, "height", "200px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość bloku lewego i prawego na 30% oraz bloku środkowego na 40%",
    wszystkie(
        css_dla("styl5.css", b_lewy, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_prawy, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_srodkowy, "width", "40%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla bloku środkowego i stopki",
    wszystkie(
        css_dla("styl5.css", b_srodkowy, "text-align", "center"),
        css_dla("styl5.css", b_stopka, "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Padding dla bloku głównego na 50px i stopki na 5px",
    wszystkie(
        css_dla("styl5.css", b_glowny, "padding", "50px"),
        css_dla("styl5.css", b_stopka, "padding", "5px"),
    ),
)

kryterium(
    "R.4.8",
    "Odnośnik: border 2px solid DarkRed, background Salmon, color DarkRed, padding 20px, line-height 200px",
    wszystkie(
        css_dla("styl5.css", s, "border", "2px solid DarkRed", selektor_html="a"),
        css_dla("styl5.css", s, "background-color", "Salmon", selektor_html="a"),
        css_dla("styl5.css", s, "color", "DarkRed", selektor_html="a"),
        css_dla("styl5.css", s, "padding", "20px", selektor_html="a"),
        css_dla("styl5.css", s, "line-height", "200px", selektor_html="a"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

s_zgl = wyslij_formularz("zawody.html", ["3", "2019-10-15", "Anna Testowa"])

kryterium(
    "R.5.1",
    "Skrypt PHP zgloszenie.php działa bez błędów i łączy się z bazą wedkarstwo",
    wszystkie(
        php_ok(s_zgl),
        php_polaczenie("zgloszenie.php", "wedkarstwo"),
    ),
)

kryterium("R.5.2", "Zamknięcie połączenia z bazą danych", php_zamkniecie("zgloszenie.php"))

kryterium(
    "R.5.3",
    "Skrypt pobiera dane z formularza ($_POST)",
    kod_php("zgloszenie.php", r"\$_POST\s*\["),
)

kryterium(
    "R.5.4",
    "Skrypt dodaje rekord do zawody_wedkarskie (Karty_wedkarskie_id=0, pozostałe pola z formularza)",
    wszystkie(
        kod_php("zgloszenie.php", r"INSERT\s+INTO\s+`?zawody_wedkarskie`?"),
        sql_sprawdz(
            "SELECT Karty_wedkarskie_id, Lowisko_id, DATE_FORMAT(data_zawodow, '%Y-%m-%d'), sedzia "
            "FROM zawody_wedkarskie "
            "WHERE Karty_wedkarskie_id = 0 AND Lowisko_id = 3 AND data_zawodow = '2019-10-15' AND sedzia = 'Anna Testowa'",
            wierszy=1,
        ),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
