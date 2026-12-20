import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2021-01-01", baza="egzamin", import_sql="egzamin.sql")

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z egzamin.sql do bazy egzamin udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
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
    "R.1.4",
    "Zapytanie 2: imie i nazwisko z tabeli zawodnik dla pozycja_id = 3 (Grzegorz Krychowiak, Kamil Grosicki)",
    zapytanie(
        2,
        wierszy=2,
        kolumn=2,
        nazwy_kolumn=["imie", "nazwisko"],
        zawiera_wiersz=[("Grzegorz", "Krychowiak"), ("Kamil", "Grosicki")],
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: id zawodnika, nazwisko i nazwa pozycji dla id 1, 2, 3 (3 rekordy)",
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
    "R.1.6",
    "Zapytanie 4: usunięcie tabeli liga (DROP TABLE liga)",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"DROP\s+TABLE\s+(?:IF\s+EXISTS\s+)?`?liga`?"]),
        sql_sprawdz("SHOW TABLES LIKE 'liga'", wierszy=0),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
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
b_prawy = blok(s, zawiera_selektor="img[src='zad1.png']")
b_lewy_poz3 = blok(s_poz3, zawiera_selektor="form")
b_lewy_pusty = blok(s_pusty, zawiera_selektor="form")
b_lewy_poz1 = blok(s_poz1, zawiera_selektor="form")
b_kontener = rodzic(b_baner, "kontener całej strony")

kryterium(
    "R.2.1",
    "Plik zad1.png przeskalowany z zachowaniem proporcji: szerokość 150 px, wysokość 165 px (±5 px), przezroczystość",
    wszystkie(
        obraz("zad1.png", szerokosc=150, tolerancja=0, przezroczyste=True, format="PNG"),
        obraz("zad1.png", wysokosc=165, tolerancja=5),
    ),
)

kryterium(
    "R.2.2",
    "Plik futbol.php z właściwym standardem kodowania polskich znaków",
    wszystkie(plik_istnieje("futbol.php"), html5(s, wymagaj_lang=False)),
)

kryterium("R.2.3", "Tytuł strony: Rozgrywki futbolowe", html_tytul(s, "Rozgrywki futbolowe"))


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.4",
    "Podział strony na bloki (znaczniki sekcji): baner, mecze (z blokami rozgrywek), główny, lewy, prawy",
    wszystkie(
        _rozne_bloki(b_baner, b_mecze, b_glowny, b_lewy, b_prawy),
        _rozne_bloki(b_mecz, b_mecze),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=6),
    ),
)

kryterium(
    "R.2.5",
    "Nagłówki h2 'Światowe rozgrywki piłkarskie' (baner), 'Reprezentacja Polski' (główny) i paragraf",
    wszystkie(
        html_tekst(b_baner, "h2", "Światowe rozgrywki piłkarskie"),
        html_tekst(b_glowny, "h2", "Reprezentacja Polski"),
        html_element(s, "p", min_ile=1),
    ),
)

kryterium(
    "R.2.6",
    "Obrazy obraz1.jpg (baner) i zad1.png (prawy); przynajmniej jeden ma alt ('boisko' lub 'piłkarz')",
    wszystkie(
        html_atrybut(b_baner, "img", "src", "obraz1.jpg"),
        html_atrybut(b_prawy, "img", "src", "zad1.png"),
        ktorykolwiek(
            html_atrybut(b_baner, "img[src='obraz1.jpg']", "alt", "boisko"),
            html_atrybut(b_prawy, "img[src='zad1.png']", "alt", "piłkarz"),
        ),
    ),
)

kryterium("R.2.7", "W bloku lewym umieszczono formularz <form>", html_element(b_lewy, "form"))

kryterium(
    "R.2.8",
    "W formularzu pole edycyjne oraz przycisk 'Sprawdź'",
    wszystkie(
        html_element(b_lewy, "form input:not([type='submit']):not([type='button']):not([type='reset'])"),
        html_przycisk_submit(b_lewy, tekst="Sprawdź"),
    ),
)

