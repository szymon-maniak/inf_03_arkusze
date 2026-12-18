import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2025-06-04", baza="przewozy")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabeli do bazy przewozy udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: id_zadania, zadanie, data z tabeli zadania (7 lub 8 rekordów)",
    zapytanie(1, kolumn=3, nazwy_kolumn=["id_zadania", "zadanie", "data"], warunek_wierszy=lambda w: (len(w) in (7, 8), f"zwrócono {len(w)} rekordów, oczekiwano 7 lub 8")),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: wstawienie zadania 'spotkanie firmowe' z datą 2024-05-10 dla osoby o id 1",
    wszystkie(
        zapytanie(2, sql_zawiera=r"INSERT\s+INTO\s+`?zadania`?"),
        sql_sprawdz("SELECT zadanie, data, osoba_id FROM zadania WHERE zadanie LIKE 'spotkanie firmowe'", wierszy=1, zawiera_wiersz=("spotkanie firmowe", "2024-05-10", 1)),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: usunięcie rekordu o id_zadania = 2",
    wszystkie(zapytanie(3, sql_zawiera=r"DELETE\s+FROM\s+`?zadania`?\s+WHERE\s+`?id_zadania`?\s*=\s*2"), sql_sprawdz("SELECT COUNT(*) FROM zadania WHERE id_zadania = 2", wartosc=0)),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: imię, nazwisko, telefon, zadanie, data",
    zapytanie(4, min_wierszy=1, kolumn=5, nazwy_kolumn=["imie", "nazwisko", "telefon", "zadanie", "data"], sql_zawiera=r"JOIN|WHERE"),
)

