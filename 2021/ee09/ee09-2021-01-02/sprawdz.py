import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2021-01-02", baza="egzamin", import_sql="egzamin.sql", bez_komentarzy=True)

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
    "Zapytanie 1: imie i nazwisko z tabeli zawodnik dla pozycja_id = 4 (Arkadiusz Milik, Adam Buksa)",
    wszystkie(
        zapytanie(
            1,
            wierszy=2,
            kolumn=2,
            nazwy_kolumn=["imie", "nazwisko"],
            zawiera_wiersz=[("Arkadiusz", "Milik"), ("Adam", "Buksa")],
        ),
        # inni zawodnicy na pozycji nr 4 oraz pozycja o wyższym numerze
        zapytanie_jak_wzor(
            1,
            "SELECT imie, nazwisko FROM zawodnik WHERE pozycja_id = 4",
            przed="UPDATE zawodnik SET pozycja_id = 4 WHERE id = 1; UPDATE zawodnik SET pozycja_id = 5 WHERE id = 7",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: zespol, punkty, grupa z tabeli liga sortowane malejąco wg punktów (6 rekordów)",
    wszystkie(
        zapytanie(
            2,
            wierszy=6,
            kolumn=3,
            nazwy_kolumn=["zespol", "punkty", "grupa"],
            wszystkie_wiersze=[
                ("EVG", 34, "A"),
                ("ARS", 24, "C"),
                ("FCB", 21, "A"),
                ("CHL", 17, "C"),
                ("JUV", 13, "B"),
                ("RM", 5, "B"),
            ],
            kolejnosc=True,
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT zespol, punkty, grupa FROM liga ORDER BY punkty DESC",
            przed="UPDATE liga SET punkty = 40 WHERE id = 3; UPDATE liga SET punkty = 0 WHERE id = 1; INSERT INTO liga (zespol, punkty, grupa) VALUES ('LEG', 9, 'D')",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: id, nazwisko z tabeli zawodnik oraz nazwa z tabeli pozycja dla id 3 lub 5 (2 rekordy)",
    wszystkie(
        zapytanie(
            3,
            wierszy=2,
            kolumn=3,
            nazwy_kolumn={0: "id", 1: "nazwisko", 2: "nazwa"},
            zawiera_wiersz=[
                (3, "Bednarek", "obronca"),
                (5, "Grosicki", "pomocnik"),
            ],
        ),
        # zawodnicy na innych pozycjach
        zapytanie_jak_wzor(
            3,
            "SELECT zawodnik.id, nazwisko, pozycja.nazwa FROM zawodnik JOIN pozycja ON zawodnik.pozycja_id = pozycja.id WHERE zawodnik.id = 3 OR zawodnik.id = 5",
            przed="UPDATE zawodnik SET pozycja_id = 4 WHERE id = 3; UPDATE zawodnik SET pozycja_id = 1 WHERE id = 5",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: usunięcie wszystkich danych z tabeli rozgrywka bez usuwania tabeli (TRUNCATE lub DELETE)",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"(?:TRUNCATE(?:\s+TABLE)?|DELETE\s+FROM)\s+`?rozgrywka`?"]),
        sql_sprawdz("SHOW TABLES LIKE 'rozgrywka'", wierszy=1),
        sql_sprawdz("SELECT COUNT(*) FROM rozgrywka", wartosc=0),
        # usuwa każdy wiersz (także dodany później), a pozostałe tabele zostają bez zmian
        zapytanie_jak_wzor(
            4,
            "DELETE FROM rozgrywka",
            przed="INSERT INTO rozgrywka (id, zespol1, zespol2, wynik, data_rozgrywki) VALUES (50, 'LEG', 'WIS', '1:0', '2021-01-10')",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("liga.php")
s_poz3 = wyslij_formularz("liga.php", ["3"])
s_poz4 = wyslij_formularz("liga.php", ["4"])

b_baner = blok(s, zawiera_tekst="Reprezentacja polski w piłce nożnej")
b_lewy = blok(s, zawiera_selektor="form")
b_prawy = blok(s, zawiera_selektor="ol")
b_glowny = blok(s, zawiera_tekst="Liga mistrzów")
b_druzyna = blok(s, zawiera_selektor="h1")
b_liga = rodzic(b_druzyna, "blok liga")
b_kontener = rodzic(b_baner, "kontener całej strony")

b_prawy_poz3 = blok(s_poz3, zawiera_selektor="ol")
b_prawy_poz4 = blok(s_poz4, zawiera_selektor="ol")

kryterium(
    "R.2.1",
    "Plik zad2.png przeskalowany z zachowaniem proporcji: szerokość 50 px, wysokość 71 px (±5 px), przezroczystość",
    wszystkie(
        obraz("zad2.png", szerokosc=50, tolerancja=0, przezroczyste=True, format="PNG"),
        obraz("zad2.png", wysokosc=71, tolerancja=5),
    ),
)

kryterium(
    "R.2.2",
    "Plik liga.php z właściwym standardem kodowania polskich znaków",
    wszystkie(plik_istnieje("liga.php"), html5(s, wymagaj_lang=False)),
)

kryterium("R.2.3", "Tytuł strony: piłka nożna", html_tytul(s, "piłka nożna"))


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.4",
    "Podział strony na bloki (znaczniki sekcji): baner, lewy, prawy, główny, liga (z blokami drużyn)",
    wszystkie(
        _rozne_bloki(b_baner, b_lewy, b_prawy, b_glowny, b_liga),
        _rozne_bloki(b_druzyna, b_liga),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=6),
    ),
)

kryterium(
    "R.2.5",
    "Nagłówki h3 'Reprezentacja polski w piłce nożnej' (baner) i 'Liga mistrzów' (główny) oraz paragraf z PESEL",
    wszystkie(
        html_tekst(b_baner, "h3", "Reprezentacja polski w piłce nożnej"),
        html_tekst(b_glowny, "h3", "Liga mistrzów"),
        html_podpis(b_lewy, "p", "Autor:"),
    ),
)

kryterium(
    "R.2.6",
    "Obrazy obraz1.jpg (baner) i zad2.png (lewy); przynajmniej jeden ma alt ('reprezentacja' lub 'piłka')",
    wszystkie(
        html_atrybut(b_baner, "img", "src", "obraz1.jpg"),
        html_atrybut(b_lewy, "img", "src", "zad2.png"),
        ktorykolwiek(
            html_atrybut(b_baner, "img[src='obraz1.jpg']", "alt", "reprezentacja"),
            html_atrybut(b_lewy, "img[src='zad2.png']", "alt", "piłka"),
        ),
    ),
)

kryterium("R.2.7", "W bloku lewym umieszczono formularz <form>", html_element(b_lewy, "form"))

kryterium(
    "R.2.8",
    "W formularzu lista rozwijalna z 4 elementami oraz przycisk 'Zobacz'",
    wszystkie(
        html_element(b_lewy, "form select option", dokladnie=4),
        html_przycisk_submit(b_lewy, tekst="Zobacz"),
    ),
)

kryterium(
    "R.2.9",
    "W bloku prawym lista numerowana <ol>, <li> (generowana skryptem lub HTML)",
    wszystkie(
        html_element(b_prawy, "ol", min_ile=1),
        ktorykolwiek(
            html_element(b_prawy, "ol li", min_ile=1),
            html_element(b_prawy_poz3, "ol li", min_ile=1),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium("R.3.2", "Przycisk wysyła dane z formularza (submit)", html_przycisk_submit(b_lewy))

kryterium(
    "R.3.3",
    "Formularz wysyła dane metodą POST do tego samego pliku",
    html_formularz(b_lewy, metoda="post", ten_sam_plik=True),
)

kryterium(
    "R.3.4",
    "Zewnętrzny arkusz styl2.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl2.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Krój czcionki Verdana dla body lub kontenera całej strony",
    ktorykolwiek(
        css("styl2.css", ["body", "html", "*"], "font-family", "Verdana"),
        css_dla("styl2.css", b_kontener, "font-family", "Verdana"),
    ),
)

kryterium(
    "R.4.2",
    "Tło SeaGreen (body lub kontener) oraz WhiteSmoke (blok lewy i prawy)",
    wszystkie(
        ktorykolwiek(
            css("styl2.css", ["body", "html"], "background-color", "SeaGreen"),
            css_dla("styl2.css", b_kontener, "background-color", "SeaGreen"),
        ),
        css_dla("styl2.css", b_lewy, "background-color", "WhiteSmoke"),
        css_dla("styl2.css", b_prawy, "background-color", "WhiteSmoke"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera i bloku głównego",
    wszystkie(
        css_dla("styl2.css", b_baner, "color", "white"),
        css_dla("styl2.css", b_glowny, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość: baner 330px, blok lewy i prawy 150px",
    wszystkie(
        css_dla("styl2.css", b_baner, "height", "330px"),
        css_dla("styl2.css", b_lewy, "height", "150px"),
        css_dla("styl2.css", b_prawy, "height", "150px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: blok lewy 30%, blok prawy 70%",
    wszystkie(
        css_dla("styl2.css", b_lewy, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_prawy, "width", "70%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla banera, bloku lewego i selektora h3",
    wszystkie(
        css_dla("styl2.css", b_baner, "text-align", "center"),
        css_dla("styl2.css", b_lewy, "text-align", "center"),
        css("styl2.css", "h3", "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Pojedynczy blok drużyny: margin 5px, kolor biały, szerokość 170px, text-align center",
    wszystkie(
        css_dla("styl2.css", b_druzyna, "margin", "5px"),
        css_dla("styl2.css", b_druzyna, "color", "white"),
        css_dla("styl2.css", b_druzyna, "width", "170px"),
        css_dla("styl2.css", b_druzyna, "text-align", "center"),
    ),
)

kryterium(
    "R.4.8",
    "Pojedynczy blok drużyny: border 1px solid white oraz border-radius 15px",
    wszystkie(
        css_dla("styl2.css", b_druzyna, "border", "1px solid white"),
        css_dla("styl2.css", b_druzyna, "border-radius", "15px"),
    ),
)

kryterium(
    "R.4.9",
    "Po najechaniu kursorem (:hover) na pojedynczy blok drużyny: tło białe, czcionka czarna",
    wszystkie(
        css_dla("styl2.css", b_druzyna, "background-color", "white", pseudoklasa=":hover"),
        css_dla("styl2.css", b_druzyna, "color", "black", pseudoklasa=":hover"),
    ),
)

kryterium(
    "R.4.10",
    "Selektor h3: letter-spacing 6px oraz kapitaliki (text-transform: capitalize lub font-variant: small-caps)",
    wszystkie(
        css("styl2.css", "h3", "letter-spacing", "6px"),
        ktorykolwiek(
            css("styl2.css", "h3", "text-transform", "capitalize"),
            css("styl2.css", "h3", "font-variant", "small-caps"),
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
        php_ok(s_poz3),
        php_ok(s_poz4),
        kod_php("liga.php", r"\S+"),
    ),
)

kryterium(
    "R.5.2",
    "Połączenie z serwerem bazy danych i wybór bazy egzamin",
    php_polaczenie("liga.php", "egzamin"),
)

kryterium("R.5.3", "Zamknięcie połączenia z bazą danych", php_zamkniecie("liga.php"))

kryterium(
    "R.5.4",
    "W skrypcie obsługującym formularz zastosowano tablicę $_POST",
    kod_php("liga.php", r"\$_POST\s*\["),
)

kryterium(
    "R.5.5",
    "Skrypt 1 wysyła zmodyfikowane zapytanie 1 lub Skrypt 2 wysyła zapytanie 2",
    ktorykolwiek(
        kod_php("liga.php", r"SELECT.+imie.+nazwisko.+FROM\s+`?zawodnik`?.+pozycja_id\s*=\s*(?:['\"\s.{]*\$|\?|:\w+)"),
        kod_php("liga.php", r"SELECT.+zespol.+punkty.+grupa.+FROM\s+`?liga`?.+ORDER\s+BY\s+`?punkty`?\s+DESC"),
    ),
)

kryterium(
    "R.5.6",
    "Skrypt 1 wyświetla zwrócone zapytaniem imiona i nazwiska dla pozycji wybranej w formularzu",
    wszystkie(
        html_element(b_prawy_poz3, "ol li", dokladnie=2),
        html_tekst(b_prawy_poz3, "ol li", ["Grzegorz Krychowiak", "Kamil Grosicki"]),
        html_element(b_prawy_poz4, "ol li", dokladnie=2),
        html_tekst(b_prawy_poz4, "ol li", ["Arkadiusz Milik", "Adam Buksa"]),
    ),
)


def _bloki_druzyn():
    if b_liga.tag is None:
        return []
    return [h1.parent for h1 in b_liga.tag.select("h1")]


_bd = _bloki_druzyn()

kryterium(
    "R.5.7",
    "Skrypt 2 definiuje blok (znacznik sekcji) i wyświetla w nim dane dotyczące jednego rekordu",
    (
        len(_bd) >= 1 and all(b.name in ("div", "section", "article", "aside") and b.select_one("h2") and b.select_one("p") for b in _bd),
        "brak pojedynczych bloków sekcji z h2, h1, p dla drużyn",
    ),
)

DRUZYNY = [("EVG", 34, "A"), ("ARS", 24, "C"), ("FCB", 21, "A"), ("CHL", 17, "C"), ("JUV", 13, "B"), ("RM", 5, "B")]


def _tresc(blok_druzyny, znacznik):
    el = blok_druzyny.select_one(znacznik)
    return normalizuj_tekst(el.get_text(" ", strip=True)) if el else ""


def _zla_druzyna():
    """Opis pierwszego bloku, którego h2, h1 i p nie są danymi jednej drużyny (None = brak takich)."""
    wzory = {tuple(normalizuj_tekst(t) for t in (z, p, f"grupa: {g}")) for z, p, g in DRUZYNY}
    return next((t for t in (tuple(_tresc(b, zn) for zn in ("h2", "h1", "p")) for b in _bd) if t not in wzory), None)


kryterium(
    "R.5.8",
    "Skrypt 2: nazwa zespołu w h2, punkty w h1, paragraf 'grupa: <grupa>'",
    wszystkie(
        html_tekst(b_liga, "h2", ["EVG", "ARS", "FCB", "CHL", "JUV", "RM"]),
        html_tekst(b_liga, "h1", ["34", "24", "21", "17", "13", "5"]),
        html_tekst(b_liga, "p", ["grupa: A", "grupa: B", "grupa: C"]),
        (_zla_druzyna() is None, f"blok nie zawiera danych jednej drużyny w h2, h1 i p: {_zla_druzyna()}"),
    ),
)

kryterium(
    "R.5.9",
    "Liczba wygenerowanych bloków skryptem 2 odpowiada liczbie wierszy zwróconych zapytaniem (6)",
    (
        len(_bd) == 6 and len({id(b) for b in _bd}) == 6,
        f"znaleziono {len(_bd)} bloków, oczekiwano 6 osobnych",
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
