import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2020-06-02", baza="wynajem", plik_kwerend="baza.txt", uzytkownicy=["najemca"])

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
    zapytanie(6, wartosc=30),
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
    ),
)
kryterium(
    "R.1.8",
    "Kwerenda 8: utworzenie użytkownika najemca z hasłem n@JEM1@!",
    wszystkie(
        zapytanie(8, sql_zawiera=r"n@JEM1@!"),
        sql_uzytkownik("najemca"),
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
    "padding-top: 10px dla baner1 i menu1-3; 100px dla lewego, środkowego i prawego",
    wszystkie(
        css_dla("styl.css", b_baner1, "padding-top", "10px"),
        css_dla("styl.css", b_menu1, "padding-top", "10px"),
        css_dla("styl.css", b_menu2, "padding-top", "10px"),
        css_dla("styl.css", b_menu3, "padding-top", "10px"),
        css_dla("styl.css", b_lewy, "padding-top", "100px"),
        css_dla("styl.css", b_srodkowy, "padding-top", "100px"),
        css_dla("styl.css", b_prawy, "padding-top", "100px"),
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
kryterium("R.5.3", "Zamknięcie połączenia z serwerem bazy danych", php_zamkniecie("cennik.php"))
kryterium(
    "R.5.4",
    "Zapytanie wybierające wszystkie wiersze z tabeli pokoje",
    kod_php("cennik.php", r"SELECT\s+.+\s+FROM\s+`?pokoje`?"),
)
kryterium(
    "R.5.5",
    "Skrypt wyświetla wszystkie dane pobrane z bazy",
    wszystkie(
        html_tekst(strona_cennik, "table td", ["jednoosobowy", "dwuosobowy", "trzyosobowy", "115", "241.5"]),
        ktorykolwiek(
            html_tekst(strona_cennik, "table td", "195.5"),
            (
                sum(1 for td in strona_cennik.soup.select("table td") if normalizuj_tekst(td.get_text()) == "115") >= 2,
                "brak ceny pokoju dwuosobowego (195.5 lub 115)",
            ),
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
