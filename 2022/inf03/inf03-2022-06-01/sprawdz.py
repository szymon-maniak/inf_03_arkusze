import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2022-06-01", baza="wedkowanie", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy wedkowanie udokumentowany w pliku import.png")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: id, nazwa, wystepowanie ryb drapieżnych (5 wierszy dla id 1, 3, 4, 5, 6)",
    wszystkie(
        zapytanie(1, wierszy=5, kolumn=3, nazwy_kolumn=["id", "nazwa", "wystepowanie"], warunek_wierszy=lambda w: (sorted(int(r[0]) for r in w) == [1, 3, 4, 5, 6], f"id: {[r[0] for r in w]}")),
        zapytanie_jak_wzor(1, "SELECT id, nazwa, wystepowanie FROM ryby WHERE styl_zycia = 1", przed="UPDATE ryby SET styl_zycia = 2 WHERE id = 3; UPDATE ryby SET styl_zycia = 1 WHERE id = 8"),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: Ryby_id i wymiar_ochronny dla wymiaru ochronnego < 30 cm (4 wiersze: 4 15; 6 0; 7 0; 8 25)",
    wszystkie(
        zapytanie(2, wierszy=4, kolumn=2, wszystkie_wiersze=[(4, 15), (6, 0), (7, 0), (8, 25)], kolejnosc=False),
        zapytanie_jak_wzor(2, "SELECT Ryby_id, wymiar_ochronny FROM okres_ochronny WHERE wymiar_ochronny < 30", przed="UPDATE okres_ochronny SET wymiar_ochronny = 29 WHERE id = 1; UPDATE okres_ochronny SET wymiar_ochronny = 40 WHERE id = 7"),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa ryby, akwen i województwo dla łowisk - rzek (2 rekordy: Szczupak Warta-Obrzycko Wielkopolskie; Leszcz Przemsza k.Okradzinowa Slaskie)",
    wszystkie(
        zapytanie(
            3,
            wierszy=2,
            kolumn=3,
            warunek_wierszy=lambda w: (
                sorted((r[0], normalizuj_tekst(r[1]).replace(" ", ""), normalizuj_tekst(r[2])) for r in w)
                == sorted([("Szczupak", "warta-obrzycko", "wielkopolskie"), ("Leszcz", "przemszak.okradzinowa", "slaskie")]),
                f"rekordy: {w}",
            ),
        ),
        # relacja przez Ryby_id, a nie przez wpisane na stałe identyfikatory
        zapytanie_jak_wzor(
            3,
            "SELECT nazwa, akwen, wojewodztwo FROM ryby JOIN lowisko ON ryby.id = lowisko.Ryby_id WHERE rodzaj = 3",
            przed="UPDATE lowisko SET rodzaj = 1 WHERE id = 4; UPDATE lowisko SET Ryby_id = 5 WHERE id = 6; INSERT INTO lowisko VALUES (7, 8, 'Odra', 'Opolskie', 3)",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: nowa kolumna dobowy_limit typu TINYINT UNSIGNED w tabeli ryby",
    wszystkie(
        zapytanie(4, sql_zawiera=r"ALTER\s+TABLE\s+`?ryby`?"),
        sql_sprawdz("SELECT COLUMN_TYPE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'ryby' AND COLUMN_NAME = 'dobowy_limit'", warunek_wierszy=lambda w: (len(w) == 1 and w[0][0].lower().startswith("tinyint") and "unsigned" in w[0][0].lower(), f"kolumna dobowy_limit: {w[0] if w else None}")),
    ),
)

# Strona wedkuj.php
S = "wedkuj.php"
s_get = pobierz_php(S)

# Druga strona po dodaniu łowiska i ryby do bazy: listy mają pochodzić z bazy, a nie z kodu HTML
RZEKI = "SELECT nazwa, akwen, wojewodztwo FROM ryby JOIN lowisko ON ryby.id = lowisko.Ryby_id WHERE rodzaj = 3"
DRAPIEZNE = "SELECT id, nazwa, wystepowanie FROM ryby WHERE styl_zycia = 1"
rzeki, drapiezne = sql_wiersze(RZEKI), sql_wiersze(DRAPIEZNE)
wykonaj_sql("INSERT INTO lowisko (id, Ryby_id, akwen, wojewodztwo, rodzaj) VALUES (7, 8, 'Odra-Opole', 'Opolskie', 3)")
wykonaj_sql("INSERT INTO ryby (id, nazwa, wystepowanie, styl_zycia) VALUES (9, 'Bolen', 'duze rzeki', 1)")
s_get2 = pobierz_php(S)
rzeki2, drapiezne2 = sql_wiersze(RZEKI), sql_wiersze(DRAPIEZNE)
wykonaj_sql("DELETE FROM lowisko WHERE id = 7")
wykonaj_sql("DELETE FROM ryby WHERE id = 9")
b_lista2 = blok(s_get2, zawiera_selektor="ol")
b_tabela2 = blok(s_get2, zawiera_selektor="table")

b_baner = blok(s_get, selektor="header")
b_lewy1 = blok(s_get, zawiera_selektor="ol")
b_lewy2 = blok(s_get, zawiera_selektor="table")
b_prawy = blok(s_get, zawiera_selektor="img")
b_stopka = blok(s_get, selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "ryba1.jpg: szerokość 400 px, wysokość 320 px (±2 px)", wszystkie(obraz("ryba1.jpg", szerokosc=400, wysokosc=320, tolerancja_wys=2), obraz_z_oryginalu("ryba1.jpg")))
kryterium("R.2.2", "wedkuj.php: <!DOCTYPE HTML>, jawne kodowanie, język polski", wszystkie(plik_istnieje(S), html5(s_get)))
kryterium("R.2.3", "Tytuł strony 'Wędkowanie'", html_tytul(s_get, "Wędkowanie"))
kryterium(
    "R.2.4",
    "Układ: baner, dwa bloki lewe, prawy i stopka (znaczniki sekcji)",
    wszystkie(*((b.tag is not None, "brak jednego z bloków (baner, lewy 1, lewy 2, prawy, stopka)") for b in (b_baner, b_lewy1, b_lewy2, b_prawy, b_stopka)), (len({id(b.tag) for b in (b_baner, b_lewy1, b_lewy2, b_prawy, b_stopka)}) == 5, "bloki nie są osobne")),
)
kryterium(
    "R.2.5",
    "h1 'Portal dla wędkarzy' w banerze; h3 'Ryby zamieszkujące rzeki' / 'Ryby drapieżne naszych wód' w blokach lewych; w stopce paragraf 'Stronę wykonał:' z numerem",
    wszystkie(
        html_tekst(b_baner, "h1", "Portal dla wędkarzy"),
        ktorykolwiek(html_tekst(b_lewy1, "h3", "Ryby zamieszkujące rzeki"), html_tekst(b_lewy2, "h3", "Ryby drapieżne naszych wód")),
        html_podpis(b_stopka, "p", "Stronę wykonał:"),
    ),
)
kryterium("R.2.6", "W pierwszym bloku lewym lista numerowana z dwoma elementami", wszystkie(html_element(b_lewy1, "ol", dokladnie=1), html_element(b_lewy1, "ol li", dokladnie=2)))
kryterium("R.2.7", "W drugim bloku lewym tabela o trzech kolumnach", html_tabela(b_lewy2, kolumn=3, wymagaj_td=True))
kryterium(
    "R.2.8",
    "Pierwszy wiersz tabeli: komórki nagłówkowe (th) L.p., Gatunek, Występowanie",
    html_wartosci(b_lewy2, "table tr:first-child th", [["L.p.", "L.p", "Lp.", "Lp"], "Gatunek", "Występowanie"]),
)
kryterium("R.2.9", "W bloku prawym obraz ryba1.jpg z alt='Sum'", html_atrybut(b_prawy, "img[src='ryba1.jpg']", "alt", "Sum"))
recznie("R.2.10", "(kryterium bez treści w zasadach oceniania)")

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium("R.3.2", "Odnośnik 'Pobierz kwerendy' otwiera / pobiera plik kwerendy.txt", wszystkie(html_link(s_get, href="kwerendy.txt", tekst="Pobierz kwerendy"), plik_istnieje("kwerendy.txt")))
kryterium("R.3.3", "Działające połączenie z styl_1.css, formatowanie jedynie z tego arkusza", html_arkusz_css(s_get, "styl_1.css", tylko_zewnetrzny=True, sprawdz_selektory=True))

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Helvetica (pierwsza)", css("styl_1.css", "*", "font-family", "Helvetica"))
kryterium(
    "R.4.2",
    "Tło: baner i stopka #00838F; oba bloki lewe #EFEFEF; blok prawy #4FB3BF",
    wszystkie(css_dla("styl_1.css", b_baner, "background-color", "#00838F"), css_dla("styl_1.css", b_stopka, "background-color", "#00838F"), css_dla("styl_1.css", b_lewy1, "background-color", "#EFEFEF"), css_dla("styl_1.css", b_lewy2, "background-color", "#EFEFEF"), css_dla("styl_1.css", b_prawy, "background-color", "#4FB3BF")),
)
kryterium("R.4.3", "Baner i stopka: kolor biały, font-size 130%", wszystkie(*(css_dla("styl_1.css", b, w, v) for b in (b_baner, b_stopka) for w, v in (("color", "white"), ("font-size", "130%")))))
kryterium("R.4.4", "Wysokość: pierwszy lewy 150px, drugi lewy 300px, prawy 450px", wszystkie(css_dla("styl_1.css", b_lewy1, "height", "150px"), css_dla("styl_1.css", b_lewy2, "height", "300px"), css_dla("styl_1.css", b_prawy, "height", "450px")))
kryterium(
    "R.4.5",
    "Szerokość: oba lewe 55%, prawy 45%; selektor table 80%",
    wszystkie(css_dla("styl_1.css", b_lewy1, "width", "55%", akceptuj_flex_grid=True), css_dla("styl_1.css", b_lewy2, "width", "55%", akceptuj_flex_grid=True), css_dla("styl_1.css", b_prawy, "width", "45%", akceptuj_flex_grid=True), css("styl_1.css", "table", "width", "80%")),
)
kryterium("R.4.6", "text-align center: baner, stopka i blok prawy", wszystkie(css_dla("styl_1.css", b_baner, "text-align", "center"), css_dla("styl_1.css", b_stopka, "text-align", "center"), css_dla("styl_1.css", b_prawy, "text-align", "center")))
kryterium(
    "R.4.7",
    "Padding: baner i stopka 5px, selektory td i th 4px; margin: selektor img 20px, tabela auto",
    wszystkie(css_dla("styl_1.css", b_baner, "padding", "5px"), css_dla("styl_1.css", b_stopka, "padding", "5px"), css("styl_1.css", "td", "padding", "4px"), css("styl_1.css", "th", "padding", "4px"), css("styl_1.css", "img", "margin", "20px"), css("styl_1.css", "table", "margin", ["auto", "0 auto"])),
)
kryterium("R.4.8", "Obraz: box-shadow 10px 10px 7px DimGray", css("styl_1.css", "img", "box-shadow", ["10px 10px 7px DimGray", "10px 10px 7px DimGrey"]))
kryterium(
    "R.4.9",
    "Tabela i komórki tabeli: obramowanie 1px solid #4FB3BF; border-collapse collapse lub border-spacing 0",
    wszystkie(
        css("styl_1.css", "table", "border", "1px solid #4FB3BF"),
        css("styl_1.css", "td", "border", "1px solid #4FB3BF"),
        ktorykolwiek(css("styl_1.css", "table", "border-collapse", "collapse"), css("styl_1.css", "table", "border-spacing", "0px")),
    ),
)
kryterium("R.4.10", "Wiersz tabeli po najechaniu: tło #4FB3BF", css("styl_1.css", "tr:hover", "background-color", "#4FB3BF"))

# R.5 Skrypty PHP
kryterium("R.5.1", "Połączenie z serwerem bazy danych i wybór bazy wedkowanie", php_polaczenie(S, "wedkowanie", wymagaj_localhost_root=True))
kryterium(
    "R.5.2",
    "Ostatnią operacją na bazie jest zamknięcie połączenia",
    wszystkie(
        php_zamkniecie(S),
        # po ostatnim zamknięciu połączenia nie ma już zapytań ani odczytu wyników
        kod_php(S, r"(mysqli_close\s*\(|->\s*close\s*\(|=\s*null\s*;)(?!.*(mysqli_(query|fetch\w*)|->\s*(query|fetch\w*|execute))\s*\()"),
    ),
)
kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 3 lub skrypt 2 wysyła zapytanie 1",
    wszystkie(php_ok(s_get), ktorykolwiek(kod_php(S, r"FROM\s+`?ryby`?\s+JOIN\s+`?lowisko`?.*WHERE\s+.*rodzaj"), kod_php(S, r"SELECT\s+`?id`?\s*,\s*`?nazwa`?\s*,\s*`?wystepowanie`?\s+FROM\s+`?ryby`?\s+WHERE\s+`?styl_zycia`?"))),
)
kryterium(
    "R.5.4",
    "Skrypt 1: wiersze według wzoru '<nazwa_gatunku> pływa w rzece <nazwa_akwenu>, <województwo>' (z bazy, 2 wiersze)",
    wszystkie(
        (len(rzeki) == 2, "nie udało się odczytać łowisk z bazy"),
        *(html_tekst(b_lewy1, None, f"{ryba} pływa w rzece {akwen}, {woj}") for ryba, akwen, woj in rzeki),
        # drugi raz po dodaniu łowiska do bazy
        *(html_tekst(b_lista2, None, f"{ryba} pływa w rzece {akwen}, {woj}") for ryba, akwen, woj in rzeki2),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 1 wyświetla każdy zwrócony wiersz jako element listy",
    wszystkie(
        html_wartosci(b_lewy1, "ol li", [re.compile(re.escape(akwen)) for _, akwen, _ in rzeki], kolejnosc=False),
        html_wartosci(b_lista2, "ol li", [re.compile(re.escape(akwen)) for _, akwen, _ in rzeki2], kolejnosc=False),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt 2 wyświetla każdy zwrócony wiersz jako osobny wiersz tabeli (5 wierszy: id, nazwa, występowanie)",
    wszystkie(
        html_element(b_lewy2, "table tr", dokladnie=len(drapiezne) + 1),
        html_wiersze_tabeli(b_lewy2, [tuple(map(str, wiersz)) for wiersz in drapiezne], kolejnosc=False),
        # drugi raz po dodaniu ryby do bazy
        html_element(b_tabela2, "table tr", dokladnie=len(drapiezne2) + 1),
        html_wiersze_tabeli(b_tabela2, [tuple(map(str, wiersz)) for wiersz in drapiezne2], kolejnosc=False),
    ),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
