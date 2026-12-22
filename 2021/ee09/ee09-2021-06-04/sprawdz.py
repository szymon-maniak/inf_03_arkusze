import datetime
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("ee09-2021-06-04", baza="dane4", import_sql="dane.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z dane.sql do bazy dane4 udokumentowany plikiem egzamin.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: id, imie, nazwisko, rok_urodzenia, zdjecie z tabeli osoby, pierwsze 30 wierszy (LIMIT 30)",
    wszystkie(
        zapytanie(
            1,
            wierszy=30,
            kolumn=5,
            nazwy_kolumn=["id", "imie", "nazwisko", "rok_urodzenia", "zdjecie"],
            sql_zawiera=r"\bLIMIT\b",
            pierwszy_wiersz=(2, "Monika", "Kowalska", 1976, "osoba1.jpg"),
        ),
        # 30 wierszy także wtedy, gdy w tabeli brakuje niektórych id
        zapytanie_jak_wzor(
            1,
            "SELECT id, imie, nazwisko, rok_urodzenia, zdjecie FROM osoby LIMIT 30",
            przed="DELETE FROM osoby WHERE id IN (2, 12)",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: imie, nazwisko, rok_urodzenia, opis, zdjecie z osoby i nazwa z hobby dla id = 10 (Roksana Rybnik)",
    wszystkie(
        zapytanie(
            2,
            wierszy=1,
            kolumn=6,
            nazwy_kolumn=["imie", "nazwisko", "rok_urodzenia", "opis", "zdjecie", "nazwa"],
            pierwszy_wiersz=("Roksana", "Rybnik", 1995, "pozdrawiam", "osoba3.jpg", "biegi"),
        ),
        # osoba o id 10 ma inne hobby
        zapytanie_jak_wzor(
            2,
            "SELECT imie, nazwisko, rok_urodzenia, opis, zdjecie, nazwa FROM osoby JOIN hobby ON osoby.Hobby_id = hobby.id WHERE osoby.id = 10",
            przed="UPDATE osoby SET Hobby_id = 8 WHERE id = 10",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: średni, najniższy i najwyższy rok urodzenia z tabeli osoby (ok. 1992.7, 1967, 2009)",
    zapytanie(
        3,
        wierszy=1,
        kolumn=3,
        warunek_wierszy=lambda w: (
            abs(float(w[0][0]) - 1992.7) <= 0.8 and int(w[0][1]) == 1967 and int(w[0][2]) == 2009,
            f"otrzymano {w[0]}, oczekiwano (ok. 1992.7, 1967, 2009)",
        ),
    ),
)

def _tylko_hobby_4():
    """Zapytanie 4 zmienia opis (na dowolny) wszystkich osób z Hobby_id = 4 i nikogo więcej."""
    opisy = sql_wiersze("SELECT opis FROM osoby WHERE Hobby_id = 4")
    if not opisy or opisy[0][0] is None:
        return False, "pole opis dla Hobby_id = 4 jest puste (NULL)"
    return zapytanie_jak_wzor(
        4,
        f"UPDATE osoby SET opis = {sprawdzarka._stan.conn.escape(opisy[0][0])} WHERE Hobby_id = 4",
        przed="UPDATE osoby SET Hobby_id = 4 WHERE id IN (3, 9); UPDATE osoby SET Hobby_id = 2 WHERE id = 25",
    )


kryterium(
    "R.1.6",
    "Zapytanie 4: aktualizacja pola opis w tabeli osoby dla Hobby_id = 4",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"UPDATE\s+`?osoby`?", r"SET\s+`?opis`?\s*=", r"Hobby_id"]),
        sql_sprawdz(
            "SELECT opis FROM osoby WHERE Hobby_id = 4",
            wierszy=1,
            warunek_wierszy=lambda w: (
                w[0][0] is not None and str(w[0][0]) != "Rzym jest cudny!",
                "pole opis dla Hobby_id = 4 nie zostało zaktualizowane",
            ),
        ),
        _tylko_hobby_4(),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("users.php")
s_10 = wyslij_formularz("users.php", ["10"])
s_17 = wyslij_formularz("users.php", ["17"])

b_baner = blok(s, zawiera_tekst="Portal Społecznościowy - panel administratora")
b_lewy = blok(s, zawiera_tekst="Użytkownicy")
b_prawy = blok(s, zawiera_tekst="Podaj id użytkownika")
b_stopka = blok(s, zawiera_tekst="Stronę wykonał")
b_kontener = rodzic(b_stopka, "kontener całej strony")

b_prawy_10 = blok(s_10, zawiera_tekst="Podaj id użytkownika")
b_prawy_17 = blok(s_17, zawiera_tekst="Podaj id użytkownika")

def _widoczna_twarz(plik):
    """Czy plik to kwadratowy (nieściśnięty) kadr oryginału z materialy/ zawierający całą twarz osoby?"""
    lewo, gora, prawo, dol = 107, 52, 165, 118  # twarz na oryginale 300×200 px
    try:
        im = Image.open(sprawdzarka._sciezka_rozwiazania(plik)).convert("L").resize((32, 32), Image.Resampling.BOX)
        oryginal = Image.open(sprawdzarka._stan.folder_materialow / plik).convert("L")
    except OSError as e:
        return False, f"nie można porównać {plik} z oryginałem: {e}"
    roznica = min(
        ImageStat.Stat(ImageChops.difference(im, oryginal.resize((32, 32), Image.Resampling.BOX, box=(x, y, x + bok, y + bok)))).mean[0]
        for bok in range(70, oryginal.height + 1, 5)
        for x in range(max(0, prawo - bok), min(lewo, oryginal.width - bok) + 1, 3)
        for y in range(max(0, dol - bok), min(gora, oryginal.height - bok) + 1, 3)
    )
    # poprawne kadry mają różnicę poniżej 10, a obraz ściśnięty, odbity albo z uciętą twarzą - powyżej 25
    return roznica <= 15, f"{plik} nie jest kadrem 1:1 z widoczną twarzą (obraz ściśnięty albo wykadrowany inny fragment)"


kryterium(
    "R.2.1",
    "Plik osoba1.jpg skadrowany tak, że widać twarz osoby, rozmiar dokładnie 100×100 px (JPEG)",
    wszystkie(
        obraz("osoba1.jpg", szerokosc=100, wysokosc=100, tolerancja=0, format="JPEG"),
        _widoczna_twarz("osoba1.jpg"),
    ),
)

kryterium("R.2.2", "Witrynę zapisano w pliku users.php", plik_istnieje("users.php"))

kryterium("R.2.3", "Zastosowano właściwy standard kodowania polskich znaków", html5(s, wymagaj_lang=False))

kryterium("R.2.4", "Tytuł strony: Panel administratora", html_tytul(s, "Panel administratora"))


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.5",
    "Podział strony na bloki (znaczniki sekcji): baner, lewy, prawy i stopka",
    wszystkie(
        _rozne_bloki(b_baner, b_lewy, b_prawy, b_stopka),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=4),
    ),
)

kryterium(
    "R.2.6",
    "Baner: h3 'Portal Społecznościowy - panel administratora'; lewy: h4 'Użytkownicy'; prawy: h4 'Podaj id użytkownika'",
    wszystkie(
        html_tekst(b_baner, "h3", "Portal Społecznościowy - panel administratora"),
        html_tekst(b_lewy, "h4", "Użytkownicy"),
        html_tekst(b_prawy, "h4", "Podaj id użytkownika"),
    ),
)

kryterium(
    "R.2.7",
    "W bloku prawym formularz <form> z polem edycyjnym i przyciskiem",
    wszystkie(
        html_element(b_prawy, "form"),
        html_element(b_prawy, "form input:not([type='submit']):not([type='button']):not([type='reset'])", min_ile=1),
        html_element(b_prawy, "form button, form input[type='submit'], form input[type='button']", min_ile=1),
    ),
)

kryterium(
    "R.2.8",
    "W stopce napis 'Stronę wykonał: ' i numer PESEL zdającego",
    html_podpis(b_stopka, None, "Stronę wykonał:"),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z Obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'Inne ustawienia' prowadzący do strony settings.html",
    wszystkie(
        html_link(s, href="settings.html", tekst="Inne ustawienia"),
        plik_istnieje("settings.html"),
    ),
)

kryterium(
    "R.3.3",
    "Formularz wysyła dane do tego samego pliku metodą POST",
    html_formularz(b_prawy, metoda="post", ten_sam_plik=True),
)

kryterium(
    "R.3.4",
    "Pole edycyjne typu number oraz przycisk 'ZOBACZ' wysyłający dane z formularza (submit)",
    wszystkie(
        html_atrybut(b_prawy, "form input", "type", "number"),
        html_przycisk_submit(b_prawy, tekst="ZOBACZ"),
    ),
)

kryterium(
    "R.3.5",
    "Zewnętrzny arkusz styl4.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl4.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki Helvetica dla całej strony (*, body, html lub kontener)",
    ktorykolwiek(
        css("styl4.css", ["*", "body", "html"], "font-family", "Helvetica"),
        css_dla("styl4.css", b_kontener, "font-family", "Helvetica"),
    ),
)

kryterium(
    "R.4.2",
    "Tło #AF4448 (baner i stopka) oraz #FFA4A2 (blok lewy i prawy)",
    wszystkie(
        css_dla("styl4.css", b_baner, "background-color", "#AF4448"),
        css_dla("styl4.css", b_stopka, "background-color", "#AF4448"),
        css_dla("styl4.css", b_lewy, "background-color", "#FFA4A2"),
        css_dla("styl4.css", b_prawy, "background-color", "#FFA4A2"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera i stopki",
    wszystkie(
        css_dla("styl4.css", b_baner, "color", "white"),
        css_dla("styl4.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość bloków: baner i stopka 20px, lewy i prawy 650px",
    wszystkie(
        css_dla("styl4.css", b_baner, "height", "20px"),
        css_dla("styl4.css", b_stopka, "height", "20px"),
        css_dla("styl4.css", b_lewy, "height", "650px"),
        css_dla("styl4.css", b_prawy, "height", "650px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość bloków lewego i prawego: 50%",
    wszystkie(
        css_dla("styl4.css", b_lewy, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_prawy, "width", "50%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla banera i stopki",
    wszystkie(
        css_dla("styl4.css", b_baner, "text-align", "center"),
        css_dla("styl4.css", b_stopka, "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Selektor h4: marginesy zewnętrzne (margin) 0",
    css("styl4.css", "h4", "margin", "0"),
)

_SEL_PRZYCISK = "form button, form input[type='submit']"

kryterium(
    "R.4.8",
    "Przycisk formularza: tło #AF4448, kolor biały, padding 5px, margin 10px",
    wszystkie(
        css_dla("styl4.css", b_prawy, "background-color", "#AF4448", selektor_html=_SEL_PRZYCISK),
        css_dla("styl4.css", b_prawy, "color", "white", selektor_html=_SEL_PRZYCISK),
        css_dla("styl4.css", b_prawy, "padding", "5px", selektor_html=_SEL_PRZYCISK),
        css_dla("styl4.css", b_prawy, "margin", "10px", selektor_html=_SEL_PRZYCISK),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Połączenie z serwerem bazy danych i wybór bazy dane4; brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_ok(s_10),
        php_ok(s_17),
        php_polaczenie("users.php", "dane4"),
    ),
)

kryterium("R.5.2", "Zamknięcie połączenia z bazą danych", php_zamkniecie("users.php"))

kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 1 lub skrypt 2 wysyła zmodyfikowane zapytanie 2 (id z formularza)",
    ktorykolwiek(
        kod_php("users.php", r"SELECT.+id.+imie.+nazwisko.+rok_urodzenia.+zdjecie.+FROM\s+`?osoby`?.+LIMIT\s+30"),
        kod_php(
            "users.php",
            r"SELECT.+imie.+nazwisko.+rok_urodzenia.+opis.+zdjecie.+nazwa.+FROM\s+`?osoby`?.+id\s*=\s*(?:['\"\s.{]*\$|\?|:\w+)",
        ),
    ),
)


OSOBY = sql_wiersze("SELECT id, imie, nazwisko, rok_urodzenia FROM osoby LIMIT 30")


def _linie_lewego():
    """Tekst bloku lewego podzielony na linie tak, jak w przeglądarce (<br>, akapity, elementy listy...)."""
    if b_lewy.tag is None:
        return []
    kod = re.sub(r"\s+", " ", str(b_lewy.tag))
    kod = re.sub(r"<br[^>]*>|</?(?:p|div|li|tr|h\d|section|article)\b[^>]*>", "\n", kod)
    return [normalizuj_tekst(re.sub(r"<[^>]+>", "", linia)) for linia in kod.split("\n")]


def _linia_osoby(nr, imie, nazwisko):
    """Dalszy ciąg linii '<id>. <imie> <nazwisko>' (np. ', 26 lat') albo None, gdy nie ma takiej linii."""
    wzor = normalizuj_tekst(f"{nr}. {imie} {nazwisko}")
    return next((linia[len(wzor):] for linia in _linie_lewego() if linia.startswith(wzor)), None)


def _sprawdz_wiek():
    lata = set()
    for nr, imie, nazwisko, rok in OSOBY:
        m = re.search(r"\d+", _linia_osoby(nr, imie, nazwisko) or "")
        if not m:
            return False, f"brak obliczonego wieku w linii '{nr}. {imie} {nazwisko}'"
        lata.add(int(rok) + int(m.group()))
    # bieżący rok z date('Y') albo rok 2019 lub 2021 (tak dopuszczają zasady)
    if len(lata) != 1 or not lata <= {datetime.date.today().year, 2019, 2021}:
        return False, f"nieprawidłowo obliczony wiek: rok urodzenia + wiek daje {sorted(lata)}"
    return True, ""


def _sprawdz_linie():
    brak = [f"{nr}. {imie} {nazwisko}" for nr, imie, nazwisko, _ in OSOBY if _linia_osoby(nr, imie, nazwisko) is None]
    return len(OSOBY) == 30 and not brak, f"brak osobnych linii: {', '.join(brak[:3])} (razem {len(brak)} z {len(OSOBY)})"


kryterium(
    "R.5.4",
    "Skrypt 1 oblicza wiek osoby na podstawie jej roku urodzenia",
    _sprawdz_wiek(),
)

kryterium(
    "R.5.5",
    "Skrypt 1 wyświetla każdy z 30 wierszy w osobnej linii '<id>. <imie> <nazwisko>'",
    wszystkie(
        _sprawdz_linie(),
        nie_(html_tekst(b_lewy, None, "32. Monika Kowalewska"), "wyświetlono więcej niż 30 wierszy (widoczny id 32)"),
    ),
)

kryterium(
    "R.5.6",
    "Skrypt 2 wyświetla nagłówek h2 '<id>. <imie> <nazwisko>' dla id z formularza",
    wszystkie(
        html_tekst(b_prawy_10, "h2", "10. Roksana Rybnik"),
        html_tekst(b_prawy_17, "h2", "17. Monika Lewandowska"),
    ),
)

kryterium(
    "R.5.7",
    "Skrypt 2 wyświetla zdjęcie o nazwie z bazy z tekstem alternatywnym równym id z formularza",
    wszystkie(
        html_znacznik(b_prawy_10, "img", {"src": "osoba3.jpg", "alt": "10"}),
        html_znacznik(b_prawy_17, "img", {"src": "osoba4.jpg", "alt": "17"}),
    ),
)

kryterium(
    "R.5.8",
    "Skrypt 2 wyświetla trzy paragrafy z rokiem urodzenia, opisem i hobby z bazy",
    wszystkie(
        # każda wartość w osobnym paragrafie
        html_wartosci(b_prawy_10, "p", ["1995", "pozdrawiam", "biegi"], dokladnie=False, tylko_te=False),
        html_wartosci(b_prawy_17, "p", ["1967", "slucham Rocka", "muzyka"], dokladnie=False, tylko_te=False),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
