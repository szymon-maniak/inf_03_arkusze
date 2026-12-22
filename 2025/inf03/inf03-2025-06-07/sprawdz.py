import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2025-06-07", baza="wyprawy", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy wyprawy udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: nazwy wszystkich miejscowości rosnąco (21 rekordów: pierwszy Brno, ostatni Wiedeń)",
    wszystkie(
        zapytanie(1, wierszy=21, kolumn=1, warunek_wierszy=lambda w: (w[0][0] == "Brno" and w[-1][0] == "Wiedeń", f"pierwszy {w[0][0]}, ostatni {w[-1][0]}")),
        zapytanie_jak_wzor(
            1,
            "SELECT nazwa FROM miejsca ORDER BY nazwa",
            przed="INSERT INTO miejsca (nazwa, link_obraz, cena) VALUES ('Zakopane', '22.jpg', 100), ('Ateny', NULL, 30000)",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: cena wycieczki do Malborka (wartość 2000.00)",
    wszystkie(
        zapytanie(2, wierszy=1, kolumn=1, wartosc=2000),
        zapytanie_jak_wzor(2, "SELECT cena FROM miejsca WHERE nazwa = 'Malbork'", przed="UPDATE miejsca SET cena = 1234.5 WHERE nazwa = 'Malbork'"),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa, cena, link_obraz dla linków zaczynających się od 0 (9 rekordów: pierwszy Malbork 2000 01.jpg, ostatni Olsztyn 660 09.jpg)",
    wszystkie(
        zapytanie(
            3,
            wierszy=9,
            kolumn=3,
            warunek_wierszy=lambda w: (
                (w[0][0], float(w[0][1]), w[0][2]) == ("Malbork", 2000, "01.jpg") and (w[-1][0], float(w[-1][1]), w[-1][2]) == ("Olsztyn", 660, "09.jpg"),
                f"pierwszy rekord {w[0]}, ostatni {w[-1]}",
            ),
        ),
        zapytanie_jak_wzor(
            3,
            "SELECT nazwa, cena, link_obraz FROM miejsca WHERE link_obraz LIKE '0%'",
            przed="INSERT INTO miejsca (nazwa, link_obraz, cena) VALUES ('Zakopane', '0022.png', 100)",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: nazwy miejsc i średnia (AVG) liczba osób dorosłych zaokrąglona do liczby całkowitej (16 rekordów)",
    wszystkie(
        zapytanie(4, wierszy=16, kolumn=2, sql_zawiera=r"GROUP\s+BY"),
        # zasady dopuszczają dowolną metodę zaokrąglenia do liczby całkowitej
        zapytanie_jak_wzor(
            4,
            [
                f"SELECT nazwa, {funkcja}(AVG(liczba_doroslych)) FROM miejsca JOIN wycieczki USING(id_miejsca) GROUP BY nazwa"
                for funkcja in ("ROUND", "CEIL", "FLOOR")
            ],
        ),
    ),
)
kryterium(
    "R.1.7",
    "Zapytanie 5: tabela klienci (id_klienta INT dodatni, AUTO_INCREMENT, klucz główny; imie VARCHAR(20); nazwisko VARCHAR(40); data_ur DATE)",
    wszystkie(
        zapytanie(5, sql_zawiera=r"CREATE\s+TABLE\s+`?klienci`?"),
        sql_sprawdz(
            "SELECT COLUMN_NAME, COLUMN_TYPE, EXTRA, COLUMN_KEY, IS_NULLABLE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'klienci'",
            warunek_wierszy=lambda w: (
                {r[0].lower(): r for r in w}.get("id_klienta") is not None
                and "unsigned" in {r[0].lower(): r for r in w}["id_klienta"][1].lower()
                and "auto_increment" in {r[0].lower(): r for r in w}["id_klienta"][2].lower()
                and {r[0].lower(): r for r in w}["id_klienta"][3] == "PRI"
                and {r[0].lower(): r for r in w}.get("imie", (0, ""))[1].lower() == "varchar(20)"
                and {r[0].lower(): r for r in w}.get("nazwisko", (0, ""))[1].lower() == "varchar(40)"
                and {r[0].lower(): r for r in w}.get("data_ur", (0, ""))[1].lower() == "date",
                f"struktura tabeli klienci: {[(r[0], r[1], r[2]) for r in w]}",
            ),
        ),
    ),
)

# Strona index.php
S = "index.php"
s_get = pobierz_php(S)
b_nav = blok(s_get, selektor="nav")
b_main = blok(s_get, selektor="main")
b_aside = blok(s_get, selektor="main aside")
b_section = blok(s_get, selektor="main section")
b_footer = blok(s_get, selektor="footer")


def _symulacja(miejsce, dorosli, dzieci, termin):
    """Wysyła formularz z wybranym miejscem (wartość opcji o tej treści) i zwraca stronę z wynikiem skryptu 2."""
    wartosc = next((o.get("value", miejsce) for o in s_get.soup.select("aside form option") if o.get_text(strip=True) == miejsce), miejsce)
    return wyslij_formularz(S, [wartosc, dorosli, dzieci, termin])


# Malbork 2000 zł: 2 dorosłych i 1 dziecko = 5000 zł; Olsztyn 660 zł: 3 dorosłych i 4 dzieci = 3300 zł
SYMULACJE = [
    (_symulacja("Malbork", 2, 1, "2024-07-01"), "5000", "2024-07-01"),
    (_symulacja("Olsztyn", 3, 4, "2025-12-24"), "3300", "2025-12-24"),
]


def _wynik_symulacji(wzorzec):
    """Czy po każdej symulacji w bloku bocznym jest tekst zgodny z wzorcem ({koszt}: sama liczba, np. 5000 lub 5000.00)?"""
    return wszystkie(*(
        warunek
        for strona, koszt, termin in SYMULACJE
        for warunek in (
            php_ok(strona),
            html_tekst(
                blok(strona, selektor="main aside"), None,
                re.compile(wzorzec.format(koszt=rf"(?<![\d.,]){koszt[0]}\s?{koszt[1:]}([.,]00?)?(?![.,]?\d)", termin=termin), re.I),
            ),
        )
    ))


# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Grafika 02.jpg: szerokość 200 px, wysokość 134 px (±5 px)", obraz("02.jpg", 200, 134, tolerancja=5))
kryterium("R.2.2", "index.php: <!DOCTYPE HTML>, lang='pl', kodowanie znaków w head", wszystkie(plik_istnieje(S), html5(s_get)))
kryterium("R.2.3", "Tytuł strony 'Biuro turystyczne'", html_tytul(s_get, "Biuro turystyczne"))
kryterium("R.2.4", "Semantyczny podział: nav, main -> aside + section, footer", wszystkie(html_semantyczne(s_get, ["nav", "main", "aside", "section", "footer"]), html_element(b_main, "aside"), html_element(b_main, "section")))
kryterium(
    "R.2.5",
    "h3 'Twój cel wyprawy' i h4 'Koszt wycieczki' w bloku bocznym; h3 'Wycieczki' w sekcji; paragraf z numerem zdającego w stopce",
    wszystkie(
        html_tekst(b_aside, "h3", "Twój cel wyprawy"),
        html_tekst(b_aside, "h4", "Koszt wycieczki"),
        html_tekst(b_section, "h3", "Wycieczki"),
        html_podpis(b_footer, "p", "Autor:"),
    ),
)
kryterium("R.2.6", "W bloku nawigacyjnym jedna lista punktowana z trzema elementami", wszystkie(html_element(b_nav, "ul", dokladnie=1), html_element(b_nav, "ul li", dokladnie=3)))
kryterium(
    "R.2.7",
    "W bloku bocznym formularz z listą rozwijaną, 3 polami edycyjnymi i przyciskiem 'Symulacja ceny'",
    wszystkie(
        html_element(b_aside, "form select"),
        html_element(b_aside, "form input:not([type=submit]):not([type=button])", dokladnie=3),
        html_tekst(b_aside, "form button", "Symulacja ceny") if b_aside.tag is not None and b_aside.tag.select("form button") else html_przycisk_submit(b_aside, tekst="Symulacja ceny"),
    ),
)
kryterium("R.2.8", "W sekcji przynajmniej jeden blok z klasą wycieczka", html_element(b_section, ".wycieczka"))
kryterium("R.2.9", "W sekcji przynajmniej jedna grafika z alt='zdjęcie z wycieczki'", html_atrybut(b_section, "img", "alt", "zdjęcie z wycieczki"))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_get, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "Odnośniki: 'Wczasy' -> wczasy.html, 'Wycieczki' -> wycieczki.html, 'All inclusive' -> allinclusive.html",
    wszystkie(
        *(plik_istnieje(p) for p in ("wczasy.html", "wycieczki.html", "allinclusive.html")),
        html_link(s_get, href="wczasy.html", tekst="Wczasy"),
        html_link(s_get, href="wycieczki.html", tekst="Wycieczki"),
        html_link(s_get, href="allinclusive.html", tekst="All inclusive"),
    ),
)
kryterium("R.3.4", "Formularz wysyła dane metodą POST do tego samego pliku", html_formularz(b_aside, metoda="post", ten_sam_plik=True, plik_strony=S))
kryterium("R.3.5", "Przycisk realizuje funkcję wysłania danych (submit)", html_przycisk_submit(b_aside))
kryterium(
    "R.3.6",
    "Przynajmniej jedna etykieta powiązana z kontrolką; dwa pola edycyjne typu number, jedno typu date",
    wszystkie(
        html_element(b_aside, "form input[type=number]", dokladnie=2),
        html_element(b_aside, "form input[type=date]", dokladnie=1),
        (
            b_aside.tag is not None
            and any((l.get("for") and b_aside.tag.find(id=l["for"]) is not None) or l.find(["input", "select"]) for l in b_aside.tag.select("label")),
            "żadna etykieta nie jest powiązana z kontrolką",
        ),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "*: font-family 'Comic Sans MS', sans-serif; text-align center",
    wszystkie(css("styl.css", "*", "font-family", "Comic Sans MS, sans-serif"), css("styl.css", "*", "text-align", "center")),
)
kryterium(
    "R.4.2",
    "Tło: nawigacja i stopka #00838F; blok boczny #B2DFDB",
    wszystkie(css_dla("styl.css", b_nav, "background-color", "#00838F"), css_dla("styl.css", b_footer, "background-color", "#00838F"), css_dla("styl.css", b_aside, "background-color", "#B2DFDB")),
)
kryterium(
    "R.4.3",
    "Kolor czcionki #B2DFDB: nawigacja, stopka i selektor a",
    wszystkie(css_dla("styl.css", b_nav, "color", "#B2DFDB"), css_dla("styl.css", b_footer, "color", "#B2DFDB"), css("styl.css", "a", "color", "#B2DFDB")),
)
kryterium(
    "R.4.4",
    "Blok boczny i sekcja: height 600px, width 50%",
    wszystkie(
        css_dla("styl.css", b_aside, "height", "600px"),
        css_dla("styl.css", b_section, "height", "600px"),
        css_dla("styl.css", b_aside, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_section, "width", "50%", akceptuj_flex_grid=True),
    ),
)
kryterium(
    "R.4.5",
    "Blok boczny i sekcja: overflow auto",
    wszystkie(
        ktorykolwiek(css_dla("styl.css", b_aside, "overflow", "auto"), css_dla("styl.css", b_aside, "overflow-y", "auto")),
        ktorykolwiek(css_dla("styl.css", b_section, "overflow", "auto"), css_dla("styl.css", b_section, "overflow-y", "auto")),
    ),
)
kryterium(
    "R.4.6",
    "Padding 10px: nawigacja i stopka; margin: 7px dla selektora img, jedynie lewy 50px dla odnośnika",
    wszystkie(
        css_dla("styl.css", b_nav, "padding", "10px"),
        css_dla("styl.css", b_footer, "padding", "10px"),
        css("styl.css", "img", "margin", "7px"),
        css("styl.css", "a", "margin-left", "50px"),
        css_jedynie("styl.css", b_nav, "margin", {"left": "50px"}, selektor_html="a"),
    ),
)
kryterium("R.4.7", "Obraz: float right, border-radius 30px", wszystkie(css("styl.css", "img", "float", "right"), css("styl.css", "img", "border-radius", "30px")))
kryterium(
    "R.4.8",
    "li: display inline-block, brak punktorów; odnośnik: text-decoration none",
    wszystkie(
        css("styl.css", "li", "display", "inline-block"),
        ktorykolwiek(css("styl.css", "li", "list-style-type", "none"), css("styl.css", "li", "list-style", "none"), css("styl.css", "ul", "list-style-type", "none"), css("styl.css", "ul", "list-style", "none")),
        css("styl.css", "a", "text-decoration", "none"),
    ),
)
_tlo_wycieczki = ["rgba(0, 131, 143, 0.7)", "#00838fb3", "rgba(0,131,143,.7)"]
kryterium(
    "R.4.9",
    ".wycieczka: tło #00838F z przezroczystością 0.7, height 150px, margin: góra/dół 10px, boczne 100px, border-radius 30px",
    wszystkie(
        ktorykolwiek(
            css("styl.css", ".wycieczka", "background-color", _tlo_wycieczki),
            wszystkie(css("styl.css", ".wycieczka", "background-color", "#00838F"), css("styl.css", ".wycieczka", "opacity", "0.7")),
        ),
        css("styl.css", ".wycieczka", "height", "150px"),
        css("styl.css", ".wycieczka", "margin", ["10px 100px", "10px 100px 10px 100px"]),
        css("styl.css", ".wycieczka", "border-radius", "30px"),
    ),
)
kryterium(
    "R.4.10",
    "Odnośnik po najechaniu: kolor biały i podkreślenie; lub .wycieczka:hover: przezroczystość 1",
    ktorykolwiek(
        wszystkie(css("styl.css", "a:hover", "color", "white"), css("styl.css", "a:hover", "text-decoration", "underline")),
        ktorykolwiek(css("styl.css", ".wycieczka:hover", "opacity", "1"), css("styl.css", ".wycieczka:hover", "background-color", ["rgba(0, 131, 143, 1)", "#00838F"])),
    ),
)

# R.5 Skrypty PHP
kryterium("R.5.1", "Połączenie z serwerem bazy danych i wybór bazy wyprawy; ostatnią operacją jest zamknięcie połączenia", php_polaczenie(S, "wyprawy", wymagaj_zamkniecia=True))
kryterium(
    "R.5.2",
    "Skrypt 1 zawiera zapytanie 1 lub skrypt 3 zawiera zapytanie 3",
    ktorykolwiek(
        kod_php(S, r"SELECT\s+`?nazwa`?\s+FROM\s+`?miejsca`?\s+ORDER\s+BY\s+`?nazwa`?"),
        kod_php(S, r"SELECT\s+`?nazwa`?\s*,\s*`?cena`?\s*,\s*`?link_obraz`?\s+FROM\s+`?miejsca`?\s+WHERE\s+`?link_obraz`?\s+LIKE"),
    ),
)
kryterium(
    "R.5.3",
    "Skrypt 1 wyświetla kolejne miejsca wycieczki jako elementy listy rozwijanej (21 opcji z nazwami rosnąco)",
    wszystkie(php_ok(s_get), html_wartosci(b_aside, "form select option", [r[0] for r in sql_wiersze("SELECT nazwa FROM miejsca ORDER BY nazwa")])),
)
kryterium("R.5.4", "Skrypt 2: zmodyfikowane zapytanie 2 z miejscem wycieczki wysłanym z formularza", kod_php(S, r"SELECT\s+`?cena`?\s+FROM\s+`?miejsca`?\s+WHERE\s+`?(nazwa|id_miejsca)`?\s*=\s*['\"]?\s*[\$']"))
kryterium(
    "R.5.5",
    "Skrypt 2 wylicza wartość wycieczki: dorośli * cena + dzieci * cena / 2 (Malbork, 2 dorosłych, 1 dziecko = 5000; Olsztyn, 3 dorosłych, 4 dzieci = 3300)",
    _wynik_symulacji("{koszt}"),
)
kryterium("R.5.6", "Skrypt 2 wyświetla tekst 'W dniu: <termin>'", _wynik_symulacji(r"W dniu:?\s*{termin}"))
kryterium("R.5.7", "Skrypt 2 wyświetla tekst '<wartość> złotych'", _wynik_symulacji(r"{koszt}\s*z[łl]otych"))
kryterium(
    "R.5.8",
    "Skrypt 3: dla każdego zwróconego wiersza blok z miejscem i ceną wycieczki (9 bloków)",
    wszystkie(
        html_element(b_section, ".wycieczka", dokladnie=9),
        sql_sprawdz(
            "SELECT nazwa, cena FROM miejsca WHERE link_obraz LIKE '0%'",
            warunek_wierszy=lambda w: (
                b_section.tag is not None
                and all(
                    normalizuj_tekst(r[0]) in normalizuj_tekst(blk.get_text(" ")) and (str(int(r[1])) in blk.get_text(" "))
                    for r, blk in zip(w, b_section.tag.select(".wycieczka"))
                ),
                "bloki nie zawierają miejsca i ceny wycieczki",
            ),
        ),
    ),
)
kryterium(
    "R.5.9",
    "Skrypt 3 wyświetla obrazy, których nazwy zostały zwrócone zapytaniem (01.jpg-09.jpg)",
    (
        b_section.tag is not None and sorted(i.get("src") for i in b_section.tag.select("img")) == [f"0{n}.jpg" for n in range(1, 10)],
        "obrazy w sekcji nie odpowiadają plikom 01.jpg-09.jpg",
    ),
)
kryterium("R.5.10", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
