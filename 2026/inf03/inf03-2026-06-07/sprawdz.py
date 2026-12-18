import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-06-07", baza="grytowarzyskie")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy gryTowarzyskie udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa i potrzebne dla gier dla więcej niż 4 graczy (2 rekordy: Państwa - miasta, Kalambury)",
    zapytanie(
        1,
        wierszy=2,
        kolumn=2,
        warunek_wierszy=lambda w: (
            {r[0] for r in w} == {"Państwa - miasta", "Kalambury"},
            f"nazwy: {[r[0] for r in w]}, oczekiwano Państwa - miasta, Kalambury",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: średni czas gier dla 2 graczy, alias 'średnia w minutach', wartość 12.75 (dowolne zaokrąglenie)",
    zapytanie(
        2,
        wierszy=1,
        kolumn=1,
        nazwy_kolumn=["średnia w minutach"],
        warunek_wierszy=lambda w: (abs(float(w[0][0]) - 12.75) <= 0.75, f"wartość {w[0][0]}, oczekiwano 12.75"),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwy gier o najdłuższym czasie rozgrywki (kwerenda zagnieżdżona; 2 rekordy)",
    zapytanie(
        3,
        wierszy=2,
        kolumn=1,
        sql_zawiera=r"\(\s*SELECT\s+MAX",
        warunek_wierszy=lambda w: (
            {r[0] for r in w} == {"Państwa - miasta", "Kalambury"},
            f"nazwy: {[r[0] for r in w]}",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: gry karciane dla mniej niż 4 graczy (Piotruś Pan, Pasjans, Tysiąc)",
    zapytanie(
        4,
        wierszy=3,
        kolumn=1,
        sql_zawiera=r"LIKE\s+['\"]%?karty%['\"]",
        warunek_wierszy=lambda w: (
            {r[0] for r in w} == {"Piotruś Pan", "Pasjans", "Tysiąc"},
            f"nazwy: {[r[0] for r in w]}",
        ),
    ),
)

# Strona gra.html
S = "gra.html"
b_header = blok(S, selektor="header")
b_main = blok(S, selektor="main")
b_lewa = blok(S, selektor="main section", indeks=0)
b_srodek = blok(S, selektor="main section", indeks=1)
b_prawa = blok(S, selektor="main section", indeks=2)
b_footer = blok(S, selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "gra.html: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    wszystkie(plik_istnieje(S), html5(S, wymagaj_charset=False, wymagaj_head_body=False)),
)
kryterium("R.2.2", "W head kodowanie znaków i tytuł 'Gra'", wszystkie(html5(S, wymagaj_lang=False), html_tytul(S, "Gra")))
kryterium(
    "R.2.3",
    "Semantyczny podział: header, main -> 3 sekcje, footer",
    wszystkie(html_semantyczne(S, ["header", "main", "section", "footer"]), html_element(b_main, "section", dokladnie=3)),
)
kryterium(
    "R.2.4",
    "h1 'Zagraj w kółko i krzyżyk', h2 'Gra kółko' (lewa), h2 'Gra krzyżyk' (prawa), p w stopce",
    wszystkie(
        html_tekst(b_header, "h1", "Zagraj w kółko i krzyżyk"),
        html_tekst(b_lewa, "h2", "Gra kółko"),
        html_tekst(b_prawa, "h2", "Gra krzyżyk"),
        html_element(b_footer, "p"),
    ),
)
kryterium(
    "R.2.5",
    "W sekcji środkowej tabela 3x3 (table, tr, td)",
    wszystkie(html_tabela(b_srodek, wierszy=3, kolumn=3, wymagaj_td=True), html_element(b_srodek, "td", dokladnie=9)),
)
kryterium("R.2.6", "Na stronie przynajmniej jeden obraz nic.png", html_element(S, "img[src='nic.png']"))
kryterium(
    "R.2.7",
    "Wszystkie komórki tabeli wypełnione obrazami",
    (
        b_srodek.tag is not None
        and len(b_srodek.tag.select("td")) > 0
        and all(td.find("img") is not None for td in b_srodek.tag.select("td")),
        "nie wszystkie komórki tabeli zawierają obraz",
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(S, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "Odnośnik 'Zagraj w statki' prowadzi do https://pl.battleship-game.org/ w nowym oknie (target=_blank)",
    wszystkie(
        html_link(S, href="https://pl.battleship-game.org/", tekst="Zagraj w statki"),
        html_atrybut(S, "a[href*='battleship-game']", "target", "_blank"),
    ),
)
kryterium(
    "R.3.4",
    "Dla obrazu lub komórki tabeli zdarzenie kliknięcia uruchamia funkcję skryptu",
    html_zdarzenie(S, selektor="img, td", zdarzenie="onclick", plik_js="skrypt.js"),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family 'Lucida Console', monospace", css("styl.css", "*", "font-family", "Lucida Console, monospace"))
kryterium(
    "R.4.2",
    "Tło: body HoneyDew, sekcja lewa i prawa PaleGreen",
    wszystkie(
        css("styl.css", "body", "background-color", "HoneyDew"),
        css_dla("styl.css", b_lewa, "background-color", "PaleGreen"),
        css_dla("styl.css", b_prawa, "background-color", "PaleGreen"),
    ),
)
kryterium(
    "R.4.3",
    "Szerokość: sekcje lewa i prawa 20%, środkowa 60%, img 80%, table 90%",
    wszystkie(
        css_dla("styl.css", b_lewa, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawa, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_srodek, "width", "60%", akceptuj_flex_grid=True),
        css("styl.css", "img", "width", "80%"),
        css("styl.css", "table", "width", "90%"),
    ),
)
kryterium(
    "R.4.4",
    "Sekcje lewa i prawa: border-radius 40px; środkowa: box-shadow 0 0 10px DarkGreen",
    wszystkie(
        css_dla("styl.css", b_lewa, "border-radius", "40px"),
        css_dla("styl.css", b_prawa, "border-radius", "40px"),
        css_dla("styl.css", b_srodek, "box-shadow", "0 0 10px DarkGreen"),
    ),
)
kryterium("R.4.5", "body: text-align center", css("styl.css", "body", "text-align", "center"))
kryterium(
    "R.4.6",
    "Padding: nagłówek i stopka 20px; sekcje lewa i prawa górny i dolny 80px, boczne 0",
    wszystkie(
        css_dla("styl.css", b_header, "padding", "20px"),
        css_dla("styl.css", b_footer, "padding", "20px"),
        css_dla("styl.css", b_lewa, "padding", ["80px 0", "80px 0 80px 0", "80px 0px"]),
        css_dla("styl.css", b_prawa, "padding", ["80px 0", "80px 0 80px 0", "80px 0px"]),
    ),
)
kryterium(
    "R.4.7",
    "Margin 10px: obraz i tabela; img: cursor pointer",
    wszystkie(
        css("styl.css", "img", "margin", "10px"),
        css("styl.css", "table", "margin", "10px"),
        css("styl.css", "img", "cursor", "pointer"),
    ),
)
kryterium(
    "R.4.8",
    "Sekcja prawa niewidoczna (visibility: hidden lub opacity: 0, nie display: none)",
    ktorykolwiek(
        css_dla("styl.css", b_prawa, "visibility", "hidden"),
        css_dla("styl.css", b_prawa, "opacity", "0"),
    ),
)
kryterium(
    "R.4.9",
    "td: obramowanie 3px solid SeaGreen; table: border-collapse collapse",
    wszystkie(
        css("styl.css", "td", "border", "3px solid SeaGreen"),
        css("styl.css", "table", "border-collapse", "collapse"),
    ),
)
kryterium(
    "R.4.10",
    "Kliknięta komórka: tło SeaGreen (:active lub JavaScript)",
    ktorykolwiek(
        css("styl.css", "td:active", "background-color", "SeaGreen"),
        js_zawiera("skrypt.js", r"background(Color)?\s*=\s*['\"]SeaGreen['\"]", regex=True, bez_wielkosci=True),
    ),
)

# R.5 Skrypt JavaScript
kryterium("R.5.1", "Skrypt JavaScript istnieje, jest podpięty i zawiera instrukcje", wszystkie(js_istnieje("skrypt.js"), html_skrypt(S, "skrypt.js")))
kryterium("R.5.2", "Zastosowana zmienna lub funkcja o znaczącej nazwie", js_funkcja("skrypt.js"))
kryterium(
    "R.5.3",
    "Gra rozpoczyna się od kółka (wartość początkowa zmiennej)",
    js_zawiera("skrypt.js", r"^\s*(var|let)\s+\w+\s*=\s*['\"\d\w]+\s*;", regex=True),
)
kryterium(
    "R.5.4",
    "Uczestnicy grają naprzemiennie (warunek sprawdzający gracza i zmiana wartości na przeciwną)",
    wszystkie(
        js_zawiera("skrypt.js", r"if\s*\(", regex=True),
        js_zawiera("skrypt.js", r"\b(\w+)\s*=\s*['\"\d\w!]+[^;]*;[^}]*}\s*else\s*{[^}]*\b\1\s*=|\b(\w+)\s*=\s*!\s*\2|\b(\w+)\s*=\s*\(?\s*1\s*-\s*\3|\b(\w+)\s*=\s*\4\s*==", regex=True),
    ),
)
kryterium(
    "R.5.5",
    "Ruch kółka: widoczny blok lewy, ukryty prawy; ruch krzyżyka: widoczny prawy, ukryty lewy",
    wszystkie(
        js_zawiera("skrypt.js", r"style\.(visibility|display|opacity)\s*=", regex=True),
        js_zawiera("skrypt.js", r"(visible|block|flex|1)", regex=True),
        js_zawiera("skrypt.js", r"(hidden|none|0)", regex=True),
        js_zawiera("skrypt.js", r"getElementById\(\s*['\"](\w+)['\"]\s*\)[^;]*style[^;]*;[^}]*getElementById\(\s*['\"](?!\1)\w+['\"]\s*\)[^;]*style", regex=True),
    ),
)
kryterium(
    "R.5.6",
    "Po kliknięciu pola kółko wyświetla o.png, krzyżyk - x.png",
    wszystkie(js_zawiera("skrypt.js", "o.png"), js_zawiera("skrypt.js", "x.png"), js_zawiera("skrypt.js", r"\.src\s*=|setAttribute\(\s*['\"]src", regex=True)),
)
kryterium(
    "R.5.7",
    "Zajęte pole (obraz kółka lub krzyżyka) nie zmienia się po ponownym kliknięciu",
    js_zawiera("skrypt.js", r"if\s*\([^)]*nic\.png[^)]*\)|if\s*\([^)]*(o\.png|x\.png)[^)]*\)\s*(return|{\s*return)|!=\s*['\"]nic\.png['\"]|!==\s*['\"]nic\.png['\"]", regex=True),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
