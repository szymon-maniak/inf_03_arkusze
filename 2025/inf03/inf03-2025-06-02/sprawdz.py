import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from bs4 import Tag
from sprawdzarka import *

start("inf03-2025-06-02", baza="notatki", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy notatki udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: najmniejszy priorytet notatki dla osoby o id 3 (wartość 2)",
    wszystkie(
        zapytanie(1, wierszy=1, kolumn=1, wartosc=2),
        zapytanie_jak_wzor(
            1, "SELECT MIN(priorytet) FROM notatki WHERE Osoby_id = 3", przed="UPDATE notatki SET priorytet = 4 WHERE id = 11"
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa i priorytet notatek zawierających 'na' (Gimnastyka 1; Projekt na geografię 2; Wyjazd na wakacje 5; Weterynarz Brutus 5)",
    wszystkie(
        zapytanie(
            2,
            wierszy=4,
            kolumn=2,
            wszystkie_wiersze=[("Gimnastyka", 1), ("Projekt na geografię", 2), ("Wyjazd na wakacje", 5), ("Weterynarz Brutus", 5)],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT nazwa, priorytet FROM notatki WHERE nazwa LIKE '%na%'",
            przed="UPDATE notatki SET nazwa = 'Sauna' WHERE id = 11; UPDATE notatki SET nazwa = 'Napisać list' WHERE id = 13",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: imię osoby i nazwa notatki o priorytecie 5 (5 rekordów: Krzysiek, Ewelina)",
    wszystkie(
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
        zapytanie_jak_wzor(
            3,
            "SELECT imie, nazwa FROM notatki JOIN osoby ON osoby.id = Osoby_id WHERE priorytet = 5",
            przed="UPDATE notatki SET priorytet = 5 WHERE id = 13; UPDATE notatki SET priorytet = 6 WHERE id = 5",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: imię i liczba notatek (Ewelina 5; Grześ 1; Krzysiek 4; Paula 3)",
    wszystkie(
        zapytanie(
            4,
            wierszy=4,
            kolumn=2,
            wszystkie_wiersze=[("Ewelina", 5), ("Grześ", 1), ("Krzysiek", 4), ("Paula", 3)],
            kolejnosc=False,
            sql_zawiera=r"GROUP\s+BY",
        ),
        zapytanie_jak_wzor(
            4,
            "SELECT imie, COUNT(*) FROM notatki JOIN osoby ON osoby.id = Osoby_id GROUP BY imie",
            przed="UPDATE notatki SET Osoby_id = 4 WHERE id = 8; INSERT INTO notatki (Osoby_id, nazwa, priorytet) VALUES (4, 'Kino', 1), (4, 'Kino', 1)",
        ),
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
    wszystkie(html_tekst(b_header, "h2", "Moje zadania"), html_podpis(b_footer, "h3", "Notatki:")),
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
kryterium("R.3.4", "Po wciśnięciu przycisku 'Dodaj' wywoływana jest funkcja skryptu", html_zdarzenie(b_nav, selektor="button", zdarzenie="onclick", plik_js="skrypt.js", istnieje_funkcja=True))
kryterium("R.3.5", "Po wciśnięciu przynajmniej jednego przycisku 'Wykonane' wywoływana jest funkcja skryptu", html_zdarzenie(b_main, selektor="li button", zdarzenie="onclick", plik_js="skrypt.js", istnieje_funkcja=True))

# R.4 Styl CSS witryny internetowej
_bloki_fioletowe = [b_header, b_footer, b_nav]
kryterium("R.4.1", "*: font-family Verdana", css("styl.css", "*", "font-family", "Verdana"))
kryterium(
    "R.4.2",
    "Tło MediumPurple: nagłówek, stopka, nawigacja, jedynie przyciski w liście (nie przez id); Thistle: blok główny",
    wszystkie(
        *(css_dla("styl.css", b, "background-color", "MediumPurple") for b in _bloki_fioletowe),
        css_dla("styl.css", b_main, "background-color", "Thistle"),
        css_dla("styl.css", b_main, "background-color", "MediumPurple", selektor_html="li button", zakaz_id=True, wszystkie=True),
        css_tylko_dla("styl.css", b_main, "background-color", "MediumPurple", selektor_html="li button"),
    ),
)
kryterium(
    "R.4.3",
    "Biały kolor czcionki: nagłówek, stopka, nawigacja i przyciski",
    wszystkie(*(css_dla("styl.css", b, "color", "white") for b in _bloki_fioletowe), css_dla("styl.css", b_main, "color", "white", selektor_html="li button", wszystkie=True)),
)
kryterium(
    "R.4.4",
    "Wysokość: blok boczny i obraz 610px; nagłówek, stopka, nawigacja 50px; główny 450px; przyciski 30px",
    wszystkie(
        css_dla("styl.css", b_aside, "height", "610px"),
        css_dla("styl.css", b_aside, "height", "610px", selektor_html="img"),
        *(css_dla("styl.css", b, "height", "50px") for b in _bloki_fioletowe),
        css_dla("styl.css", b_main, "height", "450px"),
        css_dla("styl.css", b_main, "height", "30px", selektor_html="li button", wszystkie=True),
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
        css_jedynie("styl.css", b_nav, "padding", {"top": "10px"}),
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
            css_dla("styl.css", b_main, "border", ["none", "0"], selektor_html="li button", wszystkie=True),
            css_dla("styl.css", b_main, "border-style", "none", selektor_html="li button", wszystkie=True),
            css_dla("styl.css", b_main, "border-width", "0", selektor_html="li button", wszystkie=True),
        ),
    ),
)
kryterium(
    "R.4.10",
    "Element listy po najechaniu: tło Lavender; tylko parzyste elementy listy: tło #DDCADD",
    wszystkie(
        css_dla("styl.css", b_main, "background-color", "Lavender", selektor_html="li", pseudoklasa="hover"),
        css_tylko_dla(
            "styl.css", b_main, "background-color", "#DDCADD", selektor_html="li:nth-child(even)", poza="li:nth-child(odd)"
        ),
    ),
)

# R.5 Skrypt JavaScript
kryterium("R.5.1", "Skrypt JavaScript istnieje, jest podpięty i zawiera instrukcje", wszystkie(js_istnieje("skrypt.js"), html_skrypt(S, "skrypt.js")))
POLE = "nav input:not([type=button]):not([type=submit])"
DODAJ = "nav button, nav input[type=button], nav input[type=submit]"
s_dodano = uruchom_js(S, [("wpisz", POLE, "Lekarz"), ("klik", DODAJ)])
s_dodano_wykonane = uruchom_js(S, [("wpisz", POLE, "Lekarz"), ("klik", DODAJ), ("klik", "main li:nth-child(7) button")])
s_wykonane = uruchom_js(S, [("klik", "main li:nth-child(3) button"), ("klik", "main li:nth-child(1) button")])


def _przekreslone(strona, oczekiwane):
    """Czy po działaniu skryptu przekreślone są teksty tylko tych elementów listy (numery od 1)?"""
    if strona.blad:
        return False, strona.blad

    def przekreslony(li):
        teksty = [t for t in li.find_all(string=True) if t.strip() and not t.find_parent("button")]
        return bool(teksty) and all(
            any("line-through" in str(e.get("data-js-styl")) for e in t.parents if isinstance(e, Tag) and e.name != "main") for t in teksty
        )

    numery = [nr for nr, li in enumerate(strona.soup.select("main li"), start=1) if przekreslony(li)]
    return numery == oczekiwane, f"przekreślone elementy listy: {numery}, oczekiwano {oczekiwane}"


def _styl_jak_pozostale():
    """Czy nowy przycisk ma po działaniu skryptu takie same cechy z arkusza stylów jak przycisk pierwszego elementu?"""
    if s_dodano.blad:
        return False, s_dodano.blad
    przyciski = s_dodano.soup.select("main li button")
    style = [json.loads(p["data-js-styl"]) for p in przyciski]
    rozne = [
        w for w in ("background-color", "color", "height", "border-top-style", "font-size")
        if not style or style[-1][w] != style[0][w]
    ]
    return not rozne, f"nowy przycisk ma inne właściwości niż pozostałe: {', '.join(rozne)}"


kryterium(
    "R.5.2",
    "Po wybraniu przycisku 'Dodaj' tekst z pola edycyjnego jest wyświetlany jako ostatni element listy",
    wszystkie(html_element(s_dodano, "main ul > li", dokladnie=7), html_tekst(s_dodano, "main ul > li:last-child", "Lekarz")),
)
kryterium(
    "R.5.3",
    "Funkcja dodająca wyświetla w ostatnim elemencie listy przycisk",
    wszystkie(html_element(s_dodano, "main ul > li", dokladnie=7), html_element(s_dodano, "main ul > li:last-child button", dokladnie=1)),
)
kryterium(
    "R.5.4",
    "Utworzony przycisk 'Wykonane' formatowany tak samo jak pozostałe przyciski listy (przycisk w <li>)",
    wszystkie(html_tekst(s_dodano, "main ul > li:nth-child(7) button", "Wykonane", dokladnie=True), _styl_jak_pozostale()),
)
kryterium(
    "R.5.5",
    "Po wybraniu przycisku w liście tylko skojarzony z nim tekst jest przekreślany (sprawdzone: przycisk 3., potem 1.)",
    _przekreslone(s_wykonane, [1, 3]),
)
kryterium("R.5.6", "Dla nowego elementu listy kliknięcie jego przycisku też przekreśla element", _przekreslone(s_dodano_wykonane, [7]))
kryterium("R.5.7", "Zastosowana zmienna lub funkcja o znaczącej nazwie", js_funkcja("skrypt.js"))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
