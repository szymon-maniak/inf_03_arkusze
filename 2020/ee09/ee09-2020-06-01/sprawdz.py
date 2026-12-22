import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("ee09-2020-06-01", baza="egzamin6", import_sql="baza5.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza5.sql do bazy egzamin6 udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: dataZadania, miesiac, wpis z tabeli zadania dla miesiac = 'sierpien' (31 rekordów)",
    wszystkie(
        zapytanie(
            1,
            wierszy=31,
            kolumn=3,
            nazwy_kolumn=["dataZadania", "miesiac", "wpis"],
            zawiera_wiersz=[
                ("2020-08-01", "sierpien", "Remont"),
                ("2020-08-17", "sierpien", "Wyjazd na wakacje!"),
                ("2020-08-31", "sierpien", ""),
            ],
            warunek_wierszy=lambda w: (
                all(str(r[0]).startswith("2020-08-") and normalizuj_tekst(r[1]) == "sierpien" for r in w),
                "nie wszystkie rekordy dotyczą sierpnia 2020",
            ),
        ),
        # dodatkowe zadanie i usunięte zadanie z miesiąca sierpien
        zapytanie_jak_wzor(
            1,
            "SELECT dataZadania, miesiac, wpis FROM zadania WHERE miesiac = 'sierpien'",
            przed="DELETE FROM zadania WHERE id = 40; "
            "INSERT INTO zadania (id, dataZadania, wpis, miesiac, rok) VALUES (900, '2020-08-09', 'Rower', 'sierpien', 2020)",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: miesiac i rok z tabeli zadania dla dataZadania = '2020-08-01' (sierpien, 2020)",
    wszystkie(
        zapytanie(
            2,
            wierszy=1,
            kolumn=2,
            nazwy_kolumn=["miesiac", "rok"],
            pierwszy_wiersz=("sierpien", 2020),
        ),
        # zadanie z datą 2020-08-01 ma inne id, miesiąc i rok
        zapytanie_jak_wzor(
            2,
            "SELECT miesiac, rok FROM zadania WHERE dataZadania = '2020-08-01'",
            przed="UPDATE zadania SET dataZadania = '2020-12-31' WHERE dataZadania = '2020-08-01'; "
            "UPDATE zadania SET dataZadania = '2020-08-01', miesiac = 'luty', rok = 1999 WHERE id = 5",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: unikalne pole wpis z tabeli zadania dla wpisów kończących się na 'o' (1 rekord: Mielno)",
    wszystkie(
        zapytanie(
            3,
            wierszy=1,
            kolumn=1,
            nazwy_kolumn=["wpis"],
            pierwszy_wiersz=("Mielno",),
            sql_zawiera=[r"DISTINCT"],
        ),
        # inne wpisy kończące się literą o i wpis z literą o w środku
        zapytanie_jak_wzor(
            3,
            "SELECT DISTINCT wpis FROM zadania WHERE wpis LIKE '%o'",
            przed="UPDATE zadania SET wpis = 'Judo' WHERE id IN (3, 4); UPDATE zadania SET wpis = 'Mielno - powrót' WHERE id = 24",
        ),
    ),
)


def _tylko_zadanie_z_data():
    """Zapytanie 4 zmienia wpis zadania z datą 2020-08-27 i żadnego innego."""
    wpisy = sql_wiersze("SELECT wpis FROM zadania WHERE dataZadania = '2020-08-27'")
    if not wpisy or wpisy[0][0] is None:
        return False, "pole wpis dla daty 2020-08-27 jest puste (NULL)"
    return zapytanie_jak_wzor(
        4,
        f"UPDATE zadania SET wpis = {sprawdzarka._stan.conn.escape(wpisy[0][0])} WHERE dataZadania = '2020-08-27'",
    )


kryterium(
    "R.1.6",
    "Zapytanie 4: zmiana pola wpis na 'Wycieczka: Karkonosze' dla dataZadania = '2020-08-27'",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"UPDATE\s+`?zadania`?", r"SET", r"wpis", r"2020-08-27"]),
        sql_sprawdz(
            "SELECT wpis FROM zadania WHERE dataZadania = '2020-08-27'",
            wartosc="Wycieczka: Karkonosze",
        ),
        _tylko_zadanie_z_data(),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("organizer.php")

# Dane, które powinien wyświetlić skrypt z kalendarzem
ZADANIA = sql_wiersze("SELECT dataZadania, miesiac, wpis FROM zadania WHERE miesiac = 'sierpien'")

# Strona, gdy zadanie z datą 2020-08-01 ma w bazie inny miesiąc i rok (czy dane są pobierane, a nie wpisane na stałe)
wykonaj_sql("UPDATE zadania SET miesiac = 'luty', rok = 1999 WHERE dataZadania = '2020-08-01'")
s_luty = pobierz_php("organizer.php")
wykonaj_sql("UPDATE zadania SET miesiac = 'sierpien', rok = 2020 WHERE dataZadania = '2020-08-01'")

b_b1 = blok(s, zawiera_tekst="MÓJ ORGANIZER")
if b_b1.tag is None:
    b_b1 = blok(s, zawiera_tekst="MÓJ OGRANIZER")
b_b2 = blok(s, zawiera_selektor="form")
b_b3 = blok(s, zawiera_selektor="img[src='logo2.png']")
b_dzien = blok(s, zawiera_selektor="h6")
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
    "Plik logo2.png przeskalowany do wymiarów 100 px na 100 px (±2 px)",
    obraz("logo2.png", szerokosc=100, wysokosc=100, tolerancja=2),
)

kryterium(
    "R.2.2",
    "Plik organizer.php z właściwym standardem kodowania polskich znaków",
    wszystkie(plik_istnieje("organizer.php"), html5(s, wymagaj_lang=False)),
)

kryterium("R.2.3", "Tytuł strony: Organizer", html_tytul(s, "Organizer"))

kryterium(
    "R.2.4",
    "Podział strony na bloki (znaczniki sekcji): 3 bloki banera, blok główny, blok stopki",
    wszystkie(
        _rozne_bloki(b_b1, b_b2, b_b3, b_glowny, b_stopka),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=5),
    ),
)

kryterium(
    "R.2.5",
    "h2 'MÓJ ORGANIZER' (1. baner), h1 w stopce oraz przynajmniej jeden paragraf",
    wszystkie(
        ktorykolwiek(
            html_tekst(b_b1, "h2", "MÓJ ORGANIZER"),
            html_tekst(b_b1, "h2", "MÓJ OGRANIZER"),
        ),
        html_element(b_stopka, "h1", min_ile=1),
        html_element(s, "p", min_ile=1),
    ),
)

kryterium("R.2.6", "W drugim bloku banera formularz <form>", html_element(b_b2, "form", min_ile=1))

kryterium(
    "R.2.7",
    "W formularzu pole do wprowadzania danych oraz przycisk 'ZAPISZ'",
    wszystkie(
        html_element(b_b2, "form input:not([type='submit']):not([type='button']):not([type='reset'])", min_ile=1),
        html_przycisk_submit(b_b2, tekst="ZAPISZ"),
    ),
)

kryterium(
    "R.2.8",
    "W trzecim bloku banera obraz logo2.png z tekstem alternatywnym 'Mój organizer'",
    wszystkie(
        html_atrybut(b_b3, "img", "src", "logo2.png"),
        html_atrybut(b_b3, "img[src='logo2.png']", "alt", "Mój organizer"),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu strony w przeglądarce w pełni zgodny z Obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Zastosowano przycisk do wysyłania danych z formularza (submit)",
    html_przycisk_submit(b_b2),
)

kryterium(
    "R.3.3",
    "Zdefiniowano dla formularza metodę POST (do tej samej strony)",
    html_formularz(b_b2, metoda="post", ten_sam_plik=True),
)

kryterium(
    "R.3.4",
    "Połączenie z zewnętrznym arkuszem styl6.css jako jedynym źródłem formatowania, poprawne selektory",
    html_arkusz_css(s, "styl6.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Georgia",
    ktorykolwiek(
        css("styl6.css", ["*", "body", "html"], "font-family", "Georgia"),
        css_dla("styl6.css", b_kontener, "font-family", "Georgia"),
    ),
)

kryterium(
    "R.4.2",
    "Kolor tła #3CB371 dla trzech bloków banera i stopki",
    wszystkie(
        css_dla("styl6.css", b_b1, "background-color", "#3CB371"),
        css_dla("styl6.css", b_b2, "background-color", "#3CB371"),
        css_dla("styl6.css", b_b3, "background-color", "#3CB371"),
        css_dla("styl6.css", b_stopka, "background-color", "#3CB371"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla pierwszego i drugiego bloku banera oraz dla stopki",
    wszystkie(
        css_dla("styl6.css", b_b1, "color", "white"),
        css_dla("styl6.css", b_b2, "color", "white"),
        css_dla("styl6.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość dla wszystkich bloków banera: 100px",
    wszystkie(
        css_dla("styl6.css", b_b1, "height", "100px"),
        css_dla("styl6.css", b_b2, "height", "100px"),
        css_dla("styl6.css", b_b3, "height", "100px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: 1. i 2. blok banera 40%, 3. blok banera 20%",
    wszystkie(
        css_dla("styl6.css", b_b1, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl6.css", b_b2, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl6.css", b_b3, "width", "20%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do prawej strony dla znacznika h6",
    css("styl6.css", "h6", "text-align", "right"),
)

kryterium(
    "R.4.7",
    "Marginesy wewnętrzne (padding) 30px dla znacznika formularza",
    css("styl6.css", "form", "padding", "30px"),
)

kryterium(
    "R.4.8",
    "Blok z danymi kalendarza: tło #FFDAB9, width 170px, height 90px, margin 5px, border 1px solid #3CB371",
    wszystkie(
        css_dla("styl6.css", b_dzien, "background-color", "#FFDAB9"),
        css_dla("styl6.css", b_dzien, "width", "170px"),
        css_dla("styl6.css", b_dzien, "height", "90px"),
        css_dla("styl6.css", b_dzien, "margin", "5px"),
        css_dla("styl6.css", b_dzien, "border", "1px solid #3CB371"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

INNE_ZADANIA = "SELECT id, dataZadania, wpis, miesiac, rok FROM zadania WHERE dataZadania != '2020-08-27' ORDER BY id"
inne_przed = sql_wiersze(INNE_ZADANIA)
s_post = wyslij_formularz("organizer.php", ["Spotkanie testowe"])
inne_po = sql_wiersze(INNE_ZADANIA)


def _bloki_kalendarza():
    if b_glowny.tag is None:
        return []
    return [h6.parent for h6 in b_glowny.tag.select("h6")]


_bd = _bloki_kalendarza()


def _dane_w_blokach():
    """Czy dla każdego zadania z bazy jest blok z odpowiednim nagłówkiem <h6> i wpisem w paragrafie?"""
    bloki = [
        (re.sub(r" ?, ?", ", ", normalizuj_tekst(b.select_one("h6").get_text())), normalizuj_tekst(b.select_one("p").get_text()))
        for b in _bd if b.select_one("p") is not None
    ]
    oczekiwane = [(f"{data}, {normalizuj_tekst(miesiac)}", normalizuj_tekst(wpis)) for data, miesiac, wpis in ZADANIA]
    brak = [o for o in oczekiwane if o not in bloki]
    return bool(oczekiwane) and not brak, f"brak bloku z danymi {brak[0]}" if brak else "brak danych w bazie"


kryterium(
    "R.5.1",
    "Skrypt PHP działa bez błędów i łączy się z bazą egzamin6",
    wszystkie(
        php_ok(s),
        php_ok(s_post),
        php_polaczenie("organizer.php", "egzamin6"),
    ),
)

kryterium(
    "R.5.2",
    "Ostatnią operacją na bazie jest jej zamknięcie",
    php_zamkniecie("organizer.php"),
)

kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 1 lub Skrypt 2 wysyła zapytanie 2",
    ktorykolwiek(
        kod_php("organizer.php", r"SELECT.+dataZadania.+miesiac.+wpis.+FROM\s+`?zadania`?.+sierpien"),
        kod_php("organizer.php", r"SELECT.+miesiac.+rok.+FROM\s+`?zadania`?.+2020-08-01"),
    ),
)

kryterium(
    "R.5.4",
    "Skrypt 1 definiuje w bloku głównym 31 osobnych bloków (znaczniki sekcji) dla każdego wiersza",
    (
        len(_bd) == 31
        and len({id(b) for b in _bd}) == 31
        and all(b.name in ("div", "section", "article", "aside") and b.select_one("p") is not None for b in _bd),
        f"znaleziono {len(_bd)} bloków kalendarza z <h6> i <p>, oczekiwano 31 osobnych",
    ),
)

kryterium(
    "R.5.5",
    "W każdym bloku data i miesiąc w <h6> oraz wpis w <p>",
    _dane_w_blokach(),
)

kryterium(
    "R.5.6",
    "Skrypt 2 wyświetla w stopce w <h1> tekst: 'miesiąc: sierpien, rok: 2020'",
    wszystkie(
        html_tekst(b_stopka, "h1", "miesiąc: sierpien, rok: 2020"),
        # po zmianie danych w bazie
        html_tekst(s_luty, "h1", "miesiąc: luty, rok: 1999"),
    ),
)

kryterium(
    "R.5.7",
    "W skrypcie obsługującym formularz zastosowano tablicę $_POST",
    kod_php("organizer.php", r"\$_POST\s*\["),
)

kryterium(
    "R.5.8",
    "Skrypt obsługujący formularz uaktualnia wpis w bazie dla daty 2020-08-27",
    wszystkie(
        php_ok(s_post),
        sql_sprawdz(
            "SELECT wpis FROM zadania WHERE dataZadania = '2020-08-27'",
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
