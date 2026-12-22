"""Sprawdzarka e14-2018-06-02."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2018-06-02", baza="baza", import_sql="baza.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Rezultat 1: Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel do bazy danych 'baza' udokumentowany plikiem zad2.jpg (cały ekran)")

kryterium(
    "R.1.2",
    "Zapisano plik tekstowy kwerendy.txt z zapytaniami SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: INSERT INTO pracownicy (Joanna, Dobrowolska, 2)",
    wszystkie(
        zapytanie(1, sql_zawiera=[r"INSERT\s+INTO", r"pracownicy"]),
        sql_sprawdz(
            "SELECT imie, nazwisko, stanowisko FROM pracownicy WHERE nazwisko = 'Dobrowolska'",
            wierszy=1,
            zawiera_wiersz=("Joanna", "Dobrowolska", 2),
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: imie i nazwisko z tabeli pracownicy dla kelnerów (stanowisko = 3)",
    wszystkie(
        zapytanie(
            2,
            wierszy=2,
            kolumn=2,
            nazwy_kolumn=["imie", "nazwisko"],
            wszystkie_wiersze=[
                ("Anna", "Przybylska"),
                ("Maria", "Kowal"),
            ],
            kolejnosc=False,
        ),
        # inni kelnerzy niż w danych z arkusza
        zapytanie_jak_wzor(
            2,
            "SELECT imie, nazwisko FROM pracownicy WHERE stanowisko = 3",
            przed="UPDATE pracownicy SET stanowisko = 3 WHERE id = 2; UPDATE pracownicy SET stanowisko = 1 WHERE id = 5",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: id i nazwa z tabeli dania dla zup (typ = 1) o cenie < 25 (1 Gazpacho)",
    wszystkie(
        zapytanie(
            3,
            wierszy=1,
            kolumn=2,
            nazwy_kolumn=["id", "nazwa"],
            pierwszy_wiersz=(1, "Gazpacho"),
        ),
        # w danych z arkusza nie ma zup w cenie między 20 a 25 zł
        zapytanie_jak_wzor(
            3,
            "SELECT id, nazwa FROM dania WHERE typ = 1 AND cena < 25",
            przed="UPDATE dania SET cena = 24 WHERE id = 3",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: UPDATE dania SET cena = cena + 1 WHERE typ = 4 (3 rekordy zmodyfikowane)",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"UPDATE\s+`?dania`?", r"SET"]),
        sql_sprawdz(
            "SELECT nazwa, cena FROM dania WHERE typ = 4 ORDER BY id",
            wierszy=3,
            zawiera_wiersz=[("Sok porzeczkowy", 4), ("Cola", 4), ("Woda", 3)],
        ),
        # ceny pozostałych dań bez zmian, a napoje nie tylko o id 14-16
        zapytanie_jak_wzor(
            4,
            "UPDATE dania SET cena = cena + 1 WHERE typ = 4",
            przed="UPDATE dania SET typ = 4 WHERE id = 13; UPDATE dania SET typ = 3 WHERE id = 16",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Rezultat 2: Witryna internetowa
# ---------------------------------------------------------------------------

plik_strony = "bar.php" if plik_istnieje("bar.php")[0] else "bar.html"

b_baner = blok(plik_strony, zawiera_selektor="h2")
b_lewy = blok(plik_strony, zawiera_selektor="table")
b_prawy = blok(plik_strony, zawiera_selektor="img[src='menu.jpg']")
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
    "Witryna zapisana w pliku bar.html / bar.php z kodowaniem polskich znaków",
    wszystkie(
        ktorykolwiek(plik_istnieje("bar.html"), plik_istnieje("bar.php")),
        html5(plik_strony, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False),
    ),
)

kryterium(
    "R.2.2",
    "Tytuł strony: 'Bar Smaczne Jadło'",
    html_tytul(plik_strony, "Bar Smaczne Jadło"),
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
    "Nagłówki: h2 'Bar Smaczne Jadło zaprasza serdecznie' (baner), h5 'Przykładowe menu' (lewy), h3 'Chcesz z nami pracować?' (dolny)",
    wszystkie(
        html_tekst(b_baner, "h2", "Bar Smaczne Jadło zaprasza serdecznie"),
        html_tekst(b_lewy, "h5", "Przykładowe menu"),
        html_tekst(b_dolny, "h3", "Chcesz z nami pracować?"),
    ),
)

kryterium(
    "R.2.5",
    "W panelu prawym umieszczono obraz menu.jpg",
    html_atrybut(b_prawy, "img", "src", "menu.jpg"),
)

kryterium(
    "R.2.6",
    "Zdefiniowano dla obrazu tekst alternatywny 'Smaczne'",
    html_atrybut(b_prawy, "img", "alt", "Smaczne", tolerancyjnie=True),
)

kryterium(
    "R.2.7",
    "W panelu lewym tabela 2x2 (table, tr, td) z Tabelą 1 (Zupa Gazpacho 20 zł, Kurczak pieczony 40 zł)",
    wszystkie(
        html_tabela(b_lewy, wierszy=2, kolumn=2, wymagaj_td=True),
        html_wiersze_tabeli(
            b_lewy,
            [
                ("Zupa Gazpacho", re.compile(r"^cena: ?20 ?z[lł]$", re.I)),
                ("Kurczak pieczony", re.compile(r"^cena: ?40 ?z[lł]$", re.I)),
            ],
            tylko_te=True,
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
    if action != "rekrutacja.php":
        return False, f"action formularza to {action!r}, oczekiwano 'rekrutacja.php'"
    ma_reset = bool(form.select("input[type='reset'], button[type='reset']"))
    if not ma_reset:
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
    "W panelu dolnym formularz do rekrutacja.php z przyciskami typu reset i submit",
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
    if len(pola) != 3:
        return False, f"znaleziono {len(pola)} pól wejściowych, oczekiwano 3"
    typy = [(el.get("type") or "text").strip().lower() for el in pola]
    if typy[0] != "text":
        return False, f"pierwsze pole (Imię) ma type={typy[0]!r}, oczekiwano 'text'"
    if typy[1] != "text":
        return False, f"drugie pole (Nazwisko) ma type={typy[1]!r}, oczekiwano 'text'"
    if typy[2] != "number":
        return False, f"trzecie pole (Stanowisko) ma type={typy[2]!r}, oczekiwano 'number'"
    return True, ""


def _podpisy_pol(podpisy):
    """Czy przed kolejnymi polami formularza są kolejne podpisy z obrazu 2?"""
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
        if not re.search(rf"(?:^|\W){re.escape(normalizuj_tekst(podpis))}(?:\W|$)", jest):
            return False, f"przed polem nr {nr} brak podpisu '{podpis}' (jest: {jest!r})"
    return True, ""


kryterium(
    "R.2.9",
    "Trzy pola formularza z podpisami kolejno: Imię (text), Nazwisko (text), Stanowisko (number)",
    wszystkie(_sprawdz_pola_formularza(), _podpisy_pol(["Imię", "Nazwisko", "Stanowisko"])),
)


def _sprawdz_stopke():
    """Czy tekst zaraz po "Stronę internetową opracował:" (numer zdającego, a nie dowolne słowo stopki) jest pogrubiony?"""
    ok, powod = html_podpis(b_stopka, None, "Stronę internetową opracował:")
    if not ok:
        return False, powod
    etykieta, przed = re.sub(r"\W", "", normalizuj_tekst("Stronę internetową opracował:")), ""
    for tekst in b_stopka.tag.find_all(string=True):
        nowy = przed + re.sub(r"\W", "", normalizuj_tekst(tekst))
        if etykieta in nowy and not nowy.endswith(etykieta):
            for el in tekst.parents:
                if el.name in ("b", "strong") or css_dla("styl2.css", ElementRef(b_stopka.strona, el), "font-weight", ["bold", "700"])[0]:
                    return True, ""
            return False, "numer zdającego w stopce nie jest pogrubiony"
        przed = nowy
    return False, "w stopce brak numeru zdającego"


kryterium(
    "R.2.10",
    "Stopka: 'Stronę internetową opracował: ' + pogrubiony numer PESEL",
    _sprawdz_stopke(),
)

# ---------------------------------------------------------------------------
# R.3 Rezultat 3: Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.3.1",
    "Styl CSS w pliku styl2.css, jedyne źródło formatowania",
    html_arkusz_css(plik_strony, "styl2.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

kryterium(
    "R.3.2",
    "Kolory tła: cała strona #AEF1F4, baner i stopka #0EA2A9, panel dolny #4FCDD4",
    wszystkie(
        ktorykolwiek(
            css("styl2.css", ("body", "html", "*"), "background-color", "#AEF1F4"),
            css_dla("styl2.css", rodzic(b_baner), "background-color", "#AEF1F4"),
        ),
        css_dla("styl2.css", b_baner, "background-color", "#0EA2A9"),
        css_dla("styl2.css", b_stopka, "background-color", "#0EA2A9"),
        css_dla("styl2.css", b_dolny, "background-color", "#4FCDD4"),
    ),
)

kryterium(
    "R.3.3",
    "Wyrównanie tekstu do środka dla banera",
    css_dla("styl2.css", b_baner, "text-align", "center"),
)

kryterium(
    "R.3.4",
    "Biały kolor czcionki dla banera i stopki",
    wszystkie(
        css_dla("styl2.css", b_baner, "color", "white"),
        css_dla("styl2.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.3.5",
    "Krój czcionki Georgia dla całej strony / kontenera / wszystkich bloków",
    ktorykolwiek(
        css("styl2.css", ("body", "html", "*"), "font-family", "Georgia"),
        css_dla("styl2.css", rodzic(b_baner), "font-family", "Georgia"),
        wszystkie(
            css_dla("styl2.css", b_baner, "font-family", "Georgia"),
            css_dla("styl2.css", b_lewy, "font-family", "Georgia"),
            css_dla("styl2.css", b_prawy, "font-family", "Georgia"),
            css_dla("styl2.css", b_dolny, "font-family", "Georgia"),
            css_dla("styl2.css", b_stopka, "font-family", "Georgia"),
        ),
    ),
)

kryterium(
    "R.3.6",
    "Wysokość banera i stopki: 80px, obrazu: 300px",
    wszystkie(
        css_dla("styl2.css", b_baner, "height", "80px"),
        css_dla("styl2.css", b_stopka, "height", "80px"),
        css_dla("styl2.css", b_prawy, "height", "300px", selektor_html="img"),
    ),
)

kryterium(
    "R.3.7",
    "Szerokość panelu lewego: 40%",
    css_dla("styl2.css", b_lewy, "width", "40%", akceptuj_flex_grid=True),
)

kryterium(
    "R.3.8",
    "Marginesy wewnętrzne dla panelu dolnego: 30px",
    css_dla("styl2.css", b_dolny, "padding", "30px"),
)

kryterium(
    "R.3.9",
    "Rozmiar czcionki dla panelu lewego: 150%",
    css_dla("styl2.css", b_lewy, "font-size", "150%"),
)

kryterium(
    "R.3.10",
    "Obramowanie tabeli: 1px linią ciągłą czarną (lub bez określenia koloru)",
    css_dla("styl2.css", b_lewy, "border", ["1px solid black", "1px solid"], selektor_html="table", scisle=True),
)

# ---------------------------------------------------------------------------
# R.4 Rezultat 4: Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

s_rek = wyslij_formularz(plik_strony, ["Marek", "Testowy", "4"])

kryterium(
    "R.4.1",
    "Skrypt napisano w języku PHP w pliku rekrutacja.php i działa bez błędów",
    wszystkie(
        plik_istnieje("rekrutacja.php"),
        kod_php("rekrutacja.php", r";"),
        php_ok(s_rek),
    ),
)

kryterium(
    "R.4.2",
    "Skrypt łączy się z serwerem bazy danych na localhost, użytkownik root, bez hasła",
    wszystkie(
        kod_php("rekrutacja.php", r"(mysqli_connect|new\s+mysqli|new\s+PDO)\s*\("),
        kod_php("rekrutacja.php", r"""['"]localhost['"]|['"]127\.0\.0\.1['"]|host\s*=\s*localhost"""),
        kod_php("rekrutacja.php", r"""['"]root['"]"""),
    ),
)

