import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("ee09-2020-06-03", baza="egzamin5", import_sql="baza5.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza5.sql do bazy egzamin5 udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: miesiac i rok z tabeli zadania dla dataZadania = '2020-07-01' (lipiec, 2020)",
    wszystkie(
        zapytanie(
            1,
            wierszy=1,
            kolumn=2,
            nazwy_kolumn=["miesiac", "rok"],
            pierwszy_wiersz=("lipiec", 2020),
        ),
        # zadanie z datą 2020-07-01 ma inne id, miesiąc i rok
        zapytanie_jak_wzor(
            1,
            "SELECT miesiac, rok FROM zadania WHERE dataZadania = '2020-07-01'",
            przed="UPDATE zadania SET dataZadania = '2020-12-31' WHERE dataZadania = '2020-07-01'; "
            "UPDATE zadania SET dataZadania = '2020-07-01', miesiac = 'luty', rok = 1999 WHERE id = 5",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: dataZadania i wpis z tabeli zadania dla miesiac = 'lipiec' (31 rekordów)",
    wszystkie(
        zapytanie(
            2,
            wierszy=31,
            kolumn=2,
            nazwy_kolumn=["dataZadania", "wpis"],
            zawiera_wiersz=[
                ("2020-07-01", "Projekt z programowania"),
                ("2020-07-18", "Wyjazd na wakacje!"),
                ("2020-07-31", "Warszawa"),
            ],
            warunek_wierszy=lambda w: (
                all(str(r[0]).startswith("2020-07-") for r in w),
                "nie wszystkie rekordy mają daty z lipca 2020",
            ),
        ),
        # dodatkowe zadanie i usunięte zadanie z miesiąca lipiec
        zapytanie_jak_wzor(
            2,
            "SELECT dataZadania, wpis FROM zadania WHERE miesiac = 'lipiec'",
            przed="DELETE FROM zadania WHERE id = 12; "
            "INSERT INTO zadania (id, dataZadania, wpis, miesiac, rok) VALUES (900, '2020-07-12', 'Rower', 'lipiec', 2020)",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: unikalne pole miesiac z tabeli zadania dla miesięcy zaczynających się na 'l' (lipiec, listopad)",
    wszystkie(
        zapytanie(
            3,
            wierszy=2,
            kolumn=1,
            nazwy_kolumn=["miesiac"],
            wszystkie_wiersze=[("lipiec",), ("listopad",)],
            kolejnosc=False,
            sql_zawiera=[r"DISTINCT"],
        ),
        # inny miesiąc na literę l
        zapytanie_jak_wzor(
            3,
            "SELECT DISTINCT miesiac FROM zadania WHERE miesiac LIKE 'l%'",
            przed="UPDATE zadania SET miesiac = 'luty' WHERE id IN (3, 4, 70)",
        ),
    ),
)


def _tylko_zadanie_z_data():
    """Zapytanie 4 zmienia wpis zadania z datą 2020-07-13 i żadnego innego."""
    wpisy = sql_wiersze("SELECT wpis FROM zadania WHERE dataZadania = '2020-07-13'")
    if not wpisy or wpisy[0][0] is None:
        return False, "pole wpis dla daty 2020-07-13 jest puste (NULL)"
    return zapytanie_jak_wzor(
        4,
        f"UPDATE zadania SET wpis = {sprawdzarka._stan.conn.escape(wpisy[0][0])} WHERE dataZadania = '2020-07-13'",
    )


kryterium(
    "R.1.6",
    "Zapytanie 4: zmiana pola wpis na 'Wycieczka: jezioro' dla dataZadania = '2020-07-13'",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"UPDATE\s+`?zadania`?", r"SET", r"wpis", r"2020-07-13"]),
        sql_sprawdz(
            "SELECT wpis FROM zadania WHERE dataZadania = '2020-07-13'",
            wartosc="Wycieczka: jezioro",
        ),
        _tylko_zadanie_z_data(),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("kalendarz.php")

# Dane, które powinien wyświetlić skrypt z kalendarzem
ZADANIA = sql_wiersze("SELECT dataZadania, wpis FROM zadania WHERE miesiac = 'lipiec'")

# Strona, gdy zadanie z datą 2020-07-01 ma w bazie inny miesiąc i rok (czy dane są pobierane, a nie wpisane na stałe)
wykonaj_sql("UPDATE zadania SET miesiac = 'luty', rok = 1999 WHERE dataZadania = '2020-07-01'")
s_luty = pobierz_php("kalendarz.php")
wykonaj_sql("UPDATE zadania SET miesiac = 'lipiec', rok = 2020 WHERE dataZadania = '2020-07-01'")

b_b1 = blok(s, zawiera_selektor="img[src='logo1.png']")
b_b2 = blok(s, zawiera_tekst="KALENDARZ")
b_dzien = blok(s, zawiera_selektor="h5")
b_glowny = rodzic(b_dzien, "blok główny")
if b_glowny.tag is None:
    b_glowny = blok(s, selektor="main, #glowny")
b_stopka = blok(s, zawiera_tekst="Stronę wykonał")
b_kontener = rodzic(b_glowny, "kontener całej strony")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Plik logo1.png przeskalowany z zachowaniem proporcji: wysokość 150 px, szerokość 188 px (±2 px)",
    wszystkie(
        obraz("logo1.png", wysokosc=150, tolerancja=0),
        obraz("logo1.png", szerokosc=188, tolerancja=2),
    ),
)

kryterium(
    "R.2.2",
    "Plik kalendarz.php z właściwym standardem kodowania polskich znaków",
    wszystkie(plik_istnieje("kalendarz.php"), html5(s, wymagaj_lang=False)),
)

kryterium("R.2.3", "Tytuł strony: Mój kalendarz", html_tytul(s, "Mój kalendarz"))

kryterium(
    "R.2.4",
    "Podział strony na bloki (znaczniki sekcji): 2 bloki banera, blok główny, blok stopki",
    wszystkie(
        _rozne_bloki(b_b1, b_b2, b_glowny, b_stopka),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=4),
    ),
)

kryterium(
    "R.2.5",
    "W 2. bloku banera h1 'KALENDARZ' i h3 oraz przynajmniej jeden paragraf <p>",
    wszystkie(
        html_tekst(b_b2, "h1", "KALENDARZ"),
        html_element(b_b2, "h3", min_ile=1),
        html_element(s, "p", min_ile=1),
    ),
)

kryterium(
    "R.2.6",
    "W 1. bloku banera obraz logo1.png z tekstem alternatywnym 'Mój kalendarz'",
    wszystkie(
        html_atrybut(b_b1, "img", "src", "logo1.png"),
        html_atrybut(b_b1, "img[src='logo1.png']", "alt", "Mój kalendarz"),
    ),
)

kryterium("R.2.7", "W bloku stopki formularz <form>", html_element(b_stopka, "form", min_ile=1))

kryterium(
    "R.2.8",
    "W formularzu pole do wprowadzania danych oraz przycisk 'DODAJ'",
    wszystkie(
        html_element(b_stopka, "form input:not([type='submit']):not([type='button']):not([type='reset'])", min_ile=1),
        html_przycisk_submit(b_stopka, tekst="DODAJ"),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu strony w przeglądarce w pełni zgodny z Obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Zastosowano przycisk do wysyłania danych z formularza (submit)",
    html_przycisk_submit(b_stopka),
)

kryterium(
    "R.3.3",
    "Zdefiniowano dla formularza metodę POST (do tej samej strony)",
    html_formularz(b_stopka, metoda="post", ten_sam_plik=True),
)

kryterium(
    "R.3.4",
    "Połączenie z zewnętrznym arkuszem styl5.css jako jedynym źródłem formatowania, poprawne selektory",
    html_arkusz_css(s, "styl5.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Arial",
    ktorykolwiek(
        css("styl5.css", ["*", "body", "html"], "font-family", "Arial"),
        css_dla("styl5.css", b_kontener, "font-family", "Arial"),
    ),
)

kryterium(
    "R.4.2",
    "Kolor tła #483D8B dla obu bloków banera i stopki",
    wszystkie(
        css_dla("styl5.css", b_b1, "background-color", "#483D8B"),
        css_dla("styl5.css", b_b2, "background-color", "#483D8B"),
        css_dla("styl5.css", b_stopka, "background-color", "#483D8B"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla drugiego bloku banera i dla stopki",
    wszystkie(
        css_dla("styl5.css", b_b2, "color", "white"),
        css_dla("styl5.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość dla wszystkich bloków banera: 150px",
    wszystkie(
        css_dla("styl5.css", b_b1, "height", "150px"),
        css_dla("styl5.css", b_b2, "height", "150px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: 1. blok banera 30%, 2. blok banera 70%",
    wszystkie(
        css_dla("styl5.css", b_b1, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_b2, "width", "70%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla znacznika h5",
    css("styl5.css", "h5", "text-align", "center"),
)

kryterium(
    "R.4.7",
    "Marginesy wewnętrzne (padding) 10px dla stopki",
    css_dla("styl5.css", b_stopka, "padding", "10px"),
)

kryterium(
    "R.4.8",
    "Blok z danymi kalendarza: tło #AFEEEE, height 100px, width 150px, margin 3px, border 1px solid",
    wszystkie(
        css_dla("styl5.css", b_dzien, "background-color", "#AFEEEE"),
        css_dla("styl5.css", b_dzien, "height", "100px"),
        css_dla("styl5.css", b_dzien, "width", "150px"),
        css_dla("styl5.css", b_dzien, "margin", "3px"),
        css_dla("styl5.css", b_dzien, "border", "1px solid"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

INNE_ZADANIA = "SELECT id, dataZadania, wpis, miesiac, rok FROM zadania WHERE dataZadania != '2020-07-13' ORDER BY id"
inne_przed = sql_wiersze(INNE_ZADANIA)
s_post = wyslij_formularz("kalendarz.php", ["Spotkanie testowe"])
inne_po = sql_wiersze(INNE_ZADANIA)


def _bloki_kalendarza():
    if b_glowny.tag is None:
        return []
    return [h5.parent for h5 in b_glowny.tag.select("h5")]


_bd = _bloki_kalendarza()


def _dane_w_blokach():
    """Czy dla każdego zadania z bazy jest blok z odpowiednim nagłówkiem <h5> i wpisem w paragrafie?"""
    bloki = [
        (re.sub(r" ?, ?", ", ", normalizuj_tekst(b.select_one("h5").get_text())), normalizuj_tekst(b.select_one("p").get_text()))
        for b in _bd if b.select_one("p") is not None
    ]
    oczekiwane = [(str(data), normalizuj_tekst(wpis)) for data, wpis in ZADANIA]
    brak = [o for o in oczekiwane if o not in bloki]
    return bool(oczekiwane) and not brak, f"brak bloku z danymi {brak[0]}" if brak else "brak danych w bazie"


kryterium(
    "R.5.1",
    "Skrypt PHP działa bez błędów, łączy się z serwerem bazy i wybiera bazę egzamin5",
    wszystkie(
        php_ok(s),
        php_ok(s_post),
        php_polaczenie("kalendarz.php", "egzamin5"),
    ),
)

kryterium(
    "R.5.2",
    "Po wykonaniu operacji na bazie zastosowano funkcję zamknięcia bazy",
    php_zamkniecie("kalendarz.php"),
)

kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 1 lub Skrypt 2 wysyła zapytanie 2",
    ktorykolwiek(
        kod_php("kalendarz.php", r"SELECT.+miesiac.+rok.+FROM\s+`?zadania`?.+2020-07-01"),
        kod_php("kalendarz.php", r"SELECT.+dataZadania.+wpis.+FROM\s+`?zadania`?.+lipiec"),
    ),
)

kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla w <h3> tekst: 'miesiąc: lipiec, rok: 2020'",
    wszystkie(
        html_tekst(b_b2, "h3", re.compile(r"miesi[aą]c: ?lipiec, rok: ?2020", re.I)),
        # po zmianie danych w bazie
        html_tekst(s_luty, "h3", re.compile(r"miesi[aą]c: ?luty, rok: ?1999", re.I)),
    ),
)

kryterium(
    "R.5.5",
    "Skrypt 2 definiuje w bloku głównym 31 osobnych bloków (znaczniki sekcji) dla każdego wiersza",
    (
        len(_bd) == 31
        and len({id(b) for b in _bd}) == 31
        and all(b.name in ("div", "section", "article", "aside") and b.select_one("p") is not None for b in _bd),
        f"znaleziono {len(_bd)} bloków kalendarza z <h5> i <p>, oczekiwano 31 osobnych",
    ),
)

kryterium(
    "R.5.6",
    "W każdym bloku data zadania w <h5> oraz wpis w <p>",
    _dane_w_blokach(),
)

kryterium(
    "R.5.7",
    "W skrypcie obsługującym formularz zastosowano tablicę $_POST",
    kod_php("kalendarz.php", r"\$_POST\s*\["),
)

kryterium(
    "R.5.8",
    "Skrypt obsługujący formularz uaktualnia wpis w bazie dla daty 2020-07-13",
    wszystkie(
        php_ok(s_post),
        sql_sprawdz(
            "SELECT wpis FROM zadania WHERE dataZadania = '2020-07-13'",
            wartosc="Spotkanie testowe",
        ),
        (inne_po == inne_przed, "skrypt zmienił też inne zadania w tabeli"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
