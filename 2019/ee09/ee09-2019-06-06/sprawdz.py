import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2019-06-06", baza="ratownictwo", import_sql="baza3.sql", uzytkownicy=["anna"], bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza3.sql do bazy ratownictwo udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: dodanie pilnego rekordu (1, 4, 'Warszawa, Staszica 34/5', 1, aktualny czas) do tabeli zgloszenia",
    wszystkie(
        zapytanie(1, sql_zawiera=[r"INSERT\s+INTO\s+`?zgloszenia`?"]),
        sql_sprawdz(
            "SELECT id, ratownicy_id, dyspozytorzy_id, adres, pilne, czas_zgloszenia "
            "FROM zgloszenia "
            "WHERE ratownicy_id = 1 AND dyspozytorzy_id = 4 "
            "AND adres = 'Warszawa, Staszica 34/5' AND pilne = 1",
            min_wierszy=1,
            warunek_wierszy=lambda w: (
                w[0][0] is not None and int(w[0][0]) >= 8 and w[0][5] is not None,
                "dodany rekord nie ma automatycznego id lub poprawnego czasu zgłoszenia",
            ),
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: adres i dyspozytorzy_id z tabeli zgloszenia dla ratownicy_id = 3 (3 rekordy)",
    zapytanie(
        2,
        wierszy=3,
        kolumn=2,
        nazwy_kolumn=["adres", "dyspozytorzy_id"],
        wszystkie_wiersze=[
            ("Warszawa, Marszalkowska 133/2", 4),
            ("Warszawa, Postepu 13/2", 4),
            ("Warszawa, Krasinskiego 34", 2),
        ],
        kolejnosc=False,
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: utworzenie użytkownika anna z hasłem Anna4!",
    wszystkie(
        zapytanie(3, sql_zawiera=[r"CREATE\s+USER", r"anna", r"Anna4!"]),
        sql_uzytkownik("anna"),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: nadanie użytkownikowi anna jedynie praw SELECT, INSERT, UPDATE dla tabeli zgloszenia",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"GRANT", r"zgloszenia", r"anna"]),
        ktorykolwiek(
            sql_uprawnienia("anna", ["SELECT", "INSERT", "UPDATE"], tabela="zgloszenia", host="localhost", tylko_te=True),
            sql_uprawnienia("anna", ["SELECT", "INSERT", "UPDATE"], tabela="zgloszenia", host="%", tylko_te=True),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = "pogotowie.html"

b_b1 = blok(s, zawiera_selektor="img[src='obraz.jpg']")
b_b2 = blok(s, zawiera_tekst="Pogotowie Ratunkowe")
b_b3 = blok(s, zawiera_tekst="Kontakt:")
b_glowny = blok(s, zawiera_selektor="form")
b_s1 = blok(s, zawiera_tekst="Numery alarmowe")
b_s2 = blok(s, zawiera_tekst="Pobierz kwerendy")
b_s3 = blok(s, zawiera_tekst="Autor")
b_kontener = rodzic(b_b1, "kontener całej strony")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


def _przycisk_etykieta(blok_ref, etykieta, wymagany_typ=None):
    if blok_ref.tag is None:
        return False, "brak bloku z formularzem"
    for el in blok_ref.tag.select("form button, form input"):
        if el.name == "input":
            typ = (el.get("type") or "text").strip().lower()
            if typ not in ("submit", "reset", "button"):
                continue
            tekst = el.get("value") or ""
        else:
            typ = (el.get("type") or "submit").strip().lower()
            tekst = el.get_text(" ", strip=True)
        if wymagany_typ and typ != wymagany_typ:
            continue
        if normalizuj_tekst(tekst) == normalizuj_tekst(etykieta):
            return True, ""
    dod = f" typu {wymagany_typ}" if wymagany_typ else ""
    return False, f"brak przycisku{dod} o etykiecie {etykieta!r}"


kryterium(
    "R.2.1",
    "Plik obraz.jpg przeskalowany z zachowaniem proporcji: wysokość 150 px, szerokość 260 px (±5 px)",
    wszystkie(
        obraz("obraz.jpg", wysokosc=150, tolerancja=0),
        obraz("obraz.jpg", szerokosc=260, tolerancja=5),
    ),
)

kryterium(
    "R.2.2",
    "Plik pogotowie.html z właściwym standardem kodowania polskich znaków",
    wszystkie(plik_istnieje(s), html5(s, wymagaj_lang=False)),
)

kryterium("R.2.3", "Tytuł strony: Pogotowie Ratunkowe", html_tytul(s, "Pogotowie Ratunkowe"))

kryterium(
    "R.2.4",
    "Podział strony na bloki (znaczniki sekcji): 3 bloki banera, blok główny, 3 bloki stopki",
    wszystkie(
        _rozne_bloki(b_b1, b_b2, b_b3, b_glowny, b_s1, b_s2, b_s3),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=7),
    ),
)

kryterium(
    "R.2.5",
    "h1 'Pogotowie Ratunkowe' (2. baner), h2 'Dodaj nowe zgłoszenie' (główny), h4 'Numery alarmowe' (1. stopka) oraz paragraf",
    wszystkie(
        html_tekst(b_b2, "h1", "Pogotowie Ratunkowe"),
        html_tekst(b_glowny, "h2", "Dodaj nowe zgłoszenie"),
        html_tekst(b_s1, "h4", "Numery alarmowe"),
        html_element(s, "p", min_ile=1),
    ),
)

kryterium(
    "R.2.6",
    "W pierwszym bloku stopki lista punktowana <ul>, <li> z dwoma elementami (999, 112)",
    wszystkie(
        html_element(b_s1, "ul", min_ile=1),
        html_element(b_s1, "ul li", dokladnie=2),
        html_tekst(b_s1, "ul li", ["999", "112"]),
    ),
)

kryterium(
    "R.2.7",
    "W pierwszym bloku banera obraz.jpg z tekstem alternatywnym 'pogotowie'",
    wszystkie(
        html_atrybut(b_b1, "img", "src", "obraz.jpg"),
        html_atrybut(b_b1, "img[src='obraz.jpg']", "alt", "pogotowie"),
    ),
)

kryterium(
    "R.2.8",
    "W bloku głównym formularz z trzema polami edycyjnymi oraz przyciskami 'WYCZYŚĆ' i 'ZGŁOŚ'",
    wszystkie(
        html_element(b_glowny, "form", min_ile=1),
        html_element(b_glowny, "form input:not([type='submit']):not([type='button']):not([type='reset'])", dokladnie=3),
        _przycisk_etykieta(b_glowny, "WYCZYŚĆ"),
        _przycisk_etykieta(b_glowny, "ZGŁOŚ"),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu strony w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'Pobierz kwerendy' otwiera/pobiera plik kwerendy.txt",
    html_link(s, href="kwerendy.txt", tekst="Pobierz kwerendy", wzgledna=True),
)

kryterium(
    "R.3.3",
    "Dwa pola typu number, pole z adresem ma size=100, 'WYCZYŚĆ' to reset, 'ZGŁOŚ' to submit",
    wszystkie(
        html_element(b_glowny, "form input[type='number']", dokladnie=2),
        html_atrybut(
            b_glowny,
            "form input:not([type='number']):not([type='reset']):not([type='submit']):not([type='button'])",
            "size",
            "100",
        ),
        _przycisk_etykieta(b_glowny, "WYCZYŚĆ", wymagany_typ="reset"),
        html_przycisk_submit(b_glowny, tekst="ZGŁOŚ"),
    ),
)

kryterium(
    "R.3.4",
    "Formularz wysyła dane metodą POST do pliku zgloszenie.php",
    wszystkie(
        html_formularz(b_glowny, metoda="post"),
        html_atrybut(b_glowny, "form", "action", ["zgloszenie.php", "./zgloszenie.php"]),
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
    "Domyślny krój czcionki dla całej strony: Georgia",
    ktorykolwiek(
        css("styl5.css", ["*", "body", "html"], "font-family", "Georgia"),
        css_dla("styl5.css", b_kontener, "font-family", "Georgia"),
    ),
)

kryterium(
    "R.4.2",
    "Kolor tła Sienna dla wszystkich bloków banera i stopki oraz Tan dla bloku głównego",
    wszystkie(
        css_dla("styl5.css", b_b1, "background-color", "Sienna"),
        css_dla("styl5.css", b_b2, "background-color", "Sienna"),
        css_dla("styl5.css", b_b3, "background-color", "Sienna"),
        css_dla("styl5.css", b_s1, "background-color", "Sienna"),
        css_dla("styl5.css", b_s2, "background-color", "Sienna"),
        css_dla("styl5.css", b_s3, "background-color", "Sienna"),
        css_dla("styl5.css", b_glowny, "background-color", "Tan"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla wszystkich bloków banera i stopki",
    wszystkie(
        css_dla("styl5.css", b_b1, "color", "white"),
        css_dla("styl5.css", b_b2, "color", "white"),
        css_dla("styl5.css", b_b3, "color", "white"),
        css_dla("styl5.css", b_s1, "color", "white"),
        css_dla("styl5.css", b_s2, "color", "white"),
        css_dla("styl5.css", b_s3, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość wszystkich bloków banera i stopki: 150px",
    wszystkie(
        css_dla("styl5.css", b_b1, "height", "150px"),
        css_dla("styl5.css", b_b2, "height", "150px"),
        css_dla("styl5.css", b_b3, "height", "150px"),
        css_dla("styl5.css", b_s1, "height", "150px"),
        css_dla("styl5.css", b_s2, "height", "150px"),
        css_dla("styl5.css", b_s3, "height", "150px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: 1. blok banera i stopki 40%, 2. blok 50%, 3. blok 10%",
    wszystkie(
        css_dla("styl5.css", b_b1, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_s1, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_b2, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_s2, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_b3, "width", "10%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_s3, "width", "10%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla 3. bloku banera i stopki",
    wszystkie(
        css_dla("styl5.css", b_b3, "text-align", "center"),
        css_dla("styl5.css", b_s3, "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Marginesy wewnętrzne (padding) 100px dla bloku głównego",
    css_dla("styl5.css", b_glowny, "padding", "100px"),
)

kryterium(
    "R.4.8",
    "Rozmiar czcionki 150% dla 2. bloku banera i stopki",
    wszystkie(
        css_dla("styl5.css", b_b2, "font-size", "150%"),
        css_dla("styl5.css", b_s2, "font-size", "150%"),
    ),
)

kryterium(
    "R.4.9",
    "Znacznik a: border 1px dashed Sienna, tło Tan, kolor Sienna, padding 40px, line-height 150px",
    wszystkie(
        css("styl5.css", "a", "border", "1px dashed Sienna"),
        css("styl5.css", "a", "background-color", "Tan"),
        css("styl5.css", "a", "color", "Sienna"),
        css("styl5.css", "a", "padding", "40px"),
        css("styl5.css", "a", "line-height", "150px"),
    ),
)

kryterium(
    "R.4.10",
    "Styl znacznika li ustawiony na circle",
    ktorykolwiek(
        css("styl5.css", "li", "list-style-type", "circle"),
        css("styl5.css", "li", "list-style", "circle"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt
# ---------------------------------------------------------------------------

s_post = wyslij_formularz("pogotowie.html", ["2", "3", "Krakow, Florianska 10"])

# PHP domyślnie używa strefy UTC, ale w php.ini lub w skrypcie może być ustawiony czas lokalny
TERAZ = [datetime.now(timezone.utc), datetime.now(), datetime.now(ZoneInfo("Europe/Warsaw"))]


def _aktualny_czas(czas):
    """Czy czas zapisany w bazie różni się od aktualnego najwyżej o 2 minuty?"""
    if not isinstance(czas, timedelta):
        return False
    roznice = [(czas.total_seconds() - (t.hour * 3600 + t.minute * 60 + t.second)) % 86400 for t in TERAZ]
    return any(min(r, 86400 - r) <= 120 for r in roznice)


kryterium(
    "R.5.1",
    "Skrypt PHP w zgloszenie.php działa bez błędów i łączy się z bazą ratownictwo",
    wszystkie(
        php_ok(s_post),
        php_polaczenie("zgloszenie.php", "ratownictwo"),
    ),
)

kryterium(
    "R.5.2",
    "Ostatnią operacją na bazie jest jej zamknięcie",
    php_zamkniecie("zgloszenie.php"),
)

kryterium(
    "R.5.3",
    "Skrypt pobiera dane z formularza",
    kod_php("zgloszenie.php", r"\$_(?:POST|REQUEST)\s*\["),
)

kryterium(
    "R.5.4",
    "Skrypt dodaje do tabeli zgloszenia rekord z formularza (pilne=0, aktualny czas z funkcji języka, auto id)",
    wszystkie(
        php_ok(s_post),
        kod_php("zgloszenie.php", r"\b(?:date|strftime|localtime|DateTime|CURTIME|CURRENT_TIME|NOW)\b"),
        sql_sprawdz(
            "SELECT id, ratownicy_id, dyspozytorzy_id, adres, pilne, czas_zgloszenia "
            "FROM zgloszenia "
            "WHERE ratownicy_id = 2 AND dyspozytorzy_id = 3 "
            "AND adres = 'Krakow, Florianska 10' AND pilne = 0",
            wierszy=1,
            warunek_wierszy=lambda w: (
                w[0][0] is not None and int(w[0][0]) >= 8 and _aktualny_czas(w[0][5]),
                f"dodany rekord z formularza nie ma automatycznego id lub aktualnego czasu (id: {w[0][0]}, czas: {w[0][5]})",
            ),
        ),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
