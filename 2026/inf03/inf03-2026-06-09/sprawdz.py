import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-06-09", baza="restauracja", uzytkownicy=["administrator"])

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy restauracja udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: imię i nazwisko kelnera, malejąco po nazwisku (3 rekordy: Piotr, Anna, Jan)",
    zapytanie(
        1,
        wierszy=3,
        kolumn=2,
        sql_zawiera=r"ORDER\s+BY\s+`?nazwisko`?\s+DESC",
        warunek_wierszy=lambda w: (
            {r[0] for r in w} == {"Piotr", "Anna", "Jan"}
            and [r[1] for r in w] == sorted((r[1] for r in w), reverse=True),
            f"wiersze: {w}, oczekiwano Piotr, Anna, Jan posortowanych malejąco po nazwisku",
        ),
    ),
)
kryterium("R.1.4", "Zapytanie 2: liczba zamówień dla stolika 3 w sali 1 (wartość 2)", zapytanie(2, wartosc=2))
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwy potraw zamówionych 9 czerwca 2024 (1 rekord: Spaghetti bolognese)",
    zapytanie(3, wierszy=1, kolumn=1, wartosc="Spaghetti bolognese"),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: użytkownik administrator@localhost z hasłem boss123!",
    wszystkie(zapytanie(4, sql_zawiera=[r"boss123!", r"localhost"]), sql_uzytkownik("administrator", host="localhost")),
)
kryterium(
    "R.1.7",
    "Zapytanie 5: kolumna cena w Potrawy typu DECIMAL(6,2) NOT NULL",
    wszystkie(
        zapytanie(5, sql_zawiera=r"ALTER\s+TABLE\s+`?Potrawy`?"),
        sql_sprawdz(
            "SELECT COLUMN_TYPE, IS_NULLABLE FROM INFORMATION_SCHEMA.COLUMNS "
            "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'Potrawy' AND COLUMN_NAME = 'cena'",
            warunek_wierszy=lambda w: (
                len(w) == 1 and w[0][0].lower().replace(" ", "") == "decimal(6,2)" and w[0][1] == "NO",
                f"kolumna cena: {w[0] if w else None}, oczekiwano decimal(6,2) NOT NULL",
            ),
        ),
    ),
)

