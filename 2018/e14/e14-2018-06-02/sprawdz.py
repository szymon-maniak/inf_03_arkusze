"""Sprawdzarka e14-2018-06-02."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2018-06-02", baza="baza", import_sql="baza.sql")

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
)

kryterium(
    "R.1.5",
    "Zapytanie 3: id i nazwa z tabeli dania dla zup (typ = 1) o cenie < 25 (1 Gazpacho)",
    zapytanie(
        3,
        wierszy=1,
        kolumn=2,
        nazwy_kolumn=["id", "nazwa"],
        pierwszy_wiersz=(1, "Gazpacho"),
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
        html_tekst(b_lewy, "table td", ["Zupa Gazpacho", "cena: 20 zł", "Kurczak pieczony", "cena: 40 zł"]),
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

    tekst = normalizuj_tekst(form.get_text(" ", strip=True))
    podpisy = ["Imię:", "Nazwisko", "Stanowisko:"]
    braki = [p for p in podpisy if normalizuj_tekst(p) not in tekst]
    if braki:
        return False, f"brak podpisów w formularzu: {', '.join(braki)}"
    return True, ""


kryterium(
    "R.2.9",
    "Trzy pola formularza z podpisami kolejno: Imię (text), Nazwisko (text), Stanowisko (number)",
    _sprawdz_pola_formularza(),
)


def _sprawdz_stopke():
    if b_stopka.tag is None:
        return False, "nie znaleziono stopki"
    txt = b_stopka.tag.get_text(" ", strip=True)
    if normalizuj_tekst("Stronę internetową opracował:") not in normalizuj_tekst(txt):
        return False, f"w stopce brak napisu 'Stronę internetową opracował:' (jest: {txt!r})"
    po = txt.split(":", 1)[1].strip() if ":" in txt else ""
    if not po:
        return False, "w stopce brak numeru PESEL / danych autora"
    ma_pogrub = bool(b_stopka.tag.find(["b", "strong"])) or css_dla("styl2.css", b_stopka, "font-weight", "bold")[0]
    if not ma_pogrub:
        return False, "numer PESEL w stopce nie jest pogrubiony (<b> / <strong> / font-weight: bold)"
    return True, ""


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
    css_dla("styl2.css", b_lewy, "border", "1px solid", selektor_html="table"),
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