kryterium(
    "R.4.3",
    "Skrypt wybiera bazę danych o nazwie 'baza'",
    php_polaczenie("rekrutacja.php", "baza"),
)

kryterium(
    "R.4.4",
    "Po wykonaniu operacji na bazie zastosowano funkcję zamknięcia połączenia",
    php_zamkniecie("rekrutacja.php"),
)

kryterium(
    "R.4.5",
    "Skrypt wypisuje tekst 'Dodano dane rekrutacyjne do bazy'",
    wszystkie(
        php_ok(s_rek),
        html_tekst(s_rek, None, "Dodano dane rekrutacyjne do bazy"),
    ),
)

kryterium(
    "R.4.6",
    "Użyto metody POST do pobierania danych z formularza",
    wszystkie(
        html_formularz(b_dolny, metoda="post"),
        kod_php("rekrutacja.php", r"\$_POST"),
    ),
)

kryterium(
    "R.4.7",
    "Skrypt wysyła zapytanie INSERT INTO pracownicy i rekord trafia do bazy",
    wszystkie(
        php_ok(s_rek),
        kod_php("rekrutacja.php", r"INSERT\s+INTO\s+`?pracownicy`?"),
        sql_sprawdz(
            "SELECT imie, nazwisko, stanowisko FROM pracownicy WHERE nazwisko = 'Testowy'",
            wierszy=1,
            zawiera_wiersz=("Marek", "Testowy", 4),
        ),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
