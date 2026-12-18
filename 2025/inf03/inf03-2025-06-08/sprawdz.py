import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2025-06-08", baza="smoki")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy smoki udokumentowany w pliku import.jpg (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium("R.1.3", "Zapytanie 1: nazwa, dlugosc, szerokosc smoków z Polski (23 rekordy)", zapytanie(1, wierszy=23, kolumn=3, nazwy_kolumn=["nazwa", "dlugosc", "szerokosc"]))
kryterium(
    "R.1.4",
    "Zapytanie 2: niepowtarzające się kraje pochodzenia rosnąco (Bułgaria, Chiny, Francja, Japonia, Polska)",
    zapytanie(2, wierszy=5, kolumn=1, wszystkie_wiersze=[("Bułgaria",), ("Chiny",), ("Francja",), ("Japonia",), ("Polska",)]),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: rok i średnia długość (alias 'Średnia długość') dla lat po 2005 (2006 4.6; 2013 7.6; 2014 5.5; 2021 7.625; 2025 6.4091)",
    zapytanie(
        3,
        wierszy=5,
        kolumn=2,
        nazwy_kolumn={1: "Średnia długość"},
        warunek_wierszy=lambda w: (
            all(abs(float(r[1]) - {2006: 4.6, 2013: 7.6, 2014: 5.5, 2021: 7.625, 2025: 6.4091}[int(r[0])]) < 0.1 for r in w if int(r[0]) in {2006, 2013, 2014, 2021, 2025})
            and sorted(int(r[0]) for r in w) == [2006, 2013, 2014, 2021, 2025],
            f"wiersze: {w}",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: nowa kolumna lokalizacja typu VARCHAR(100) w tabeli parada",
    wszystkie(
        zapytanie(4, sql_zawiera=r"ALTER\s+TABLE\s+`?parada`?"),
        sql_sprawdz(
            "SELECT DATA_TYPE, CHARACTER_MAXIMUM_LENGTH FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'parada' AND COLUMN_NAME = 'lokalizacja'",
            warunek_wierszy=lambda w: (len(w) == 1 and w[0][0].lower() == "varchar" and int(w[0][1]) == 100, f"kolumna lokalizacja: {w[0] if w else None}"),
        ),
    ),
)

# Strona smoki.php
S = "smoki.php"
s_get = pobierz_php(S)
s_post = wyslij_formularz(S, wartosci={"kraj": "Polska"})
_sel = s_get.soup.select_one("form select")
if _sel is not None and _sel.get("name"):
    s_post = wyslij_formularz(S, wartosci={_sel["name"]: "Polska"})
b_header = blok(s_get, selektor="header")
b_nav = blok(s_get, selektor="nav")
b_main = blok(s_get, selektor="main")
b_footer = blok(s_get, selektor="footer")
_bloki_nav = [ElementRef(s_get, t, f"blok {i + 1} w nawigacji") for i, t in enumerate(b_nav.tag.find_all(recursive=False) if b_nav.tag is not None else [])]
_sekcje = [ElementRef(s_get, t, f"sekcja {i + 1} w bloku głównym") for i, t in enumerate(b_main.tag.find_all(recursive=False) if b_main.tag is not None else [])]

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Grafika smok1.jpg: wysokość 300 px, szerokość 448 px (±5 px)", obraz("smok1.jpg", 448, 300, tolerancja=5))
kryterium(
    "R.2.2",
    "smoki.php: <!DOCTYPE HTML>, lang='pl', kodowanie znaków w head, tytuł 'Smoki'",
    wszystkie(plik_istnieje(S), html5(s_get), html_tytul(s_get, "Smoki")),
)
kryterium("R.2.3", "Semantyczny podział: header, nav, main, footer", html_semantyczne(s_get, ["header", "nav", "main", "footer"]))
kryterium(
    "R.2.4",
    "W bloku nawigacyjnym i w bloku głównym po trzy bloki",
    (len(_bloki_nav) == 3 and len(_sekcje) == 3, f"nawigacja: {len(_bloki_nav)} bloków, blok główny: {len(_sekcje)} bloków (oczekiwano po 3)"),
)
kryterium(
    "R.2.5",
    "h2 'Poznaj smoki!', przynajmniej jeden h3 ('Baza Smoków' / 'Opisy smoków' / 'Galeria'), paragraf z numerem zdającego w stopce",
    wszystkie(
        html_tekst(s_get, "h2", "Poznaj smoki!"),
        ktorykolwiek(html_tekst(s_get, "h3", "Baza Smoków"), html_tekst(s_get, "h3", "Opisy smoków"), html_tekst(s_get, "h3", "Galeria")),
        html_element(b_footer, "p"),
    ),
)
kryterium(
    "R.2.6",
    "Trzy grafiki: smok1.jpg - 'Smok czerwony', smok2.jpg - 'Smok wielki', smok3.jpg - 'Skrzydlaty łaciaty'",
    wszystkie(
        html_atrybut(s_get, "img[src='smok1.jpg']", "alt", "Smok czerwony"),
        html_atrybut(s_get, "img[src='smok2.jpg']", "alt", "Smok wielki"),
        html_atrybut(s_get, "img[src='smok3.jpg']", "alt", "Skrzydlaty łaciaty"),
    ),
)
kryterium(
    "R.2.7",
    "Jedna lista definicji (dl) z trzema definicjami; dt: Smok czerwony, Smok zielony, Smok niebieski",
    wszystkie(
        html_element(s_get, "dl", dokladnie=1),
        html_element(s_get, "dl dt", dokladnie=3),
        html_element(s_get, "dl dd", min_ile=3),
        ([normalizuj_tekst(t.get_text()) for t in s_get.soup.select("dl dt")] == ["smok czerwony", "smok zielony", "smok niebieski"], "terminy dt nie są w kolejności: Smok czerwony, Smok zielony, Smok niebieski"),
    ),
)
kryterium("R.2.8", "Tabela o 3 kolumnach (table, tr, td)", html_tabela(s_post, kolumn=3, wymagaj_td=True))
kryterium(
    "R.2.9",
    "Pierwszy wiersz tabeli zawiera komórki nagłówkowe (th)",
    (s_get.soup.select_one("table tr") is not None and len(s_get.soup.select_one("table tr").find_all("th")) == 3, "pierwszy wiersz tabeli nie zawiera 3 komórek <th>"),
)
kryterium("R.2.10", "Formularz z listą rozwijaną (select, option) i przyciskiem", wszystkie(html_element(s_get, "form select option"), html_przycisk_submit(s_get)))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza (poza stylami ustawianymi skryptem JS)",
    html_arkusz_css(s_get, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium("R.3.3", "Formularz wysyła dane metodą POST do tego samego pliku", html_formularz(s_get, metoda="post", ten_sam_plik=True, plik_strony=S))
kryterium("R.3.4", "Przycisk realizuje funkcję wysłania danych (submit)", html_przycisk_submit(s_get))
kryterium(
    "R.3.5",
    "Kliknięcie na dowolnym bloku w bloku nawigacyjnym wywołuje funkcję skryptu",
    html_zdarzenie(b_nav, selektor="div, section, article", zdarzenie="onclick", plik_js="skrypt.js"),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: text-align center, font-family Georgia", wszystkie(css("styl.css", "*", "text-align", "center"), css("styl.css", "*", "font-family", "Georgia")))
kryterium(
    "R.4.2",
    "Tło: nagłówek i stopka Tomato; blok główny i Blok 1 MistyRose; Blok 2 i 3 #FFAEA5",
    wszystkie(
        css_dla("styl.css", b_header, "background-color", "Tomato"),
        css_dla("styl.css", b_footer, "background-color", "Tomato"),
        css_dla("styl.css", b_main, "background-color", "MistyRose"),
        *(css_dla("styl.css", _bloki_nav[0], "background-color", "MistyRose") for _ in [0] if _bloki_nav),
        *(css_dla("styl.css", b, "background-color", "#FFAEA5") for b in _bloki_nav[1:]),
        (len(_bloki_nav) == 3, "brak trzech bloków w nawigacji"),
    ),
)
kryterium("R.4.3", "Kolor czcionki MistyRose: nagłówek i stopka", wszystkie(css_dla("styl.css", b_header, "color", "MistyRose"), css_dla("styl.css", b_footer, "color", "MistyRose")))
kryterium(
    "R.4.4",
    "Wysokość: bloki 1, 2, 3 170px, blok główny 510px; szerokość: nawigacja 20%, główny 80%, table 60%",
    wszystkie(
        (len(_bloki_nav) == 3, "brak trzech bloków w nawigacji"),
        *(css_dla("styl.css", b, "height", "170px") for b in _bloki_nav),
        css_dla("styl.css", b_main, "height", "510px"),
        css_dla("styl.css", b_nav, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_main, "width", "80%", akceptuj_flex_grid=True),
        css("styl.css", "table", "width", "60%"),
    ),
)
kryterium("R.4.5", "Blok główny: overflow auto", ktorykolwiek(css_dla("styl.css", b_main, "overflow", "auto"), css_dla("styl.css", b_main, "overflow-y", "auto")))
kryterium(
    "R.4.6",
    "Padding 10px: nagłówek i stopka; margin 20px: lista rozwijana i przycisk; tabela: margin auto",
    wszystkie(
        css_dla("styl.css", b_header, "padding", "10px"),
        css_dla("styl.css", b_footer, "padding", "10px"),
        css_dla("styl.css", s_get, "margin", "20px", selektor_html="select"),
        css_dla("styl.css", s_get, "margin", "20px", selektor_html="form button, form input[type=submit]"),
        css("styl.css", "table", "margin", ["auto", "0 auto"]),
    ),
)
kryterium(
    "R.4.7",
    "Bloki 1, 2, 3: font-size 200%; dt: pogrubiona i pochylona",
    wszystkie(
        (len(_bloki_nav) == 3, "brak trzech bloków w nawigacji"),
        *(css_dla("styl.css", b, "font-size", "200%") for b in _bloki_nav),
        css("styl.css", "dt", "font-weight", "bold"),
        css("styl.css", "dt", "font-style", ["italic", "oblique"]),
    ),
)
kryterium(
    "R.4.8",
    "Sekcje 2 i 3 w bloku głównym: display none",
    wszystkie((len(_sekcje) == 3, "brak trzech sekcji w bloku głównym"), *(css_dla("styl.css", b, "display", "none") for b in _sekcje[1:])),
)
kryterium("R.4.9", "Tabela: obramowanie 1px dashed Indigo", css("styl.css", "table", "border", "1px dashed Indigo"))
kryterium("R.4.10", "Po najechaniu na dt (Smok czerwony/zielony/niebieski): font-size 180%", css("styl.css", "dt:hover", "font-size", "180%"))

# R.5 Skrypty PHP i JavaScript
kryterium("R.5.1", "Połączenie z serwerem bazy danych i wybór bazy smoki; ostatnią operacją jest zamknięcie połączenia", php_polaczenie(S, "smoki", wymagaj_zamkniecia=True))
kryterium(
    "R.5.2",
    "Skrypt 1: zapytanie 2 (DISTINCT pochodzenie) lub skrypt 2: zapytanie 1 z krajem z formularza",
    ktorykolwiek(
        kod_php(S, r"SELECT\s+DISTINCT\s+`?pochodzenie`?\s+FROM\s+`?smok`?"),
        kod_php(S, r"SELECT\s+`?nazwa`?\s*,\s*`?dlugosc`?\s*,\s*`?szerokosc`?\s+FROM\s+`?smok`?\s+WHERE\s+`?pochodzenie`?\s*=\s*['\"]?\s*[\$']"),
    ),
)
kryterium(
    "R.5.3",
    "Skrypt 2 wykonywany tylko po wysłaniu formularza; dane z tablicy globalnej",
    wszystkie(kod_php(S, r"\$_(POST|GET|REQUEST)\s*\["), kod_php(S, r"(isset|empty)\s*\(\s*\$_(POST|GET|REQUEST)|\$_SERVER\s*\[\s*['\"]REQUEST_METHOD['\"]\s*\]"), (len(s_get.soup.select("table tr")) == 1, "bez wysłania formularza tabela zawiera wiersze danych")),
)
kryterium("R.5.4", "Skrypt 1 wyświetla w opcjach listy rozwijanej wszystkie zwrócone wiersze (5 krajów)", wszystkie(php_ok(s_get), html_element(s_get, "form select option", dokladnie=5)))
kryterium(
    "R.5.5",
    "Skrypt 2 wyświetla każdy zwrócony wiersz jako wiersz tabeli, komórki zgodnie z nagłówkami (Polska: 23 wiersze)",
    wszystkie(
        php_ok(s_post),
        html_element(s_post, "table tr", dokladnie=24),
        sql_sprawdz(
            "SELECT nazwa, dlugosc, szerokosc FROM smok WHERE pochodzenie = 'Polska'",
            warunek_wierszy=lambda w: (
                sorted((tr.find_all("td")[0].get_text(strip=True), float(tr.find_all("td")[1].get_text(strip=True)), float(tr.find_all("td")[2].get_text(strip=True))) for tr in s_post.soup.select("table tr")[1:])
                == sorted((str(r[0]).strip(), float(r[1]), float(r[2])) for r in w),
                "dane w tabeli nie odpowiadają kolumnom nazwa, dlugosc, szerokosc",
            ),
        ),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt JS: funkcja i modyfikacja stylu bloku metodami obiektu document (getElementById(...).style...)",
    wszystkie(js_funkcja("skrypt.js"), js_zawiera("skrypt.js", r"document\.(getElementById|querySelector)\(", regex=True), js_zawiera("skrypt.js", r"\.style\.\w+\s*=", regex=True)),
)
kryterium(
    "R.5.7",
    "Po kliknięciu bloku lewego jego tło MistyRose, pozostałych bloków lewych #FFAEA5",
    wszystkie(js_zawiera("skrypt.js", r"backgroundColor\s*=\s*['\"]MistyRose['\"]", regex=True), js_zawiera("skrypt.js", r"backgroundColor\s*=\s*['\"]#FFAEA5['\"]", regex=True, bez_wielkosci=True)),
)
kryterium(
    "R.5.8",
    "Po kliknięciu bloku lewego wyświetlona jest w bloku prawym tylko sekcja z nim skojarzona (display none/block)",
    wszystkie(js_zawiera("skrypt.js", r"display\s*=\s*['\"]none['\"]", regex=True), js_zawiera("skrypt.js", r"display\s*=\s*['\"]block['\"]", regex=True)),
)
kryterium(
    "R.5.9",
    "Po kliknięciu bloku 'Baza' strona wraca do stanu początkowego (kolor i sekcja)",
    wszystkie(
        html_zdarzenie(b_nav, selektor="div, section, article", zdarzenie="onclick", plik_js="skrypt.js"),
        js_zawiera("skrypt.js", r"['\"]baza['\"]|['\"]Baza['\"]|Baza", regex=True),
    ),
)
kryterium("R.5.10", "Zastosowana zmienna lub funkcja o znaczącej nazwie", js_funkcja("skrypt.js"))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
