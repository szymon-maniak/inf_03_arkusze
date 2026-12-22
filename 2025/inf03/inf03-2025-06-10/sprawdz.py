import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2025-06-10", baza="szkolenia", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy szkolenia udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: kod, nazwa, cena kursów rosnąco po cenie (8 rekordów: pierwszy 5 gastronomia 1000, ostatni 7 spawanie 3200)",
    wszystkie(
        zapytanie(
            1,
            wierszy=8,
            kolumn=3,
            warunek_wierszy=lambda w: (
                (int(w[0][0]), w[0][1], float(w[0][2])) == (5, "gastronomia", 1000) and (int(w[-1][0]), w[-1][1], float(w[-1][2])) == (7, "spawanie", 3200),
                f"pierwszy rekord {w[0]}, ostatni {w[-1]}",
            ),
        ),
        zapytanie_jak_wzor(1, "SELECT kod, nazwa, cena FROM kursy ORDER BY cena", przed="UPDATE kursy SET cena = 5000 WHERE kod = 4"),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwy wszystkich kursów (8 rekordów: pierwszy język angielski, ostatni rysunek techniczny)",
    wszystkie(
        zapytanie(2, wierszy=8, kolumn=1, warunek_wierszy=lambda w: (w[0][0] == "język angielski" and w[-1][0] == "rysunek techniczny", f"pierwszy {w[0][0]}, ostatni {w[-1][0]}")),
        zapytanie_jak_wzor(
            2, "SELECT nazwa FROM kursy", przed="INSERT INTO kursy (nazwa, cena, max_liczba_miejsc) VALUES ('taniec', 10, 1), ('chemia', 9000, 50)"
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: wstawienie uczestnika Tadeusz Wysocki, wiek 36, z automatycznym kluczem",
    wszystkie(
        zapytanie(3, sql_zawiera=r"INSERT\s+INTO\s+`?uczestnicy`?"),
        sql_sprawdz("SELECT imie, nazwisko, wiek FROM uczestnicy WHERE nazwisko = 'Wysocki'", wierszy=1, zawiera_wiersz=("Tadeusz", "Wysocki", 36)),
        # po dodaniu innego uczestnika klucz ma nadać baza, a nie liczba wpisana w zapytaniu
        zapytanie_jak_wzor(
            3,
            "INSERT INTO uczestnicy (imie, nazwisko, wiek) VALUES ('Tadeusz', 'Wysocki', 36)",
            przed="INSERT INTO uczestnicy (imie, nazwisko, wiek) VALUES ('Ewa', 'Inna', 50)",
        ),
    ),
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
                any({(str(r[1 - nr]), str(r[nr])) for r in w} == {(kurs, str(ile)) for kurs, ile in _oczek_zapisanych} for nr in (0, 1)),
                f"wiersze: {w}",
            ),
        ),
        zapytanie_jak_wzor(
            4,
            [
                f"SELECT {kolumny} FROM kursy JOIN kursy_uczestnicy ON kod = kod_kursu GROUP BY nazwa"
                for kolumny in ("COUNT(kod_kursu), nazwa", "nazwa, COUNT(kod_kursu)")
            ],
            przed="UPDATE kursy_uczestnicy SET kod_kursu = 1 WHERE id_uczestnika = 27",
        ),
    ),
)

# Strona index.php
S = "index.php"
s_get = pobierz_php(S)
b_header = blok(s_get, selektor="header")
b_lewa = blok(s_get, selektor="main section", indeks=0)
b_prawa = blok(s_get, selektor="main section", indeks=1)
b_footer = blok(s_get, selektor="footer")

KURSY = sql_wiersze("SELECT kod, nazwa, cena FROM kursy ORDER BY cena")
_opcja = s_get.soup.select_one("main section form select option")
KURS = (_opcja.get("value") or _opcja.get_text(strip=True)) if _opcja is not None else ""


def _dodaj(imie, nazwisko, wiek):
    """Wysyła formularz (tak jak przeglądarka: puste pola też są wysyłane); zwraca (strona, sekcja prawa, liczba dodanych rekordów)."""
    przed = len(sql_wiersze("SELECT id_uczestnika FROM uczestnicy"))
    strona = wyslij_formularz(S, [imie, nazwisko, wiek, KURS])
    return strona, blok(strona, selektor="main section", indeks=1), len(sql_wiersze("SELECT id_uczestnika FROM uczestnicy")) - przed


