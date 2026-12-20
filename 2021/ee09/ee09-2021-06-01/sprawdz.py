import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2021-06-01", baza="dane", import_sql="dane.sql")

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z dane.sql do bazy dane udokumentowany plikiem egzamin.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: imie, nazwisko, opis, zdjecie z tabeli osoby dla Hobby_id 1, 2 lub 6 (13 rekordów)",
    zapytanie(
        1,
        wierszy=13,
        kolumn=4,
        nazwy_kolumn=["imie", "nazwisko", "opis", "zdjecie"],
        zawiera_wiersz=[
            ("Monika", "Kowalska", "Z checia Ciebie poznam", "osoba1.jpg"),
            ("Grzegorz", "Konieczny", "Polecam nowy procesor XS756FFT", "osoba6.jpg"),
        ],
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: osoby.id, nazwisko, nazwa (hobby) dla osób urodzonych po 2000 roku (16 rekordów)",
    zapytanie(
        2,
        wierszy=16,
        kolumn=3,
        nazwy_kolumn={0: "id", 1: "nazwisko", 2: "nazwa"},
        zawiera_wiersz=[
            (3, "Kowalski", "biegi"),
            (5, "Kowalska", "turystyka"),
        ],
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: id i zdjecie z tabeli osoby dla imie='Monika', pierwsze 5 wierszy (LIMIT 5)",
    zapytanie(
        3,
        wierszy=5,
        kolumn=2,
        nazwy_kolumn=["id", "zdjecie"],
        sql_zawiera=r"\bLIMIT\s+5\b",
        wszystkie_wiersze=[
            (2, "osoba1.jpg"),
            (4, "osoba2.jpg"),
            (7, "osoba1.jpg"),
            (12, "osoba1.jpg"),
            (17, "osoba4.jpg"),
        ],
        kolejnosc=False,
    ),
)


def _sprawdz_tabele_wpisy(wiersze):
    # SHOW COLUMNS zwraca: (Field, Type, Null, Key, Default, Extra)
    cols = {r[0].lower(): r for r in wiersze}
    if "id" not in cols:
        return False, "brak kolumny id w tabeli wpisy"
    _, typ_id, null_id, key_id, _, extra_id = cols["id"]
    if "int" not in typ_id.lower() or "unsigned" not in typ_id.lower():
        return False, f"kolumna id ma typ {typ_id!r}, oczekiwano całkowitego dodatniego (UNSIGNED)"
    if null_id.upper() != "NO" or key_id.upper() != "PRI" or "auto_increment" not in (extra_id or "").lower():
        return False, "kolumna id musi być NOT NULL, PRIMARY KEY, AUTO_INCREMENT"

    if "uzytkownik_id" not in cols:
        return False, "brak kolumny uzytkownik_id w tabeli wpisy"
    _, typ_u, null_u, _, _, _ = cols["uzytkownik_id"]
    if "int" not in typ_u.lower() or "unsigned" not in typ_u.lower() or null_u.upper() != "NO":
        return False, f"kolumna uzytkownik_id ({typ_u}, null={null_u}) musi być całkowita dodatnia NOT NULL"

    ma_tekst = any(
        k not in ("id", "uzytkownik_id") and any(t in r[1].lower() for t in ("text", "char"))
        for k, r in cols.items()
    )
    if not ma_tekst:
        return False, "w tabeli wpisy brak kolumny typu tekstowego"
    return True, ""


kryterium(
    "R.1.6",
    "Zapytanie 4: utworzenie tabeli wpisy (id INT UNSIGNED NOT NULL AUTO_INCREMENT PK, pole tekstowe, uzytkownik_id INT UNSIGNED NOT NULL)",
    wszystkie(
        zapytanie(4, sql_zawiera=r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?`?wpisy`?"),
        sql_sprawdz("SHOW COLUMNS FROM wpisy", warunek_wierszy=_sprawdz_tabele_wpisy),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("lista.php")

b_baner = blok(s, zawiera_tekst="Portal Społecznościowy - moje konto")
b_glowny = blok(s, zawiera_tekst="Moje zainteresowania")
b_stopka1 = blok(s, zawiera_tekst="Stronę wykonał")
b_stopka2 = blok(s, zawiera_selektor="a[href*='mailto:ja@portal.pl']")
b_zdjecie = blok(s, zawiera_selektor="img[alt='przyjaciel']")
b_opis = blok(s, zawiera_selektor="h3")
b_kontener = rodzic(b_baner, "kontener całej strony")

kryterium(
    "R.2.1",
    "Plik osoba1.jpg przeskalowany dokładnie do 100×100 px (JPEG)",
    obraz("osoba1.jpg", szerokosc=100, wysokosc=100, tolerancja=0, format="JPEG"),
)

kryterium("R.2.2", "Witrynę zapisano w pliku lista.php", plik_istnieje("lista.php"))

kryterium("R.2.3", "Zastosowano właściwy standard kodowania polskich znaków", html5(s, wymagaj_lang=False))

kryterium("R.2.4", "Tytuł strony: Lista przyjaciół", html_tytul(s, "Lista przyjaciół"))


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.5",
    "Podział strony na bloki (znaczniki sekcji): baner, główny i dwa bloki stopki",
    wszystkie(
        _rozne_bloki(b_baner, b_glowny, b_stopka1, b_stopka2),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=4),
    ),
)

kryterium(
    "R.2.6",
    "Baner: h1 'Portal Społecznościowy - moje konto'; główny: h2 'Moje zainteresowania' i 'Moi znajomi'",
    wszystkie(
        html_tekst(b_baner, "h1", "Portal Społecznościowy - moje konto"),
        html_tekst(b_glowny, "h2", ["Moje zainteresowania", "Moi znajomi"]),
    ),
)

kryterium(
    "R.2.7",
    "W bloku głównym lista punktowana <ul> z 3 elementami (muzyka, film, komputery)",
    wszystkie(
        html_element(b_glowny, "ul li", dokladnie=3),
        html_tekst(b_glowny, "ul li", ["muzyka", "film", "komputery"]),
    ),
)

kryterium(
    "R.2.8",
    "W pierwszym bloku stopki umieszczono numer PESEL zdającego ('Stronę wykonał: ...')",
    html_tekst(b_stopka1, None, "Stronę wykonał:"),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z Obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik pocztowy 'napisz do mnie' prowadzący do mailto:ja@portal.pl",
    html_link(s, href="mailto:ja@portal.pl", tekst="napisz do mnie"),
)

kryterium(
    "R.3.3",
    "Zewnętrzny arkusz styl.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki Georgia dla całej strony (*, body, html lub kontener)",
    ktorykolwiek(
        css("styl.css", ["*", "body", "html"], "font-family", "Georgia"),
        css_dla("styl.css", b_kontener, "font-family", "Georgia"),
    ),
)

kryterium(
    "R.4.2",
    "Tło: #005B4F (baner, stopki), #E1E2E1 (główny), #00897B (selektor h2)",
    wszystkie(
        css_dla("styl.css", b_baner, "background-color", "#005B4F"),
        css_dla("styl.css", b_stopka1, "background-color", "#005B4F"),
        css_dla("styl.css", b_stopka2, "background-color", "#005B4F"),
        css_dla("styl.css", b_glowny, "background-color", "#E1E2E1"),
        css("styl.css", "h2", "background-color", "#00897B"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera, stopek oraz selektora a",
    wszystkie(
        css_dla("styl.css", b_baner, "color", "white"),
        css_dla("styl.css", b_stopka1, "color", "white"),
        css_dla("styl.css", b_stopka2, "color", "white"),
        css("styl.css", "a", "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość: baner i stopki 20px, blok główny 400px",
    wszystkie(
        css_dla("styl.css", b_baner, "height", "20px"),
        css_dla("styl.css", b_stopka1, "height", "20px"),
        css_dla("styl.css", b_stopka2, "height", "20px"),
        css_dla("styl.css", b_glowny, "height", "400px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: obie stopki 50%, blok ze zdjęciem 20%",
    wszystkie(
        css_dla("styl.css", b_stopka1, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_stopka2, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_zdjecie, "width", "20%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla banera, stopek oraz selektora h2",
    wszystkie(
        css_dla("styl.css", b_baner, "text-align", "center"),
        css_dla("styl.css", b_stopka1, "text-align", "center"),
        css_dla("styl.css", b_stopka2, "text-align", "center"),
        css("styl.css", "h2", "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Padding 20px dla bloku głównego i selektora img",
    wszystkie(
        css_dla("styl.css", b_glowny, "padding", "20px"),
        css("styl.css", "img", "padding", "20px"),
    ),
)

kryterium(
    "R.4.8",
    "Rozmiar czcionki banera 50%",
    css_dla("styl.css", b_baner, "font-size", "50%"),
)

kryterium(
    "R.4.9",
    "Przynajmniej jeden pasek przewijania dla bloku głównego (overflow: scroll lub auto)",
    ktorykolwiek(
        css_dla("styl.css", b_glowny, "overflow", ["scroll", "auto"]),
        css_dla("styl.css", b_glowny, "overflow-y", ["scroll", "auto"]),
        css_dla("styl.css", b_glowny, "overflow-x", ["scroll", "auto"]),
    ),
)

kryterium(
    "R.4.10",
    "Zakrzywienie obramowania 100% (lub 50%–100%) dla obrazu (img)",
    css("styl.css", "img", "border-radius", [f"{p}%" for p in range(50, 101)]),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Połączenie z serwerem bazy danych i wybór bazy dane; brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_polaczenie("lista.php", "dane"),
    ),
)

kryterium("R.5.2", "Zamknięcie połączenia z bazą danych", php_zamkniecie("lista.php"))

kryterium(
    "R.5.3",
    "Skrypt wysyła do bazy danych zapytanie 1",
    kod_php("lista.php", r"SELECT.+imie.+nazwisko.+opis.+zdjecie.+FROM\s+`?osoby`?"),
)

kryterium(
    "R.5.4",
    "Dane wiersza podzielone na bloki zdjęcie i opis oraz linia pozioma <hr>",
    wszystkie(
        _rozne_bloki(b_glowny, b_zdjecie, b_opis),
        html_element(b_glowny, "hr", min_ile=1),
    ),
)

kryterium(
    "R.5.5",
    "Wyświetlono obraz o nazwie z bazy danych z tekstem alternatywnym 'przyjaciel'",
    wszystkie(
        html_atrybut(b_glowny, "img", "src", "osoba1.jpg"),
        html_atrybut(b_glowny, "img", "src", "osoba6.jpg"),
        html_atrybut(b_glowny, "img", "alt", "przyjaciel"),
    ),
)

kryterium(
    "R.5.6",
    "Wyświetlono h3 z imieniem i nazwiskiem oraz paragraf 'Ostatni wpis: <opis>'",
    wszystkie(
        html_tekst(b_glowny, "h3", ["Monika Kowalska", "Grzegorz Konieczny"]),
        html_tekst(b_glowny, "p", ["Ostatni wpis: Z checia Ciebie poznam", "Ostatni wpis: Polecam nowy procesor XS756FFT"]),
    ),
)

kryterium(
    "R.5.7",
    "Wyświetlono wszystkie 13 wierszy zwróconych zapytaniem w oparciu o pętlę",
    wszystkie(
        kod_php("lista.php", r"\b(?:while|foreach|for)\s*\("),
        html_element(b_glowny, "h3", dokladnie=13),
        html_element(b_glowny, "img[alt='przyjaciel']", dokladnie=13),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