# Strona przewozy.php
S = "przewozy.php"
s_get = pobierz_php(S)
_ile_przed = len(s_get.soup.select("section#lewy table tr")) if s_get.soup.select("table") else 0
b_header = blok(s_get, selektor="header")
b_nav = blok(s_get, selektor="nav")
b_main = blok(s_get, selektor="main")
b_lewy = blok(s_get, selektor="main section", indeks=0)
b_prawy = blok(s_get, selektor="main section", indeks=1)
b_footer = blok(s_get, selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Grafika auto.png: przezroczyste tło, szerokość 400 px, wysokość 200 px (±5 px)", obraz("auto.png", 400, 200, tolerancja=5, przezroczyste=True))
recznie("R.2.2", "Tekst z napisy.jpg nałożony na bok samochodu, nie przekracza boku, kształt transformowany jak na ilustracji 2")
kryterium("R.2.3", "przewozy.php: <!DOCTYPE HTML>, lang='pl', kodowanie znaków w head", wszystkie(plik_istnieje(S), html5(s_get)))
kryterium("R.2.4", "Tytuł strony 'Firma Przewozowa'", html_tytul(s_get, "Firma Przewozowa"))
kryterium(
    "R.2.5",
    "Semantyczny podział: header, nav, main -> 2 x section, footer",
    wszystkie(html_semantyczne(s_get, ["header", "nav", "main", "section", "footer"]), html_element(b_main, "section", dokladnie=2)),
)
kryterium(
    "R.2.6",
    "h1 'Firma przewozowa Półdarmo' w nagłówku; h2 'Zadania do wykonania' w sekcji lewej; h3 'Nasza specjalność' w prawej; p w stopce",
    wszystkie(
        html_tekst(b_header, "h1", "Firma przewozowa Półdarmo"),
        html_tekst(b_lewy, "h2", "Zadania do wykonania"),
        html_tekst(b_prawy, "h3", "Nasza specjalność"),
        html_element(b_footer, "p"),
    ),
)
kryterium(
    "R.2.7",
    "W sekcji lewej formularz z dwoma polami edycyjnymi i przyciskiem 'Dodaj'; przynajmniej jedna etykieta",
    wszystkie(
        html_element(b_lewy, "form input:not([type=submit]):not([type=button])", dokladnie=2),
        html_przycisk_submit(b_lewy, tekst="Dodaj"),
        html_element(b_lewy, "form label"),
    ),
)
kryterium(
    "R.2.8",
    "W sekcji lewej tabela o 3 kolumnach z wierszem nagłówkowym (th)",
    wszystkie(
        html_tabela(b_lewy, kolumn=3, wymagaj_th=True, wymagaj_td=True),
        (b_lewy.tag is not None and b_lewy.tag.find("tr") is not None and len(b_lewy.tag.find("tr").find_all("th")) == 3, "pierwszy wiersz tabeli nie zawiera 3 komórek <th>"),
    ),
)
kryterium("R.2.9", "W sekcji prawej obraz auta z alt='auto firmowe'", html_atrybut(b_prawy, "img", "alt", "auto firmowe"))
kryterium("R.2.10", "W sekcji prawej jedna lista punktowana z 5 elementami", wszystkie(html_element(b_prawy, "ul", dokladnie=1), html_element(b_prawy, "ul li", dokladnie=5)))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styles.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_get, "styles.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium("R.3.3", "Formularz wysyła dane metodą POST do tego samego pliku", html_formularz(b_lewy, metoda="post", ten_sam_plik=True, plik_strony=S))
kryterium("R.3.4", "Przycisk realizuje funkcję wysłania danych z formularza (submit)", html_przycisk_submit(b_lewy))
kryterium("R.3.5", "Pole edycyjne do wpisania daty jest typu date", html_element(b_lewy, "form input[type=date]"))
_linki_kw = [a for a in b_nav.tag.select("a")] if b_nav.tag is not None else []
kryterium(
    "R.3.6",
    "Wybranie przynajmniej jednego odnośnika powoduje wyświetlenie lub pobranie zrzutu ekranu z kwerendą",
    (
        any((a.get("href") or "").lower().endswith((".png", ".jpg", ".jpeg", ".gif")) and plik_istnieje(a["href"].lstrip("./"))[0] for a in _linki_kw),
        "żaden odnośnik w bloku nawigacyjnym nie prowadzi do istniejącego pliku ze zrzutem ekranu"
        + "".join(f" ({a['href']}: brak pliku)" for a in _linki_kw[:1] if a.get("href") and not plik_istnieje(a["href"].lstrip("./"))[0]),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "body: tło #FFCC99, font-family Garamond, text-align center",
    wszystkie(css("styles.css", "body", "background-color", "#FFCC99"), css("styles.css", "body", "font-family", "Garamond"), css("styles.css", "body", "text-align", "center")),
)
kryterium(
    "R.4.2",
    "Tło: nagłówek i stopka DarkGreen; nawigacja i sekcja prawa MediumSeaGreen",
    wszystkie(
        css_dla("styles.css", b_header, "background-color", "DarkGreen"),
        css_dla("styles.css", b_footer, "background-color", "DarkGreen"),
        css_dla("styles.css", b_nav, "background-color", "MediumSeaGreen"),
        css_dla("styles.css", b_prawy, "background-color", "MediumSeaGreen"),
    ),
)
kryterium(
    "R.4.3",
    "Biały kolor czcionki: nagłówek, stopka i selektor a",
    wszystkie(css_dla("styles.css", b_header, "color", "white"), css_dla("styles.css", b_footer, "color", "white"), css("styles.css", "a", "color", "white")),
)
kryterium(
    "R.4.4",
    "Sekcja prawa: text-align left; nawigacja: word-spacing 90px; nagłówek i stopka: font-size 140%",
    wszystkie(
        css_dla("styles.css", b_prawy, "text-align", "left"),
        css_dla("styles.css", b_nav, "word-spacing", "90px"),
        css_dla("styles.css", b_header, "font-size", "140%"),
        css_dla("styles.css", b_footer, "font-size", "140%"),
    ),
)
kryterium("R.4.5", "Wysokość 500px: obie sekcje", wszystkie(css_dla("styles.css", b_lewy, "height", "500px"), css_dla("styles.css", b_prawy, "height", "500px")))
kryterium(
    "R.4.6",
    "Szerokość: sekcja lewa 70%, prawa 30%",
    wszystkie(css_dla("styles.css", b_lewy, "width", "70%", akceptuj_flex_grid=True), css_dla("styles.css", b_prawy, "width", "30%", akceptuj_flex_grid=True)),
)
kryterium(
    "R.4.7",
    "Padding: nagłówek i stopka 30px, nawigacja 20px, komórki tabeli 5px; table margin: góra i dół 30px, pozostałe auto",
    wszystkie(
        css_dla("styles.css", b_header, "padding", "30px"),
        css_dla("styles.css", b_footer, "padding", "30px"),
        css_dla("styles.css", b_nav, "padding", "20px"),
        css("styles.css", "td", "padding", "5px"),
        css("styles.css", "table", "margin", ["30px auto", "30px auto 30px auto"]),
    ),
)
kryterium("R.4.8", "Tabela: obramowanie 1px dashed DarkGreen", css("styles.css", "table", "border", "1px dashed DarkGreen"))
kryterium("R.4.9", "ul: list-style-type circle", css("styles.css", "ul", "list-style-type", "circle"))
kryterium(
    "R.4.10",
    "Wiersz tabeli po najechaniu: tło DarkGreen, kolor czcionki biały",
    wszystkie(css("styles.css", "tr:hover", "background-color", "DarkGreen"), css("styles.css", "tr:hover", "color", "white")),
)

# R.5 Skrypty PHP
def _wiersze_zgodne(w):
    wiersze = b_lewy.tag.select("table tr")[1:] if b_lewy.tag is not None else []
    dane = [(str(r[1]).strip(), str(r[2])) for r in w]
    tabela = [tuple(td.get_text(strip=True) for td in tr.find_all("td")[:2]) for tr in wiersze]
    return sorted(dane) == sorted(tabela), f"dane w pierwszych dwóch kolumnach tabeli {tabela} nie odpowiadają rekordom bazy {dane}"


kryterium(
    "R.5.1",
    "Skrypt PHP działa bez błędów i zawiera instrukcję zgodną z treścią zadania",
    wszystkie(php_ok(s_get), kod_php(S, r"mysqli_query|->query\(|->prepare\(")),
)
kryterium("R.5.2", "Połączenie z serwerem i wybór bazy przewozy", php_polaczenie(S, "przewozy"))
kryterium("R.5.3", "Ostatnią operacją na bazie jest jej zamknięcie", php_zamkniecie(S))
kryterium(
    "R.5.4",
    "Skrypty wysyłają zapytanie 1, zapytanie 2 z danymi z formularza lub zapytanie 3 z id_zadania wiersza tabeli",
    ktorykolwiek(
        kod_php(S, r"SELECT\s+`?id_zadania`?\s*,\s*`?zadanie`?\s*,\s*`?data`?\s+FROM\s+`?zadania`?"),
        kod_php(S, r"INSERT\s+INTO\s+`?zadania`?.*\$"),
        kod_php(S, r"DELETE\s+FROM\s+`?zadania`?\s+WHERE\s+`?id_zadania`?\s*=\s*['\"]?\s*[\$']"),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 1 wyświetla w wierszach tabeli dane zwrócone zapytaniem, wpisane do pierwszych dwóch kolumn tabeli",
    sql_sprawdz("SELECT id_zadania, zadanie, data FROM zadania", warunek_wierszy=_wiersze_zgodne),
)
s_po_usunieciu = pobierz_php(S, get={"usun": 1})
kryterium(
    "R.5.6",
    "Skrypt 1 usuwa z bazy rekord o id_zadania odpowiadającym wierszowi odnośnika (usuń id=1)",
    wszystkie(
        php_ok(s_po_usunieciu),
        html_element(b_lewy, "table a[href]", min_ile=1),
        sql_sprawdz("SELECT COUNT(*) FROM zadania WHERE id_zadania = 1", wartosc=0),
    ),
)
_pola = [e.get("name") for e in b_lewy.tag.select("form input:not([type=submit])")] if b_lewy.tag is not None else []
s_po_dodaniu = wyslij_formularz(S, wartosci=dict(zip(_pola, ["Testowe zadanie", "2024-06-01"])) if len(_pola) == 2 and all(_pola) else None)
kryterium(
    "R.5.7",
    "Skrypt 2 wstawia do bazy nowy rekord z danymi z formularza",
    wszystkie(php_ok(s_po_dodaniu), sql_sprawdz("SELECT zadanie, data FROM zadania WHERE zadanie = 'Testowe zadanie'", wierszy=1, zawiera_wiersz=("Testowe zadanie", "2024-06-01"))),
)
kryterium("R.5.8", "Skrypt pobiera dane z tablicy globalnej ($_POST, $_GET lub $_REQUEST)", kod_php(S, r"\$_(POST|GET|REQUEST)\s*\["))
kryterium("R.5.9", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
