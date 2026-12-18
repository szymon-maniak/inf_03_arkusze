import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2025-01-09", baza="zdobywcy")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabeli do bazy zdobywcy udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: pasmo, nazwa_gory, wysokosc - 10 rekordów malejąco po wysokości",
    zapytanie(
        1,
        wierszy=10,
        kolumn=3,
        sql_zawiera=[r"ORDER\s+BY\s+`?wysokosc`?\s+DESC", r"LIMIT\s+10"],
        warunek_wierszy=lambda w: ([int(r[2]) for r in w] == sorted((int(r[2]) for r in w), reverse=True), "wiersze nie są posortowane malejąco po wysokości"),
    ),
)
kryterium("R.1.4", "Zapytanie 2: nazwisko, imie, funkcja, email z tabeli osoby (min. 15 rekordów)", zapytanie(2, min_wierszy=15, kolumn=4, nazwy_kolumn=["nazwisko", "imie", "funkcja", "email"]))
kryterium(
    "R.1.5",
    "Zapytanie 3: wstawienie osiągnięcia - góra 'Łysica - Skała Agaty' (182) zdobyta przez B. Urszula (4) w dniu 2024-06-08",
    wszystkie(
        zapytanie(3, sql_zawiera=r"INSERT\s+INTO\s+`?osiagniecia`?"),
        sql_sprawdz("SELECT gora_id, osoba_id, data_zdobycia FROM osiagniecia", zawiera_wiersz=(182, 4, '2024-06-08')),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: wstawienie osoby M. Miłosz, uczestnik, m.milosz@zdobywcyxyz.pl",
    wszystkie(
        zapytanie(4, sql_zawiera=r"INSERT\s+INTO\s+`?osoby`?"),
        sql_sprawdz("SELECT nazwisko, imie, funkcja, email FROM osoby WHERE email = 'm.milosz@zdobywcyxyz.pl'", zawiera_wiersz=("M.", "Miłosz", "uczestnik", "m.milosz@zdobywcyxyz.pl")),
    ),
)

# Strona zdobywcy.php
S = "zdobywcy.php"
s_get = pobierz_php(S)
b_header = blok(s_get, selektor="header")
b_nav = blok(s_get, selektor="nav")
b_lewy = blok(s_get, selektor="aside")
b_prawy = blok(s_get, selektor="section")
b_footer = blok(s_get, selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Grafika logo.png: przezroczyste tło, szerokość 600 px, wysokość 500 px (±5 px)", obraz("logo.png", 600, 500, tolerancja=5, przezroczyste=True))
recznie("R.2.2", "Na grafice tekst 'ZDOBYWCY GÓR' czcionką szeryfową w kolorze zielonym, nie wychodzi poza obszar mapy")
kryterium(
    "R.2.3",
    "zdobywcy.php: HTML5, lang='pl', kodowanie, tytuł 'ZDOBYWCY GÓR', head i body",
    wszystkie(plik_istnieje(S), html5(s_get), html_tytul(s_get, "ZDOBYWCY GÓR")),
)
kryterium(
    "R.2.4",
    "Semantyczny podział: header, nav, blok lewy, blok prawy, footer",
    wszystkie(html_semantyczne(s_get, ["header", "nav", "footer"]), (b_lewy.tag is not None and b_prawy.tag is not None, "brak bloku lewego lub prawego")),
)
kryterium(
    "R.2.5",
    "h1 'Klub zdobywców gór polskich' w nagłówku, h3 'razem z nami:' w lewym, h2 'Dołącz do naszego zespołu!' i paragraf w prawym",
    wszystkie(
        html_tekst(b_header, "h1", "Klub zdobywców gór polskich"),
        html_tekst(b_lewy, "h3", "razem z nami:"),
        html_tekst(b_prawy, "h2", "Dołącz do naszego zespołu!"),
        html_element(b_prawy, "p"),
    ),
)
kryterium("R.2.6", "W bloku lewym logo z alt='logo zdobywcy'", html_atrybut(b_lewy, "img[src='logo.png']", "alt", "logo zdobywcy"))
kryterium("R.2.7", "W bloku lewym jedna lista punktowana z pięcioma elementami", wszystkie(html_element(b_lewy, "ul", dokladnie=1), html_element(b_lewy, "ul li", dokladnie=5)))
kryterium("R.2.8", "W bloku prawym tabela o 4 kolumnach", html_tabela(b_prawy, kolumn=4, wymagaj_td=True))
kryterium(
    "R.2.9",
    "Pierwszy wiersz tabeli zawiera komórki nagłówkowe th",
    (b_prawy.tag is not None and b_prawy.tag.find("tr") is not None and len(b_prawy.tag.find("tr").find_all("th")) == 4, "pierwszy wiersz tabeli nie zawiera 4 komórek <th>"),
)
kryterium(
    "R.2.10",
    "W bloku prawym formularz z trzema polami edycyjnymi, listą rozwijalną i przyciskiem; przynajmniej jedno pole z etykietą",
    wszystkie(
        html_element(b_prawy, "form input:not([type=submit]):not([type=button])", dokladnie=3),
        html_element(b_prawy, "form select"),
        html_przycisk_submit(b_prawy),
        (
            b_prawy.tag is not None
            and any((l.get("for") and b_prawy.tag.find(id=l["for"]) is not None) or l.find(["input", "select"]) for l in b_prawy.tag.select("form label")),
            "żadna etykieta nie jest powiązana z polem",
        ),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 2 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styles.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_get, "styles.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
_linki_kw = [
    a for a in s_get.soup.select("nav a") if re.fullmatch(r"kwerenda[1-4]", normalizuj_tekst(a.get_text()))
]
kryterium(
    "R.3.3",
    "Cztery odnośniki kwerenda1-kwerenda4; po wybraniu przynajmniej jednego otwiera/pobiera się plik graficzny",
    (
        len({normalizuj_tekst(a.get_text()) for a in _linki_kw}) == 4
        and any(
            (a.get("href") or "").lower().endswith((".png", ".jpg", ".jpeg", ".gif")) and plik_istnieje(a["href"].lstrip("./"))[0]
            for a in _linki_kw
        ),
        "brak czterech odnośników kwerenda1-4 albo żaden nie prowadzi do istniejącego pliku graficznego"
        + "".join(f" ({a['href']}: brak pliku)" for a in _linki_kw[:1] if a.get("href") and not plik_istnieje(a["href"].lstrip("./"))[0]),
    ),
)
kryterium("R.3.4", "Formularz wysyła dane metodą POST do tego samego pliku", html_formularz(b_prawy, metoda="post", ten_sam_plik=True, plik_strony=S))
kryterium("R.3.5", "Przycisk realizuje funkcję wysłania danych (submit)", html_przycisk_submit(b_prawy))
kryterium("R.3.6", "Pole adresu email jest typu email", html_element(b_prawy, "form input[type=email]"))

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "body: tło #DDEEDD, font-family Tahoma, text-align center",
    wszystkie(
        css("styles.css", "body", "background-color", "#DDEEDD"),
        css("styles.css", "body", "font-family", "Tahoma"),
        css("styles.css", "body", "text-align", "center"),
    ),
)
kryterium(
    "R.4.2",
    "Tło: nagłówek #409FFF, nawigacja biały, lewy #E4C0A8, stopka #A0A0A0",
    wszystkie(
        css_dla("styles.css", b_header, "background-color", "#409FFF"),
        css_dla("styles.css", b_nav, "background-color", "white"),
        css_dla("styles.css", b_lewy, "background-color", "#E4C0A8"),
        css_dla("styles.css", b_footer, "background-color", "#A0A0A0"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki: biały dla nagłówka i stopki; #009900 dla selektora a",
    wszystkie(css_dla("styles.css", b_header, "color", "white"), css_dla("styles.css", b_footer, "color", "white"), css("styles.css", "a", "color", "#009900")),
)
kryterium(
    "R.4.4",
    "Wysokość 650px: lewy i prawy; szerokość: lewy 30%, prawy 70%; img 90%",
    wszystkie(
        css_dla("styles.css", b_lewy, "height", "650px"),
        css_dla("styles.css", b_prawy, "height", "650px"),
        css_dla("styles.css", b_lewy, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styles.css", b_prawy, "width", "70%", akceptuj_flex_grid=True),
        css("styles.css", "img", "width", "90%"),
    ),
)
kryterium("R.4.5", "Blok prawy: overflow auto", ktorykolwiek(css_dla("styles.css", b_prawy, "overflow", "auto"), css_dla("styles.css", b_prawy, "overflow-y", "auto")))
kryterium(
    "R.4.6",
    "Padding 10px: nagłówek, nawigacja, stopka; tabela: margin-top 20px lub margin auto",
    wszystkie(
        css_dla("styles.css", b_header, "padding", "10px"),
        css_dla("styles.css", b_nav, "padding", "10px"),
        css_dla("styles.css", b_footer, "padding", "10px"),
        ktorykolwiek(css("styles.css", "table", "margin-top", "20px"), css("styles.css", "table", "margin", "auto"), css("styles.css", "table", "margin", "20px auto")),
    ),
)
kryterium(
    "R.4.7",
    "ul: list-style-type square; li: text-align left",
    wszystkie(css("styles.css", "ul", "list-style-type", "square"), css("styles.css", "li", "text-align", "left")),
)
kryterium("R.4.8", "Blok nawigacji: word-spacing 30px", css_dla("styles.css", b_nav, "word-spacing", "30px"))
kryterium(
    "R.4.9",
    "Tabela i komórki tabeli: obramowanie 1px solid black",
    wszystkie(css("styles.css", "table", "border", "1px solid black"), css("styles.css", "td", "border", "1px solid black")),
)
kryterium(
    "R.4.10",
    "Font-size 120%: nagłówek i stopka",
    wszystkie(css_dla("styles.css", b_header, "font-size", "120%"), css_dla("styles.css", b_footer, "font-size", "120%")),
)

# R.5 Skrypty PHP
wykonaj_sql("DELETE FROM osoby WHERE email = 'test.anna@example.com'")
s_bez_danych = pobierz_php(S)
s_z_danymi = wyslij_formularz(
    S,
    wartosci={
        k: v
        for k, v in zip(
            [e.get("name") for e in s_get.soup.select("form input:not([type=submit]), form select")],
            ["Testowa", "Anna", "uczestnik", "test.anna@example.com"],
        )
        if k
    },
)
kryterium("R.5.1", "Skrypt PHP działa bez błędów i zawiera instrukcje zgodne z treścią zadania", wszystkie(php_ok(s_get), php_ok(s_z_danymi), kod_php(S, r"mysqli_query|->query\(|->prepare\(")))
kryterium("R.5.2", "Połączenie z serwerem i wybór bazy zdobywcy", php_polaczenie(S, "zdobywcy"))
kryterium("R.5.3", "Ostatnią operacją na bazie jest jej zamknięcie", php_zamkniecie(S))
kryterium("R.5.4", "Skrypt 1 zawiera zapytanie 2 (nazwisko, imie, funkcja, email z tabeli osoby)", kod_php(S, r"SELECT\s+`?nazwisko`?\s*,\s*`?imie`?\s*,\s*`?funkcja`?\s*,\s*`?email`?\s+FROM\s+`?osoby`?"))
kryterium(
    "R.5.5",
    "Skrypt 1 wyświetla w wierszach tabeli dane zwrócone zapytaniem (po 4 pola w odpowiednich komórkach)",
    wszystkie(
        html_element(b_prawy, "table tr td", min_ile=4 * 15),
        (
            all(len(tr.find_all("td")) == 4 for tr in s_bez_danych.soup.select("section table tr")[1:]),
            "nie każdy wiersz danych ma 4 komórki",
        ),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt 2 wysyła zmodyfikowane zapytanie 4 z danymi z formularza (sprawdzenie w bazie)",
    sql_sprawdz(
        "SELECT nazwisko, imie, funkcja, email FROM osoby WHERE email = 'test.anna@example.com'",
        wierszy=1,
        zawiera_wiersz=("Testowa", "Anna", "uczestnik", "test.anna@example.com"),
    ),
)
kryterium(
    "R.5.7",
    "Skrypt 2 pobiera dane z tablicy globalnej ($_POST/$_GET/$_REQUEST) i jest zabezpieczony na wypadek braku danych (brak wstawienia przy pustym wysłaniu)",
    wszystkie(
        kod_php(S, r"\$_(POST|GET|REQUEST)\s*\["),
        kod_php(S, r"isset\s*\(|!\s*empty\s*\(|\$_SERVER\s*\[\s*['\"]REQUEST_METHOD['\"]\s*\]|==\s*['\"]POST['\"]|if\s*\(\s*\$_(POST|GET|REQUEST)\b"),
        sql_sprawdz("SELECT COUNT(*) FROM osoby WHERE nazwisko = '' OR email = ''", wartosc=0),
    ),
)
kryterium("R.5.8", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
