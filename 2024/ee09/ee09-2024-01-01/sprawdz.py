"""Sprawdzarka ee09-2024-01-01.

Brak oficjalnych zasad oceniania – kryteria wynikają z treści arkusza (numeracja A.1, A.2, ...):
A.1 operacje na bazie danych, A.2 zawartość witryny, A.3 działanie witryny, A.4 styl CSS, A.5 skrypty.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2024-01-01", baza="egzamin", import_sql="egzamin.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# A.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("A.1.1", "Import tabel z egzamin.sql do bazy egzamin udokumentowany zrzutem import.png")

kryterium(
    "A.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "A.1.3",
    "Zapytanie 1: zespol1, zespol2, wynik, data_rozgrywki z tabeli rozgrywka dla zespol1 = 'EVG' (5 rekordów)",
    zapytanie(
        1,
        wierszy=5,
        kolumn=4,
        nazwy_kolumn=["zespol1", "zespol2", "wynik", "data_rozgrywki"],
        warunek_wierszy=lambda w: (
            all(str(r[0]) == "EVG" for r in w) and {str(r[2]) for r in w} == {"3:1", "2:3", "3:0", "2:0", "1:1"},
            "wiersze nie pasują do rozgrywek zespołu EVG",
        ),
    ),
)

kryterium(
    "A.1.4",
    "Zapytanie 2: imie i nazwisko zawodników z pozycją o id 3 (Grzegorz Krychowiak, Kamil Grosicki)",
    zapytanie(
        2,
        wierszy=2,
        kolumn=2,
        nazwy_kolumn=["imie", "nazwisko"],
        zawiera_wiersz=[("Grzegorz", "Krychowiak"), ("Kamil", "Grosicki")],
    ),
)

kryterium(
    "A.1.5",
    "Zapytanie 3: id, nazwisko zawodnika i nazwa pozycji dla zawodników o id 1, 2, 3 (relacja)",
    zapytanie(
        3,
        wierszy=3,
        kolumn=3,
        nazwy_kolumn={0: "id", 1: "nazwisko", 2: "nazwa"},
        zawiera_wiersz=[
            (1, "Szczesny", "bramkarz"),
            (2, "Pietrzak", "obronca"),
            (3, "Bednarek", "obronca"),
        ],
    ),
)

kryterium(
    "A.1.6",
    "Zapytanie 4: usunięcie tabeli liga (tabela nie istnieje po wykonaniu zapytań)",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"DROP\s+TABLE\s+(?:IF\s+EXISTS\s+)?`?liga`?"]),
        sql_sprawdz("SHOW TABLES LIKE 'liga'", wierszy=0),
    ),
)

# ---------------------------------------------------------------------------
# A.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("futbol.php")
s_pusty = wyslij_formularz("futbol.php", [""])
s_poz3 = wyslij_formularz("futbol.php", ["3"])
s_poz1 = wyslij_formularz("futbol.php", ["1"])

b_baner = blok(s, zawiera_tekst="Światowe rozgrywki piłkarskie")
b_mecz = blok(s, zawiera_selektor="h3")
b_mecze = rodzic(b_mecz, "blok mecze")
b_glowny = blok(s, zawiera_tekst="Reprezentacja Polski")
b_lewy = blok(s, zawiera_selektor="form")
b_prawy = blok(s, zawiera_tekst="Autor:")
b_lewy_poz3 = blok(s_poz3, zawiera_selektor="form")
b_lewy_pusty = blok(s_pusty, zawiera_selektor="form")
b_lewy_poz1 = blok(s_poz1, zawiera_selektor="form")

kryterium(
    "A.2.1",
    "zad1.png: szerokość dokładnie 150 px, proporcje zachowane (wysokość ok. 165 px ±2), zachowana przezroczystość",
    wszystkie(
        obraz("zad1.png", szerokosc=150, tolerancja=0, przezroczyste=True, format="PNG"),
        obraz("zad1.png", wysokosc=165, tolerancja=2),
    ),
)

kryterium("A.2.2", "Witrynę zapisano w pliku futbol.php", plik_istnieje("futbol.php"))

kryterium("A.2.3", "Kodowanie polskich znaków, <!DOCTYPE html> i język polski (lang='pl')", html5(s))

kryterium("A.2.4", "Tytuł strony: Rozgrywki futbolowe", html_tytul(s, "Rozgrywki futbolowe"))


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "A.2.5",
    "Podział na bloki (znaczniki sekcji): baner, mecze (z blokami informacyjnymi), główny, lewy, prawy",
    wszystkie(
        _rozne_bloki(b_baner, b_mecze, b_glowny, b_lewy, b_prawy),
        _rozne_bloki(b_mecz, b_mecze),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=6),
    ),
)

kryterium(
    "A.2.6",
    "Baner: nagłówek h2 'Światowe rozgrywki piłkarskie' i obraz obraz1.jpg z alt 'boisko'",
    wszystkie(
        html_tekst(b_baner, "h2", "Światowe rozgrywki piłkarskie"),
        html_atrybut(b_baner, "img", "src", "obraz1.jpg"),
        html_atrybut(b_baner, "img", "alt", "boisko"),
    ),
)

kryterium(
    "A.2.7",
    "Blok główny: nagłówek h2 'Reprezentacja Polski'",
    html_tekst(b_glowny, "h2", "Reprezentacja Polski"),
)

kryterium(
    "A.2.8",
    "Blok lewy: paragraf z opisem pozycji, formularz z polem numerycznym i przyciskiem 'Sprawdź', lista punktowana (ul)",
    wszystkie(
        ktorykolwiek(
            html_tekst(b_lewy, "p", "Podaj pozycję zawodników (1-bramkarze, 2-obrońcy, 3-pomocnicy, 4-napastnicy):"),
            html_tekst(b_lewy, "p", "Podaj pozycję zawodników (1-bramkarze, 2-obrońcy, 3-pomocnicy, 4napastnicy):"),
        ),
        html_atrybut(b_lewy, "form input", "type", "number"),
        html_przycisk_submit(b_lewy, tekst="Sprawdź"),
        html_element(b_lewy, "ul", min_ile=1),
    ),
)

kryterium(
    "A.2.9",
    "Blok prawy: obraz zad1.png z alt 'piłkarz' i paragraf 'Autor:' z numerem zdającego",
    wszystkie(
        html_atrybut(b_prawy, "img", "src", "zad1.png"),
        html_atrybut(b_prawy, "img", "alt", "piłkarz"),
        html_podpis(b_prawy, "p", "Autor:"),
    ),
)

# ---------------------------------------------------------------------------
# A.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("A.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu (baner, mecze, główny, lewy i prawy obok siebie)")

kryterium(
    "A.3.2",
    "Formularz wysyła dane metodą POST do tej samej strony",
    html_formularz(b_lewy, metoda="post", ten_sam_plik=True),
)

kryterium(
    "A.3.3",
    "Zewnętrzny arkusz styl.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# A.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "A.4.1",
    "Baner: biały kolor czcionki, wyrównanie tekstu do środka, wysokość 370 px",
    wszystkie(
        css_dla("styl.css", b_baner, "color", "white"),
        css_dla("styl.css", b_baner, "text-align", "center"),
        css_dla("styl.css", b_baner, "height", "370px"),
    ),
)

kryterium(
    "A.4.2",
    "Blok z informacją o rozgrywce: biały kolor czcionki, text-align center, szerokość 200px, margin 10px, border 1px solid black, border-radius 10px",
    wszystkie(
        css_dla("styl.css", b_mecz, "color", "white"),
        css_dla("styl.css", b_mecz, "text-align", "center"),
        css_dla("styl.css", b_mecz, "width", "200px"),
        css_dla("styl.css", b_mecz, "margin", "10px"),
        css_dla("styl.css", b_mecz, "border", "1px solid black"),
        css_dla("styl.css", b_mecz, "border-radius", "10px"),
    ),
)

kryterium(
    "A.4.3",
    "Najechanie kursorem na blok z informacją o rozgrywce: kolor ramki biały (:hover)",
    ktorykolwiek(
        css_dla("styl.css", b_mecz, "border-color", "white", pseudoklasa=":hover"),
        css_dla("styl.css", b_mecz, "border", "1px solid white", pseudoklasa=":hover"),
    ),
)

kryterium(
    "A.4.4",
    "Blok główny: tło WhiteSmoke, wysokość 50 px",
    wszystkie(
        css_dla("styl.css", b_glowny, "background-color", "WhiteSmoke"),
        css_dla("styl.css", b_glowny, "height", "50px"),
    ),
)

kryterium(
    "A.4.5",
    "Blok lewy: tło WhiteSmoke, szerokość 70%, wysokość 230 px",
    wszystkie(
        css_dla("styl.css", b_lewy, "background-color", "WhiteSmoke"),
        css_dla("styl.css", b_lewy, "width", "70%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_lewy, "height", "230px"),
    ),
)

kryterium(
    "A.4.6",
    "Blok prawy: tło WhiteSmoke, szerokość 30%, wysokość 230 px, wyrównanie tekstu do prawej",
    wszystkie(
        css_dla("styl.css", b_prawy, "background-color", "WhiteSmoke"),
        css_dla("styl.css", b_prawy, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "height", "230px"),
        css_dla("styl.css", b_prawy, "text-align", "right"),
    ),
)

kryterium(
    "A.4.7",
    "Znacznik body: krój czcionki Tahoma, kolor tła Crimson",
    wszystkie(
        css("styl.css", "body", "font-family", "Tahoma"),
        css("styl.css", "body", "background-color", "Crimson"),
    ),
)

kryterium(
    "A.4.8",
    "Znacznik h2: wyrównanie tekstu do środka, odstęp między literami 7px, text-transform: capitalize",
    wszystkie(
        css("styl.css", "h2", "text-align", "center"),
        css("styl.css", "h2", "letter-spacing", "7px"),
        css("styl.css", "h2", "text-transform", "capitalize"),
    ),
)

# ---------------------------------------------------------------------------
# A.5 Skrypty
# ---------------------------------------------------------------------------

kryterium(
    "A.5.1",
    "Połączenie z serwerem bazy danych (localhost, root) i wybór bazy egzamin; brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_ok(s_pusty),
        php_ok(s_poz3),
        php_ok(s_poz1),
        php_polaczenie("futbol.php", "egzamin", wymagaj_localhost_root=True),
    ),
)

kryterium("A.5.2", "Po wykonaniu operacji na bazie skrypt zamyka połączenie z serwerem", php_zamkniecie("futbol.php"))

kryterium(
    "A.5.3",
    "Skrypt 1 wysyła zapytanie 1 (rozgrywka, zespol1 = 'EVG')",
    kod_php("futbol.php", r"SELECT.+FROM\s+`?rozgrywka`?.+zespol1\s*=\s*['\"]?\s*\\?['\"]?EVG"),
)


def _bloki_meczow():
    """Liczba bloków (rodziców nagłówków h3) w bloku mecze."""
    if b_mecze.tag is None:
        return []
    return [h3.parent for h3 in b_mecze.tag.select("h3")]


_bm = _bloki_meczow()

kryterium(
    "A.5.4",
    "Skrypt 1 generuje po jednym bloku dla każdego z 5 wierszy zwróconych zapytaniem (osobne bloki z h3, h4, p)",
    (
        len(_bm) == 5 and len({id(b) for b in _bm}) == 5 and all(b.select_one("h4") and b.select_one("p") for b in _bm),
        f"znaleziono {len(_bm)} bloków z nagłówkiem h3, oczekiwano 5 osobnych",
    ),
)

kryterium(
    "A.5.5",
    "Skrypt 1: h3 '<zespół 1> - <zespół 2>', h4 wynik, paragraf 'w dniu: <data rozgrywki>'",
    wszystkie(
        html_tekst(b_mecze, "h3", ["EVG - FCB", "EVG - JUV", "EVG - RM"]),
        html_tekst(b_mecze, "h4", ["3:1", "2:3", "3:0", "2:0", "1:1"]),
        html_tekst(
            b_mecze,
            "p",
            ["w dniu: 2019-05-14", "w dniu: 2019-05-20", "w dniu: 2019-05-13", "w dniu: 2019-05-16", "w dniu: 2019-05-22"],
        ),
    ),
)

kryterium(
    "A.5.6",
    "Skrypt 2: puste pole edycyjne - nie jest wykonywana żadna akcja (brak elementów listy)",
    wszystkie(
        php_ok(s_pusty),
        (b_lewy_pusty.tag is not None and not b_lewy_pusty.tag.select("ul li"), "dla pustego pola wyświetlono elementy listy"),
    ),
)

kryterium(
    "A.5.7",
    "Skrypt 2 wysyła zmodyfikowane zapytanie 2: warunek pozycja_id równy wartości z pola edycyjnego",
    kod_php("futbol.php", r"SELECT.+imie.+nazwisko.+FROM\s+`?zawodnik`?.+pozycja_id\s*=\s*(?:['\"]?\s*\.?\s*\{?\$|\?|:\w+)"),
)

kryterium(
    "A.5.8",
    "Skrypt 2 dla pozycji 3 wyświetla w paragrafach, jako elementy listy punktowanej: Grzegorz Krychowiak, Kamil Grosicki",
    wszystkie(
        html_element(b_lewy_poz3, "ul li p", dokladnie=2),
        html_tekst(b_lewy_poz3, "ul li p", ["Grzegorz Krychowiak", "Kamil Grosicki"]),
    ),
)

kryterium(
    "A.5.9",
    "Skrypt 2 dla pozycji 1 wyświetla tylko bramkarza: Wojciech Szczesny",
    wszystkie(
        html_element(b_lewy_poz1, "ul li", dokladnie=1),
        html_tekst(b_lewy_poz1, "ul li p", "Wojciech Szczesny"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
