import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2025-06-03", baza="biblioteka")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabeli do bazy biblioteka udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: nazwisko, imię, klasa, data wypożyczenia po 2020-03-02 (5 rekordów: pierwsze Woźniak, ostatnie Kawtan)",
    zapytanie(
        1,
        wierszy=5,
        kolumn=4,
        nazwy_kolumn=["nazwisko", "imie", "klasa", "data_wypozyczenia"],
        warunek_wierszy=lambda w: (w[0][0] == "Woźniak" and w[-1][0] == "Kawtan", f"pierwsze nazwisko {w[0][0]}, ostatnie {w[-1][0]}"),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwisko, imię, data wypożyczenia, autor, kod (7 rekordów dla kodów 2711, 271C, 2719, 277D, 2735, 2739, 2727)",
    zapytanie(
        2,
        wierszy=7,
        kolumn=5,
        warunek_wierszy=lambda w: (
            sorted(str(r[4]).upper() for r in w) == sorted(["2711", "271C", "2719", "277D", "2735", "2739", "2727"]),
            f"kody: {[r[4] for r in w]}",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: usunięcie rekordów tabeli ksiazki z autorem '0' (621 rekordów)",
    wszystkie(
        zapytanie(3, sql_zawiera=r"DELETE\s+FROM\s+`?ksiazki`?"),
        (sprawdzarka._stan.wyniki_zapytan.get(3, {}).get("zmieniono") == 621, "zapytanie 3 nie usunęło 621 rekordów"),
        sql_sprawdz("SELECT COUNT(*) FROM ksiazki WHERE autor = '0'", wartosc=0),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: losowo 5 rekordów (autor, tytul, kod)",
    zapytanie(4, wierszy=5, kolumn=3, nazwy_kolumn=["autor", "tytul", "kod"], sql_zawiera=[r"RAND\s*\(\s*\)", r"LIMIT\s+5"]),
)

# Strona biblioteka.php
S = "biblioteka.php"
s_get = pobierz_php(S)
b_header = blok(s_get, selektor="header")
b_section = blok(s_get, selektor="section")
b_main = blok(s_get, selektor="main")
b_art = [blok(s_get, selektor="main article", indeks=i) for i in range(3)]
b_footer = blok(s_get, selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "Grafiki ksiazka1.jpg, ksiazka2.jpg, ksiazka3.jpg (JPEG) istnieją (motyw w całości mieści się w wymiarach książki - sprawdzić ręcznie)",
    wszystkie(*(obraz(f"ksiazka{i}.jpg", format="JPG") for i in (1, 2, 3))),
)
recznie("R.2.2", "Na przynajmniej jednej grafice autor i tytuł, czcionka szeryfowa, tytuły pogrubione")
kryterium("R.2.3", "biblioteka.php: <!DOCTYPE HTML>, lang='pl', kodowanie znaków w head", wszystkie(plik_istnieje(S), html5(s_get)))
kryterium("R.2.4", "Tytuł strony 'BIBLIOTEKA SZKOLNA'", html_tytul(s_get, "BIBLIOTEKA SZKOLNA"))
kryterium(
    "R.2.5",
    "Semantyczny podział: header, section, main -> 3 x article, footer",
    wszystkie(html_semantyczne(s_get, ["header", "section", "main", "article", "footer"]), html_element(b_main, "article", dokladnie=3)),
)
kryterium(
    "R.2.6",
    "h2 'STRONA BIBLIOTEKI SZKOLNEJ WIEDZAMIN' w nagłówku; h3 'Nasze dzisiejsze propozycje:' w sekcji; paragraf w przynajmniej jednym artykule",
    wszystkie(
        html_tekst(b_header, "h2", "STRONA BIBLIOTEKI SZKOLNEJ WIEDZAMIN"),
        html_tekst(b_section, "h3", "Nasze dzisiejsze propozycje:"),
        html_element(b_main, "article p"),
    ),
)
kryterium("R.2.7", "W artykule obraz ksiazka1/2/3 z alt='okładka książki'", html_atrybut(b_main, "article img", "alt", "okładka książki", tolerancyjnie=True))
kryterium("R.2.8", "W bloku stopki numer zdającego", (b_footer.tag is not None and bool(b_footer.tag.get_text(strip=True)), "stopka jest pusta"))
kryterium("R.2.9", "W bloku sekcji tabela o 3 kolumnach", html_tabela(b_section, kolumn=3, wymagaj_td=True))
kryterium(
    "R.2.10",
    "Pierwszy wiersz tabeli zawiera komórki nagłówkowe (th)",
    (b_section.tag is not None and b_section.tag.find("tr") is not None and len(b_section.tag.find("tr").find_all("th")) == 3, "pierwszy wiersz tabeli nie zawiera 3 komórek <th>"),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu dla szerokości powyżej 800 px")
kryterium(
    "R.3.2",
    "Działające połączenie z styles.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_get, "styles.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "Poniżej 800 px bloki artykułów ustawione jeden pod drugim (szerokość 98%)",
    wszystkie(*(css_dla("styles.css", b, "width", "98%") for b in b_art)),
)
kryterium(
    "R.3.4",
    "Dla 800 px i powyżej bloki artykułów obok siebie (@media min-width: 800px, szerokość 30%, flex/float/inline-block)",
    wszystkie(
        plik_zawiera("styles.css", r"@media[^{]*min-width\s*:\s*800px", regex=True),
        css_media("styles.css", r"min-width\s*:\s*800px", "article", "width", "30%"),
        ktorykolwiek(
            css_media("styles.css", r"min-width\s*:\s*800px", "main", "display", ["flex", "grid"]),
            css_media("styles.css", r"min-width\s*:\s*800px", "article", "float", "left"),
            css_media("styles.css", r"min-width\s*:\s*800px", "article", "display", ["inline-block", "inline-flex"]),
        ),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "*: font-family Roboto, Arial, sans-serif; text-align center",
    wszystkie(css("styles.css", "*", "font-family", "Roboto, Arial, sans-serif"), css("styles.css", "*", "text-align", "center")),
)
kryterium("R.4.2", "body: tło LightCyan", css("styles.css", "body", "background-color", "LightCyan"))
kryterium(
    "R.4.3",
    "Tło: nagłówek i stopka SteelBlue; artykuły: DodgerBlue, LimeGreen, DarkOrchid",
    wszystkie(
        css_dla("styles.css", b_header, "background-color", "SteelBlue"),
        css_dla("styles.css", b_footer, "background-color", "SteelBlue"),
        css_dla("styles.css", b_art[0], "background-color", "DodgerBlue"),
        css_dla("styles.css", b_art[1], "background-color", "LimeGreen"),
        css_dla("styles.css", b_art[2], "background-color", "DarkOrchid"),
    ),
)
kryterium("R.4.4", "Biały kolor czcionki: nagłówek i stopka", wszystkie(css_dla("styles.css", b_header, "color", "white"), css_dla("styles.css", b_footer, "color", "white")))
kryterium(
    "R.4.5",
    "Reguły @media dla trzech bloków artykułu: od 800px szerokość 30%, w przeciwnym przypadku 98%",
    wszystkie(
        plik_zawiera("styles.css", r"@media", regex=True),
        css_media("styles.css", r"(min-width\s*:\s*800px|width\s*>=\s*800px)", "article", "width", "30%"),
        *(css_dla("styles.css", b, "width", "98%") for b in b_art),
    ),
)
kryterium("R.4.6", "Szerokość 70%: selektor img i selektor table", wszystkie(css("styles.css", "img", "width", "70%"), css("styles.css", "table", "width", "70%")))
kryterium(
    "R.4.7",
    "Padding: nagłówek i stopka 10px, selektor p 20px, padding-top 40px dla artykułów",
    wszystkie(
        css_dla("styles.css", b_header, "padding", "10px"),
        css_dla("styles.css", b_footer, "padding", "10px"),
        css("styles.css", "p", "padding", "20px"),
        *(css_dla("styles.css", b, "padding-top", "40px") for b in b_art),
    ),
)
kryterium(
    "R.4.8",
    "Margin 1% dla trzech artykułów, auto dla tabeli",
    wszystkie(*(css_dla("styles.css", b, "margin", "1%") for b in b_art), css("styles.css", "table", "margin", ["auto", "0 auto"])),
)
kryterium("R.4.9", "Tabela: obramowanie 1px solid SteelBlue", css("styles.css", "table", "border", "1px solid SteelBlue"))
kryterium(
    "R.4.10",
    "Wiersz tabeli po najechaniu: tło SteelBlue, kolor czcionki biały",
    wszystkie(css("styles.css", "tr:hover", "background-color", "SteelBlue"), css("styles.css", "tr:hover", "color", "white")),
)

# R.5 Skrypty PHP
kryterium("R.5.1", "Skrypt PHP działa bez błędów i zawiera instrukcję zgodną z treścią zadania", wszystkie(php_ok(s_get), kod_php(S, r"mysqli_query|->query\(|->prepare\(")))
kryterium("R.5.2", "Połączenie z serwerem i wybór bazy biblioteka", php_polaczenie(S, "biblioteka"))
kryterium("R.5.3", "Ostatnią operacją na bazie jest jej zamknięcie", php_zamkniecie(S))
kryterium("R.5.4", "Skrypt zawiera zapytanie 4 (losowe 5 rekordów autor, tytul, kod)", kod_php(S, r"SELECT\s+`?autor`?\s*,\s*`?tytul`?\s*,\s*`?kod`?\s+FROM\s+`?ksiazki`?\s+ORDER\s+BY\s+RAND\s*\(\s*\)\s+LIMIT\s+5"))
kryterium(
    "R.5.5",
    "Skrypt wyświetla w wierszach tabeli dane zwrócone zapytaniem (5 wierszy po 3 komórki: autor, tytuł, kod)",
    wszystkie(
        html_element(b_section, "table tr", dokladnie=6),
        sql_sprawdz(
            "SELECT autor, tytul, kod FROM ksiazki",
            warunek_wierszy=lambda w: (
                b_section.tag is not None
                and all(
                    len(tr.find_all("td")) == 3 and (tuple(t.get_text(strip=True) for t in tr.find_all("td")) in {tuple(str(c).strip() for c in r) for r in w})
                    for tr in b_section.tag.select("table tr")[1:]
                ),
                "wiersze tabeli nie odpowiadają rekordom tabeli ksiazki (autor, tytul, kod)",
            ),
        ),
    ),
)
kryterium("R.5.6", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
