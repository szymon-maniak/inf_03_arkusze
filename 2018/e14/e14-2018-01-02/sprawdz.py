"""Sprawdzarka e14-2018-01-02.

Brak oficjalnych zasad oceniania – kryteria wynikają z treści arkusza (numeracja A.1, A.2, ...):
A.1 operacje na bazie danych, A.2 witryna internetowa, A.3 styl CSS, A.4 skrypt połączenia z bazą.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2018-01-02", baza="ogloszenia", import_sql="baza.sql", uzytkownicy=["admin"], bez_komentarzy=True)

# ---------------------------------------------------------------------------
# A.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("A.1.1", "Import tabel z baza.sql do bazy ogloszenia udokumentowany zrzutem baza.jpg")

kryterium(
    "A.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "A.1.3",
    "Zapytanie 1: id, imie, nazwisko, email z tabeli uzytkownik dla id < 4 (2 rekordy)",
    wszystkie(
        zapytanie(
            1,
            wierszy=2,
            kolumn=4,
            nazwy_kolumn=["id", "imie", "nazwisko", "email"],
            wszystkie_wiersze=[
                (1, "Anna", "Kowalska", "anna@poczta.pl"),
                (2, "Jan", "Nowak", "jan@poczta.pl"),
            ],
            kolejnosc=False,
        ),
        # w danych z arkusza jest tylko dwóch użytkowników
        zapytanie_jak_wzor(
            1,
            "SELECT id, imie, nazwisko, email FROM uzytkownik WHERE id < 4",
            przed="INSERT INTO uzytkownik VALUES (3, 'Ewa', 'Lis', '1', 'e@poczta.pl'), (4, 'Adam', 'Kot', '2', 'a@poczta.pl'), "
            "(7, 'Iga', 'Sowa', '3', 'i@poczta.pl')",
        ),
    ),
)

kryterium(
    "A.1.4",
    "Zapytanie 2: tytul ogłoszeń użytkownika o id 1 (Daniel Craig. Biografia, Selekcja)",
    wszystkie(
        zapytanie(
            2,
            wierszy=2,
            kolumn=1,
            nazwy_kolumn=["tytul"],
            wszystkie_wiersze=[
                ("Daniel Craig. Biografia",),
                ("Selekcja",),
            ],
            kolejnosc=False,
        ),
        # w danych z arkusza ogłoszenia użytkownika 1 mają id 1 i 2
        zapytanie_jak_wzor(
            2,
            "SELECT tytul FROM ogloszenie WHERE uzytkownik_id = 1",
            przed="UPDATE ogloszenie SET uzytkownik_id = 2 WHERE id = 1; UPDATE ogloszenie SET uzytkownik_id = 1 WHERE id = 5",
        ),
    ),
)

kryterium(
    "A.1.5",
    "Zapytanie 3: utworzenie użytkownika admin na localhost z hasłem zaq1@",
    wszystkie(
        zapytanie(3, sql_zawiera=[r"CREATE\s+USER", r"admin", r"zaq1@"]),
        sql_uzytkownik("admin", host="localhost"),
        sql_haslo("admin", "zaq1@"),
    ),
)

kryterium(
    "A.1.6",
    "Zapytanie 4: nadanie użytkownikowi admin praw SELECT, UPDATE, DELETE do tabeli uzytkownik",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"GRANT", r"admin"]),
        sql_uprawnienia(
            "admin",
            ["SELECT", "UPDATE", "DELETE"],
            tabela="uzytkownik",
            baza="ogloszenia",
            host="localhost",
            tylko_te=True,
        ),
    ),
)

recznie("A.1.7", "Zrzuty ekranu kw1.jpg, kw2.jpg, kw3.jpg, kw4.jpg z wynikami działania kwerend")

# ---------------------------------------------------------------------------
# A.2 Witryna internetowa
# ---------------------------------------------------------------------------

s = pobierz_php("portal.php")

b_baner = blok(s, zawiera_tekst="Ogłoszenia drobne")
b_lewy = blok(s, zawiera_tekst="Ogłoszeniodawcy")
b_prawy = blok(s, zawiera_selektor="table")
b_stopka = blok(s, zawiera_tekst="Portal ogłoszenia drobne opracował")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "A.2.1",
    "Grafika ksiazki.jpg przeskalowana do wymiarów 180x270 px (format JPG)",
    obraz("ksiazki.jpg", szerokosc=180, wysokosc=270, tolerancja=0, format="JPG"),
)

kryterium(
    "A.2.2",
    "Plik portal.php istnieje i ma zadeklarowane kodowanie polskich znaków (HTML5)",
    wszystkie(
        plik_istnieje("portal.php"),
        html5(s, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
    ),
)

kryterium(
    "A.2.3",
    "Tytuł strony: 'Ogłoszenia drobne'",
    html_tytul(s, "Ogłoszenia drobne"),
)

kryterium(
    "A.2.4",
    "Arkusz stylów styl2.css podpięty i jest jedynym źródłem formatowania",
    html_arkusz_css(s, "styl2.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

kryterium(
    "A.2.5",
    "Podział strony na 4 bloki (baner, panel lewy, panel prawy, stopka) znacznikami sekcji",
    _rozne_bloki(b_baner, b_lewy, b_prawy, b_stopka),
)

recznie("A.2.6", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "A.2.7",
    "Baner: nagłówek h2 'Ogłoszenia drobne'",
    html_tekst(b_baner, "h2", "Ogłoszenia drobne"),
)

kryterium(
    "A.2.8",
    "Panel lewy: nagłówek h2 'Ogłoszeniodawcy'",
    html_tekst(b_lewy, "h2", "Ogłoszeniodawcy"),
)

kryterium(
    "A.2.9",
    "Panel prawy: h2 'Nasze kategorie', lista ul (Książki, Muzyka, Multimedia), obraz ksiazki.jpg z alt",
    wszystkie(
        html_tekst(b_prawy, "h2", "Nasze kategorie"),
        html_wartosci(b_prawy, "ul li", ["Książki", "Muzyka", "Multimedia"]),
        html_znacznik(b_prawy, "img", {"src": "ksiazki.jpg", "alt": "uwolnij swoją książkę"}),
    ),
)


def _sprawdz_tabele_prawa():
    if b_prawy.tag is None:
        return False, "nie znaleziono panelu prawego"
    tab = b_prawy.tag.find("table")
    if not tab:
        return False, "brak tabeli w panelu prawym"
    wiersze = tab.find_all("tr")
    if len(wiersze) != 3:
        return False, f"tabela ma {len(wiersze)} wierszy, oczekiwano 3"
    kom0 = wiersze[0].find_all(["td", "th"], recursive=False)
    if len(kom0) != 3:
        return False, f"pierwszy wiersz ma {len(kom0)} kolumn, oczekiwano 3"
    scalone = tab.find(["td", "th"], attrs={"rowspan": "2"})
    if not scalone:
        return False, "brak komórki ze scalonymi 2 wierszami (rowspan='2')"
    return True, ""


kryterium(
    "A.2.10",
    "Panel prawy: tabela 3x3 ze scalonymi 2 wierszami w ostatniej kolumnie (Tabela 1)",
    wszystkie(
        _sprawdz_tabele_prawa(),
        html_wiersze_tabeli(
            b_prawy,
            [
                ("Ile?", "Koszt", "Promocja"),
                (re.compile(r"^1 ?[-–] ?40$"), "1,20 PLN", "Subskrybuj newsletter upust 0,30 PLN na ogłoszenie"),
                ("41 i więcej", "0,70 PLN"),
            ],
            tylko_te=True,
        ),
    ),
)


def _sprawdz_stopke():
    if b_stopka.tag is None:
        return False, "nie znaleziono stopki"
    txt = b_stopka.tag.get_text(" ", strip=True)
    if normalizuj_tekst("Portal ogłoszenia drobne opracował:") not in normalizuj_tekst(txt):
        return False, f"w stopce brak napisu 'Portal ogłoszenia drobne opracował:' (jest: {txt!r})"
    po_dwukropku = txt.split(":", 1)[1].strip() if ":" in txt else ""
    if not po_dwukropku:
        return False, "w stopce brak numeru PESEL / danych autora po dwukropku"
    return True, ""


kryterium(
    "A.2.11",
    "Stopka: napis 'Portal ogłoszenia drobne opracował:' i numer PESEL / autor",
    _sprawdz_stopke(),
)

# ---------------------------------------------------------------------------
# A.3 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "A.3.1",
    "Baner: tło #5A9089, kolor czcionki biały, Verdana, wyśrodkowanie, wysokość 100px",
    wszystkie(
        css_dla("styl2.css", b_baner, "background-color", "#5A9089"),
        css_dla("styl2.css", b_baner, "color", "white"),
        css_dla("styl2.css", b_baner, "font-family", "Verdana"),
        css_dla("styl2.css", b_baner, "text-align", "center"),
        css_dla("styl2.css", b_baner, "height", "100px"),
    ),
)

kryterium(
    "A.3.2",
    "Panel lewy: tło #BAD2CF, szerokość 55%, wysokość 600px",
    wszystkie(
        css_dla("styl2.css", b_lewy, "background-color", "#BAD2CF"),
        css_dla("styl2.css", b_lewy, "width", "55%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_lewy, "height", "600px"),
    ),
)

kryterium(
    "A.3.3",
    "Panel prawy: tło #88AFAA, szerokość 45%, wysokość 600px",
    wszystkie(
        css_dla("styl2.css", b_prawy, "background-color", "#88AFAA"),
        css_dla("styl2.css", b_prawy, "width", "45%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_prawy, "height", "600px"),
    ),
)

kryterium(
    "A.3.4",
    "Stopka: tło #5A9089, kolor czcionki biały, wyrównanie tekstu do prawej",
    wszystkie(
        css_dla("styl2.css", b_stopka, "background-color", "#5A9089"),
        css_dla("styl2.css", b_stopka, "color", "white"),
        css_dla("styl2.css", b_stopka, "text-align", "right"),
    ),
)

kryterium(
    "A.3.5",
    "Tabela i komórki: border 1px dotted green, width 400px, margin 15px, text-align center",
    wszystkie(
        css("styl2.css", "table", "border", "1px dotted green"),
        css("styl2.css", "td", "border", "1px dotted green"),
        css("styl2.css", "table", "width", "400px"),
        css("styl2.css", "table", "margin", "15px"),
        css("styl2.css", "table", "text-align", "center"),
    ),
)

kryterium(
    "A.3.6",
    "Obraz (img): marginesy wewnętrzne 25px",
    css("styl2.css", "img", "padding", "25px"),
)

kryterium(
    "A.3.7",
    "Lista punktowana (ul): styl punktora okrąg (circle)",
    ktorykolwiek(
        css("styl2.css", "ul", "list-style-type", "circle"),
        css("styl2.css", "ul", "list-style", "circle"),
    ),
)

# ---------------------------------------------------------------------------
# A.4 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "A.4.1",
    "Skrypt PHP działa bez błędów i łączy się z bazą ogloszenia (localhost, root, bez hasła)",
    wszystkie(
        php_ok(s),
        php_polaczenie("portal.php", "ogloszenia", wymagaj_localhost_root=True),
    ),
)

kryterium(
    "A.4.2",
    "Skrypt wysyła zapytanie 1 (uzytkownik, id < 4) i zmodyfikowane zapytanie 2 (pierwszy tytuł dla użytkownika)",
    wszystkie(
        kod_php("portal.php", r"SELECT.+id.+imie.+nazwisko.+email.+FROM\s+`?uzytkownik`?.+id\s*<\s*4"),
        kod_php("portal.php", r"SELECT.+tytul.+FROM\s+`?ogloszenie`?.+WHERE"),
    ),
)


# Ta sama strona po zmianie danych: użytkownicy i ogłoszenia mają pochodzić z bazy
wykonaj_sql(
    "UPDATE ogloszenie SET uzytkownik_id = 2 WHERE id = 1; UPDATE uzytkownik SET email = 'nowak@poczta.pl' WHERE id = 2; "
    "INSERT INTO uzytkownik VALUES (4, 'Adam', 'Kot', '700700700', 'adam@poczta.pl')"
)
s2 = pobierz_php("portal.php")
wykonaj_sql(
    "UPDATE ogloszenie SET uzytkownik_id = 1 WHERE id = 1; UPDATE uzytkownik SET email = 'jan@poczta.pl' WHERE id = 2; "
    "DELETE FROM uzytkownik WHERE id = 4"
)
b_lewy2 = blok(s2, zawiera_tekst="Ogłoszeniodawcy")

OGLOSZENIODAWCY = [
    ("1 Anna Kowalska", "anna@poczta.pl", "Daniel Craig. Biografia"),
    ("2 Jan Nowak", "jan@poczta.pl", "Buick"),
]
OGLOSZENIODAWCY2 = [
    ("1 Anna Kowalska", "anna@poczta.pl", "Selekcja"),
    ("2 Jan Nowak", "nowak@poczta.pl", "Daniel Craig. Biografia"),
]


def _ma_ogloszeniodawcow(b, osoby):
    """Czy w panelu są kolejno, dla każdej osoby: h3 (id imie nazwisko), p (email), p (pierwsze ogłoszenie) - i nic więcej?"""
    znaczniki, teksty = [], []
    for osoba, email, tytul in osoby:
        znaczniki += ["h3", "p", "p"]
        teksty += [osoba, email, re.compile(rf"^Og[lł]oszenie: ?{re.escape(tytul)}$", re.I)]
    if b.tag is None:
        return False, "nie znaleziono panelu lewego"
    jest = [el.name for el in b.tag.select("h3, p")]
    if jest != znaczniki:
        return False, f"kolejność znaczników w panelu lewym: {', '.join(jest) or 'brak'}, oczekiwano {', '.join(znaczniki)}"
    return html_wartosci(b, "h3, p", teksty)


kryterium(
    "A.4.3",
    "Skrypt wyświetla 2 ogłoszeniodawców: h3 (id imie nazwisko), p (email), p (Ogłoszenie: pierwszy tytuł)",
    wszystkie(_ma_ogloszeniodawcow(b_lewy, OGLOSZENIODAWCY), _ma_ogloszeniodawcow(b_lewy2, OGLOSZENIODAWCY2)),
)

kryterium(
    "A.4.4",
    "Skrypt zamyka połączenie z serwerem bazy danych",
    php_zamkniecie("portal.php"),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium(
    "Pliki",
    "Plik przegladarka.txt / przeglądarka.txt istnieje i nie jest pusty",
    ktorykolwiek(przegladarka_ok("przegladarka.txt"), przegladarka_ok()),
)

wynik()
