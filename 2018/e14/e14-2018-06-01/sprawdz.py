"""Sprawdzarka e14-2018-06-01."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2018-06-01", baza="baza", import_sql="baza.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Rezultat 1: Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel do bazy danych 'baza' udokumentowany plikiem zad1.jpg (cały ekran)")

kryterium(
    "R.1.2",
    "Zapisano plik tekstowy kwerendy.txt z zapytaniami SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: INSERT INTO rezerwacje (1, '2017-07-04', 4, '111222333')",
    wszystkie(
        zapytanie(1, sql_zawiera=[r"INSERT\s+INTO", r"rezerwacje"]),
        sql_sprawdz(
            "SELECT nr_stolika, DATE_FORMAT(data_rez, '%Y-%m-%d'), liczba_osob, telefon "
            "FROM rezerwacje WHERE telefon = '111222333'",
            wierszy=1,
            zawiera_wiersz=(1, "2017-07-04", 4, "111222333"),
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa i cena z tabeli dania dla dań mięsnych (typ = 2, 5 rekordów)",
    wszystkie(
        zapytanie(
            2,
            wierszy=5,
            kolumn=2,
            nazwy_kolumn=["nazwa", "cena"],
            wszystkie_wiersze=[
                ("Kaczka i owoc", 30),
                ("Kurczak pieczony", 40),
                ("wieprzowy przysmak", 35),
                ("Mintaj w panierce", 30),
                ("Alle kotlet", 30),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT nazwa, cena FROM dania WHERE typ = 2",
            przed="UPDATE dania SET typ = 1 WHERE id = 5; UPDATE dania SET typ = 2 WHERE id = 14",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa z tabeli dania dla przekąsek (typ = 3) o cenie < 15 (Orzechy i chipsy, Bukiet warzyw)",
    wszystkie(
        zapytanie(
            3,
            wierszy=2,
            kolumn=1,
            nazwy_kolumn=["nazwa"],
            wszystkie_wiersze=[
                ("Orzechy i chipsy",),
                ("Bukiet warzyw",),
            ],
            kolejnosc=False,
        ),
        # w danych z arkusza nie ma przekąsek w cenie między 10 a 15 zł
        zapytanie_jak_wzor(
            3,
            "SELECT nazwa FROM dania WHERE typ = 3 AND cena < 15",
            przed="UPDATE dania SET cena = 14 WHERE id = 9",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: UPDATE pracownicy SET stanowisko = 4 WHERE stanowisko = 3 (zmodyfikowane 2 rekordy)",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"UPDATE\s+`?pracownicy`?", r"SET"]),
        sql_sprawdz("SELECT COUNT(*) FROM pracownicy WHERE stanowisko = 3", wartosc=0),
        sql_sprawdz(
            "SELECT id FROM pracownicy WHERE stanowisko = 4 ORDER BY id",
            wierszy=3,
            zawiera_wiersz=[(4,), (5,), (6,)],
        ),
        # inni kelnerzy niż w danych z arkusza
        zapytanie_jak_wzor(
            4,
            "UPDATE pracownicy SET stanowisko = 4 WHERE stanowisko = 3",
            przed="UPDATE pracownicy SET stanowisko = 3 WHERE id = 2; UPDATE pracownicy SET stanowisko = 1 WHERE id = 5",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Rezultat 2: Witryna internetowa
# ---------------------------------------------------------------------------

plik_strony = "restauracja.php" if plik_istnieje("restauracja.php")[0] else "restauracja.html"
plik_css = "styll.css" if (not plik_istnieje("styl1.css")[0] and plik_istnieje("styll.css")[0]) else "styl1.css"

b_baner = blok(plik_strony, zawiera_selektor="h1")
b_lewy = blok(plik_strony, zawiera_selektor="img[src='menu.jpg']")
b_prawy = blok(plik_strony, zawiera_selektor="ul")
b_dolny = blok(plik_strony, zawiera_selektor="form")
b_stopka = blok(plik_strony, zawiera_tekst="Stronę internetową opracował")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 5 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Witryna zapisana w pliku restauracja.html / restauracja.php z kodowaniem polskich znaków",
    wszystkie(
        ktorykolwiek(plik_istnieje("restauracja.html"), plik_istnieje("restauracja.php")),
        html5(plik_strony, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False),
    ),
)

kryterium(
    "R.2.2",
    "Tytuł strony: 'Restauracja Wszystkie Smaki'",
    html_tytul(plik_strony, "Restauracja Wszystkie Smaki"),
)

_ok_bloki, _pow_bloki = _rozne_bloki(b_baner, b_lewy, b_prawy, b_dolny, b_stopka)
if _ok_bloki:
    recznie(
        "R.2.3",
        "Podział na 5 bloków sekcji (baner, lewy, prawy, dolny, stopka) i układ zgodny z obrazem 2 w arkuszu",
    )
else:
    kryterium(
        "R.2.3",
        "Podział na 5 bloków sekcji (baner, lewy, prawy, dolny, stopka) i układ zgodny z obrazem 2 w arkuszu",
        (False, _pow_bloki),
    )

kryterium(
    "R.2.4",
    "Nagłówki: h1 'Witamy w restauracji \"Wszystkie Smaki\"' (baner), h4 'U nas dobrze zjesz!' (prawy), h2 'Zarezerwuj stolik on-line' (dolny)",
    wszystkie(
        html_tekst(b_baner, "h1", 'Witamy w restauracji "Wszystkie Smaki"'),
        html_tekst(b_prawy, "h4", "U nas dobrze zjesz!"),
        html_tekst(b_dolny, "h2", "Zarezerwuj stolik on-line"),
    ),
)

kryterium(
    "R.2.5",
    "W panelu lewym umieszczono obraz menu.jpg",
    html_atrybut(b_lewy, "img", "src", "menu.jpg"),
)

kryterium(
    "R.2.6",
    "Zdefiniowano dla obrazu tekst alternatywny 'Nasze danie'",
    html_atrybut(b_lewy, "img", "alt", "Nasze danie", tolerancyjnie=True),
)

kryterium(
    "R.2.7",
    "W panelu prawym lista punktowana ul z 3 elementami (Obiady od 40 zł, Przekąski od 10 zł, Kolacje od 20 zł)",
    wszystkie(
        html_wartosci(
            b_prawy,
            "ul li",
            [
                ["Obiady od 40 zł", "Obiady od 40zł"],
                ["Przekąski od 10 zł", "Przekąski od 10zł"],
                ["Kolacje od 20 zł", "Kolacje od 20zł"],
            ],
            dokladnie=False,
        ),
    ),
)


def _sprawdz_formularz_przyciski():
    if b_dolny.tag is None:
        return False, "nie znaleziono panelu dolnego"
    form = b_dolny.tag.find("form")
    if not form:
        return False, "brak formularza w panelu dolnym"
    action = (form.get("action") or "").strip().lstrip("./")
    if action != "rezerwacja.php":
        return False, f"action formularza to {action!r}, oczekiwano 'rezerwacja.php'"
    ma_reset = bool(form.select("input[type='reset'], button[type='reset']"))
    if not ma_reset:
        # Zasady dopuszczają inną implementację przycisku czyszczącego
        for btn in form.select("input[type='button'], button"):
            et = btn.get("value", "") if btn.name == "input" else btn.get_text(" ", strip=True)
            if "wyczysc" in normalizuj_tekst(et):
                ma_reset = True
                break
    if not ma_reset:
        return False, "brak przycisku czyszczącego formularz (reset)"
    return True, ""


kryterium(
    "R.2.8",
    "W panelu dolnym formularz do rezerwacja.php z przyciskami typu reset i submit",
    wszystkie(
        _sprawdz_formularz_przyciski(),
        html_przycisk_submit(b_dolny),
    ),
)


def _sprawdz_pola_formularza():
    if b_dolny.tag is None:
        return False, "nie znaleziono panelu dolnego"
    form = b_dolny.tag.find("form")
    if not form:
        return False, "brak formularza"
    pola = [
        el for el in form.select("input")
        if (el.get("type") or "text").strip().lower() not in ("submit", "reset", "button", "image", "hidden")
    ]
    if len(pola) != 4:
        return False, f"znaleziono {len(pola)} pól wejściowych, oczekiwano 4"
    typy = [(el.get("type") or "text").strip().lower() for el in pola]
    if typy[0] != "text":
        return False, f"pierwsze pole (data) ma type={typy[0]!r}, oczekiwano 'text'"
    if typy[1] != "number":
        return False, f"drugie pole (ile osób) ma type={typy[1]!r}, oczekiwano 'number'"
    if typy[2] not in ("text", "tel"):
        return False, f"trzecie pole (telefon) ma type={typy[2]!r}, oczekiwano 'text'"
    if typy[3] != "checkbox":
        return False, f"czwarte pole (zgoda) ma type={typy[3]!r}, oczekiwano 'checkbox'"

    tekst = normalizuj_tekst(form.get_text(" ", strip=True))
    if normalizuj_tekst("Zgadzam się na przetwarzanie moich danych osobowych") not in tekst:
        return False, "brak napisu 'Zgadzam się na przetwarzanie moich danych osobowych'"
    return True, ""


def _podpisy_pol(podpisy):
    """Czy przed kolejnymi polami formularza są kolejne podpisy z obrazu 2 (None = bez sprawdzania)?"""
    form = b_dolny.tag.find("form") if b_dolny.tag is not None else None
    if form is None:
        return False, "brak formularza"
    przed, tekst = [], ""
    for el in form.descendants:
        if getattr(el, "name", None) in ("input", "textarea", "select"):
            if (el.get("type") or "text").strip().lower() not in ("submit", "reset", "button", "image", "hidden"):
                przed.append(normalizuj_tekst(tekst))
            tekst = ""
        elif type(el) is NavigableString:
            tekst += f" {el}"
    if len(przed) != len(podpisy):
        return False, f"formularz ma {len(przed)} pól, oczekiwano {len(podpisy)}"
    for nr, (jest, podpis) in enumerate(zip(przed, podpisy), start=1):
        if podpis and not re.search(rf"(?:^|\W){re.escape(normalizuj_tekst(podpis))}(?:\W|$)", jest):
            return False, f"przed polem nr {nr} brak podpisu '{podpis}' (jest: {jest!r})"
    return True, ""


kryterium(
    "R.2.9",
    "Cztery pola formularza z podpisami (data text, ile osób number, telefon text, zgoda checkbox)",
    wszystkie(
        _sprawdz_pola_formularza(),
        _podpisy_pol(["Data (format rrrr-mm-dd)", "Ile osób?", "Twój numer telefonu", None]),
    ),
)


def _sprawdz_stopke():
    """Czy tekst zaraz po "Stronę internetową opracował:" (numer zdającego, a nie dowolne słowo stopki) jest pochylony?"""
    ok, powod = html_podpis(b_stopka, None, "Stronę internetową opracował:")
    if not ok:
        return False, powod
    etykieta, przed = re.sub(r"\W", "", normalizuj_tekst("Stronę internetową opracował:")), ""
    for tekst in b_stopka.tag.find_all(string=True):
        nowy = przed + re.sub(r"\W", "", normalizuj_tekst(tekst))
        if etykieta in nowy and not nowy.endswith(etykieta):
            for el in tekst.parents:
                if el.name in ("i", "em") or css_dla(plik_css, ElementRef(b_stopka.strona, el), "font-style", "italic")[0]:
                    return True, ""
            return False, "numer zdającego w stopce nie jest pochylony"
        przed = nowy
    return False, "w stopce brak numeru zdającego"


kryterium(
    "R.2.10",
    "Stopka: 'Stronę internetową opracował: ' + pochylony numer PESEL",
    _sprawdz_stopke(),
)

# ---------------------------------------------------------------------------
# R.3 Rezultat 3: Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.3.1",
    "Styl CSS w pliku styl1.css (lub styll.css), jedyne źródło formatowania",
    ktorykolwiek(
        html_arkusz_css(plik_strony, "styl1.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(plik_strony, "styll.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)

kryterium(
    "R.3.2",
    "Kolory tła: cała strona #F6E5DC, baner i stopka #2F180C, panel dolny #D0B6A8",
    wszystkie(
        ktorykolwiek(
            css(plik_css, ("body", "html", "*"), "background-color", "#F6E5DC"),
            css_dla(plik_css, rodzic(b_baner), "background-color", "#F6E5DC"),
        ),
        css_dla(plik_css, b_baner, "background-color", "#2F180C"),
        css_dla(plik_css, b_stopka, "background-color", "#2F180C"),
        css_dla(plik_css, b_dolny, "background-color", "#D0B6A8"),
    ),
)

kryterium(
    "R.3.3",
    "Wyrównanie tekstu do środka dla banera i panelu dolnego",
    wszystkie(
        css_dla(plik_css, b_baner, "text-align", "center"),
        css_dla(plik_css, b_dolny, "text-align", "center"),
    ),
)

kryterium(
    "R.3.4",
    "Biały kolor czcionki dla banera i stopki",
    wszystkie(
        css_dla(plik_css, b_baner, "color", "white"),
        css_dla(plik_css, b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.3.5",
    "Krój czcionki Tahoma dla całej strony / kontenera / wszystkich bloków",
    ktorykolwiek(
        css(plik_css, ("body", "html", "*"), "font-family", "Tahoma"),
        css_dla(plik_css, rodzic(b_baner), "font-family", "Tahoma"),
        wszystkie(
            css_dla(plik_css, b_baner, "font-family", "Tahoma"),
            css_dla(plik_css, b_lewy, "font-family", "Tahoma"),
            css_dla(plik_css, b_prawy, "font-family", "Tahoma"),
            css_dla(plik_css, b_dolny, "font-family", "Tahoma"),
            css_dla(plik_css, b_stopka, "font-family", "Tahoma"),
        ),
    ),
)

kryterium(
    "R.3.6",
    "Wysokość banera i stopki: 60px, obrazu: 400px",
    wszystkie(
        css_dla(plik_css, b_baner, "height", "60px"),
        css_dla(plik_css, b_stopka, "height", "60px"),
        css_dla(plik_css, b_lewy, "height", "400px", selektor_html="img"),
    ),
)

kryterium(
    "R.3.7",
    "Szerokość panelu lewego: 60%",
    css_dla(plik_css, b_lewy, "width", "60%", akceptuj_flex_grid=True),
)

kryterium(
    "R.3.8",
    "Marginesy wewnętrzne: panel prawy 50px, panel dolny 30px",
    wszystkie(
        css_dla(plik_css, b_prawy, "padding", "50px"),
        css_dla(plik_css, b_dolny, "padding", "30px"),
    ),
)

kryterium(
    "R.3.9",
    "Rozmiar czcionki dla panelu prawego: 200%",
    css_dla(plik_css, b_prawy, "font-size", "200%"),
)

kryterium(
    "R.3.10",
    "Styl listy punktowanej: circle",
    ktorykolwiek(
        css_dla(plik_css, b_prawy, "list-style-type", "circle", selektor_html="ul"),
        css_dla(plik_css, b_prawy, "list-style", "circle", selektor_html="ul"),
    ),
)

# ---------------------------------------------------------------------------
# R.4 Rezultat 4: Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

s_rez = wyslij_formularz(plik_strony, ["2020-05-10", "5", "987654321", "on"])

kryterium(
    "R.4.1",
    "Skrypt napisano w języku PHP w pliku rezerwacja.php i działa bez błędów",
    wszystkie(
        plik_istnieje("rezerwacja.php"),
        kod_php("rezerwacja.php", r";"),
        php_ok(s_rez),
    ),
)

kryterium(
    "R.4.2",
    "Skrypt łączy się z serwerem bazy danych na localhost, użytkownik root, bez hasła",
    wszystkie(
        kod_php("rezerwacja.php", r"(mysqli_connect|new\s+mysqli|new\s+PDO)\s*\("),
        kod_php("rezerwacja.php", r"""['"]localhost['"]|['"]127\.0\.0\.1['"]|host\s*=\s*localhost"""),
        kod_php("rezerwacja.php", r"""['"]root['"]"""),
    ),
)

