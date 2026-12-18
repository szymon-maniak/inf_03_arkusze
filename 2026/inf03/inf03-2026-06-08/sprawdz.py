import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-06-08", baza="bazagier")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy bazagier udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: tytuł i gatunek gier z lat 2018-2023 z gatunkiem 'Niezależne' (The Invincible, Moonlighter)",
    zapytanie(
        1,
        wierszy=2,
        kolumn=2,
        warunek_wierszy=lambda w: (
            {r[0] for r in w} == {"The Invincible", "Moonlighter"},
            f"tytuły: {[r[0] for r in w]}, oczekiwano The Invincible, Moonlighter",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa producenta i liczba gier (alias liczba_gier), LEFT JOIN, 8 rekordów, Deep Silver = 0",
    zapytanie(
        2,
        wierszy=8,
        kolumn=2,
        nazwy_kolumn={1: "liczba_gier"},
        sql_zawiera=[r"LEFT\s+(OUTER\s+)?JOIN", r"GROUP\s+BY"],
        warunek_wierszy=lambda w: (
            any(r[0] == "Deep Silver" and int(r[1]) == 0 for r in w),
            "brak producenta Deep Silver z liczbą gier 0",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: id_gry, tytuł, producent, wydawca (aliasy), 10 rekordów",
    zapytanie(3, wierszy=10, kolumn=4, nazwy_kolumn={2: "producent", 3: "wydawca"}),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: dodana kolumna ocena (typ liczbowy, NOT NULL, domyślnie 5)",
    wszystkie(
        zapytanie(4, sql_zawiera=r"ALTER\s+TABLE\s+`?gry`?"),
        ktorykolwiek(
            sql_tabela_istnieje("gry", kolumny={"ocena": "int"}),
            sql_tabela_istnieje("gry", kolumny={"ocena": "float"}),
        ),
        sql_sprawdz(
            "SELECT COLUMN_DEFAULT, IS_NULLABLE FROM INFORMATION_SCHEMA.COLUMNS "
            "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'gry' AND COLUMN_NAME = 'ocena'",
            warunek_wierszy=lambda w: (
                len(w) == 1 and str(w[0][0]).strip("'") in ("5", "5.0", "5.00") and w[0][1] == "NO",
                f"kolumna ocena: domyślna/nullable = {w[0] if w else None}, oczekiwano 5 / NO",
            ),
        ),
    ),
)

# Strony
I, O = "index.html", "onas.html"
b_h1 = blok(I, selektor="header", indeks=0)
b_h2 = blok(I, selektor="header", indeks=1)
b_main_i = blok(I, selektor="main")
b_main_o = blok(O, selektor="main")
b_footer_i = blok(I, selektor="footer")
b_footer_o = blok(O, selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Grafika gra10.jpg ma wymiary 1024x576 px", obraz("gra10.jpg", 1024, 576, format="JPG"))
kryterium(
    "R.2.2",
    "index.html lub onas.html: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    ktorykolwiek(
        html5(I, wymagaj_charset=False, wymagaj_head_body=False),
        html5(O, wymagaj_charset=False, wymagaj_head_body=False),
    ),
)
kryterium(
    "R.2.3",
    "W head kodowanie znaków; tytuł 'Najlepsze gry | PoGRAJmy!' (główna) lub 'O nas | PoGRAJmy!' (o nas)",
    ktorykolwiek(
        wszystkie(html5(I, wymagaj_lang=False), html_tytul(I, "Najlepsze gry | PoGRAJmy!")),
        wszystkie(html5(O, wymagaj_lang=False), html_tytul(O, "O nas | PoGRAJmy!")),
    ),
)
kryterium(
    "R.2.4",
    "Semantyczny podział: header + header, main, footer",
    ktorykolwiek(
        wszystkie(html_semantyczne(I, ["header", "main", "footer"]), html_element(I, "header", min_ile=2)),
        wszystkie(html_semantyczne(O, ["header", "main", "footer"]), html_element(O, "header", min_ile=2)),
    ),
)
kryterium("R.2.5", "W pierwszym bloku nagłówkowym h2 'PoGRAJmy!'", html_tekst(b_h1, "h2", "PoGRAJmy!"))
kryterium(
    "R.2.6",
    "W drugim bloku nagłówkowym lista nieuporządkowana z elementami 'Strona główna' i 'O nas'",
    wszystkie(html_element(b_h2, "ul li", min_ile=2), html_tekst(b_h2, "ul li", ["Strona główna", "O nas"])),
)
kryterium(
    "R.2.7",
    "W stopce dwa paragrafy, w tym jeden z numerem zdającego",
    ktorykolwiek(html_element(b_footer_i, "p", dokladnie=2), html_element(b_footer_o, "p", dokladnie=2)),
)
kryterium(
    "R.2.8",
    "W bloku głównym h1 'Oto nasz wybór najciekawszych gier' lub 'Twoje centrum rozrywki'",
    ktorykolwiek(
        html_tekst(b_main_i, "h1", "Oto nasz wybór najciekawszych gier"),
        html_tekst(b_main_o, "h1", "Twoje centrum rozrywki"),
    ),
)
kryterium(
    "R.2.9",
    "Na stronie głównej obraz z alt='Miniatura gry' i title='Tytuł gry'",
    wszystkie(
        html_atrybut(I, "img", "alt", "Miniatura gry", tolerancyjnie=True),
        html_atrybut(I, "img[alt]", "title", "Tytuł gry", tolerancyjnie=True),
    ),
)
kryterium(
    "R.2.10",
    "Na podstronie w bloku głównym trzy <p>, przynajmniej jeden <strong> i jeden <em>",
    wszystkie(
        html_element(b_main_o, "p", dokladnie=3),
        html_element(b_main_o, "strong"),
        html_element(b_main_o, "em"),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl_gier.css, formatowanie jedynie z tego arkusza",
    wszystkie(
        html_arkusz_css(I, "styl_gier.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(O, "styl_gier.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)
kryterium(
    "R.3.3",
    "'Strona główna' lub 'PoGRAJmy!' prowadzi do index.html, 'O nas' do onas.html",
    wszystkie(
        ktorykolwiek(
            html_link(I, href="index.html", tekst="Strona główna"),
            html_link(I, href="index.html", tekst="PoGRAJmy!"),
        ),
        html_link(I, href="onas.html", tekst="O nas"),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family 'Segoe UI', Tahoma", css("styl_gier.css", "*", "font-family", "Segoe UI, Tahoma"))
kryterium(
    "R.4.2",
    "Szerokość: pierwszy nagłówek 40%, drugi 60%, img 20em",
    wszystkie(
        css_dla("styl_gier.css", b_h1, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl_gier.css", b_h2, "width", "60%", akceptuj_flex_grid=True),
        css("styl_gier.css", "img", "width", "20em"),
    ),
)
kryterium(
    "R.4.3",
    "Padding 1em jedynie dla odnośnika w elemencie listy",
    wszystkie(
        css_dla("styl_gier.css", I, "padding", "1em", selektor_html="li a"),
        nie_(css_dla("styl_gier.css", I, "padding", "1em", selektor_html="li"), "padding 1em ustawiony dla elementu listy, nie dla odnośnika"),
    ),
)
kryterium("R.4.4", "Margin obrazu 1em", css("styl_gier.css", "img", "margin", "1em"))
kryterium(
    "R.4.5",
    "Odnośnik: kolor #0077A2, brak podkreślenia",
    wszystkie(
        css_dla("styl_gier.css", I, "color", "#0077A2", selektor_html="a"),
        css_dla("styl_gier.css", I, "text-decoration", ["none", "underline none"], selektor_html="a"),
    ),
)
kryterium(
    "R.4.6",
    "Lista punktowana bez punktora",
    ktorykolwiek(
        css_dla("styl_gier.css", I, "list-style-type", "none", selektor_html="ul"),
        css_dla("styl_gier.css", I, "list-style", "none", selektor_html="ul"),
        css_dla("styl_gier.css", I, "list-style-type", "none", selektor_html="li"),
        css_dla("styl_gier.css", I, "list-style", "none", selektor_html="li"),
    ),
)
kryterium(
    "R.4.7",
    "Element listy wyświetlany liniowo (display inline / inline-block)",
    css_dla("styl_gier.css", I, "display", ["inline", "inline-block"], selektor_html="li"),
)
kryterium("R.4.8", "h1: text-align center", css("styl_gier.css", "h1", "text-align", "center"))
kryterium(
    "R.4.9",
    "Drugi blok nagłówkowy: wyrównanie do prawej",
    ktorykolwiek(
        css_dla("styl_gier.css", b_h2, "text-align", "right"),
        css_dla("styl_gier.css", b_h2, "justify-content", ["flex-end", "end", "right"]),
        css_dla("styl_gier.css", b_h2, "float", "right"),
    ),
)
kryterium(
    "R.4.10",
    "img:hover: outline 3px dashed #E30613",
    css("styl_gier.css", "img:hover", "outline", "3px dashed #E30613"),
)

# R.5 Skrypt JavaScript
kryterium("R.5.1", "Skrypt w pliku skrypty.js istnieje i zawiera instrukcje", wszystkie(js_istnieje("skrypty.js"), html_skrypt(I, "skrypty.js")))
kryterium("R.5.2", "Zastosowana zmienna lub funkcja o znaczącej nazwie", js_funkcja("skrypty.js"))
kryterium(
    "R.5.3",
    "Przy załadowaniu strony wywoływana funkcja licznik",
    wszystkie(
        js_funkcja("skrypty.js", "licznik"),
        ktorykolwiek(
            html_zdarzenie(I, selektor="body", zdarzenie="onload", plik_js="skrypty.js"),
            html_zdarzenie(O, selektor="body", zdarzenie="onload", plik_js="skrypty.js"),
            js_zawiera("skrypty.js", r"licznik\s*\(\s*\)\s*;?\s*$|addEventListener\(\s*['\"]load", regex=True),
        ),
    ),
)
kryterium(
    "R.5.4",
    "W skrypcie modyfikowana jest zawartość paragrafu w stopce",
    wszystkie(
        js_zawiera("skrypty.js", r"(innerHTML|innerText|textContent)\s*(\+?=)", regex=True),
        ktorykolwiek(
            (
                b_footer_i.tag is not None and any(p.get("id") for p in b_footer_i.tag.find_all("p")),
                "paragraf w stopce nie ma id",
            ),
            js_zawiera("skrypty.js", r"querySelector\(\s*['\"]footer", regex=True),
        ),
    ),
)
kryterium(
    "R.5.5",
    "Przy pierwszym uruchomieniu licznik wyświetla 1 (brak zapisanej wartości => start od 0, +1, pamięć localStorage/cookie)",
    wszystkie(
        ktorykolwiek(
            js_zawiera("skrypty.js", r"localStorage\.getItem|sessionStorage\.getItem|document\.cookie", regex=True),
        ),
        js_zawiera("skrypty.js", r"null|undefined|!\s*\w+|isNaN|\|\|\s*0|\?\?\s*0", regex=True),
    ),
)
kryterium(
    "R.5.6",
    "Każde kolejne uruchomienie zwiększa licznik o 1 i zapisuje wartość",
    wszystkie(
        js_zawiera("skrypty.js", r"\+\+|\+=\s*1|\+\s*1", regex=True),
        js_zawiera("skrypty.js", r"localStorage\.setItem|sessionStorage\.setItem|document\.cookie\s*=", regex=True),
    ),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
