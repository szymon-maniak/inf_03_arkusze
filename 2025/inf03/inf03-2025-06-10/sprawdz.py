import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2025-06-10", baza="szkolenia")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy szkolenia udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: kod, nazwa, cena kursów rosnąco po cenie (8 rekordów: pierwszy 5 gastronomia 1000, ostatni 7 spawanie 3200)",
    zapytanie(
        1,
        wierszy=8,
        kolumn=3,
        sql_zawiera=r"ORDER\s+BY\s+`?cena`?",
        warunek_wierszy=lambda w: (
            (int(w[0][0]), w[0][1], float(w[0][2])) == (5, "gastronomia", 1000) and (int(w[-1][0]), w[-1][1], float(w[-1][2])) == (7, "spawanie", 3200),
            f"pierwszy rekord {w[0]}, ostatni {w[-1]}",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwy wszystkich kursów (8 rekordów: pierwszy język angielski, ostatni rysunek techniczny)",
    zapytanie(2, wierszy=8, kolumn=1, warunek_wierszy=lambda w: (w[0][0] == "język angielski" and w[-1][0] == "rysunek techniczny", f"pierwszy {w[0][0]}, ostatni {w[-1][0]}")),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: wstawienie uczestnika Tadeusz Wysocki, wiek 36, z automatycznym kluczem",
    wszystkie(zapytanie(3, sql_zawiera=r"INSERT\s+INTO\s+`?uczestnicy`?"), sql_sprawdz("SELECT imie, nazwisko, wiek FROM uczestnicy WHERE nazwisko = 'Wysocki'", wierszy=1, zawiera_wiersz=("Tadeusz", "Wysocki", 36))),
)
_oczek_zapisanych = {("florystyka", 6), ("gastronomia", 12), ("informatyka", 7), ("język angielski", 2), ("język francuski", 6), ("język niemiecki", 6), ("rysunek techniczny", 4), ("spawanie", 3)}
kryterium(
    "R.1.6",
    "Zapytanie 4: liczba zapisanych (alias 'Zapisanych') i nazwa kursu: florystyka 6, gastronomia 12, informatyka 7, język angielski 2, język francuski 6, język niemiecki 6, rysunek techniczny 4, spawanie 3",
    wszystkie(
        ktorykolwiek(zapytanie(4, nazwy_kolumn={0: "Zapisanych"}), zapytanie(4, nazwy_kolumn={1: "Zapisanych"})),
        zapytanie(
            4,
            wierszy=8,
            kolumn=2,
            sql_zawiera=r"GROUP\s+BY",
            warunek_wierszy=lambda w: (
                {(r[1], int(r[0])) for r in w} == _oczek_zapisanych or {(r[0], int(r[1])) for r in w} == _oczek_zapisanych,
                f"wiersze: {w}",
            ),
        ),
    ),
)

# Strona index.php
S = "index.php"
s_get = pobierz_php(S)
_pola = [e.get("name") for e in s_get.soup.select("section form input:not([type=submit])")]
s_post = wyslij_formularz(S, wartosci=dict(zip(_pola, ["Jan", "Testowy", "40"])) if len(_pola) == 3 and all(_pola) else None)
s_pusty = wyslij_formularz(S, wartosci={})
b_header = blok(s_get, selektor="header")
b_lewa = blok(s_get, selektor="main section", indeks=0)
b_prawa = blok(s_get, selektor="main section", indeks=1)
b_footer = blok(s_get, selektor="footer")
b_prawa_post = blok(s_post, selektor="main section", indeks=1)
b_prawa_pusty = blok(s_pusty, selektor="main section", indeks=1)

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Grafika 1.jpg: szerokość 150 px, wysokość 100 px (±5 px)", obraz("1.jpg", 150, 100, tolerancja=5))
kryterium("R.2.2", "index.php: <!DOCTYPE HTML>, lang='pl', kodowanie znaków w head", wszystkie(plik_istnieje(S), html5(s_get)))
kryterium("R.2.3", "Tytuł strony 'Szkolenia i kursy'", html_tytul(s_get, "Szkolenia i kursy"))
kryterium("R.2.4", "Semantyczny podział: header, main -> section + section, footer", wszystkie(html_semantyczne(s_get, ["header", "main", "footer"]), html_element(s_get, "main section", dokladnie=2)))
kryterium(
    "R.2.5",
    "h1 'SZKOLENIA' w nagłówku; h2 'Zapisy na kursy' w sekcji prawej; paragraf z numerem zdającego w stopce",
    wszystkie(html_tekst(b_header, "h1", "SZKOLENIA"), html_tekst(b_prawa, "h2", "Zapisy na kursy"), html_element(b_footer, "p")),
)
kryterium("R.2.6", "W sekcji lewej grafika z alt='Kurs'", html_atrybut(b_lewa, "img", "alt", "Kurs"))
kryterium("R.2.7", "W sekcji lewej tabela o 3 kolumnach (table, tr, td)", html_tabela(b_lewa, kolumn=3, wymagaj_td=True))
kryterium(
    "R.2.8",
    "Pierwszy wiersz tabeli zawiera komórki nagłówkowe (th)",
    (b_lewa.tag is not None and b_lewa.tag.find("tr") is not None and len(b_lewa.tag.find("tr").find_all("th")) == 3, "pierwszy wiersz tabeli nie zawiera 3 komórek <th>"),
)
kryterium(
    "R.2.9",
    "W sekcji prawej formularz: 4 etykiety, 3 pola edycyjne, lista rozwijana i przycisk; przynajmniej jedna etykieta powiązana z kontrolką",
    wszystkie(
        html_element(b_prawa, "form label", dokladnie=4),
        html_element(b_prawa, "form input:not([type=submit]):not([type=button])", dokladnie=3),
        html_element(b_prawa, "form select"),
        html_przycisk_submit(b_prawa),
        (
            b_prawa.tag is not None
            and any((l.get("for") and b_prawa.tag.find(id=l["for"]) is not None) or l.find(["input", "select"]) for l in b_prawa.tag.select("form label")),
            "żadna etykieta nie jest powiązana z kontrolką",
        ),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_get, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium("R.3.3", "Formularz wysyła dane metodą POST do tego samego pliku", html_formularz(b_prawa, metoda="post", ten_sam_plik=True, plik_strony=S))
kryterium("R.3.4", "Pole edycyjne wieku typu number; przycisk wysyła dane z formularza (submit)", wszystkie(html_element(b_prawa, "form input[type=number]"), html_przycisk_submit(b_prawa)))

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "body: font-family 'Century Gothic', sans-serif; text-align center; tło #FCE4EC",
    wszystkie(css("styl.css", "body", "font-family", "Century Gothic, sans-serif"), css("styl.css", "body", "text-align", "center"), css("styl.css", "body", "background-color", "#FCE4EC")),
)
kryterium(
    "R.4.2",
    "Tło #880E4F: nagłówek, sekcja prawa, stopka",
    wszystkie(css_dla("styl.css", b_header, "background-color", "#880E4F"), css_dla("styl.css", b_prawa, "background-color", "#880E4F"), css_dla("styl.css", b_footer, "background-color", "#880E4F")),
)
kryterium(
    "R.4.3",
    "Biały kolor czcionki: nagłówek, sekcja prawa, stopka",
    wszystkie(css_dla("styl.css", b_header, "color", "white"), css_dla("styl.css", b_prawa, "color", "white"), css_dla("styl.css", b_footer, "color", "white")),
)
kryterium(
    "R.4.4",
    "Wysokość: sekcja lewa 600px, prawa 500px; szerokość: lewa 50%, prawa 40%",
    wszystkie(
        css_dla("styl.css", b_lewa, "height", "600px"),
        css_dla("styl.css", b_prawa, "height", "500px"),
        css_dla("styl.css", b_lewa, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawa, "width", "40%", akceptuj_flex_grid=True),
    ),
)
kryterium(
    "R.4.5",
    "Szerokość 70%: selektor table i wszystkie kontrolki (pola edycyjne, lista rozwijana, przycisk)",
    wszystkie(
        css("styl.css", "table", "width", "70%"),
        css_dla("styl.css", b_prawa, "width", "70%", selektor_html="input[type=text]"),
        css_dla("styl.css", b_prawa, "width", "70%", selektor_html="input[type=number]"),
        css_dla("styl.css", b_prawa, "width", "70%", selektor_html="select"),
        css_dla("styl.css", b_prawa, "width", "70%", selektor_html="input[type=submit], button"),
    ),
)
kryterium(
    "R.4.6",
    "Padding 10px: nagłówek i stopka; margin: tabela auto, sekcja prawa 35px, przynajmniej jedna kontrolka 5px",
    wszystkie(
        css_dla("styl.css", b_header, "padding", "10px"),
        css_dla("styl.css", b_footer, "padding", "10px"),
        css("styl.css", "table", "margin", ["auto", "0 auto"]),
        css_dla("styl.css", b_prawa, "margin", "35px"),
        ktorykolwiek(
            css_dla("styl.css", b_prawa, "margin", "5px", selektor_html="input[type=text]"),
            css_dla("styl.css", b_prawa, "margin", "5px", selektor_html="select"),
            css_dla("styl.css", b_prawa, "margin", "5px", selektor_html="input[type=submit], button"),
        ),
    ),
)
kryterium("R.4.7", "Nagłówek i stopka: letter-spacing 20px", wszystkie(css_dla("styl.css", b_header, "letter-spacing", "20px"), css_dla("styl.css", b_footer, "letter-spacing", "20px")))
kryterium("R.4.8", "Sekcja prawa: box-shadow 10px 10px 15px DimGray", css_dla("styl.css", b_prawa, "box-shadow", "10px 10px 15px DimGray"))
kryterium("R.4.9", "Sekcja lewa: overflow auto", ktorykolwiek(css_dla("styl.css", b_lewa, "overflow", "auto"), css_dla("styl.css", b_lewa, "overflow-y", "auto")))
kryterium("R.4.10", "Wiersz tabeli po najechaniu: tło #F8BBD0", css("styl.css", "tr:hover", "background-color", "#F8BBD0"))

# R.5 Skrypty PHP
kryterium("R.5.1", "Połączenie z serwerem bazy danych i wybór bazy szkolenia", php_polaczenie(S, "szkolenia"))
kryterium("R.5.2", "Ostatnią operacją na bazie jest jej zamknięcie", php_zamkniecie(S))
kryterium(
    "R.5.3",
    "Skrypt 1 zawiera zapytanie 1 lub skrypt 2 zawiera zapytanie 2",
    ktorykolwiek(kod_php(S, r"SELECT\s+`?kod`?\s*,\s*`?nazwa`?\s*,\s*`?cena`?\s+FROM\s+`?kursy`?"), kod_php(S, r"SELECT\s+`?nazwa`?\s+FROM\s+`?kursy`?")),
)
kryterium(
    "R.5.4",
    "Skrypt 1: w II i III kolumnie tabeli kolejne nazwy i ceny kursów (8 wierszy)",
    wszystkie(
        php_ok(s_get),
        sql_sprawdz(
            "SELECT nazwa, cena FROM kursy ORDER BY cena ASC",
            warunek_wierszy=lambda w: (
                b_lewa.tag is not None
                and [(tr.find_all("td")[1].get_text(strip=True), float(tr.find_all("td")[2].get_text(strip=True))) for tr in b_lewa.tag.select("table tr")[1:]]
                == [(str(r[0]).strip(), float(r[1])) for r in w],
                "w II i III kolumnie tabeli nie ma nazw i cen kursów w kolejności z zapytania 1",
            ),
        ),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 1: w I kolumnie obrazy o nazwach będących kodami z bazy i rozszerzeniu .jpg",
    sql_sprawdz(
        "SELECT kod FROM kursy ORDER BY cena ASC",
        warunek_wierszy=lambda w: (
            b_lewa.tag is not None and [tr.find_all("td")[0].find("img").get("src") for tr in b_lewa.tag.select("table tr")[1:]] == [f"{r[0]}.jpg" for r in w],
            "w I kolumnie tabeli nie ma obrazów <kod>.jpg zgodnych z kodami z bazy",
        ),
    ),
)
kryterium("R.5.6", "Skrypt 2: nazwy kursów jako opcje listy rozwijanej (8 opcji)", html_element(b_prawa, "form select option", dokladnie=8))
kryterium(
    "R.5.7",
    "Skrypt 3: po wysłaniu formularza wstawia uczestnika do bazy i wyświetla 'Dane uczestnika <imię> <nazwisko> zostały dodane'",
    wszystkie(
        php_ok(s_post),
        html_tekst(b_prawa_post, None, "Dane uczestnika Jan Testowy zostały dodane"),
        sql_sprawdz("SELECT imie, nazwisko, wiek FROM uczestnicy WHERE nazwisko = 'Testowy'", wierszy=1, zawiera_wiersz=("Jan", "Testowy", 40)),
    ),
)
kryterium("R.5.8", "Skrypt 3 w przeciwnym przypadku (brak danych) wyświetla 'Wprowadź wszystkie dane'", html_tekst(b_prawa_pusty, None, "Wprowadź wszystkie dane"))
kryterium("R.5.9", "Skrypt pobiera dane z tablicy globalnej ($_POST, $_GET lub $_REQUEST)", kod_php(S, r"\$_(POST|GET|REQUEST)\s*\["))
kryterium("R.5.10", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
