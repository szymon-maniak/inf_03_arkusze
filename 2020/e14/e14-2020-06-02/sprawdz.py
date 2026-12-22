import re
import sys
from itertools import permutations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2020-06-02", baza="wynajem", plik_kwerend="baza.txt", uzytkownicy=["najemca"], bez_komentarzy=True)

# R.1 Operacje na bazie danych
kryterium(
    "R.1.1",
    "Kwerenda 1: tabela pokoje (id int, nazwa tekst, cena float)",
    wszystkie(
        zapytanie(1),
        sql_tabela_istnieje("pokoje", kolumny={"id": "int", "nazwa": "tekst", "cena": "float"}),
    ),
)
kryterium(
    "R.1.2",
    "Klucz podstawowy w tabeli pokoje na kolumnie id",
    sql_tabela_istnieje("pokoje", klucz_glowny="id"),
)
kryterium(
    "R.1.3",
    "Kwerenda 3: wstawienie 3 wierszy do tabeli pokoje (jednoosobowy, dwuosobowy, trzyosobowy)",
    wszystkie(
        zapytanie(3),
        sql_sprawdz(
            "SELECT id, nazwa FROM pokoje ORDER BY id",
            wierszy=3,
            zawiera_wiersz=[(1, "jednoosobowy"), (2, "dwuosobowy"), (3, "trzyosobowy")],
        ),
    ),
)
kryterium(
    "R.1.4",
    "Kwerenda 4: klucz obcy rezerwacje.id_pok -> pokoje.id",
    wszystkie(
        zapytanie(4),
        sql_tabela_istnieje("rezerwacje", klucz_obcy=("id_pok", "pokoje", "id")),
    ),
)
kryterium(
    "R.1.5",
    "Kwerenda 5: suma dni rezerwacji wg id_pok (1->31, 2->11, 3->13)",
    zapytanie(
        5,
        wierszy=3,
        kolumn=2,
        wszystkie_wiersze=[(1, 31), (2, 11), (3, 13)],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.6",
    "Kwerenda 6: suma dni rezerwacji latem (wartość 30)",
    wszystkie(
        zapytanie(6, wartosc=30),
        # dodatkowe rezerwacje, więc warunek inny niż na sezon da inną sumę
        zapytanie_jak_wzor(
            6,
            "SELECT SUM(liczba_dn) FROM rezerwacje WHERE sezon = 'lato'",
            przed="INSERT INTO rezerwacje (id_rez, id_pok, liczba_dn, sezon) VALUES (20, 2, 7, 'lato'), (21, 1, 9, 'zima')",
        ),
    ),
)


def _sprawdz_ceny_po_podwyzce(wiersze):
    ceny = {int(r[0]): float(r[1]) for r in wiersze}
    if len(ceny) != 3:
        return False, f"oczekiwano 3 wierszy w pokoje, jest {len(ceny)}"
    if abs(ceny.get(1, 0) - 115.0) > 0.1:
        return False, f"cena pokoju 1 to {ceny.get(1)}, oczekiwano 115"
    # Zasady dopuszczają pierwotną cenę pokoju 2 równą 170 (po +15%: 195.5) lub 100 (po +15%: 115)
    if abs(ceny.get(2, 0) - 195.5) > 0.1 and abs(ceny.get(2, 0) - 115.0) > 0.1:
        return False, f"cena pokoju 2 to {ceny.get(2)}, oczekiwano 195.5 (lub 115)"
    if abs(ceny.get(3, 0) - 241.5) > 0.1:
        return False, f"cena pokoju 3 to {ceny.get(3)}, oczekiwano 241.5"
    return True, ""


kryterium(
    "R.1.7",
    "Kwerenda 7: podniesienie cen w tabeli pokoje o 15%",
    wszystkie(
        zapytanie(7),
        sql_sprawdz("SELECT id, cena FROM pokoje ORDER BY id", warunek_wierszy=_sprawdz_ceny_po_podwyzce),
        # dodatkowy pokój: podwyżka ma być o 15% dla dowolnej ceny, a nie o kwotę dobraną do danych z arkusza
        zapytanie_jak_wzor(
            7,
            "UPDATE pokoje SET cena = cena * 1.15",
            przed="INSERT INTO pokoje (id, nazwa, cena) VALUES (40, 'apartament', 300)",
            po=(1, 2, 3),
            kontrola="SELECT id, ROUND(cena, 1) FROM pokoje",
        ),
    ),
)
kryterium(
    "R.1.8",
    "Kwerenda 8: utworzenie użytkownika najemca z hasłem n@JEM1@!",
    wszystkie(
        zapytanie(8, sql_zawiera=r"n@JEM1@!"),
        sql_haslo("najemca", "n@JEM1@!"),
    ),
)
kryterium(
    "R.1.9",
    "Wyeksportowana baza (tabele pokoje i rezerwacje) do pliku wynajem.sql",
    eksport_sql("wynajem.sql", tabele=["pokoje", "rezerwacje"]),
)

# Bloki stron
strona_cennik = pobierz_php("cennik.php")
b_baner1 = blok("index.html", zawiera_selektor="h2")
b_menu1 = blok("index.html", zawiera_selektor="a[href='index.html']")
b_menu2 = blok("index.html", zawiera_selektor="a[href='cennik.php']")
b_menu3 = blok("index.html", zawiera_selektor="a[href='kalkulator.html']")
b_lewy = blok("index.html", zawiera_selektor="img[src='1.jpg']")
b_srodkowy = blok("index.html", zawiera_selektor="img[src='2.jpg']")
b_prawy = blok("index.html", zawiera_selektor="img[src='3.jpg']")
b_stopka = blok("index.html", zawiera_selektor="p")

# baner2 jest pustym blokiem pomiędzy menu3 a blokiem lewym
_baner2_tag = b_menu3.tag.find_next_sibling() if b_menu3.tag is not None else None
b_baner2 = ElementRef(b_menu3.strona, _baner2_tag, "baner2")

b_srodkowy_cennik = blok(strona_cennik, zawiera_selektor="h1")

# R.2 Wygląd witryny internetowej
kryterium(
    "R.2.1",
    "Przynajmniej jeden obraz 1.jpg / 2.jpg / 3.jpg ma 200x200 px (±2 px) w skali szarości",
    ktorykolwiek(
        obraz("1.jpg", 200, 200, tolerancja=2, skala_szarosci=True, format="JPG"),
        obraz("2.jpg", 200, 200, tolerancja=2, skala_szarosci=True, format="JPG"),
        obraz("3.jpg", 200, 200, tolerancja=2, skala_szarosci=True, format="JPG"),
    ),
)
kryterium(
    "R.2.2",
    "Pliki index.html, cennik.php, kalkulator.html istnieją; na min. jednej kodowanie polskich znaków",
    wszystkie(
        pliki_istnieja("index.html", "cennik.php", "kalkulator.html"),
        ktorykolwiek(
            html5("index.html", wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False),
            html5(strona_cennik, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False),
            html5("kalkulator.html", wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False),
        ),
    ),
)
kryterium(
    "R.2.3",
    "Tytuł przynajmniej jednej strony: 'Pokoje'",
    ktorykolwiek(
        html_tytul("index.html", "Pokoje"),
        html_tytul(strona_cennik, "Pokoje"),
        html_tytul("kalkulator.html", "Pokoje"),
    ),
)
kryterium(
    "R.2.4",
    "Podział strony na 9 bloków sekcji (baner1, menu1-3, baner2, lewy, środkowy, prawy, stopka)",
    wszystkie(
        html_element(b_baner1, "h2"),
        html_element(b_menu1, "a"),
        html_element(b_menu2, "a"),
        html_element(b_menu3, "a"),
        (b_baner2.tag is not None, "brak pustego bloku baner2"),
        html_element(b_lewy, "img"),
        html_element(b_srodkowy, "img"),
        html_element(b_prawy, "img"),
        html_element(b_stopka, "p"),
    ),
)
kryterium(
    "R.2.5",
    "h2 'WYNAJEM POKOI' w banerze1, paragraf w stopce, h1 'Cennik' w bloku środkowym cennik.php",
    wszystkie(
        ktorykolwiek(
            html_tekst(b_baner1, "h2", "WYNAJEM POKOI"),
            html_tekst(strona_cennik, "h2", "WYNAJEM POKOI"),
            html_tekst("kalkulator.html", "h2", "WYNAJEM POKOI"),
        ),
        ktorykolwiek(
            html_element(b_stopka, "p"),
            html_element(strona_cennik, "footer p"),
            html_element("kalkulator.html", "footer p"),
        ),
        html_tekst(b_srodkowy_cennik, "h1", "Cennik"),
    ),
)
kryterium(
    "R.2.6",
    "Na index.html obrazy 1.jpg, 2.jpg, 3.jpg w blokach L/Ś/P z alt='Gdzie obrazek?'",
    wszystkie(
        html_atrybut(b_lewy, "img[src='1.jpg']", "alt", "Gdzie obrazek?", tolerancyjnie=True),
        html_atrybut(b_srodkowy, "img[src='2.jpg']", "alt", "Gdzie obrazek?", tolerancyjnie=True),
        html_atrybut(b_prawy, "img[src='3.jpg']", "alt", "Gdzie obrazek?", tolerancyjnie=True),
    ),
)
kryterium(
    "R.2.7",
    "Na cennik.php tabela o 3 kolumnach (table, tr, td)",
    html_tabela(strona_cennik, kolumn=3, wymagaj_td=True),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "Odnośnik POKOJE prowadzący ścieżką względną do index.html",
    ktorykolwiek(
        html_link("index.html", href="index.html", tekst="POKOJE", wzgledna=True),
        html_link(strona_cennik, href="index.html", tekst="POKOJE", wzgledna=True),
        html_link("kalkulator.html", href="index.html", tekst="POKOJE", wzgledna=True),
    ),
)
kryterium(
    "R.3.3",
    "Odnośnik CENNIK prowadzący ścieżką względną do cennik.php",
    ktorykolwiek(
        html_link("index.html", href="cennik.php", tekst="CENNIK", wzgledna=True),
        html_link(strona_cennik, href="cennik.php", tekst="CENNIK", wzgledna=True),
        html_link("kalkulator.html", href="cennik.php", tekst="CENNIK", wzgledna=True),
    ),
)
kryterium(
    "R.3.4",
    "Odnośnik KALKULATOR prowadzący ścieżką względną do kalkulator.html",
    ktorykolwiek(
        html_link("index.html", href="kalkulator.html", tekst="KALKULATOR", wzgledna=True),
        html_link(strona_cennik, href="kalkulator.html", tekst="KALKULATOR", wzgledna=True),
        html_link("kalkulator.html", href="kalkulator.html", tekst="KALKULATOR", wzgledna=True),
    ),
)
kryterium(
    "R.3.5",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    ktorykolwiek(
        html_arkusz_css("index.html", "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(strona_cennik, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css("kalkulator.html", "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "Kolory tła: #000033 (baner1/2, stopka), #E0E9F1 (menu1/3, śr.), #B3C6D9 (menu2, lewy, prawy)",
    wszystkie(
        css_dla("styl.css", b_baner1, "background-color", "#000033"),
        css_dla("styl.css", b_baner2, "background-color", "#000033"),
        css_dla("styl.css", b_stopka, "background-color", "#000033"),
        css_dla("styl.css", b_menu1, "background-color", "#E0E9F1"),
        css_dla("styl.css", b_menu3, "background-color", "#E0E9F1"),
        css_dla("styl.css", b_srodkowy, "background-color", "#E0E9F1"),
        css_dla("styl.css", b_menu2, "background-color", "#B3C6D9"),
        css_dla("styl.css", b_lewy, "background-color", "#B3C6D9"),
        css_dla("styl.css", b_prawy, "background-color", "#B3C6D9"),
    ),
)
kryterium(
    "R.4.2",
    "Wysokość: baner1/stopka 80px, baner2 20px, menu1-3 40px, lewy/śr./prawy 400px",
    wszystkie(
        css_dla("styl.css", b_baner1, "height", "80px"),
        css_dla("styl.css", b_stopka, "height", "80px"),
        css_dla("styl.css", b_baner2, "height", "20px"),
        css_dla("styl.css", b_menu1, "height", "40px"),
        css_dla("styl.css", b_menu2, "height", "40px"),
        css_dla("styl.css", b_menu3, "height", "40px"),
        css_dla("styl.css", b_lewy, "height", "400px"),
        css_dla("styl.css", b_srodkowy, "height", "400px"),
        css_dla("styl.css", b_prawy, "height", "400px"),
    ),
)
kryterium(
    "R.4.3",
    "Szerokość: menu1/3, lewy, prawy 33%; menu2, środkowy 34%",
    wszystkie(
        css_dla("styl.css", b_menu1, "width", "33%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_menu3, "width", "33%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_lewy, "width", "33%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "width", "33%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_menu2, "width", "34%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_srodkowy, "width", "34%", akceptuj_flex_grid=True),
    ),
)
kryterium(
    "R.4.4",
    "Biały kolor czcionki dla baner1, baner2 i stopki",
    wszystkie(
        css_dla("styl.css", b_baner1, "color", "white"),
        css_dla("styl.css", b_baner2, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white"),
    ),
)
kryterium(
    "R.4.5",
    "Padding (tylko górny): 10px dla baner1 i menu1-3; 100px dla lewego, środkowego i prawego",
    wszystkie(
        *[css_jedynie("styl.css", b, "padding", {"top": "10px"}) for b in (b_baner1, b_menu1, b_menu2, b_menu3)],
        *[css_jedynie("styl.css", b, "padding", {"top": "100px"}) for b in (b_lewy, b_srodkowy, b_prawy)],
    ),
)
kryterium(
    "R.4.6",
    "font-family Arial dla baner1 i stopki",
    wszystkie(
        css_dla("styl.css", b_baner1, "font-family", "Arial"),
        css_dla("styl.css", b_stopka, "font-family", "Arial"),
    ),
)
kryterium(
    "R.4.7",
    "Selektor a: kolor czarny, text-decoration none",
    wszystkie(
        css("styl.css", "a", "color", "black"),
        css("styl.css", "a", "text-decoration", "none"),
    ),
)
kryterium(
    "R.4.8",
    "Dla *, html lub body: font-size 20px i text-align center",
    wszystkie(
        css("styl.css", ("*", "html", "body"), "font-size", "20px"),
        css("styl.css", ("*", "html", "body"), "text-align", "center"),
    ),
)
kryterium(
    "R.4.9",
    "Selektory table i td: obramowanie linią ciągłą 1px",
    wszystkie(
        css("styl.css", "table", "border", "1px solid"),
        css("styl.css", "td", "border", "1px solid"),
    ),
)

# R.5 Skrypt połączenia z bazą
kryterium(
    "R.5.1",
    "Skrypt PHP w pliku cennik.php działa bez błędów",
    wszystkie(php_ok(strona_cennik), kod_php("cennik.php", r";")),
)
kryterium(
    "R.5.2",
    "Połączenie z serwerem (localhost, root, bez hasła, baza wynajem)",
    php_polaczenie("cennik.php", "wynajem", wymagaj_localhost_root=True),
)
kryterium(
    "R.5.3",
    "Zamknięcie połączenia z serwerem bazy danych",
    wszystkie(
        php_zamkniecie("cennik.php"),
        # po ostatnim zamknięciu połączenia nie ma już zapytań ani odczytu wyników
        kod_php("cennik.php", r"(mysqli_close\s*\(|->\s*close\s*\(|=\s*null\s*;)(?!.*(mysqli_(query|fetch\w*)|->\s*(query|fetch\w*|execute))\s*\()"),
    ),
)

# Strona na danych z dodatkowymi pokojami, więc wiersze muszą pochodzić z bazy
POKOJE = []
s_nowe = strona_cennik
if sql_tabela_istnieje("pokoje", kolumny={"id": None, "nazwa": None, "cena": None})[0]:
    wykonaj_sql("INSERT INTO pokoje (id, nazwa, cena) VALUES (40, 'apartament', 300), (41, 'schowek', 0)")
    POKOJE = sql_wiersze("SELECT id, nazwa, cena FROM pokoje")
    s_nowe = pobierz_php("cennik.php")
    wykonaj_sql("DELETE FROM pokoje WHERE id IN (40, 41)")

kryterium(
    "R.5.4",
    "Zapytanie wybierające wszystkie wiersze z tabeli pokoje",
    wszystkie(
        kod_php("cennik.php", r"SELECT\s+.+\s+FROM\s+`?pokoje`?"),
        (bool(POKOJE), "brak danych w tabeli pokoje"),
        html_tekst(s_nowe, "table", [nazwa for _, nazwa, _ in POKOJE]),
    ),
)


def _cena(cena):
    """Wzorzec ceny: 115, 115.00, 195.5, 195,50 (może być też z dopiskiem zł)."""
    liczba = f"{float(cena):g}"
    reszta = "0*" if "." in liczba else "([.,]0+)?"
    return re.compile(rf"^{liczba.replace('.', '[.,]')}{reszta}(\s*zł)?$")


kryterium(
    "R.5.5",
    "Skrypt wyświetla wszystkie dane pobrane z bazy (id, nazwa i cena każdego pokoju)",
    wszystkie(
        (bool(POKOJE), "brak danych w tabeli pokoje"),
        # kolumny mogą być w dowolnej, ale tej samej dla wszystkich wierszy kolejności
        (
            any(
                html_wiersze_tabeli(s_nowe, [[(str(nr), nazwa, _cena(cena))[k] for k in uklad] for nr, nazwa, cena in POKOJE], kolejnosc=False)[0]
                for uklad in permutations(range(3))
            ),
            "w tabeli brak id, nazwy lub ceny któregoś z pokoi",
        ),
    ),
)
kryterium(
    "R.5.6",
    "Dane wyświetlane w tabeli o 3 kolumnach, każdy wiersz to osobny rekord (3 wiersze)",
    html_tabela(strona_cennik, wierszy=3, kolumn=3, wymagaj_td=True),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
