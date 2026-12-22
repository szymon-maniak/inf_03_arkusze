"""Sprawdzarka e14-2018-01-01.

Brak oficjalnych zasad oceniania – kryteria wynikają z treści arkusza (numeracja A.1, A.2, ...):
A.1 operacje na bazie danych, A.2 witryna internetowa, A.3 styl CSS, A.4 skrypt połączenia z bazą.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2018-01-01", baza="ogloszenia", import_sql="baza.sql", uzytkownicy=["moderator"], bez_komentarzy=True)

# ---------------------------------------------------------------------------
# A.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("A.1.1", "Import tabel z baza.sql do bazy ogloszenia udokumentowany zrzutem import.jpg")

kryterium(
    "A.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "A.1.3",
    "Zapytanie 1: id, tytul, tresc z tabeli ogloszenie dla kategorii książki (4 rekordy)",
    wszystkie(
        zapytanie(
            1,
            wierszy=4,
            kolumn=3,
            nazwy_kolumn=["id", "tytul", "tresc"],
            wszystkie_wiersze=[
                (1, "Daniel Craig. Biografia", "Biografia Daniela Craiga, niedrogo sprzedam"),
                (2, "Selekcja", 'Sprzedam: "Selekcja" J. Kellermana, niezniszczona'),
                (3, "Buick", "Sprzedam horror Stephena Kinga w dobrym stanie"),
                (4, "Tytus, Romek i Atomek", "Ks. IV do sprzedania, stan dobry"),
            ],
            kolejnosc=False,
        ),
        # w danych z arkusza jedyne ogłoszenie spoza kategorii 1 ma id = 5
        zapytanie_jak_wzor(
            1,
            "SELECT id, tytul, tresc FROM ogloszenie WHERE kategoria = 1",
            przed="UPDATE ogloszenie SET kategoria = 2 WHERE id = 2; UPDATE ogloszenie SET kategoria = 3 WHERE id = 3; "
            "UPDATE ogloszenie SET kategoria = 1 WHERE id = 5",
        ),
    ),
)

kryterium(
    "A.1.4",
    "Zapytanie 2: relacja tabel, telefon użytkownika przypisanego do ogłoszenia nr 1 (601601601)",
    wszystkie(
        zapytanie(
            2,
            wierszy=1,
            kolumn=1,
            nazwy_kolumn=["telefon"],
            wartosc="601601601",
            sql_zawiera=[r"uzytkownik", r"ogloszenie"],
        ),
        # w danych z arkusza ogłoszenie nr 1 ma użytkownika o tym samym id = 1
        zapytanie_jak_wzor(
            2,
            "SELECT telefon FROM uzytkownik JOIN ogloszenie ON ogloszenie.uzytkownik_id = uzytkownik.id WHERE ogloszenie.id = 1",
            przed="UPDATE ogloszenie SET uzytkownik_id = 2 WHERE id = 1",
        ),
    ),
)

kryterium(
    "A.1.5",
    "Zapytanie 3: utworzenie użytkownika moderator na localhost z hasłem qwerty",
    wszystkie(
        zapytanie(3, sql_zawiera=[r"CREATE\s+USER", r"moderator", r"qwerty"]),
        sql_uzytkownik("moderator", host="localhost"),
        sql_haslo("moderator", "qwerty"),
    ),
)

kryterium(
    "A.1.6",
    "Zapytanie 4: nadanie użytkownikowi moderator praw SELECT i DELETE do tabeli ogloszenie",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"GRANT", r"moderator"]),
        sql_uprawnienia(
            "moderator",
            ["SELECT", "DELETE"],
            tabela="ogloszenie",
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

s = pobierz_php("ogloszenia.php")

b_baner = blok(s, zawiera_selektor="h1")
b_lewy = blok(s, zawiera_selektor="table")
b_prawy = blok(s, zawiera_tekst="Ogłoszenia kategorii książki")
b_stopka = blok(s, zawiera_tekst="Portal ogłoszeniowy opracował")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "A.2.1",
    "Grafika ksiazki.jpg przeskalowana do wymiarów 200x300 px (format JPG)",
    obraz("ksiazki.jpg", szerokosc=200, wysokosc=300, tolerancja=0, format="JPG"),
)

kryterium(
    "A.2.2",
    "Plik ogloszenia.php istnieje i ma zadeklarowane kodowanie polskich znaków (HTML5)",
    wszystkie(
        plik_istnieje("ogloszenia.php"),
        html5(s, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
    ),
)

kryterium(
    "A.2.3",
    "Tytuł strony: 'Portal ogłoszeniowy'",
    html_tytul(s, "Portal ogłoszeniowy"),
)

kryterium(
    "A.2.4",
    "Arkusz stylów styl1.css podpięty i jest jedynym źródłem formatowania",
    html_arkusz_css(s, "styl1.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

kryterium(
    "A.2.5",
    "Podział strony na 4 bloki (baner, panel lewy, panel prawy, stopka) znacznikami sekcji",
    _rozne_bloki(b_baner, b_lewy, b_prawy, b_stopka),
)

recznie("A.2.6", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "A.2.7",
    "Baner: nagłówek h1 'Portal Ogłoszeniowy'",
    html_tekst(b_baner, "h1", "Portal Ogłoszeniowy"),
)

kryterium(
    "A.2.8",
    "Panel lewy: h2 'Kategorie ogłoszeń', lista ol (Książki, Muzyka, Filmy), obraz ksiazki.jpg z alt",
    wszystkie(
        html_tekst(b_lewy, "h2", "Kategorie ogłoszeń"),
        html_wartosci(b_lewy, "ol li", ["Książki", "Muzyka", "Filmy"]),
        html_znacznik(b_lewy, "img", {"src": "ksiazki.jpg", "alt": "Kupię / sprzedam książkę"}),
    ),
)


def _sprawdz_tabele_lewa():
    if b_lewy.tag is None:
        return False, "nie znaleziono panelu lewego"
    tab = b_lewy.tag.find("table")
    if not tab:
        return False, "brak tabeli w panelu lewym"
    wiersze = tab.find_all("tr")
    if len(wiersze) != 4:
        return False, f"tabela ma {len(wiersze)} wierszy, oczekiwano 4"
    kom0 = wiersze[0].find_all(["td", "th"], recursive=False)
    if len(kom0) != 3:
        return False, f"pierwszy wiersz ma {len(kom0)} kolumn, oczekiwano 3"
    scalone = tab.find(["td", "th"], attrs={"rowspan": "3"})
    if not scalone:
        return False, "brak komórki ze scalonymi 3 wierszami (rowspan='3')"
    return True, ""


kryterium(
    "A.2.9",
    "Panel lewy: tabela 3x4 ze scalonymi 3 wierszami w ostatniej kolumnie (Tabela 1)",
    wszystkie(
        _sprawdz_tabele_lewa(),
        html_wiersze_tabeli(
            b_lewy,
            [
                ("Liczba ogłoszeń", "Cena ogłoszenia", "Bonus"),
                (re.compile(r"^1 ?[-–] ?10$"), "1 PLN", "Subskrypcja newslettera to upust 0,20 PLN na ogłoszenie"),
                (re.compile(r"^11 ?[-–] ?50$"), "0,80 PLN"),
                ("51 i więcej", "0,60 PLN"),
            ],
            tylko_te=True,
        ),
    ),
)

kryterium(
    "A.2.10",
    "Panel prawy: nagłówek h2 'Ogłoszenia kategorii książki'",
    html_tekst(b_prawy, "h2", "Ogłoszenia kategorii książki"),
)


def _sprawdz_stopke():
    if b_stopka.tag is None:
        return False, "nie znaleziono stopki"
    txt = b_stopka.tag.get_text(" ", strip=True)
    if normalizuj_tekst("Portal ogłoszeniowy opracował:") not in normalizuj_tekst(txt):
        return False, f"w stopce brak napisu 'Portal ogłoszeniowy opracował:' (jest: {txt!r})"
    po_dwukropku = txt.split(":", 1)[1].strip() if ":" in txt else ""
    if not po_dwukropku:
        return False, "w stopce brak numeru PESEL / danych autora po dwukropku"
    return True, ""


kryterium(
    "A.2.11",
    "Stopka: napis 'Portal ogłoszeniowy opracował:' i numer PESEL / autor",
    _sprawdz_stopke(),
)

# ---------------------------------------------------------------------------
# A.3 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "A.3.1",
    "Baner: tło #40271A, kolor czcionki biały, Tahoma, wyśrodkowanie, wysokość 80px",
    wszystkie(
        css_dla("styl1.css", b_baner, "background-color", "#40271A"),
        css_dla("styl1.css", b_baner, "color", "white"),
        css_dla("styl1.css", b_baner, "font-family", "Tahoma"),
        css_dla("styl1.css", b_baner, "text-align", "center"),
        css_dla("styl1.css", b_baner, "height", "80px"),
    ),
)

kryterium(
    "A.3.2",
    "Panel lewy: tło #DBB29C, szerokość 40%, wysokość 700px",
    wszystkie(
        css_dla("styl1.css", b_lewy, "background-color", "#DBB29C"),
        css_dla("styl1.css", b_lewy, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl1.css", b_lewy, "height", "700px"),
    ),
)

kryterium(
    "A.3.3",
    "Panel prawy: tło #FFE3D4, szerokość 60%, wysokość 700px",
    wszystkie(
        css_dla("styl1.css", b_prawy, "background-color", "#FFE3D4"),
        css_dla("styl1.css", b_prawy, "width", "60%", akceptuj_flex_grid=True),
        css_dla("styl1.css", b_prawy, "height", "700px"),
    ),
)

kryterium(
    "A.3.4",
    "Stopka: tło #40271A, kolor czcionki biały, wyrównanie tekstu do prawej",
    wszystkie(
        css_dla("styl1.css", b_stopka, "background-color", "#40271A"),
        css_dla("styl1.css", b_stopka, "color", "white"),
        css_dla("styl1.css", b_stopka, "text-align", "right"),
    ),
)

kryterium(
    "A.3.5",
    "Tabela i komórki: border 1px dashed brown, width 500px, margin 10px, text-align center",
    wszystkie(
        css("styl1.css", "table", "border", "1px dashed brown"),
        css("styl1.css", "td", "border", "1px dashed brown"),
        css("styl1.css", "table", "width", "500px"),
        css("styl1.css", "table", "margin", "10px"),
        css("styl1.css", "table", "text-align", "center"),
    ),
)

kryterium(
    "A.3.6",
    "Obraz (img): marginesy wewnętrzne 30px",
    css("styl1.css", "img", "padding", "30px"),
)

kryterium(
    "A.3.7",
    "Lista numerowana (ol): styl punktora cyfry rzymskie wielkie (upper-roman)",
    ktorykolwiek(
        css("styl1.css", "ol", "list-style-type", "upper-roman"),
        css("styl1.css", "ol", "list-style", "upper-roman"),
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
        php_polaczenie("ogloszenia.php", "ogloszenia", wymagaj_localhost_root=True),
    ),
)

kryterium(
    "A.4.2",
    "Skrypt wysyła zapytanie 1 (kategoria 1) i zmodyfikowane zapytanie 2 (telefon dla id ogłoszenia)",
    wszystkie(
        kod_php("ogloszenia.php", r"SELECT.+id.+tytul.+tresc.+FROM\s+`?ogloszenie`?.+kategoria\s*=\s*1"),
        kod_php("ogloszenia.php", r"SELECT.+telefon.+FROM.+(?:uzytkownik|ogloszenie).+WHERE"),
    ),
)


# Ta sama strona po zmianie danych: ogłoszenia i telefony mają pochodzić z bazy
wykonaj_sql(
    "UPDATE ogloszenie SET uzytkownik_id = 2 WHERE id = 1; UPDATE ogloszenie SET kategoria = 2 WHERE id = 2; "
    "UPDATE ogloszenie SET kategoria = 1 WHERE id = 5; UPDATE uzytkownik SET telefon = '609609609' WHERE id = 2"
)
s2 = pobierz_php("ogloszenia.php")
wykonaj_sql(
    "UPDATE ogloszenie SET uzytkownik_id = 1 WHERE id = 1; UPDATE ogloszenie SET kategoria = 1 WHERE id = 2; "
    "UPDATE ogloszenie SET kategoria = 2 WHERE id = 5; UPDATE uzytkownik SET telefon = '608608608' WHERE id = 2"
)
b_prawy2 = blok(s2, zawiera_tekst="Ogłoszenia kategorii książki")

OGLOSZENIA = [
    ("1 Daniel Craig. Biografia", "Biografia Daniela Craiga, niedrogo sprzedam", "601601601"),
    ("2 Selekcja", 'Sprzedam: "Selekcja" J. Kellermana, niezniszczona', "601601601"),
    ("3 Buick", "Sprzedam horror Stephena Kinga w dobrym stanie", "608608608"),
    ("4 Tytus, Romek i Atomek", "Ks. IV do sprzedania, stan dobry", "608608608"),
]
OGLOSZENIA2 = [
    ("1 Daniel Craig. Biografia", "Biografia Daniela Craiga, niedrogo sprzedam", "609609609"),
    ("3 Buick", "Sprzedam horror Stephena Kinga w dobrym stanie", "609609609"),
    ("4 Tytus, Romek i Atomek", "Ks. IV do sprzedania, stan dobry", "609609609"),
    ("5 Imagine Dragons", "Sprzedam dwa CD Imagine Dragons", "609609609"),
]


def _ma_ogloszenia(b, ogloszenia):
    """Czy w panelu są kolejno, dla każdego ogłoszenia: h3 (id i tytuł), p (treść), p (telefon) - i nic więcej?"""
    znaczniki, teksty = [], []
    for tytul, tresc, telefon in ogloszenia:
        znaczniki += ["h3", "p", "p"]
        teksty += [tytul, tresc, re.compile(rf"^telefon kontaktowy: ?{telefon}$", re.I)]
    if b.tag is None:
        return False, "nie znaleziono panelu prawego"
    jest = [el.name for el in b.tag.select("h3, p")]
    if jest != znaczniki:
        return False, f"kolejność znaczników w panelu prawym: {', '.join(jest) or 'brak'}, oczekiwano {', '.join(znaczniki)}"
    return html_wartosci(b, "h3, p", teksty)


kryterium(
    "A.4.3",
    "Skrypt wyświetla 4 ogłoszenia kategorii książki: h3 (id i tytuł), p (treść), p (telefon kontaktowy)",
    wszystkie(_ma_ogloszenia(b_prawy, OGLOSZENIA), _ma_ogloszenia(b_prawy2, OGLOSZENIA2)),
)

kryterium(
    "A.4.4",
    "Skrypt zamyka połączenie z serwerem bazy danych",
    php_zamkniecie("ogloszenia.php"),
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