def _wprowadz_wszystkie_dane():
    """Czy przy brakujących danych skrypt 3 wyświetla komunikat i niczego nie wstawia do bazy?"""
    pola = s_get.soup.select("main section form input:not([type=submit]):not([type=button])")
    if pola and all(p.has_attr("required") for p in pola):
        # przeglądarka nie wyśle pustych pól, więc pozostaje przypadek bez danych z formularza
        return html_tekst(blok(pobierz_php(S, post={}), selektor="main section", indeks=1), None, "Wprowadź wszystkie dane")
    return wszystkie(*(
        warunek
        for dane in (("", "", ""), ("Jan", "", 40), ("Jan", "Niepelny", ""))
        for strona, sekcja, dodane in [_dodaj(*dane)]
        for warunek in (
            php_ok(strona),
            html_tekst(sekcja, None, "Wprowadź wszystkie dane"),
            (dodane == 0, f"skrypt wstawił do bazy uczestnika z niepełnymi danymi {dane}"),
        )
    ))


# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Grafika 1.jpg: szerokość 150 px, wysokość 100 px (±5 px)", obraz("1.jpg", 150, 100, tolerancja=5))
kryterium("R.2.2", "index.php: <!DOCTYPE HTML>, lang='pl', kodowanie znaków w head", wszystkie(plik_istnieje(S), html5(s_get)))
kryterium("R.2.3", "Tytuł strony 'Szkolenia i kursy'", html_tytul(s_get, "Szkolenia i kursy"))
kryterium("R.2.4", "Semantyczny podział: header, main -> section + section, footer", wszystkie(html_semantyczne(s_get, ["header", "main", "footer"]), html_element(s_get, "main section", dokladnie=2)))
kryterium(
    "R.2.5",
    "h1 'SZKOLENIA' w nagłówku; h2 'Zapisy na kursy' w sekcji prawej; paragraf z numerem zdającego w stopce",
    wszystkie(html_tekst(b_header, "h1", "SZKOLENIA"), html_tekst(b_prawa, "h2", "Zapisy na kursy"), html_podpis(b_footer, "p", "Stronę wykonał:")),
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
        css_dla("styl.css", b_prawa, "width", "70%", selektor_html="input, select, button", wszystkie=True),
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
        html_tabela(b_lewa, wierszy=len(KURSY) + 1),
        html_wiersze_tabeli(b_lewa, [(None, nazwa, re.compile(rf"^{cena}([.,]00)?(\s*zł)?$")) for _, nazwa, cena in KURSY]),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 1: w I kolumnie obrazy o nazwach będących kodami z bazy i rozszerzeniu .jpg",
    html_wartosci(b_lewa, "table tr td:first-child img", [f"{kod}.jpg" for kod, _, _ in KURSY], atrybut="src"),
)
kryterium("R.5.6", "Skrypt 2: nazwy kursów jako opcje listy rozwijanej (8 opcji)", html_wartosci(b_prawa, "form select option", [n for (n,) in sql_wiersze("SELECT nazwa FROM kursy")]))
_dodany = _dodaj("Jan", "Testowy", 40)
kryterium(
    "R.5.7",
    "Skrypt 3: po wysłaniu formularza wstawia uczestnika do bazy i wyświetla 'Dane uczestnika <imię> <nazwisko> zostały dodane'",
    wszystkie(
        php_ok(_dodany[0]),
        html_tekst(_dodany[1], None, "Dane uczestnika Jan Testowy zostały dodane"),
        sql_sprawdz("SELECT imie, nazwisko, wiek FROM uczestnicy WHERE nazwisko = 'Testowy'", wierszy=1, zawiera_wiersz=("Jan", "Testowy", 40)),
    ),
)
kryterium("R.5.8", "Skrypt 3 w przeciwnym przypadku (brak któregoś z pól) wyświetla 'Wprowadź wszystkie dane'", _wprowadz_wszystkie_dane())
kryterium("R.5.9", "Skrypt pobiera dane z tablicy globalnej ($_POST, $_GET lub $_REQUEST)", kod_php(S, r"\$_(POST|GET|REQUEST)\s*\["))
kryterium("R.5.10", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
