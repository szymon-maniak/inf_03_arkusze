"""Sprawdzarka e14-2018-01-04.

Brak oficjalnych zasad oceniania – kryteria wynikają z treści arkusza (numeracja A.1, A.2, ...):
A.1 operacje na bazie danych, A.2 witryna internetowa, A.3 styl CSS, A.4 skrypt połączenia z bazą.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2018-01-04", baza="ogloszenia", import_sql="baza.sql", uzytkownicy=["jolanta"], bez_komentarzy=True)

# ---------------------------------------------------------------------------
# A.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("A.1.1", "Import tabel z baza.sql do bazy ogloszenia udokumentowany zrzutem dane.jpg")

kryterium(
    "A.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "A.1.3",
    "Zapytanie 1: wstawienie użytkownika (Jolanta Jasny, 600600600, jolanta@poczta.pl) z auto ID",
    wszystkie(
        zapytanie(1, sql_zawiera=[r"INSERT\s+INTO", r"uzytkownik"]),
        sql_sprawdz(
            "SELECT id, imie, nazwisko, telefon, email FROM uzytkownik WHERE email = 'jolanta@poczta.pl'",
            wierszy=1,
            zawiera_wiersz=(3, "Jolanta", "Jasny", "600600600", "jolanta@poczta.pl"),
        ),
        # po dodaniu rekordu o id = 10 automatyczny klucz to 11, a wpisany ręcznie dalej 3
        zapytanie_jak_wzor(
            1,
            "INSERT INTO uzytkownik (imie, nazwisko, telefon, email) VALUES ('Jolanta', 'Jasny', '600600600', 'jolanta@poczta.pl')",
            przed="INSERT INTO uzytkownik VALUES (10, 'Adam', 'Kot', '700700700', 'adam@poczta.pl')",
        ),
    ),
)

kryterium(
    "A.1.4",
    "Zapytanie 2: tytul, tresc, podkategoria ogłoszeń użytkownika id=1 z kategorii 1 (2 rekordy)",
    wszystkie(
        zapytanie(
            2,
            wierszy=2,
            kolumn=3,
            nazwy_kolumn=["tytul", "tresc", "podkategoria"],
            wszystkie_wiersze=[
                ("Daniel Craig. Biografia", "Biografia Daniela Craiga, niedrogo sprzedam", 12),
                ("Selekcja", 'Sprzedam: "Selekcja" J. Kellermana, niezniszczona', 13),
            ],
            kolejnosc=False,
        ),
        # w danych z arkusza użytkownik 1 ma ogłoszenia tylko z kategorii 1
        zapytanie_jak_wzor(
            2,
            "SELECT tytul, tresc, podkategoria FROM ogloszenie WHERE uzytkownik_id = 1 AND kategoria = 1",
            przed="UPDATE ogloszenie SET kategoria = 2 WHERE id = 1; UPDATE ogloszenie SET uzytkownik_id = 1 WHERE id = 4",
        ),
    ),
)

kryterium(
    "A.1.5",
    "Zapytanie 3: utworzenie użytkownika jolanta na localhost z hasłem jol1@",
    wszystkie(
        zapytanie(3, sql_zawiera=[r"CREATE\s+USER", r"jolanta", r"jol1@"]),
        sql_uzytkownik("jolanta", host="localhost"),
        sql_haslo("jolanta", "jol1@"),
    ),
)

kryterium(
    "A.1.6",
    "Zapytanie 4: nadanie użytkownikowi jolanta praw SELECT i UPDATE do tabeli uzytkownik",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"GRANT", r"jolanta"]),
        sql_uprawnienia(
            "jolanta",
            ["SELECT", "UPDATE"],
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

b_baner = blok("rejestracja.html", zawiera_selektor="h2")
b_lewy = blok("rejestracja.html", zawiera_selektor="form")
b_prawy = blok("rejestracja.html", zawiera_selektor="img[src='ksiazki.jpg']")
b_stopka = blok("rejestracja.html", zawiera_tekst="Portal ogłoszeniowy opracował")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "A.2.1",
    "Grafika ksiazki.jpg przeskalowana do wymiarów 150x225 px (format JPG)",
    obraz("ksiazki.jpg", szerokosc=150, wysokosc=225, tolerancja=0, format="JPG"),
)

kryterium(
    "A.2.2",
    "Plik rejestracja.html istnieje i ma zadeklarowane kodowanie polskich znaków (HTML5)",
    wszystkie(
        plik_istnieje("rejestracja.html"),
        html5("rejestracja.html", wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
    ),
)

kryterium(
    "A.2.3",
    "Tytuł strony: 'Dodaj Użytkownika'",
    html_tytul("rejestracja.html", "Dodaj Użytkownika"),
)

kryterium(
    "A.2.4",
    "Arkusz stylów styl4.css podpięty i jest jedynym źródłem formatowania",
    html_arkusz_css("rejestracja.html", "styl4.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

kryterium(
    "A.2.5",
    "Podział strony na 4 bloki (baner, panel lewy, panel prawy, stopka) znacznikami sekcji",
    _rozne_bloki(b_baner, b_lewy, b_prawy, b_stopka),
)

recznie("A.2.6", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "A.2.7",
    "Baner: nagłówek h2 'Rejestracja użytkownika'",
    html_tekst(b_baner, "h2", "Rejestracja użytkownika"),
)


def _sprawdz_formularz_lewy():
    if b_lewy.tag is None:
        return False, "nie znaleziono panelu lewego"
    form = b_lewy.tag.find("form")
    if not form:
        return False, "brak formularza w panelu lewym"
    action = (form.get("action") or "").strip().lstrip("./")
    if action != "dodajDane.php":
        return False, f"action formularza to {action!r}, oczekiwano 'dodajDane.php'"
    metoda = (form.get("method") or "get").strip().lower()
    if metoda != "post":
        return False, f"metoda formularza to {metoda!r}, oczekiwano 'post'"
    pola = [
        el for el in form.select("input")
        if (el.get("type") or "text").strip().lower() not in ("submit", "reset", "button", "image", "hidden")
    ]
    if len(pola) != 4:
        return False, f"znaleziono {len(pola)} pól wejściowych, oczekiwano 4 (Imię, Nazwisko, Telefon, Email)"
    if str(pola[1].get("size", "")).strip() != "40":
        return False, f"pole Nazwisko ma size={pola[1].get('size')!r}, oczekiwano '40'"
    if str(pola[3].get("size", "")).strip() != "40":
        return False, f"pole Email ma size={pola[3].get('size')!r}, oczekiwano '40'"
    ma_reset = False
    for el in form.select("input[type='reset'], button[type='reset']"):
        et = el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(et) == normalizuj_tekst("CZYŚĆ"):
            ma_reset = True
            break
    if not ma_reset:
        return False, "brak przycisku reset 'CZYŚĆ'"
    return True, ""


def _podpisy_pol(b, podpisy):
    """Czy bezpośrednio przed kolejnymi polami formularza są kolejne podpisy z obrazu 2 (np. "Tytuł:")?"""
    form = b.tag.find("form") if b.tag is not None else None
    if form is None:
        return False, "brak formularza"
    przed, tekst = [], ""
    for el in form.descendants:
        if getattr(el, "name", None) in ("input", "textarea", "select"):
            if (el.get("type") or "text").strip().lower() not in ("submit", "reset", "button", "image", "hidden"):
                przed.append(normalizuj_tekst(tekst))
            tekst = ""
        elif type(el) is NavigableString and el.parent.name != "textarea":
            tekst += f" {el}"
    if len(przed) != len(podpisy):
        return False, f"formularz ma {len(przed)} pól, oczekiwano {len(podpisy)}"
    for nr, (jest, podpis) in enumerate(zip(przed, podpisy), start=1):
        if not re.search(rf"(?:^|\W){re.escape(normalizuj_tekst(podpis))} ?:?$", jest):
            return False, f"przed polem nr {nr} brak podpisu '{podpis}:' (jest: {jest!r})"
    return True, ""


kryterium(
    "A.2.8",
    "Panel lewy: h3 'Wpisz swoje dane', formularz POST -> dodajDane.php (4 pola, Nazwisko i Email size=40, CZYŚĆ, WYŚLIJ)",
    wszystkie(
        html_tekst(b_lewy, "h3", "Wpisz swoje dane"),
        _sprawdz_formularz_lewy(),
        _podpisy_pol(b_lewy, ["Imię", "Nazwisko", "telefon", "email"]),
        html_przycisk_submit(b_lewy, tekst="WYŚLIJ"),
    ),
)

kryterium(
    "A.2.9",
    "Panel prawy: obraz ksiazki.jpg (alt 'sprzedaj książkę'), link 'kwerendy SQL', h3 Kategorie/Podkategorie i 2 listy ul",
    wszystkie(
        html_znacznik(b_prawy, "img", {"src": "ksiazki.jpg", "alt": "sprzedaj książkę"}),
        html_link(b_prawy, href="kwerendy.txt", tekst="kwerendy SQL", wzgledna=True),
        html_element(b_prawy, "ul", dokladnie=2),
        html_wartosci(
            b_prawy,
            "h3, ul li",
            ["Kategorie", "Książki", "Muzyka", "Filmy", "Podkategorie", "Biografia", "Kryminał", "Komiks"],
        ),
    ),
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
    "A.2.10",
    "Stopka: napis 'Portal ogłoszeniowy opracował:' i numer PESEL / autor",
    _sprawdz_stopke(),
)

# ---------------------------------------------------------------------------
# A.3 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "A.3.1",
    "Baner: tło #301B5E, kolor czcionki biały, Arial, wysokość 60px, padding 20px",
    wszystkie(
        css_dla("styl4.css", b_baner, "background-color", "#301B5E"),
        css_dla("styl4.css", b_baner, "color", "white"),
        css_dla("styl4.css", b_baner, "font-family", "Arial"),
        css_dla("styl4.css", b_baner, "height", "60px"),
        css_dla("styl4.css", b_baner, "padding", "20px"),
    ),
)

kryterium(
    "A.3.2",
    "Panel lewy: tło #0193DA, szerokość 60%, wysokość 700px",
    wszystkie(
        css_dla("styl4.css", b_lewy, "background-color", "#0193DA"),
        css_dla("styl4.css", b_lewy, "width", "60%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_lewy, "height", "700px"),
    ),
)

kryterium(
    "A.3.3",
    "Panel prawy: tło #2DAFEE, szerokość 40%, wysokość 700px, wyśrodkowanie tekstu",
    wszystkie(
        css_dla("styl4.css", b_prawy, "background-color", "#2DAFEE"),
        css_dla("styl4.css", b_prawy, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_prawy, "height", "700px"),
        css_dla("styl4.css", b_prawy, "text-align", "center"),
    ),
)

kryterium(
    "A.3.4",
    "Stopka: tło #301B5E, kolor czcionki biały, wyśrodkowanie tekstu",
    wszystkie(
        css_dla("styl4.css", b_stopka, "background-color", "#301B5E"),
        css_dla("styl4.css", b_stopka, "color", "white"),
        css_dla("styl4.css", b_stopka, "text-align", "center"),
    ),
)

kryterium(
    "A.3.5",
    "Obraz (img): padding 20px, border 1px dotted orange",
    wszystkie(
        css("styl4.css", "img", "padding", "20px"),
        css("styl4.css", "img", "border", "1px dotted orange"),
    ),
)

kryterium(
    "A.3.6",
    "Odsyłacz: niewybrany (a / a:link) biały, po najechaniu (a:hover) czerwony",
    wszystkie(
        css("styl4.css", ("a", "a:link"), "color", "white"),
        css("styl4.css", "a:hover", "color", "red"),
    ),
)

kryterium(
    "A.3.7",
    "Przyciski submit i reset: tło pomarańczowe, czcionka biała, bez obramowania, padding 20px",
    wszystkie(
        css_dla("styl4.css", b_lewy, "background-color", "orange", selektor_html="input[type='submit'], button[type='submit']"),
        css_dla("styl4.css", b_lewy, "color", "white", selektor_html="input[type='submit'], button[type='submit']"),
        ktorykolwiek(
            css_dla("styl4.css", b_lewy, "border", "none", selektor_html="input[type='submit'], button[type='submit']"),
            css_dla("styl4.css", b_lewy, "border", "0", selektor_html="input[type='submit'], button[type='submit']"),
        ),
        css_dla("styl4.css", b_lewy, "padding", "20px", selektor_html="input[type='submit'], button[type='submit']"),
        css_dla("styl4.css", b_lewy, "background-color", "orange", selektor_html="input[type='reset'], button[type='reset']"),
        css_dla("styl4.css", b_lewy, "color", "white", selektor_html="input[type='reset'], button[type='reset']"),
        ktorykolwiek(
            css_dla("styl4.css", b_lewy, "border", "none", selektor_html="input[type='reset'], button[type='reset']"),
            css_dla("styl4.css", b_lewy, "border", "0", selektor_html="input[type='reset'], button[type='reset']"),
        ),
        css_dla("styl4.css", b_lewy, "padding", "20px", selektor_html="input[type='reset'], button[type='reset']"),
    ),
)

# ---------------------------------------------------------------------------
# A.4 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

s_dodaj = wyslij_formularz(
    "rejestracja.html",
    ["Piotr", "Testowy", "505505505", "piotr.testowy@poczta.pl"],
)

kryterium(
    "A.4.1",
    "Plik dodajDane.php istnieje, działa bez błędów i łączy się z bazą ogloszenia (localhost, root)",
    wszystkie(
        plik_istnieje("dodajDane.php"),
        php_ok(s_dodaj),
        php_polaczenie("dodajDane.php", "ogloszenia", wymagaj_localhost_root=True),
    ),
)

kryterium(
    "A.4.2",
    "Skrypt pobiera dane z formularza POST i wstawia nowy rekord do tabeli uzytkownik",
    wszystkie(
        kod_php("dodajDane.php", r"\$_POST"),
        kod_php("dodajDane.php", r"INSERT\s+INTO\s+`?uzytkownik`?"),
        sql_sprawdz(
            "SELECT imie, nazwisko, telefon, email FROM uzytkownik WHERE email = 'piotr.testowy@poczta.pl'",
            wierszy=1,
            zawiera_wiersz=("Piotr", "Testowy", "505505505", "piotr.testowy@poczta.pl"),
        ),
    ),
)

kryterium(
    "A.4.3",
    "Skrypt zamyka połączenie z serwerem bazy danych",
    php_zamkniecie("dodajDane.php"),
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