kryterium(
    "R.2.9",
    "W bloku lewym lista punktowana <ul>, <li> (generowana skryptem lub HTML)",
    wszystkie(
        html_element(b_lewy, "ul", min_ile=1),
        ktorykolwiek(
            html_element(b_lewy, "ul li", min_ile=1),
            html_element(b_lewy_poz3, "ul li", min_ile=1),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Przycisk wysyła dane z formularza (submit) oraz pole jest typu liczbowego (number)",
    wszystkie(
        html_przycisk_submit(b_lewy),
        html_atrybut(b_lewy, "form input", "type", "number"),
    ),
)

kryterium(
    "R.3.3",
    "Formularz wysyła dane metodą POST do tego samego pliku",
    html_formularz(b_lewy, metoda="post", ten_sam_plik=True),
)

kryterium(
    "R.3.4",
    "Zewnętrzny arkusz styl.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Krój czcionki Tahoma dla body lub kontenera całej strony",
    ktorykolwiek(
        css("styl.css", ["body", "html", "*"], "font-family", "Tahoma"),
        css_dla("styl.css", b_kontener, "font-family", "Tahoma"),
    ),
)

kryterium(
    "R.4.2",
    "Tło Crimson (body lub kontener) oraz WhiteSmoke (bloki główny, lewy, prawy)",
    wszystkie(
        ktorykolwiek(
            css("styl.css", ["body", "html"], "background-color", "Crimson"),
            css_dla("styl.css", b_kontener, "background-color", "Crimson"),
        ),
        css_dla("styl.css", b_glowny, "background-color", "WhiteSmoke"),
        css_dla("styl.css", b_lewy, "background-color", "WhiteSmoke"),
        css_dla("styl.css", b_prawy, "background-color", "WhiteSmoke"),
    ),
)

kryterium("R.4.3", "Biały kolor czcionki dla banera", css_dla("styl.css", b_baner, "color", "white"))

kryterium(
    "R.4.4",
    "Wysokość: baner 370px, blok główny 50px, bloki lewy i prawy 230px",
    wszystkie(
        css_dla("styl.css", b_baner, "height", "370px"),
        css_dla("styl.css", b_glowny, "height", "50px"),
        css_dla("styl.css", b_lewy, "height", "230px"),
        css_dla("styl.css", b_prawy, "height", "230px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: blok lewy 70%, blok prawy 30%",
    wszystkie(
        css_dla("styl.css", b_lewy, "width", "70%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "width", "30%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka (baner, h2) oraz do prawej (blok prawy)",
    wszystkie(
        css_dla("styl.css", b_baner, "text-align", "center"),
        css("styl.css", "h2", "text-align", "center"),
        css_dla("styl.css", b_prawy, "text-align", "right"),
    ),
)

kryterium(
    "R.4.7",
    "Pojedynczy blok rozgrywki: margin 10px, kolor biały, szerokość 200px, text-align center",
    wszystkie(
        css_dla("styl.css", b_mecz, "margin", "10px"),
        css_dla("styl.css", b_mecz, "color", "white"),
        css_dla("styl.css", b_mecz, "width", "200px"),
        css_dla("styl.css", b_mecz, "text-align", "center"),
    ),
)

kryterium(
    "R.4.8",
    "Pojedynczy blok rozgrywki: border 1px solid (black) oraz border-radius 10px",
    wszystkie(
        ktorykolwiek(
            css_dla("styl.css", b_mecz, "border", "1px solid black"),
            css_dla("styl.css", b_mecz, "border", "1px solid"),
        ),
        css_dla("styl.css", b_mecz, "border-radius", "10px"),
    ),
)

kryterium(
    "R.4.9",
    "Po najechaniu kursorem (:hover) na pojedynczy blok rozgrywki kolor ramki zmienia się na biały",
    ktorykolwiek(
        css_dla("styl.css", b_mecz, "border-color", "white", pseudoklasa=":hover"),
        css_dla("styl.css", b_mecz, "border", "1px solid white", pseudoklasa=":hover"),
    ),
)

kryterium(
    "R.4.10",
    "Selektor h2: letter-spacing 7px oraz kapitaliki (text-transform: capitalize lub font-variant: small-caps)",
    wszystkie(
        css("styl.css", "h2", "letter-spacing", "7px"),
        ktorykolwiek(
            css("styl.css", "h2", "text-transform", "capitalize"),
            css("styl.css", "h2", "font-variant", "small-caps"),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt napisano w języku PHP i działa bez błędów/ostrzeżeń",
    wszystkie(
        php_ok(s),
        php_ok(s_pusty),
        php_ok(s_poz3),
        php_ok(s_poz1),
        kod_php("futbol.php", r"\S+"),
    ),
)

kryterium(
    "R.5.2",
    "Połączenie z serwerem bazy danych i wybór bazy egzamin",
    php_polaczenie("futbol.php", "egzamin"),
)

kryterium("R.5.3", "Zamknięcie połączenia z bazą danych", php_zamkniecie("futbol.php"))

kryterium(
    "R.5.4",
    "W skrypcie obsługującym formularz zastosowano tablicę $_POST",
    kod_php("futbol.php", r"\$_POST\s*\["),
)

kryterium(
    "R.5.5",
    "Skrypt 1 wysyła zapytanie 1 lub Skrypt 2 wysyła zmodyfikowane zapytanie 2 (pozycja_id = pole edycyjne)",
    ktorykolwiek(
        kod_php("futbol.php", r"SELECT.+FROM\s+`?rozgrywka`?.+zespol1\s*=\s*['\"]?\s*\\?['\"]?EVG"),
        kod_php("futbol.php", r"SELECT.+imie.+nazwisko.+FROM\s+`?zawodnik`?.+pozycja_id\s*=\s*(?:['\"]?\s*\.?\s*\{?\$|\?|:\w+)"),
    ),
)


def _bloki_meczow():
    if b_mecze.tag is None:
        return []
    return [h3.parent for h3 in b_mecze.tag.select("h3")]


_bm = _bloki_meczow()

kryterium(
    "R.5.6",
    "Skrypt 1 definiuje blok (znacznik sekcji) i wyświetla w nim dane dotyczące jednego rekordu",
    (
        len(_bm) >= 1 and all(b.name in ("div", "section", "article", "aside") and b.select_one("h4") and b.select_one("p") for b in _bm),
        "brak pojedynczych bloków sekcji z h3, h4, p dla rekordów rozgrywek",
    ),
)

kryterium(
    "R.5.7",
    "Skrypt 1: h3 '<zespół 1> - <zespół 2>', h4 '<wynik>', paragraf 'w dniu: <data rozgrywki>'",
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
    "R.5.8",
    "Liczba wygenerowanych bloków skryptem 1 odpowiada liczbie wierszy zwróconych zapytaniem (5)",
    (
        len(_bm) == 5 and len({id(b) for b in _bm}) == 5,
        f"znaleziono {len(_bm)} bloków, oczekiwano 5 osobnych",
    ),
)

kryterium(
    "R.5.9",
    "Skrypt 2 wyświetla imiona i nazwiska, jeśli wypełniono pole edycyjne (brak akcji dla pustego pola)",
    wszystkie(
        (b_lewy_pusty.tag is not None and not b_lewy_pusty.tag.select("ul li"), "dla pustego pola wyświetlono elementy listy"),
        html_element(b_lewy_poz3, "ul li", dokladnie=2),
        html_tekst(b_lewy_poz3, "ul li", ["Grzegorz Krychowiak", "Kamil Grosicki"]),
        html_element(b_lewy_poz1, "ul li", dokladnie=1),
        html_tekst(b_lewy_poz1, "ul li", "Wojciech Szczesny"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
