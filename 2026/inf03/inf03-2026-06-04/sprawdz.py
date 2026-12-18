import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-06-04", baza="wyprawy")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy wyprawy udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: imiona i nazwiska osób z wyżywieniem 3 (Anna, Jan, Judyta, Jolanta)",
    zapytanie(
        1,
        wierszy=4,
        kolumn=2,
        warunek_wierszy=lambda w: (
            {r[0] for r in w} == {"Anna", "Jan", "Judyta", "Jolanta"},
            f"imiona: {[r[0] for r in w]}, oczekiwano Anna, Jan, Judyta, Jolanta",
        ),
    ),
)
kryterium("R.1.4", "Zapytanie 2: liczba rezerwacji wycieczki 2 z wylotem z Warszawy (wartość 2)", zapytanie(2, wartosc=2))
kryterium("R.1.5", "Zapytanie 3: miejsce, imię, nazwisko (relacja), 10 rekordów", zapytanie(3, wierszy=10, kolumn=3))
kryterium(
    "R.1.6",
    "Zapytanie 4: miejsce i suma osób: Barcelona 5, Londyn 4, Rzym 10",
    zapytanie(
        4,
        wierszy=3,
        kolumn=2,
        wszystkie_wiersze=[("Barcelona", 5), ("Londyn", 4), ("Rzym", 10)],
        kolejnosc=False,
        sql_zawiera=r"GROUP\s+BY",
    ),
)