kryterium(
    "R.4.3",
    "Skrypt wybiera bazę danych o nazwie 'baza'",
    php_polaczenie("rezerwacja.php", "baza"),
)

kryterium(
    "R.4.4",
    "Po wykonaniu operacji na bazie zastosowano funkcję zamknięcia połączenia",
    php_zamkniecie("rezerwacja.php"),
)

kryterium(
    "R.4.5",
    "Skrypt wypisuje tekst 'Dodano rezerwację do bazy'",
    wszystkie(
        php_ok(s_rez),
        html_tekst(s_rez, None, "Dodano rezerwację do bazy"),
    ),
)

kryterium(
    "R.4.6",
    "Użyto metody POST do pobierania danych z formularza",
    wszystkie(
        html_formularz(b_dolny, metoda="post"),
        kod_php("rezerwacja.php", r"\$_POST"),
    ),
)

kryterium(
    "R.4.7",
    "Skrypt wysyła zapytanie INSERT INTO rezerwacje i rekord trafia do bazy (bez numeru stolika)",
    wszystkie(
        php_ok(s_rez),
        kod_php("rezerwacja.php", r"INSERT\s+INTO\s+`?rezerwacje`?"),
        sql_sprawdz(
            # numer stolika ma zostać pusty: NULL (albo 0, gdy serwer bez trybu ścisłego dostanie '')
            "SELECT COALESCE(nr_stolika, 0), DATE_FORMAT(data_rez, '%Y-%m-%d'), liczba_osob, telefon "
            "FROM rezerwacje WHERE telefon = '987654321'",
            wierszy=1,
            zawiera_wiersz=(0, "2020-05-10", 5, "987654321"),
        ),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