# Strona index.html
S = "index.html"
b_header = blok(S, selektor="header")
b_hl = blok(S, selektor="header section", indeks=0)
b_hp = blok(S, selektor="header section", indeks=1)
b_main = blok(S, selektor="main")
b_ml = blok(S, selektor="main section", indeks=0)
b_mp = blok(S, selektor="main section", indeks=1)
b_footer = blok(S, selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "index.html: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    wszystkie(plik_istnieje(S), html5(S, wymagaj_charset=False, wymagaj_head_body=False)),
)
kryterium(
    "R.2.2",
    "W head kodowanie znaków i tytuł 'Restauracja Marchewka'",
    wszystkie(html5(S, wymagaj_lang=False), html_tytul(S, "Restauracja Marchewka")),
)
kryterium(
    "R.2.3",
    "Semantyczny podział: header -> section + section, main -> section + section, footer",
    wszystkie(
        html_semantyczne(S, ["header", "main", "section", "footer"]),
        html_element(b_header, "section", dokladnie=2),
        html_element(b_main, "section", dokladnie=2),
    ),
)
kryterium(
    "R.2.4",
    "Lewy nagłówek: h1 'Restauracja Marchewka' i h3 'Twoje wegetariańskie miejsce na mapie miasta'; lewa główna: h4 'Twoje zamówienie'; p w stopce",
    wszystkie(
        html_tekst(b_hl, "h1", "Restauracja Marchewka"),
        html_tekst(b_hl, "h3", "Twoje wegetariańskie miejsce na mapie miasta"),
        html_tekst(b_ml, "h4", "Twoje zamówienie"),
        html_element(b_footer, "p"),
    ),
)
kryterium("R.2.5", "W prawej sekcji nagłówkowej obraz logo.png z alt='logo'", html_atrybut(b_hp, "img[src='logo.png']", "alt", "logo"))
kryterium(
    "R.2.6",
    "W lewej sekcji głównej lista punktowana <ul>, początkowo bez elementów",
    wszystkie(
        html_element(b_ml, "ul", dokladnie=1),
        (b_ml.tag is not None and not b_ml.tag.select("ul li"), "lista <ul> w stanie początkowym zawiera elementy"),
    ),
)
kryterium(
    "R.2.7",
    "W lewej sekcji głównej dwa przyciski 'Wyczyść' i 'Zatwierdź'",
    wszystkie(html_element(b_ml, "button, input[type=button], input[type=submit]", min_ile=2), html_tekst(b_ml, "button", ["Wyczyść", "Zatwierdź"])),
)
kryterium(
    "R.2.8",
    "Prawa sekcja główna: 6 bloków z potrawami, każdy ze zdjęciem (z alt) i akapitem z podpisem",
    wszystkie(
        html_element(b_mp, "img[alt]", dokladnie=6),
        html_element(b_mp, "p", dokladnie=6),
        (
            b_mp.tag is not None
            and len([d for d in b_mp.tag.find_all(["div", "article", "figure", "section"], recursive=False) if d.find("img") and d.find("p")]) == 6,
            "nie ma 6 bloków, z których każdy zawiera obraz i akapit",
        ),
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
    "Dla minimum jednego przycisku zdarzenie wciśnięcia uruchamia funkcję skryptu",
    html_zdarzenie(S, selektor="button", zdarzenie="onclick", plik_js="skrypt.js"),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "*: font-family Verdana, border-radius 5px",
    wszystkie(css("styl.css", "*", "font-family", "Verdana"), css("styl.css", "*", "border-radius", "5px")),
)
kryterium("R.4.2", "body: tło #D1E2C4", css("styl.css", "body", "background-color", "#D1E2C4"))
kryterium(
    "R.4.3",
    "Tło #778A35: sekcje nagłówkowe, bloki z potrawami, stopka, przyciski; lewa sekcja główna #EBEBE8",
    wszystkie(
        css_dla("styl.css", b_hl, "background-color", "#778A35"),
        css_dla("styl.css", b_hp, "background-color", "#778A35"),
        css_dla("styl.css", b_mp, "background-color", "#778A35", selektor_html="div"),
        css_dla("styl.css", b_footer, "background-color", "#778A35"),
        css_dla("styl.css", b_ml, "background-color", "#EBEBE8"),
        css_dla("styl.css", S, "background-color", "#778A35", selektor_html="button"),
    ),
)
kryterium(
    "R.4.4",
    "Rozmiar czcionki: h1 50px, h3 30px; h3 pochylony",
    wszystkie(
        css("styl.css", "h1", "font-size", "50px"),
        css("styl.css", "h3", "font-size", "30px"),
        css("styl.css", "h3", "font-style", ["italic", "oblique"]),
    ),
)
kryterium(
    "R.4.5",
    "Wysokość: obie sekcje nagłówkowe 200px; obraz w bloku z potrawą 150px",
    wszystkie(
        css_dla("styl.css", b_hl, "height", "200px"),
        css_dla("styl.css", b_hp, "height", "200px"),
        css_dla("styl.css", b_mp, "height", "150px", selektor_html="div img"),
    ),
)
kryterium(
    "R.4.6",
    "Szerokość: nagłówek lewa 80%, prawa 20%; sekcje główne lewa 25%, prawa 75%",
    wszystkie(
        css_dla("styl.css", b_hl, "width", "80%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_hp, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_ml, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_mp, "width", "75%", akceptuj_flex_grid=True),
    ),
)
kryterium(
    "R.4.7",
    "text-align: bloki z potrawami center, stopka right",
    wszystkie(
        css_dla("styl.css", b_mp, "text-align", "center", selektor_html="div"),
        css_dla("styl.css", b_footer, "text-align", "right"),
    ),
)
kryterium(
    "R.4.8",
    "Padding: stopka 10px, przyciski 5px, h1 i h3 jedynie lewy 200px; margin: potrawy 20px, obraz w potrawie 15px, stopka margin-top 10px",
    wszystkie(
        css_dla("styl.css", b_footer, "padding", "10px"),
        css_dla("styl.css", S, "padding", "5px", selektor_html="button"),
        css("styl.css", "h1", "padding-left", "200px"),
        css("styl.css", "h3", "padding-left", "200px"),
        css_dla("styl.css", b_mp, "margin", "20px", selektor_html="div"),
        css_dla("styl.css", b_mp, "margin", "15px", selektor_html="div img"),
        css_dla("styl.css", b_footer, "margin-top", "10px"),
    ),
)
kryterium(
    "R.4.9",
    "Bloki z potrawami wyświetlane obok siebie",
    ktorykolwiek(
        css_dla("styl.css", b_mp, "display", ["inline-block", "inline", "inline-flex"], selektor_html="div"),
        css_dla("styl.css", b_mp, "float", "left", selektor_html="div"),
        css_dla("styl.css", b_mp, "display", ["flex", "grid"]),
    ),
)
kryterium(
    "R.4.10",
    "Blok z potrawą po najechaniu: outline 2px solid white",
    css_dla("styl.css", b_mp, "outline", "2px solid white", selektor_html="div", pseudoklasa="hover"),
)

# R.5 Skrypt JavaScript
kryterium("R.5.1", "Skrypt JavaScript istnieje, jest podpięty i zawiera instrukcje", wszystkie(js_istnieje("skrypt.js"), html_skrypt(S, "skrypt.js")))
kryterium("R.5.2", "Zastosowana zmienna lub funkcja o znaczącej nazwie", js_funkcja("skrypt.js"))
kryterium(
    "R.5.3",
    "Kliknięcie bloku z potrawą dodaje <li> z nazwą potrawy do listy (działa dla wszystkich bloków)",
    wszystkie(
        html_zdarzenie(S, selektor="main section div, main section img, main section p", zdarzenie="onclick", plik_js="skrypt.js"),
        js_zawiera("skrypt.js", r"createElement\(\s*['\"]li['\"]\s*\)|<li>", regex=True),
        js_zawiera("skrypt.js", r"appendChild\(|innerHTML\s*\+=|insertAdjacentHTML|append\(", regex=True),
    ),
)
kryterium(
    "R.5.4",
    "Przycisk Wyczyść czyści zawartość listy",
    wszystkie(
        html_zdarzenie(S, selektor="button", zdarzenie="onclick", plik_js="skrypt.js"),
        js_zawiera("skrypt.js", r"innerHTML\s*=\s*['\"]{2}|textContent\s*=\s*['\"]{2}|innerText\s*=\s*['\"]{2}|removeChild|replaceChildren|\.remove\(\)", regex=True),
    ),
)
kryterium(
    "R.5.5",
    "Przycisk Zatwierdź wyświetla alert 'Zamówienie zostało przekazane do realizacji'",
    js_zawiera("skrypt.js", r"alert\(\s*['\"]Zamówienie zostało przekazane do realizacji['\"]\s*\)", regex=True, bez_wielkosci=True),
)
kryterium(
    "R.5.6",
    "Po Zatwierdź zawartość listy jest czyszczona",
    js_zawiera(
        "skrypt.js",
        r"function\s+\w+\s*\([^)]*\)\s*{[^}]*alert\([^)]*\)[^}]*(innerHTML\s*=\s*['\"]{2}|textContent\s*=\s*['\"]{2}|innerText\s*=\s*['\"]{2}|removeChild|replaceChildren|\.remove\(\)|\w+\(\s*\))[^}]*}",
        regex=True,
    ),
)
kryterium(
    "R.5.7",
    "Po wyczyszczeniu możliwe jest ponowne dodanie elementu (lista nie jest usuwana, tylko czyszczona)",
    wszystkie(
        nie_(js_zawiera("skrypt.js", r"getElementById\(\s*['\"]zamowienie['\"]\s*\)\.remove\(\)", regex=True), "usunięto cały element listy"),
        js_zawiera("skrypt.js", r"createElement\(\s*['\"]li['\"]\s*\)|<li>", regex=True),
    ),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