# Strona rezerwacja (PHP lub HTML)
REZ = "rezerwacja.php" if plik_istnieje("rezerwacja.php")[0] else "rezerwacja.html"
b_header = blok(REZ, selektor="header")
b_main = blok(REZ, selektor="main")
b_nav = blok(REZ, selektor="main nav")
b_sek1 = blok(REZ, selektor="main section", indeks=0)
b_sek2 = blok(REZ, selektor="main section", indeks=1)
b_aside = blok(REZ, selektor="main aside")
b_footer = blok(REZ, selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Grafika osoba.png ma wymiary 100x100 px i tło przezroczyste", obraz("osoba.png", 100, 100, przezroczyste=True))
kryterium(
    "R.2.2",
    "W pliku rezerwacja deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    wszystkie(plik_istnieje(REZ), html5(REZ, wymagaj_charset=False, wymagaj_head_body=False)),
)
kryterium(
    "R.2.3",
    "W head kodowanie znaków i tytuł 'Biuro turystyczne'",
    wszystkie(html5(REZ, wymagaj_lang=False), html_tytul(REZ, "Biuro turystyczne")),
)
kryterium(
    "R.2.4",
    "Semantyczny podział: header, main -> nav + section + section + aside, footer",
    wszystkie(
        html_semantyczne(REZ, ["header", "main", "nav", "section", "aside", "footer"]),
        html_element(b_main, "nav"),
        html_element(b_main, "section", dokladnie=2),
        html_element(b_main, "aside"),
    ),
)
kryterium(
    "R.2.5",
    "h1 'Rezerwacja wycieczek', h2 'Dane Klienta' i 'Dane rezerwacji', h4 'Barcelona', p w stopce",
    wszystkie(
        html_tekst(b_header, "h1", "Rezerwacja wycieczek"),
        html_tekst(b_sek1, "h2", "Dane Klienta"),
        html_tekst(b_sek2, "h2", "Dane rezerwacji"),
        html_tekst(b_sek2, "h4", "Barcelona"),
        html_element(b_footer, "p"),
    ),
)
kryterium(
    "R.2.6",
    "W bloku nawigacyjnym dwa przyciski 'Uczestnik' i 'Rezerwacja'",
    wszystkie(
        html_element(b_nav, "button, input[type=button], input[type=submit]", min_ile=2),
        html_tekst(b_nav, "button", ["Uczestnik", "Rezerwacja"]),
    ),
)
kryterium(
    "R.2.7",
    "Obrazy: osoba.png (alt 'Klient') w sekcji 1, 1.jpg (alt 'Wycieczka') w sekcji 2, 9 obrazów w bloku bocznym",
    wszystkie(
        html_atrybut(b_sek1, "img[src='osoba.png']", "alt", "Klient"),
        html_atrybut(b_sek2, "img[src='1.jpg']", "alt", "Wycieczka"),
        html_element(b_aside, "img", dokladnie=9),
    ),
)
kryterium(
    "R.2.8",
    "Sekcja 1: dwa pola edycyjne; sekcja 2: pole edycyjne, lista rozwijana, 3 pola opcji, przycisk; etykiety powiązane z polami",
    wszystkie(
        html_element(b_sek1, "input[type=text], input:not([type])", dokladnie=2),
        html_element(b_sek2, "input[type=number]", dokladnie=1),
        html_element(b_sek2, "select", dokladnie=1),
        html_element(b_sek2, "input[type=radio]", dokladnie=3),
        html_element(b_sek2, "button, input[type=button], input[type=submit]"),
        (
            b_sek1.tag is not None
            and b_sek2.tag is not None
            and any(
                (l.get("for") and l.find_parent("main").find(id=l["for"]) is not None) or l.find(["input", "select"])
                for l in b_sek1.tag.select("label") + b_sek2.tag.select("label")
            ),
            "żadna etykieta nie jest powiązana z polem (for + id lub zagnieżdżenie)",
        ),
    ),
)
kryterium(
    "R.2.9",
    "Dwa znaczniki <span> ze znakami « i »",
    wszystkie(html_tekst(REZ, "span", ["«", "»"]), html_element(REZ, "span", min_ile=2)),
)
kryterium("R.2.10", "Numer zdającego w znaczniku <em>", html_element(b_footer, "em"))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(REZ, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "Dla przynajmniej jednego przycisku zdarzenie kliknięcia uruchamia funkcję skryptu",
    html_zdarzenie(REZ, selektor="button", zdarzenie="onclick", plik_js="skrypt.js"),
)
kryterium("R.3.4", "Odnośnik 'Do strony głównej' prowadzi do wycieczki.html", html_link(REZ, href="wycieczki.html", tekst="Do strony głównej"))
kryterium(
    "R.3.5",
    "Pola z drugiego bloku sekcji są nieaktywne (stan początkowy)",
    ktorykolwiek(
        wszystkie(
            html_atrybut(b_sek2, "input[type=number]", "disabled"),
            html_atrybut(b_sek2, "select", "disabled"),
            html_atrybut(b_sek2, "input[type=radio]", "disabled"),
        ),
        wszystkie(
            js_zawiera("skrypt.js", r"\.disabled\s*=\s*true", regex=True),
            html_zdarzenie(REZ, selektor="body", zdarzenie="onload", plik_js="skrypt.js"),
        ),
    ),
)
kryterium(
    "R.3.6",
    "Pole liczby osób: number, 1-4, wartość 2; pola opcji zgrupowane (wspólne name), pierwsze zaznaczone",
    wszystkie(
        html_atrybut(b_sek2, "input[type=number]", "min", "1"),
        html_atrybut(b_sek2, "input[type=number]", "max", "4"),
        ktorykolwiek(
            html_atrybut(b_sek2, "input[type=number]", "value", "2"),
            html_atrybut(b_sek2, "input[type=number]", "placeholder", "2"),
        ),
        (
            b_sek2.tag is not None
            and len({r.get("name") for r in b_sek2.tag.select("input[type=radio]")}) == 1
            and None not in {r.get("name") for r in b_sek2.tag.select("input[type=radio]")}
            and b_sek2.tag.select("input[type=radio]")[0].has_attr("checked"),
            "pola opcji nie mają wspólnego name lub pierwsze nie jest zaznaczone",
        ),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family 'Bookman Old Style'", css("styl.css", "*", "font-family", "Bookman Old Style"))
kryterium(
    "R.4.2",
    "Tło: body AliceBlue; nagłówek, stopka, przyciski SkyBlue",
    wszystkie(
        css("styl.css", "body", "background-color", "AliceBlue"),
        css_dla("styl.css", b_header, "background-color", "SkyBlue"),
        css_dla("styl.css", b_footer, "background-color", "SkyBlue"),
        css_dla("styl.css", REZ, "background-color", "SkyBlue", selektor_html="button"),
    ),
)
kryterium(
    "R.4.3",
    "Szerokość: nav 90%, sekcje 45%, aside 10%, obraz w aside 100%, przyciski 45%",
    wszystkie(
        css_dla("styl.css", b_nav, "width", "90%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_sek1, "width", "45%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_sek2, "width", "45%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_aside, "width", "10%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_aside, "width", "100%", selektor_html="img"),
        css_dla("styl.css", REZ, "width", "45%", selektor_html="button"),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość: sekcje 640px, aside 700px",
    wszystkie(
        css_dla("styl.css", b_sek1, "height", "640px"),
        css_dla("styl.css", b_sek2, "height", "640px"),
        css_dla("styl.css", b_aside, "height", "700px"),
    ),
)
kryterium(
    "R.4.5",
    "text-align center: nagłówek, nav, stopka",
    wszystkie(
        css_dla("styl.css", b_header, "text-align", "center"),
        css_dla("styl.css", b_nav, "text-align", "center"),
        css_dla("styl.css", b_footer, "text-align", "center"),
    ),
)
kryterium(
    "R.4.6",
    "Padding: nagłówek i stopka 1px; przyciski górny/dolny 15px, pozostałe 40px",
    wszystkie(
        css_dla("styl.css", b_header, "padding", "1px"),
        css_dla("styl.css", b_footer, "padding", "1px"),
        css_dla("styl.css", REZ, "padding", ["15px 40px", "15px 40px 15px 40px"], selektor_html="button"),
    ),
)
kryterium(
    "R.4.7",
    "Margin: kontrolki 3px; przyciski górny/dolny 3px, pozostałe 2%",
    wszystkie(
        css_dla("styl.css", REZ, "margin", "3px", selektor_html="input[type=text]"),
        css_dla("styl.css", REZ, "margin", "3px", selektor_html="input[type=number]"),
        css_dla("styl.css", REZ, "margin", "3px", selektor_html="select"),
        css_dla("styl.css", REZ, "margin", "3px", selektor_html="input[type=radio]"),
        css_dla("styl.css", REZ, "margin", ["3px 2%", "3px 2% 3px 2%"], selektor_html="button"),
    ),
)
kryterium(
    "R.4.8",
    "border-radius 15px: nagłówek, stopka, przyciski",
    wszystkie(
        css_dla("styl.css", b_header, "border-radius", "15px"),
        css_dla("styl.css", b_footer, "border-radius", "15px"),
        css_dla("styl.css", REZ, "border-radius", "15px", selektor_html="button"),
    ),
)
kryterium(
    "R.4.9",
    "span: font-size 200%, cursor pointer",
    wszystkie(css("styl.css", "span", "font-size", "200%"), css("styl.css", "span", "cursor", "pointer")),
)
kryterium(
    "R.4.10",
    "Blok boczny: overflow hidden",
    ktorykolwiek(
        css_dla("styl.css", b_aside, "overflow", "hidden"),
        css_dla("styl.css", b_aside, "overflow-y", "hidden"),
    ),
)

# R.5 Skrypt JavaScript
kryterium("R.5.1", "Skrypt JavaScript istnieje i zawiera instrukcje", wszystkie(js_istnieje("skrypt.js"), html_skrypt(REZ, "skrypt.js")))
kryterium("R.5.2", "Zastosowana zmienna lub funkcja o znaczącej nazwie", js_funkcja("skrypt.js"))
kryterium(
    "R.5.3",
    "Odwołania do elementów DOM (getElementById / querySelector) zapisane zgodnie ze składnią",
    js_zawiera("skrypt.js", r"document\.(getElementById|querySelector(All)?|getElementsBy\w+)\s*\(", regex=True),
)
kryterium(
    "R.5.4",
    "Kliknięcie przycisku ustawia jego tło na DodgerBlue, drugiego na SkyBlue; stan początkowy DodgerBlue",
    wszystkie(
        js_zawiera("skrypt.js", r"style\.background(Color)?\s*=\s*['\"]DodgerBlue['\"]", regex=True, bez_wielkosci=True),
        js_zawiera("skrypt.js", r"style\.background(Color)?\s*=\s*['\"]SkyBlue['\"]", regex=True, bez_wielkosci=True),
        html_zdarzenie(REZ, selektor="nav button", zdarzenie="onclick", plik_js="skrypt.js"),
    ),
)
kryterium(
    "R.5.5",
    "Kliknięcie przycisku aktywuje kontrolki odpowiedniej sekcji i dezaktywuje sąsiedniej (disabled)",
    wszystkie(
        js_zawiera("skrypt.js", r"\.disabled\s*=|setAttribute\(\s*['\"]disabled|removeAttribute\(\s*['\"]disabled", regex=True),
        js_zawiera("skrypt.js", r"getElementById\(\s*['\"](imie|nazwisko)['\"]\s*\)[^;]*disabled|querySelector[^;]*(imie|nazwisko|input)[^;]*disabled", regex=True, bez_wielkosci=True),
        html_zdarzenie(REZ, selektor="nav button", zdarzenie="onclick", plik_js="skrypt.js"),
    ),
)
kryterium(
    "R.5.6",
    "Znak « zmienia obraz na poprzedni z zawinięciem: Barcelona -> Londyn -> Rzym -> Barcelona",
    wszystkie(
        html_zdarzenie(REZ, selektor="span", zdarzenie="onclick", plik_js="skrypt.js"),
        js_zawiera("skrypt.js", "Barcelona"),
        js_zawiera("skrypt.js", "Londyn"),
        js_zawiera("skrypt.js", "Rzym"),
        js_zawiera("skrypt.js", r"--|-=\s*1|-\s*1|\.pop\(|\.length", regex=True),
    ),
)
kryterium(
    "R.5.7",
    "Znak » zmienia obraz na następny z zawinięciem: Barcelona -> Rzym -> Londyn -> Barcelona",
    wszystkie(
        html_zdarzenie(REZ, selektor="span", zdarzenie="onclick", plik_js="skrypt.js"),
        js_zawiera("skrypt.js", r"\+\+|\+=\s*1|\+\s*1|%", regex=True),
        js_zawiera("skrypt.js", r"\.src\s*=|setAttribute\(\s*['\"]src['\"]", regex=True),
    ),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
