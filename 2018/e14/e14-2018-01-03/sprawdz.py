"""Sprawdzarka e14-2018-01-03.

Brak oficjalnych zasad oceniania – kryteria wynikają z treści arkusza (numeracja A.1, A.2, ...):
A.1 operacje na bazie danych, A.2 witryna internetowa, A.3 styl CSS, A.4 skrypt połączenia z bazą.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2018-01-03", baza="ogloszenia", import_sql="baza.sql", uzytkownicy=["andrzej"], bez_komentarzy=True)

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
    "Zapytanie 1: wstawienie rekordu (uzytkownik_id=1, kategoria=2, podkategoria=0, 'Celine Dion', 'Sprzedam CD piosenkarki')",
    wszystkie(
        zapytanie(1, sql_zawiera=[r"INSERT\s+INTO", r"ogloszenie"]),
        sql_sprawdz(
            "SELECT id, uzytkownik_id, kategoria, podkategoria, tytul, tresc FROM ogloszenie WHERE tytul = 'Celine Dion'",
            wierszy=1,
            zawiera_wiersz=(6, 1, 2, 0, "Celine Dion", "Sprzedam CD piosenkarki"),
        ),
        # po dodaniu rekordu o id = 10 automatyczny klucz to 11, a wpisany ręcznie dalej 6
        zapytanie_jak_wzor(
            1,
            "INSERT INTO ogloszenie (uzytkownik_id, kategoria, podkategoria, tytul, tresc) "
            "VALUES (1, 2, 0, 'Celine Dion', 'Sprzedam CD piosenkarki')",
            przed="INSERT INTO ogloszenie VALUES (10, 2, 2, 0, 'Inne', 'Inna')",
        ),
    ),
)

kryterium(
    "A.1.4",
    "Zapytanie 2: tytul i tresc ogłoszeń dla kategoria=1 i podkategoria=13 (Selekcja, Buick)",
    wszystkie(
        zapytanie(
            2,
            wierszy=2,
            kolumn=2,
            nazwy_kolumn=["tytul", "tresc"],
            wszystkie_wiersze=[
                ("Selekcja", 'Sprzedam: "Selekcja" J. Kellermana, niezniszczona'),
                ("Buick", "Sprzedam horror Stephena Kinga w dobrym stanie"),
            ],
            kolejnosc=False,
        ),
        # w danych z arkusza podkategoria 13 jest tylko w kategorii 1
        zapytanie_jak_wzor(
            2,
            "SELECT tytul, tresc FROM ogloszenie WHERE kategoria = 1 AND podkategoria = 13",
            przed="UPDATE ogloszenie SET kategoria = 2 WHERE id = 2; UPDATE ogloszenie SET podkategoria = 13 WHERE id = 1",
        ),
    ),
)

kryterium(
    "A.1.5",
    "Zapytanie 3: utworzenie użytkownika andrzej na localhost z hasłem xsw23",
    wszystkie(
        zapytanie(3, sql_zawiera=[r"CREATE\s+USER", r"andrzej", r"xsw23"]),
        sql_uzytkownik("andrzej", host="localhost"),
        sql_haslo("andrzej", "xsw23"),
    ),
)

kryterium(
    "A.1.6",
    "Zapytanie 4: nadanie użytkownikowi andrzej praw SELECT i ALTER do tabeli ogloszenie",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"GRANT", r"andrzej"]),
        sql_uprawnienia(
            "andrzej",
            ["SELECT", "ALTER"],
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

b_baner = blok("formularz.html", zawiera_selektor="h1")
b_lewy = blok("formularz.html", zawiera_selektor="img[src='ksiazki.jpg']")
b_prawy = blok("formularz.html", zawiera_selektor="form")
b_stopka = blok("formularz.html", zawiera_tekst="Portal ogłoszeniowy opracował")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "A.2.1",
    "Grafika ksiazki.jpg przeskalowana do wymiarów 190x285 px (format JPG)",
    obraz("ksiazki.jpg", szerokosc=190, wysokosc=285, tolerancja=0, format="JPG"),
)

kryterium(
    "A.2.2",
    "Plik formularz.html istnieje i ma zadeklarowane kodowanie polskich znaków (HTML5)",
    wszystkie(
        plik_istnieje("formularz.html"),
        html5("formularz.html", wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
    ),
)

kryterium(
    "A.2.3",
    "Tytuł strony: 'Dodaj ogłoszenie'",
    html_tytul("formularz.html", "Dodaj ogłoszenie"),
)

kryterium(
    "A.2.4",
    "Arkusz stylów styl3.css podpięty i jest jedynym źródłem formatowania",
    html_arkusz_css("formularz.html", "styl3.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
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
    "Panel lewy: h2 'Kategorie' + ol (3 el.), h2 'Podkategorie' + ol (4 el.)",
    wszystkie(
        html_element(b_lewy, "ol", dokladnie=2),
        html_wartosci(
            b_lewy,
            "h2, ol li",
            ["Kategorie", "Książki", "Muzyka", "Filmy", "Podkategorie", "Romans", "Biografia", "Kryminał", "Komiks"],
        ),
    ),
)

kryterium(
    "A.2.9",
    "Panel lewy: obraz ksiazki.jpg z alt 'Dodaj ogłoszenie' oraz link 'Pobierz kwerendy' do kwerendy.txt",
    wszystkie(
        html_znacznik(b_lewy, "img", {"src": "ksiazki.jpg", "alt": "Dodaj ogłoszenie"}),
        html_link(b_lewy, href="kwerendy.txt", tekst="Pobierz kwerendy", wzgledna=True),
    ),
)


def _sprawdz_formularz_prawy():
    if b_prawy.tag is None:
        return False, "nie znaleziono panelu prawego"
    form = b_prawy.tag.find("form")
    if not form:
        return False, "brak formularza w panelu prawym"
    action = (form.get("action") or "").strip().lstrip("./")
    if action != "dodajRekord.php":
        return False, f"action formularza to {action!r}, oczekiwano 'dodajRekord.php'"
    metoda = (form.get("method") or "get").strip().lower()
    if metoda != "post":
        return False, f"metoda formularza to {metoda!r}, oczekiwano 'post'"
    numery = form.select("input[type='number']")
    if len(numery) < 2:
        return False, f"znaleziono {len(numery)} pól input[type=number], oczekiwano 2"
    tekstowe = [
        el for el in form.select("input")
        if (el.get("type") or "text").strip().lower() == "text"
    ]
    if not tekstowe:
        return False, "brak pola tekstowego na tytuł"
    ta = form.find("textarea")
    if not ta:
        return False, "brak pola textarea na treść"
    if str(ta.get("rows", "")).strip() != "10" or str(ta.get("cols", "")).strip() != "40":
        return False, f"textarea ma rows={ta.get('rows')!r}, cols={ta.get('cols')!r}, oczekiwano rows='10', cols='40'"
    # Przycisk reset WYCZYŚĆ
    ma_reset = False
    for el in form.select("input[type='reset'], button[type='reset']"):
        et = el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(et) == normalizuj_tekst("WYCZYŚĆ"):
            ma_reset = True
            break
    if not ma_reset:
        return False, "brak przycisku reset 'WYCZYŚĆ'"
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
    "A.2.10",
    "Panel prawy: h2 'Anna Kowalska – dodanie ogłoszenia', formularz POST -> dodajRekord.php z polami i przyciskami",
    wszystkie(
        ktorykolwiek(
            html_tekst(b_prawy, "h2", "Anna Kowalska – dodanie ogłoszenia"),
            html_tekst(b_prawy, "h2", "Anna Kowalska - dodanie ogłoszenia"),
        ),
        _sprawdz_formularz_prawy(),
        _podpisy_pol(b_prawy, ["Kategoria", "Podkategoria", "Tytuł", "Treść"]),
        html_przycisk_submit(b_prawy, tekst="ZAPISZ"),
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
    "A.2.11",
    "Stopka: napis 'Portal ogłoszeniowy opracował:' i numer PESEL / autor",
    _sprawdz_stopke(),
)

# ---------------------------------------------------------------------------
# A.3 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "A.3.1",
    "Baner: tło #00839C, kolor czcionki biały, Tahoma, wyśrodkowanie, wysokość 80px",
    wszystkie(
        css_dla("styl3.css", b_baner, "background-color", "#00839C"),
        css_dla("styl3.css", b_baner, "color", "white"),
        css_dla("styl3.css", b_baner, "font-family", "Tahoma"),
        css_dla("styl3.css", b_baner, "text-align", "center"),
        css_dla("styl3.css", b_baner, "height", "80px"),
    ),
)

kryterium(
    "A.3.2",
    "Panel lewy: tło #20D9FB, szerokość 30%, wysokość 750px",
    wszystkie(
        css_dla("styl3.css", b_lewy, "background-color", "#20D9FB"),
        css_dla("styl3.css", b_lewy, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_lewy, "height", "750px"),
    ),
)

kryterium(
    "A.3.3",
    "Panel prawy: tło #00BDE2, szerokość 70%, wysokość 750px",
    wszystkie(
        css_dla("styl3.css", b_prawy, "background-color", "#00BDE2"),
        css_dla("styl3.css", b_prawy, "width", "70%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_prawy, "height", "750px"),
    ),
)

kryterium(
    "A.3.4",
    "Stopka: tło #00839C, kolor czcionki biały, wyrównanie tekstu do prawej",
    wszystkie(
        css_dla("styl3.css", b_stopka, "background-color", "#00839C"),
        css_dla("styl3.css", b_stopka, "color", "white"),
        css_dla("styl3.css", b_stopka, "text-align", "right"),
    ),
)

kryterium(
    "A.3.5",
    "Obraz (img): padding 30px, border 2px solid blue",
    wszystkie(
        css("styl3.css", "img", "padding", "30px"),
        css("styl3.css", "img", "border", "2px solid blue"),
    ),
)

kryterium(
    "A.3.6",
    "Odsyłacz: niewybrany (a / a:link) czarny, wybrany (a:visited) biały",
    wszystkie(
        css("styl3.css", ("a", "a:link"), "color", "black"),
        css("styl3.css", "a:visited", "color", "white"),
    ),
)

kryterium(
    "A.3.7",
    "Przyciski submit i reset: tło niebieskie, czcionka biała, bez obramowania, margin 20px",
    wszystkie(
        css_dla("styl3.css", b_prawy, "background-color", "blue", selektor_html="input[type='submit'], button[type='submit']"),
        css_dla("styl3.css", b_prawy, "color", "white", selektor_html="input[type='submit'], button[type='submit']"),
        ktorykolwiek(
            css_dla("styl3.css", b_prawy, "border", "none", selektor_html="input[type='submit'], button[type='submit']"),
            css_dla("styl3.css", b_prawy, "border", "0", selektor_html="input[type='submit'], button[type='submit']"),
        ),
        css_dla("styl3.css", b_prawy, "margin", "20px", selektor_html="input[type='submit'], button[type='submit']"),
        css_dla("styl3.css", b_prawy, "background-color", "blue", selektor_html="input[type='reset'], button[type='reset']"),
        css_dla("styl3.css", b_prawy, "color", "white", selektor_html="input[type='reset'], button[type='reset']"),
        ktorykolwiek(
            css_dla("styl3.css", b_prawy, "border", "none", selektor_html="input[type='reset'], button[type='reset']"),
            css_dla("styl3.css", b_prawy, "border", "0", selektor_html="input[type='reset'], button[type='reset']"),
        ),
        css_dla("styl3.css", b_prawy, "margin", "20px", selektor_html="input[type='reset'], button[type='reset']"),
    ),
)

# ---------------------------------------------------------------------------
# A.4 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

s_dodaj = wyslij_formularz(
    "formularz.html",
    ["2", "12", "Testowy tytul ogloszenia", "Testowa tresc nowego ogloszenia"],
)

kryterium(
    "A.4.1",
    "Plik dodajRekord.php istnieje, działa bez błędów i łączy się z bazą ogloszenia (localhost, root)",
    wszystkie(
        plik_istnieje("dodajRekord.php"),
        php_ok(s_dodaj),
        php_polaczenie("dodajRekord.php", "ogloszenia", wymagaj_localhost_root=True),
    ),
)

kryterium(
    "A.4.2",
    "Skrypt pobiera dane z formularza POST i wstawia nowy rekord do tabeli ogloszenie z uzytkownik_id=1",
    wszystkie(
        kod_php("dodajRekord.php", r"\$_POST"),
        kod_php("dodajRekord.php", r"INSERT\s+INTO\s+`?ogloszenie`?"),
        sql_sprawdz(
            "SELECT uzytkownik_id, kategoria, podkategoria, tytul, tresc FROM ogloszenie WHERE tytul = 'Testowy tytul ogloszenia'",
            wierszy=1,
            zawiera_wiersz=(1, 2, 12, "Testowy tytul ogloszenia", "Testowa tresc nowego ogloszenia"),
        ),
    ),
)

kryterium(
    "A.4.3",
    "Skrypt zamyka połączenie z serwerem bazy danych",
    php_zamkniecie("dodajRekord.php"),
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
