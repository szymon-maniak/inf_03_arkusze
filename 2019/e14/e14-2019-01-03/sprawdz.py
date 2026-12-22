"""Sprawdzarka e14-2019-01-03."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2019-01-03", baza="dane", import_sql="dane.sql", bez_komentarzy=True)

S = "index.php"
CSS = "styl3.css"

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel do bazy dane udokumentowany zrzutem import.png (cały ekran z paskiem zadań)")

kryterium("R.1.2", "Plik kwerendy.txt z zapytaniami SQL (4 zapytania)", kwerendy_istnieja(4))

kryterium(
    "R.1.3",
    "Zapytanie 1: tytul, rok, ocena z tabeli filmy dla komedii (2 rekordy: W starym, dobrym stylu; Bodyguard Zawodowiec)",
    wszystkie(
        zapytanie(
            1,
            wierszy=2,
            kolumn=3,
            nazwy_kolumn=["tytul", "rok", "ocena"],
            zawiera_wiersz=[("W starym, dobrym stylu", 2017, 6), ("Bodyguard Zawodowiec", 2017, 5)],
        ),
        # w danych z arkusza komedie to dwa ostatnie filmy
        zapytanie_jak_wzor(
            1,
            "SELECT tytul, rok, ocena FROM filmy WHERE gatunki_id = 5",
            przed="INSERT INTO filmy (id, gatunki_id, rezyserzy_id, tytul, rok, ocena) VALUES "
            "(20, 1, 6, 'Test A', 2017, 5), (21, 5, 1, 'Test B', 2015, 3)",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: id, tytul filmu oraz imie i nazwisko reżysera (relacja) – 7 rekordów o id 1-7",
    wszystkie(
        zapytanie(
            2,
            wierszy=7,
            kolumn=4,
            nazwy_kolumn=["id", "tytul", "imie", "nazwisko"],
            warunek_wierszy=lambda w: {int(r[0]) for r in w} == {1, 2, 3, 4, 5, 6, 7},
            zawiera_wiersz=[(1, "Arrival", "Denis", "Villeneuve")],
        ),
        # w danych z arkusza id filmu i id reżysera są takie same
        zapytanie_jak_wzor(
            2,
            "SELECT filmy.id, tytul, imie, nazwisko FROM filmy JOIN rezyserzy ON filmy.rezyserzy_id = rezyserzy.id",
            przed="UPDATE filmy SET rezyserzy_id = 8 WHERE id = 1; UPDATE filmy SET rezyserzy_id = 4 WHERE id = 3",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: id i tytul filmów z roku 2017 o ocenie 6 (id 4 i 6)",
    wszystkie(
        zapytanie(
            3,
            wierszy=2,
            kolumn=2,
            nazwy_kolumn=["id", "tytul"],
            warunek_wierszy=lambda w: {int(r[0]) for r in w} == {4, 6},
        ),
        # w danych z arkusza ocenę 6 mają tylko filmy z 2017 roku
        zapytanie_jak_wzor(
            3,
            "SELECT id, tytul FROM filmy WHERE rok = 2017 AND ocena = 6",
            przed="INSERT INTO filmy (id, gatunki_id, rezyserzy_id, tytul, rok, ocena) VALUES "
            "(20, 1, 1, 'Test A', 2016, 6), (21, 2, 2, 'Test B', 2017, 7), (22, 1, 3, 'Test C', 2017, 6)",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: zmiana imienia reżysera o id 8 na 'Francis Ford'",
    wszystkie(
        zapytanie(4, sql_zawiera=r"UPDATE\s+`?rezyserzy`?"),
        sql_sprawdz("SELECT imie FROM rezyserzy WHERE id = 8", wierszy=1, wartosc="Francis Ford"),
        # pozostali reżyserzy mają zostać bez zmian
        zapytanie_jak_wzor(
            4,
            "UPDATE rezyserzy SET imie = 'Francis Ford' WHERE id = 8",
            przed="INSERT INTO rezyserzy VALUES (9, 'Sofia', 'Coppola'), (10, 'Francis', 'Lawrence')",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

strona = pobierz_php(S)


def _wybierz(gatunek):
    """Strona po wybraniu z listy pozycji o podanej treści i wysłaniu formularza."""
    for opcja in strona.soup.select("form select option"):
        tekst = opcja.get_text(" ", strip=True)
        if normalizuj_tekst(tekst) == normalizuj_tekst(gatunek):
            return wyslij_formularz(S, [opcja.get("value", tekst)])
    return pobierz_php(S)


FILMY = {
    "Sci-Fi": [("Arrival", 2016, 4)],
    "animacja": [("Vaiana: Skarb oceanu", 2016, 5)],
    "dramat": [("Sully", 2016, 5), ("Milczenie", 2017, 6)],
    "horror": [("Uciekaj!", 2017, 5)],
    "komedia": [("W starym, dobrym stylu", 2017, 6), ("Bodyguard Zawodowiec", 2017, 5)],
}
s_gatunki = {g: _wybierz(g) for g in FILMY}
s_post = s_gatunki["dramat"]

# Strona po dodaniu filmu do bazy: dane mają pochodzić z zapytań
wykonaj_sql("INSERT INTO filmy (id, gatunki_id, rezyserzy_id, tytul, rok, ocena) VALUES (20, 3, 2, 'Film testowy', 1999, 3)")
s_nowy = _wybierz("dramat")
wykonaj_sql("DELETE FROM filmy WHERE id = 20")

b_g1 = blok(strona, zawiera_selektor="img[src='klaps.png']")
b_g2 = blok(strona, zawiera_selektor="h1")
b_g3 = blok(strona, zawiera_selektor="form")
b_g4 = blok(strona, zawiera_selektor="img[src='gwiezdneWojny.jpg']")
b_lewy = blok(strona, zawiera_tekst="Wybrano filmy")
b_prawy = blok(strona, zawiera_tekst="Wszystkie filmy")
b_stopka = blok(strona, zawiera_tekst="Zapytania do bazy")
b_lewy_post = blok(s_post, zawiera_tekst="Wybrano filmy")
GORNE = (b_g1, b_g2, b_g3, b_g4)
GLOWNE = (b_lewy, b_prawy)


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 7 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Witryna w pliku index.php z kodowaniem polskich znaków",
    wszystkie(plik_istnieje(S), html5(strona, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False)),
)

kryterium("R.2.2", "Tytuł strony: 'Filmoteka'", html_tytul(strona, "Filmoteka"))

_ok_b, _pow_b = _rozne_bloki(*GORNE, *GLOWNE, b_stopka)
_opis_23 = "Podział na bloki: cztery górne, dwa główne (lewy i prawy), stopka (znaczniki sekcji)"
if _ok_b:
    recznie("R.2.3", _opis_23)
else:
    kryterium("R.2.3", _opis_23, (False, _pow_b))

kryterium(
    "R.2.4",
    "Górny drugi blok: h1 'BAZA FILMÓW'; w blokach głównych h2 ('Wybrano filmy:' / 'Wszystkie filmy'); w stopce paragraf z PESEL",
    wszystkie(
        html_tekst(b_g2, "h1", "BAZA FILMÓW"),
        ktorykolwiek(html_tekst(b_lewy, "h2", "Wybrano filmy"), html_tekst(b_prawy, "h2", "Wszystkie filmy")),
        html_podpis(b_stopka, "p", "Autor:"),
    ),
)

kryterium(
    "R.2.5",
    "Górny trzeci blok: formularz z listą rozwijalną i przyciskiem 'Filmy'",
    wszystkie(
        html_element(b_g3, "form select", dokladnie=1),
        ktorykolwiek(
            html_atrybut(b_g3, "input[type='submit'], input[type='button']", "value", "Filmy"),
            html_tekst(b_g3, "button", "Filmy"),
        ),
    ),
)

kryterium(
    "R.2.6",
    "Lista rozwijalna: 5 elementów: Sci-Fi, animacja, dramat, horror, komedia",
    wszystkie(
        html_wartosci(b_g3, "select option", ["Sci-Fi", "animacja", "dramat", "horror", "komedia"], kolejnosc=False),
    ),
)

kryterium(
    "R.2.7",
    "W bloku górnym obraz klaps.png z alt 'Nasze filmy' lub gwiezdneWojny.jpg z alt 'szturmowcy'",
    ktorykolwiek(
        html_atrybut(b_g1, "img[src='klaps.png']", "alt", "Nasze filmy"),
        html_atrybut(b_g4, "img[src='gwiezdneWojny.jpg']", "alt", "szturmowcy"),
    ),
)

kryterium(
    "R.2.8",
    "Przynajmniej jeden obraz przeskalowany z zachowaniem proporcji do wysokości 200px (klaps.png 172px, gwiezdneWojny.jpg 267px, ±5px)",
    ktorykolwiek(
        obraz("klaps.png", szerokosc=172, wysokosc=200, tolerancja_szer=5),
        obraz("gwiezdneWojny.jpg", szerokosc=267, wysokosc=200, tolerancja_szer=5),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium("R.3.2", "Dane z formularza przesyłane metodą POST", html_formularz(b_g3, metoda="post"))

kryterium(
    "R.3.3",
    "Przycisk formularza jest typu submit",
    html_element(b_g3, "input[type='submit'], button[type='submit'], button:not([type])", min_ile=1),
)

kryterium(
    "R.3.4",
    "Odnośniki: 'Zapytania do bazy' -> kwerendy.txt oraz 'Przejdź do filmy.pl' -> filmy.pl",
    wszystkie(
        html_link(b_stopka, href="kwerendy.txt", tekst="Zapytania do bazy", wzgledna=True),
        plik_istnieje("kwerendy.txt"),
        html_link_zewnetrzny(b_stopka, "filmy.pl", "Przejdź do filmy.pl"),
    ),
)

kryterium(
    "R.3.5",
    "Strona filmy.pl otwierana w osobnym oknie (target=_blank)",
    html_atrybut(b_stopka, "a[href*='filmy.pl']", "target", "_blank"),
)

kryterium(
    "R.3.6",
    "Połączenie z arkuszem styl3.css, formatowanie jedynie z CSS",
    html_arkusz_css(strona, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium("R.4.1", "Domyślny (*) krój czcionki Garamond", css(CSS, "*", "font-family", "Garamond"))

kryterium(
    "R.4.2",
    "Tło: bloki górne i stopka #790DB5, bloki główne #FFE6A3",
    wszystkie(
        *[css_dla(CSS, b, "background-color", "#790DB5") for b in (*GORNE, b_stopka)],
        *[css_dla(CSS, b, "background-color", "#FFE6A3") for b in GLOWNE],
    ),
)

kryterium(
    "R.4.3",
    "Kolor czcionki orange: bloki górne i stopka",
    wszystkie(*[css_dla(CSS, b, "color", "orange") for b in (*GORNE, b_stopka)]),
)

kryterium(
    "R.4.4",
    "Wysokość: bloki górne 200px, główne 500px",
    wszystkie(
        *[css_dla(CSS, b, "height", "200px") for b in GORNE],
        *[css_dla(CSS, b, "height", "500px") for b in GLOWNE],
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: bloki górne 25%, główne 50%",
    wszystkie(
        *[css_dla(CSS, b, "width", "25%", akceptuj_flex_grid=True) for b in GORNE],
        *[css_dla(CSS, b, "width", "50%", akceptuj_flex_grid=True) for b in GLOWNE],
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka: bloki górne i stopka",
    wszystkie(*[css_dla(CSS, b, "text-align", "center") for b in (*GORNE, b_stopka)]),
)

kryterium("R.4.7", "Padding 30px dla stopki", css_dla(CSS, b_stopka, "padding", "30px"))

kryterium("R.4.8", "padding-top 60px dla formularza", css_dla(CSS, b_g3, "padding-top", "60px", selektor_html="form"))

kryterium("R.4.9", "Rozmiar czcionki 150% dla akapitu (p)", css(CSS, "p", "font-size", "150%"))

kryterium(
    "R.4.10",
    "Kolor czcionki odnośnika: niewybrany (link) yellow, odwiedzony (visited) orange",
    wszystkie(
        ktorykolwiek(css(CSS, "a:link", "color", "yellow"), css(CSS, "a", "color", "yellow")),
        css(CSS, "a:visited", "color", "orange"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt PHP w pliku index.php działa bez błędów PHP (także po wysłaniu formularza)",
    wszystkie(plik_istnieje(S), php_ok(strona), php_ok(s_post), kod_php(S, r";")),
)

kryterium("R.5.2", "Połączenie z serwerem bazy danych i wybór bazy dane", php_polaczenie(S, "dane"))

kryterium("R.5.3", "Zamknięcie połączenia z bazą po wykonaniu operacji", php_zamkniecie(S))

REZYSERIA = [
    (1, "Arrival", "Denis Villeneuve"), (2, "Vaiana: Skarb oceanu", "Ron Clements"), (3, "Sully", "Clint Eastwood"),
    (4, "Milczenie", "Martin Scorseze"), (5, "Uciekaj!", "Jordan Peele"), (6, "W starym, dobrym stylu", "Zach Braff"),
    (7, "Bodyguard Zawodowiec", "Patrick Hughes"),
]
b_lewy_nowy = blok(s_nowy, zawiera_tekst="Wybrano filmy")
b_prawy_nowy = blok(s_nowy, zawiera_tekst="Wszystkie filmy")

kryterium(
    "R.5.4",
    "Zwrócone rekordy wypisywane w osobnych akapitach",
    ktorykolwiek(
        html_wartosci(b_lewy_post, "p", [t for t, _, _ in FILMY["dramat"]], dokladnie=False, tylko_te=False, kolejnosc=False),
        html_wartosci(b_prawy, "p", [t for _, t, _ in REZYSERIA], dokladnie=False, tylko_te=False, kolejnosc=False),
    ),
)


def _filmy_gatunku():
    """Czy dla KAŻDEJ pozycji listy skrypt 1 wypisuje filmy tego gatunku i żadnych innych?"""
    for gatunek, strona_g in s_gatunki.items():
        b = blok(strona_g, zawiera_tekst="Wybrano filmy")
        for g, filmy in FILMY.items():
            for tytul, _, _ in filmy:
                jest = html_tekst(b, None, tytul)[0]
                if jest != (g == gatunek):
                    return False, f"po wybraniu '{gatunek}' " + ("wypisano" if jest else "brak filmu") + f" '{tytul}'"
    return True, ""


kryterium(
    "R.5.5",
    "Skrypt 1: wysyła zmodyfikowane zapytanie 1 – filmy gatunku wybranego w liście rozwijanej",
    wszystkie(kod_php(S, r"\$_POST\s*\["), _filmy_gatunku(), html_tekst(b_lewy_nowy, None, "Film testowy")),
)

kryterium(
    "R.5.6",
    "Skrypt 1: format 'Tytuł: <tytul>, Rok produkcji: <rok>, Ocena: <ocena>' (dane z bazy)",
    wszystkie(
        html_tekst(b_lewy_post, None, "Tytuł: Sully, Rok produkcji: 2016, Ocena: 5"),
        html_tekst(b_lewy_post, None, "Tytuł: Milczenie, Rok produkcji: 2017, Ocena: 6"),
        html_tekst(b_lewy_nowy, None, "Tytuł: Film testowy, Rok produkcji: 1999, Ocena: 3"),
    ),
)

kryterium(
    "R.5.7",
    "Skrypt 2: wysyła do bazy zapytanie 2 (filmy z reżyserami – relacja)",
    wszystkie(
        kod_php(S, r"SELECT\s+.+\s+FROM\s+`?filmy`?.+(JOIN\s+`?rezyserzy`?|,\s*`?rezyserzy`?)"),
        *[html_tekst(b_prawy, None, [tytul, rezyser]) for _, tytul, rezyser in REZYSERIA],
        html_tekst(b_prawy_nowy, None, "Film testowy"),
    ),
)

kryterium(
    "R.5.8",
    "Skrypt 2: format '<id>. <tytul>, reżyseria: <imie> <nazwisko>' (dane z bazy)",
    wszystkie(
        *[html_tekst(b_prawy, None, f"{nr}. {tytul}, reżyseria: {rezyser}") for nr, tytul, rezyser in REZYSERIA],
        html_tekst(b_prawy_nowy, None, "20. Film testowy, reżyseria: Ron Clements"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
