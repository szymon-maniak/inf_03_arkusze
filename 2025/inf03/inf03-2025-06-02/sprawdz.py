import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2025-06-02", baza="notatki")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy notatki udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium("R.1.3", "Zapytanie 1: najmniejszy priorytet notatki dla osoby o id 3 (wartość 2)", zapytanie(1, wierszy=1, kolumn=1, wartosc=2))
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa i priorytet notatek zawierających 'na' (Gimnastyka 1; Projekt na geografię 2; Wyjazd na wakacje 5; Weterynarz Brutus 5)",
    zapytanie(
        2,
        wierszy=4,
        kolumn=2,
        wszystkie_wiersze=[("Gimnastyka", 1), ("Projekt na geografię", 2), ("Wyjazd na wakacje", 5), ("Weterynarz Brutus", 5)],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: imię osoby i nazwa notatki o priorytecie 5 (5 rekordów: Krzysiek, Ewelina)",
    zapytanie(
        3,
        wierszy=5,
        kolumn=2,
        wszystkie_wiersze=[
            ("Krzysiek", "Wyprowadzić psa"), ("Krzysiek", "Spacer z kumplem"),
            ("Ewelina", "Wyjazd na wakacje"), ("Ewelina", "Weterynarz Brutus"), ("Ewelina", "Lekarz"),
        ],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: imię i liczba notatek (Ewelina 5; Grześ 1; Krzysiek 4; Paula 3)",
    zapytanie(
        4,
        wierszy=4,
        kolumn=2,
        wszystkie_wiersze=[("Ewelina", 5), ("Grześ", 1), ("Krzysiek", 4), ("Paula", 3)],
        kolejnosc=False,
        sql_zawiera=r"GROUP\s+BY",
    ),
)

# Strona notatki.html
S = "notatki.html"
b_aside = blok(S, selektor="aside")
b_header = blok(S, selektor="header")
b_nav = blok(S, selektor="nav")
b_main = blok(S, selektor="main")
b_footer = blok(S, selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Plik obraz.jpg: wysokość 610 px, szerokość 458 px (±5 px)", obraz("obraz.jpg", 458, 610, tolerancja=5))
kryterium("R.2.2", "notatki.html: <!DOCTYPE HTML>, lang='pl', kodowanie znaków w head", wszystkie(plik_istnieje(S), html5(S)))
kryterium("R.2.3", "Tytuł strony 'Planer zadań'", html_tytul(S, "Planer zadań"))
kryterium("R.2.4", "Semantyczny podział: aside, header, nav, main, footer", html_semantyczne(S, ["aside", "header", "nav", "main", "footer"]))
kryterium(
    "R.2.5",
    "h2 'Moje zadania' w nagłówku; h3 'Notatki: ' z numerem zdającego w stopce",
    wszystkie(html_tekst(b_header, "h2", "Moje zadania"), html_tekst(b_footer, "h3", "Notatki:")),
)
kryterium("R.2.6", "W bloku bocznym obraz obraz.jpg z alt='notatki'", html_atrybut(b_aside, "img[src='obraz.jpg']", "alt", "notatki"))
kryterium(
    "R.2.7",
    "W bloku nawigacyjnym pole edycyjne i przycisk 'Dodaj'",
    wszystkie(html_element(b_nav, "input[type=text], input:not([type])"), html_tekst(b_nav, "button", "Dodaj")),
)
kryterium("R.2.8", "W bloku głównym jedna lista punktowana z sześcioma elementami", wszystkie(html_element(b_main, "ul", dokladnie=1), html_element(b_main, "ul li", dokladnie=6)))
kryterium(
    "R.2.9",
    "Wewnątrz każdego elementu <li> przycisk 'Wykonane'",
    (
        b_main.tag is not None
        and len(b_main.tag.select("ul li")) > 0
        and all(
            normalizuj_tekst("Wykonane") in [normalizuj_tekst(b.get_text()) for b in li.find_all("button")]
            for li in b_main.tag.select("ul li")
        ),
        "nie każdy element listy zawiera przycisk 'Wykonane'",
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(S, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium("R.3.3", "Pole edycyjne: placeholder 'Dodaj zadanie…'", html_atrybut(b_nav, "input", "placeholder", "Dodaj zadanie", zawiera=True, tolerancyjnie=True))
kryterium("R.3.4", "Po wciśnięciu przycisku 'Dodaj' wywoływana jest funkcja skryptu", html_zdarzenie(b_nav, selektor="button", zdarzenie="onclick", plik_js="skrypt.js"))
kryterium("R.3.5", "Po wciśnięciu przynajmniej jednego przycisku 'Wykonane' wywoływana jest funkcja skryptu", html_zdarzenie(b_main, selektor="li button", zdarzenie="onclick", plik_js="skrypt.js"))

# R.4 Styl CSS witryny internetowej
_bloki_fioletowe = [b_header, b_footer, b_nav]
kryterium("R.4.1", "*: font-family Verdana", css("styl.css", "*", "font-family", "Verdana"))
kryterium(
    "R.4.2",
    "Tło MediumPurple: nagłówek, stopka, nawigacja, przyciski w liście (nie przez id); Thistle: blok główny",
    wszystkie(
        *(css_dla("styl.css", b, "background-color", "MediumPurple") for b in _bloki_fioletowe),
        css_dla("styl.css", b_main, "background-color", "Thistle"),
        css_dla("styl.css", b_main, "background-color", "MediumPurple", selektor_html="li button", zakaz_id=True),
    ),
)
kryterium(
    "R.4.3",
    "Biały kolor czcionki: nagłówek, stopka, nawigacja i przyciski",
    wszystkie(*(css_dla("styl.css", b, "color", "white") for b in _bloki_fioletowe), css_dla("styl.css", b_main, "color", "white", selektor_html="li button")),
)
kryterium(
    "R.4.4",
    "Wysokość: blok boczny i obraz 610px; nagłówek, stopka, nawigacja 50px; główny 450px; przyciski 30px",
    wszystkie(
        css_dla("styl.css", b_aside, "height", "610px"),
        css_dla("styl.css", b_aside, "height", "610px", selektor_html="img"),
        *(css_dla("styl.css", b, "height", "50px") for b in _bloki_fioletowe),
        css_dla("styl.css", b_main, "height", "450px"),
        css_dla("styl.css", b_main, "height", "30px", selektor_html="li button"),
    ),
)
kryterium(
    "R.4.5",
    "Szerokość: boczny 20%, obraz 100%, pozostałe bloki 80%, lista punktowana 70%",
    wszystkie(
        css_dla("styl.css", b_aside, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_aside, "width", "100%", selektor_html="img"),
        *(css_dla("styl.css", b, "width", "80%", akceptuj_flex_grid=True) for b in _bloki_fioletowe),
        css_dla("styl.css", b_main, "width", "80%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_main, "width", "70%", selektor_html="ul"),
    ),
)
kryterium("R.4.6", "text-align center: nagłówek, stopka, nawigacja", wszystkie(*(css_dla("styl.css", b, "text-align", "center") for b in _bloki_fioletowe)))
kryterium(
    "R.4.7",
    "Padding: element listy 10px, nawigacja jedynie górny 10px; margin listy: górny i dolny 40px, lewy i prawy auto",
    wszystkie(
        css_dla("styl.css", b_main, "padding", "10px", selektor_html="li"),
        css_dla("styl.css", b_nav, "padding-top", "10px"),
        css_dla("styl.css", b_main, "margin", ["40px auto", "40px auto 40px auto"], selektor_html="ul"),
    ),
)
kryterium(
    "R.4.8",
    "text-shadow 4px 4px DimGray: nagłówek, stopka, nawigacja; blok główny: overflow auto",
    wszystkie(
        *(css_dla("styl.css", b, "text-shadow", "4px 4px DimGray") for b in _bloki_fioletowe),
        ktorykolwiek(css_dla("styl.css", b_main, "overflow", "auto"), css_dla("styl.css", b_main, "overflow-y", "auto")),
    ),
)
kryterium(
    "R.4.9",
    "Lista: font-size 25px, obramowanie 2px solid MediumPurple, brak punktora; przyciski: brak obramowania",
    wszystkie(
        css_dla("styl.css", b_main, "font-size", "25px", selektor_html="ul"),
        css_dla("styl.css", b_main, "border", "2px solid MediumPurple", selektor_html="ul"),
        ktorykolwiek(
            css_dla("styl.css", b_main, "list-style-type", "none", selektor_html="ul"),
            css_dla("styl.css", b_main, "list-style", "none", selektor_html="ul"),
        ),
        ktorykolwiek(
            css_dla("styl.css", b_main, "border", ["none", "0"], selektor_html="li button"),
            css_dla("styl.css", b_main, "border-style", "none", selektor_html="li button"),
            css_dla("styl.css", b_main, "border-width", "0", selektor_html="li button"),
        ),
    ),
)
kryterium(
    "R.4.10",
    "Element listy po najechaniu: tło Lavender; tylko parzyste elementy listy: tło #DDCADD",
    wszystkie(
        css_dla("styl.css", b_main, "background-color", "Lavender", selektor_html="li", pseudoklasa="hover"),
        ktorykolwiek(
            css("styl.css", "li:nth-child(even)", "background-color", "#DDCADD"),
            css("styl.css", "li:nth-of-type(even)", "background-color", "#DDCADD"),
            css("styl.css", "li:nth-child(2n)", "background-color", "#DDCADD"),
            css("styl.css", "ul li:nth-child(even)", "background-color", "#DDCADD"),
        ),
    ),
)

# R.5 Skrypt JavaScript
kryterium("R.5.1", "Skrypt JavaScript istnieje, jest podpięty i zawiera instrukcje", wszystkie(js_istnieje("skrypt.js"), html_skrypt(S, "skrypt.js")))
kryterium(
    "R.5.2",
    "Po wybraniu przycisku 'Dodaj' tekst z pola edycyjnego jest wyświetlany jako ostatni element listy",
    wszystkie(
        js_zawiera("skrypt.js", r"\.value\b", regex=True),
        js_zawiera("skrypt.js", r"createElement\(\s*['\"]li['\"]\s*\)|<li", regex=True),
        js_zawiera("skrypt.js", r"\.(appendChild|append)\(|innerHTML\s*\+=|insertAdjacentHTML", regex=True),
    ),
)
kryterium(
    "R.5.3",
    "Funkcja dodająca wyświetla w ostatnim elemencie listy przycisk",
    ktorykolwiek(
        js_zawiera("skrypt.js", r"createElement\(\s*['\"]button['\"]\s*\)", regex=True),
        js_zawiera("skrypt.js", r"<button", regex=True),
    ),
)
kryterium(
    "R.5.4",
    "Utworzony przycisk 'Wykonane' formatowany tak samo jak pozostałe przyciski listy (przycisk w <li>)",
    wszystkie(
        js_zawiera("skrypt.js", r"Wykonane", bez_wielkosci=True),
        ktorykolwiek(
            js_zawiera("skrypt.js", r"createElement\(\s*['\"]li['\"]\s*\)[\s\S]*appendChild\(\s*\w+\s*\)", regex=True),
            js_zawiera("skrypt.js", r"<li>[^;]*<button", regex=True),
        ),
    ),
)
kryterium(
    "R.5.5",
    "Po wybraniu przycisku w liście tylko skojarzony z nim tekst jest przekreślany (line-through)",
    wszystkie(
        js_zawiera("skrypt.js", r"line-through|lineThrough", regex=True),
        ktorykolwiek(
            js_zawiera("skrypt.js", r"parentElement|parentNode|closest\(|this", regex=True),
            js_zawiera("skrypt.js", r"getElementById\(|querySelector", regex=True),
        ),
    ),
)
kryterium(
    "R.5.6",
    "Dla nowego elementu listy kliknięcie jego przycisku też przekreśla element",
    ktorykolwiek(
        js_zawiera("skrypt.js", r"\.onclick\s*=|addEventListener\(\s*['\"]click|setAttribute\(\s*['\"]onclick|onclick\s*=", regex=True),
    ),
)
kryterium("R.5.7", "Zastosowana zmienna lub funkcja o znaczącej nazwie", js_funkcja("skrypt.js"))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
