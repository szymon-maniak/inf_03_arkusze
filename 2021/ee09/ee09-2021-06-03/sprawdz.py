import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2021-06-03", baza="dane3", import_sql="dane.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z dane.sql do bazy dane3 udokumentowany plikiem egzamin.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: id, nazwa, opis, zdjecie z tabeli produkty dla id 18, 22, 23, 25 (4 rekordy)",
    zapytanie(
        1,
        wierszy=4,
        kolumn=4,
        nazwy_kolumn=["id", "nazwa", "opis", "zdjecie"],
        wszystkie_wiersze=[
            (18, "Alien4", "Zaloga statku Nostromo odbiera tajemniczy sygnal i laduje na planetoidzie...", "alien.jpg"),
            (22, "Koralowa wyspa", "Hamprey Bogart w jednej ze swoich wielkich rol.", "koralowa_wyspa.jpg"),
            (23, "krokodyl", "Gigantyczny krokodyl atakuje pewne miasto.", "krokodyl.jpg"),
            (25, "SteamPunk", "Wizja postapokaliptycznej planety", "steampunk.jpg"),
        ],
        kolejnosc=False,
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: id, nazwa, opis, zdjecie z tabeli produkty dla Rodzaje_id = 12 (11 rekordów)",
    wszystkie(
        zapytanie(
            2,
            wierszy=11,
            kolumn=4,
            nazwy_kolumn=["id", "nazwa", "opis", "zdjecie"],
            warunek_wierszy=lambda w: (
                {int(r[0]) for r in w} == {9, 11, 13, 14, 16, 17, 19, 20, 21, 24, 25},
                f"id wierszy: {[r[0] for r in w]}",
            ),
        ),
        # inne produkty rodzaju 12
        zapytanie_jak_wzor(
            2,
            "SELECT id, nazwa, opis, zdjecie FROM produkty WHERE Rodzaje_id = 12",
            przed="UPDATE produkty SET Rodzaje_id = 7 WHERE id = 9; UPDATE produkty SET Rodzaje_id = 12 WHERE id = 10; UPDATE produkty SET Rodzaje_id = 13 WHERE id = 25",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa z produkty i nazwa z rodzaje, gdzie opis zawiera 'Leia' (Star Wars 1..4 fantastyczne)",
    wszystkie(
        zapytanie(
            3,
            wierszy=4,
            kolumn=2,
            wszystkie_wiersze=[
                ("Star Wars 1", "fantastyczne"),
                ("Star Wars 2", "fantastyczne"),
                ("Star Wars 3", "fantastyczne"),
                ("Star Wars 4", "fantastyczne"),
            ],
            kolejnosc=False,
        ),
        # inny rodzaj filmu oraz „Leia” w opisie innego filmu
        zapytanie_jak_wzor(
            3,
            "SELECT produkty.nazwa, rodzaje.nazwa FROM produkty JOIN rodzaje ON produkty.Rodzaje_id = rodzaje.id WHERE opis LIKE '%Leia%'",
            przed="UPDATE produkty SET Rodzaje_id = 13 WHERE id = 17; UPDATE produkty SET opis = 'Leia i krokodyl' WHERE id = 23; UPDATE produkty SET opis = 'Luke Skywalker' WHERE id = 24",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: usunięcie wiersza z tabeli produkty o id = 15",
    wszystkie(
        zapytanie(4, sql_zawiera=r"DELETE\s+FROM\s+`?produkty`?"),
        sql_sprawdz("SELECT id FROM produkty WHERE id = 15", wierszy=0),
        # usunięty tylko ten jeden wiersz (wybrany po id, a nie po nazwie)
        zapytanie_jak_wzor(
            4,
            "DELETE FROM produkty WHERE id = 15",
            przed="UPDATE produkty SET nazwa = 'Alien3' WHERE id = 10",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("video.php")

b_baner_lewy = blok(s, zawiera_tekst="Internetowa wypożyczalnia filmów")
b_baner_prawy = blok(s, zawiera_selektor="table")
b_polecamy = blok(s, zawiera_tekst="Polecamy")
b_fantastyczne = blok(s, zawiera_tekst="Filmy fantastyczne")
b_stopka = blok(s, zawiera_selektor="form")
b_film = blok(s, zawiera_selektor="h4")
b_kontener = rodzic(b_stopka, "kontener całej strony")

kryterium(
    "R.2.1",
    "Plik koralowa_wyspa.jpg skadrowany do 226×150 px (dokładnie), JPEG",
    wszystkie(
        obraz("koralowa_wyspa.jpg", szerokosc=226, wysokosc=150, tolerancja=0, format="JPEG"),
        # wykadrowany w pionie z oryginału, a nie ściśnięty
        obraz_z_oryginalu("koralowa_wyspa.jpg"),
    ),
)

kryterium("R.2.2", "Witrynę zapisano w pliku video.php", plik_istnieje("video.php"))

kryterium("R.2.3", "Zastosowano właściwy standard kodowania polskich znaków", html5(s, wymagaj_lang=False))

kryterium("R.2.4", "Tytuł strony: Video On Demand", html_tytul(s, "Video On Demand"))


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.5",
    "Podział strony na bloki (znaczniki sekcji): dwa bloki banera, lista Polecamy, lista Filmy fantastyczne i stopka",
    wszystkie(
        _rozne_bloki(b_baner_lewy, b_baner_prawy, b_polecamy, b_fantastyczne, b_stopka),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=5),
    ),
)

kryterium(
    "R.2.6",
    "W banerze lewym h1 'Internetowa wypożyczalnia filmów' oraz w bloku listy h3 'Polecamy' lub 'Filmy fantastyczne'",
    wszystkie(
        html_tekst(b_baner_lewy, "h1", "Internetowa wypożyczalnia filmów"),
        ktorykolwiek(
            html_tekst(b_polecamy, "h3", "Polecamy"),
            html_tekst(b_fantastyczne, "h3", "Filmy fantastyczne"),
        ),
    ),
)

kryterium(
    "R.2.7",
    "W banerze prawym tabela 2 wiersze × 3 kolumny zgodna z obrazem 3 (Kryminał 20, Horror 30, Przygodowy 20)",
    wszystkie(
        html_tabela(b_baner_prawy, wierszy=2, kolumn=3, wymagaj_td=True),
        html_wiersze_tabeli(b_baner_prawy, [("Kryminał", "Horror", "Przygodowy"), ("20", "30", "20")], tylko_te=True),
    ),
)

kryterium(
    "R.2.8",
    "Przynajmniej jeden obraz ma tekst alternatywny 'film' (w HTML lub skrypcie)",
    ktorykolwiek(
        html_atrybut(s, "img", "alt", "film"),
        kod_php("video.php", r"alt\s*=\s*\\?['\"]film\\?['\"]"),
    ),
)

kryterium(
    "R.2.9",
    "W stopce formularz <form> z polem edycyjnym i przyciskiem",
    wszystkie(
        html_element(b_stopka, "form"),
        html_element(b_stopka, "form input:not([type='submit']):not([type='button']):not([type='reset'])", min_ile=1),
        html_element(b_stopka, "form button, form input[type='submit'], form input[type='button']", min_ile=1),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik pocztowy połączony z adresem mailto:ja@poczta.com",
    html_link(s, href="mailto:ja@poczta.com"),
)

kryterium("R.3.3", "Formularz wysyła dane metodą POST", html_formularz(b_stopka, metoda="post"))

kryterium(
    "R.3.4",
    "Pole edycyjne typu number oraz przycisk wysyłający dane (submit)",
    wszystkie(
        html_atrybut(b_stopka, "form input", "type", "number"),
        html_przycisk_submit(b_stopka),
    ),
)

kryterium(
    "R.3.5",
    "Zewnętrzny arkusz styl3.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl3.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki Verdana dla całej strony (*, body, html lub kontener)",
    ktorykolwiek(
        css("styl3.css", ["*", "body", "html"], "font-family", "Verdana"),
        css_dla("styl3.css", b_kontener, "font-family", "Verdana"),
    ),
)

kryterium(
    "R.4.2",
    "Tło #29434E (oba bloki banera i stopka) oraz #B0BEC5 (oba bloki listy)",
    wszystkie(
        css_dla("styl3.css", b_baner_lewy, "background-color", "#29434E"),
        css_dla("styl3.css", b_baner_prawy, "background-color", "#29434E"),
        css_dla("styl3.css", b_stopka, "background-color", "#29434E"),
        css_dla("styl3.css", b_polecamy, "background-color", "#B0BEC5"),
        css_dla("styl3.css", b_fantastyczne, "background-color", "#B0BEC5"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla obu bloków banera i stopki",
    wszystkie(
        css_dla("styl3.css", b_baner_lewy, "color", "white"),
        css_dla("styl3.css", b_baner_prawy, "color", "white"),
        css_dla("styl3.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość: oba bloki banera 70px, oba bloki listy 320px",
    wszystkie(
        css_dla("styl3.css", b_baner_lewy, "height", "70px"),
        css_dla("styl3.css", b_baner_prawy, "height", "70px"),
        css_dla("styl3.css", b_polecamy, "height", "320px"),
        css_dla("styl3.css", b_fantastyczne, "height", "320px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: baner lewy 70%, baner prawy 30%",
    wszystkie(
        css_dla("styl3.css", b_baner_lewy, "width", "70%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_baner_prawy, "width", "30%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla banera lewego",
    css_dla("styl3.css", b_baner_lewy, "text-align", "center"),
)

kryterium(
    "R.4.7",
    "Przynajmniej jeden pasek przewijania dla przynajmniej jednego bloku listy (overflow: scroll lub auto)",
    ktorykolwiek(
        css_dla("styl3.css", b_polecamy, "overflow", ["scroll", "auto"]),
        css_dla("styl3.css", b_polecamy, "overflow-y", ["scroll", "auto"]),
        css_dla("styl3.css", b_polecamy, "overflow-x", ["scroll", "auto"]),
        css_dla("styl3.css", b_fantastyczne, "overflow", ["scroll", "auto"]),
        css_dla("styl3.css", b_fantastyczne, "overflow-y", ["scroll", "auto"]),
        css_dla("styl3.css", b_fantastyczne, "overflow-x", ["scroll", "auto"]),
    ),
)

kryterium(
    "R.4.8",
    "Styl bloku filmu: padding 5px, szerokość 226px, wysokość 280px",
    wszystkie(
        css_dla("styl3.css", b_film, "padding", "5px"),
        css_dla("styl3.css", b_film, "width", "226px"),
        css_dla("styl3.css", b_film, "height", "280px"),
    ),
)

kryterium(
    "R.4.9",
    "Selektor h3: tło #546E7A, kolor biały, margin 0",
    wszystkie(
        css("styl3.css", "h3", "background-color", "#546E7A"),
        css("styl3.css", "h3", "color", "white"),
        css("styl3.css", "h3", "margin", "0"),
    ),
)

kryterium(
    "R.4.10",
    "Selektor h4: wyrównanie tekstu do środka, margin 0",
    wszystkie(
        css("styl3.css", "h4", "text-align", "center"),
        css("styl3.css", "h4", "margin", "0"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt
# ---------------------------------------------------------------------------

id_przed = {r[0] for r in sql_wiersze("SELECT id FROM produkty")}
s_post = wyslij_formularz("video.php", ["5"])

kryterium(
    "R.5.1",
    "Połączenie z serwerem bazy danych i wybór bazy dane3; brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_ok(s_post),
        php_polaczenie("video.php", "dane3"),
    ),
)

kryterium("R.5.2", "Zamknięcie połączenia z bazą danych", php_zamkniecie("video.php"))

kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 1 lub skrypt 2 - zapytanie 2, lub skrypt 3 - zapytanie 4",
    ktorykolwiek(
        # [^;] - całość w jednym zapytaniu, z warunkiem z zapytania 1 (id 18, 22, 23, 25) lub 2 (rodzaj 12)
        kod_php(
            "video.php",
            r"SELECT[^;]+\bid\b[^;]+nazwa[^;]+opis[^;]+zdjecie[^;]+FROM\s+`?produkty`?[^;]*WHERE[^;]*(?:\b18\b[^;]*\b25\b|Rodzaje_id[^;]*\b12\b)",
        ),
        kod_php("video.php", r"DELETE\s+FROM\s+`?produkty`?[^;]*WHERE[^;]*?(?:\$|\?|:\w+)"),
    ),
)


def _bloki_filmow(b_lista):
    if b_lista.tag is None:
        return []
    return [h4.parent for h4 in b_lista.tag.select("h4")]


def _poprawna_struktura_filmow(bloki):
    return (
        len(bloki) >= 1
        and all(
            b.name in ("div", "section", "article", "aside")
            and b.select_one("h4")
            and b.select_one("img")
            and b.select_one("p")
            for b in bloki
        ),
        "brak bloków filmów z elementami h4, img i p",
    )


def _dane_filmow(b_lista, warunek):
    """Czy kolejne bloki filmów mają h4 '<id>. <nazwa>', obraz i opis wszystkich filmów z bazy spełniających warunek?"""
    filmy = sql_wiersze(f"SELECT id, nazwa, opis, zdjecie FROM produkty WHERE {warunek} ORDER BY id")
    return wszystkie(
        html_wartosci(b_lista, "h4", [f"{nr}. {nazwa}" for nr, nazwa, _, _ in filmy]),
        html_wartosci(b_lista, "img", [zdjecie for *_, zdjecie in filmy], atrybut="src"),
        html_wartosci(b_lista, "p", [opis for _, _, opis, _ in filmy]),
    )


_bf_polecamy = _bloki_filmow(b_polecamy)
_bf_fantastyczne = _bloki_filmow(b_fantastyczne)

kryterium(
    "R.5.4",
    "Skrypt 1 lub 2 tworzy blok filmu: h4 '<id>. <nazwa>', obraz oraz paragraf z opisem z bazy",
    ktorykolwiek(
        wszystkie(
            _poprawna_struktura_filmow(_bf_polecamy),
            _dane_filmow(b_polecamy, "id IN (18, 22, 23, 25)"),
        ),
        wszystkie(
            _poprawna_struktura_filmow(_bf_fantastyczne),
            _dane_filmow(b_fantastyczne, "Rodzaje_id = 12"),
        ),
    ),
)

kryterium(
    "R.5.5",
    "Skrypt 1 (4 filmy) oraz skrypt 2 (11 filmów) wyświetlają wszystkie pobrane bloki przy zastosowaniu pętli",
    wszystkie(
        kod_php("video.php", r"\b(?:while|foreach|for)\s*\("),
        (
            len(_bf_polecamy) == 4 and len({id(b) for b in _bf_polecamy}) == 4,
            f"skrypt 1: znaleziono {len(_bf_polecamy)} bloków filmów, oczekiwano 4 osobnych",
        ),
        (
            len(_bf_fantastyczne) == 11 and len({id(b) for b in _bf_fantastyczne}) == 11,
            f"skrypt 2: znaleziono {len(_bf_fantastyczne)} bloków filmów, oczekiwano 11 osobnych",
        ),
        html_wartosci(b_polecamy, "h4", ["18. Alien4", "22. Koralowa wyspa", "23. krokodyl", "25. SteamPunk"]),
        html_wartosci(
            b_fantastyczne,
            "h4",
            [
                "9. Star Wars 1", "11. E.T.", "13. hobbit2", "14. Fantasy2", "16. hobbit3", "17. Star Wars 2",
                "19. Fantasy", "20. Star Wars 3", "21. hobbit", "24. Star Wars 4", "25. SteamPunk",
            ],
        ),
    ),
)

kryterium(
    "R.5.6",
    "Skrypt 3 usuwa z tabeli produkty wiersz o id podanym w formularzu (test dla id = 5)",
    wszystkie(
        sql_sprawdz("SELECT id FROM produkty WHERE id = 5", wierszy=0),
        sql_sprawdz(
            "SELECT id FROM produkty",
            warunek_wierszy=lambda w: (
                {r[0] for r in w} == id_przed - {5},
                f"oprócz wiersza 5 usunięto też: {sorted(id_przed - {5} - {r[0] for r in w})}",
            ),
        ),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
