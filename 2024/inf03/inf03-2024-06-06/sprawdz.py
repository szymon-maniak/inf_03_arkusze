import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-06-06", baza="konferencja")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy konferencja udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: imie, nazwisko, koszt dla uczestników z zaplacono = FALSE (5 wierszy)",
    zapytanie(
        1,
        wierszy=5,
        kolumn=3,
        nazwy_kolumn=["imie", "nazwisko", "koszt"],
        wszystkie_wiersze=[
            ("Piotr", "Górski", 100),
            ("Marcin", "Szpak", 150),
            ("Adam", "Binder", 120),
            ("Robert", "Halicki", 90),
            ("Alicja", "Warkowska", 120),
        ],
        kolejnosc=False,
    ),
)


def _sprawdz_statystyki(wiersze):
    r = wiersze[0]
    try:
        sr, suma, ile = float(r[0]), float(r[1]), int(r[2])
    except (TypeError, ValueError):
        return False, f"nieprawidłowe typy wartości: {r}"
    if abs(sr - 117.1429) > 0.5:
        return False, f"średni koszt to {sr}, oczekiwano ok. 117.1429"
    if abs(suma - 820) > 1e-6:
        return False, f"całkowity koszt to {suma}, oczekiwano 820"
    if ile != 7:
        return False, f"liczba uczestników to {ile}, oczekiwano 7"
    return True, ""


kryterium(
    "R.1.4",
    "Zapytanie 2: średni koszt (~117.14), całkowity koszt (820), liczba uczestników (7) z aliasami",
    zapytanie(
        2,
        wierszy=1,
        kolumn=3,
        nazwy_kolumn=["Średni koszt", "Całkowity koszt", "Liczba uczestników"],
        warunek_wierszy=_sprawdz_statystyki,
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa wykładu, nazwisko, email dla uczestników z zaplacono = TRUE (2 wiersze)",
    zapytanie(
        3,
        wierszy=2,
        kolumn=3,
        nazwy_kolumn=["nazwa", "nazwisko", "email"],
        wszystkie_wiersze=[
            ("Jak dbać o kwiaty doniczkowe?", "Nowak", "anowak@interia.pl"),
            ("Przegląd kwiatów występujących w Polsce", "Rutkowski", "mrutkowski@gov.pl"),
        ],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: usunięcie kolumny haslo z tabeli uczestnicy",
    wszystkie(
        zapytanie(4),
        nie_(sql_tabela_istnieje("uczestnicy", kolumny={"haslo": None}), "kolumna haslo nadal istnieje w tabeli uczestnicy"),
    ),
)

# Bloki strony
b_baner = blok("rejestracja.html", selektor="header")
b_glowny = blok("rejestracja.html", selektor="main")
if b_glowny.tag is None:
    b_glowny = blok("rejestracja.html", zawiera_selektor="form")
b_blok1 = blok("rejestracja.html", zawiera_tekst="Dane osobowe")
b_blok2 = blok("rejestracja.html", zawiera_tekst="Dane kontaktowe")
b_blok3 = blok("rejestracja.html", zawiera_tekst="Hasło do logowania")
b_stopka1 = blok("rejestracja.html", zawiera_selektor="video")
b_stopka2 = blok("rejestracja.html", zawiera_tekst="Plan konferencji")
b_stopka3 = blok("rejestracja.html", zawiera_tekst="Internetowa kwiaciarnia")
b_stopka4 = blok("rejestracja.html", zawiera_tekst="Formularz wykonał")
stopki = [b_stopka1, b_stopka2, b_stopka3, b_stopka4]

# R.2 Zawartość witryny internetowej
recznie("R.2.1", "tulipany.jpg rozmyty (kwiaty rozpoznawalne) i udokumentowany zrzutem rozmycie.png z oknem filtra")
kryterium(
    "R.2.2",
    "rejestracja.html: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(plik_istnieje("rejestracja.html"), html5("rejestracja.html")),
)
kryterium("R.2.3", "Tytuł strony 'Rejestracja'", html_tytul("rejestracja.html", "Rejestracja"))
kryterium(
    "R.2.4",
    "Podział strony na baner, blok główny oraz cztery bloki stopki ze znacznikami semantycznymi HTML5",
    wszystkie(
        html_semantyczne("rejestracja.html", ["header", "footer"]),
        ktorykolwiek(
            html_semantyczne("rejestracja.html", ["main"]),
            html_semantyczne("rejestracja.html", ["section"]),
        ),
        html_element(b_stopka1, "video"),
        html_element(b_stopka2, "table"),
        html_element(b_stopka3, "a"),
        html_element(b_stopka4, "p"),
    ),
)
kryterium(
    "R.2.5",
    "Nagłówki h1 (baner), h2 (główny), h3 (2. stopka) oraz paragrafy w 3. i 4. stopce",
    wszystkie(
        html_tekst(b_baner, "h1", "Formularz rejestracyjny konferencji Nasze Kwiaty"),
        ktorykolwiek(
            html_tekst(b_glowny, "h2", "Dane osobowe"),
            html_tekst(b_glowny, "h2", "Dane kontaktowe"),
            html_tekst(b_glowny, "h2", "Hasło do logowania"),
        ),
        html_tekst(b_stopka2, "h3", "Plan konferencji"),
        html_element(b_stopka3, "p", min_ile=1),
        html_element(b_stopka4, "p", min_ile=1),
    ),
)
kryterium("R.2.6", "W bloku głównym umieszczono formularz <form>", html_element(b_glowny, "form", min_ile=1))


def _sprawdz_6_pol_3_przyciski():
    s, blad = sprawdzarka._wczytaj_strone("rejestracja.html")
    if blad:
        return False, blad
    pola = [
        el for el in s.soup.find_all("input")
        if (el.get("type") or "text").strip().lower() not in ("button", "submit", "reset", "image")
    ]
    przyciski = s.soup.select("button, input[type='button'], input[type='submit']")
    if len(pola) != 6:
        return False, f"znaleziono {len(pola)} pól edycyjnych, oczekiwano 6"
    if len(przyciski) != 3:
        return False, f"znaleziono {len(przyciski)} przycisków, oczekiwano 3"
    return True, ""


kryterium("R.2.7", "Na stronie zdefiniowano 6 pól edycyjnych i 3 przyciski", _sprawdz_6_pol_3_przyciski())
kryterium(
    "R.2.8",
    "W 1. bloku stopki video motyl.mp4 z widocznymi kontrolkami",
    wszystkie(
        html_atrybut(b_stopka1, "video", "controls"),
        ktorykolwiek(
            html_atrybut(b_stopka1, "video", "src", "motyl.mp4"),
            html_atrybut(b_stopka1, "video source", "src", "motyl.mp4"),
        ),
    ),
)
kryterium(
    "R.2.9",
    "W 2. bloku stopki tabela 2 wiersze x 2 kolumny (<table>, <tr>, <td>)",
    html_tabela(b_stopka2, wierszy=2, kolumn=2, wymagaj_td=True),
)
kryterium("R.2.10", "Fraza 'Nasze Kwiaty' w znaczniku <em>", html_tekst(b_baner, "em", "Nasze Kwiaty"))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "W bloku głównym zdefiniowano trzy bloki",
    wszystkie(
        html_element(b_blok1, "h2"),
        html_element(b_blok2, "h2"),
        html_element(b_blok3, "h2"),
    ),
)
kryterium(
    "R.3.3",
    "placeholder, required (imię i nazwisko), type email, tel oraz 2x password",
    wszystkie(
        html_atrybut("rejestracja.html", "input", "placeholder"),
        html_element(b_blok1, "input[required]", min_ile=2),
        html_element("rejestracja.html", "input[type='email']", min_ile=1),
        html_element("rejestracja.html", "input[type='tel']", min_ile=1),
        html_element("rejestracja.html", "input[type='password']", dokladnie=2),
    ),
)
kryterium(
    "R.3.4",
    "Odnośnik prowadzący do strony https://kwiaty.pl/",
    ktorykolwiek(
        html_link("rejestracja.html", href="https://kwiaty.pl/"),
        html_link("rejestracja.html", href="https://kwiaty.pl"),
    ),
)
kryterium(
    "R.3.5",
    "Zdarzenie kliknięcia przycisku odwołujące się do funkcji w skrypcie",
    wszystkie(
        html_zdarzenie("rejestracja.html", "button, input[type='button'], input[type='submit']", "onclick"),
        js_funkcja("rejestracja.html"),
    ),
)
kryterium(
    "R.3.6",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css("rejestracja.html", "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Cambria", css("styl.css", "*", "font-family", "Cambria"))


def _tlo_obraz_tulipany():
    if b_glowny.tag is None:
        return False, "brak bloku głównego"
    reguly, _, blad = sprawdzarka._parsuj_css("styl.css")
    if blad:
        return False, blad
    soup = b_glowny.strona.soup
    for sel, dekl in reguly.items():
        if sprawdzarka._selektor_pasuje_do_tagu(soup, b_glowny.tag, sel):
            bg = (dekl.get("background-image") or "") + " " + (dekl.get("background") or "")
            if "tulipany.jpg" in bg.lower():
                return True, ""
    return False, "w styl.css dla bloku głównego brak tła z obrazem tulipany.jpg"


SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"
SEL_POLE = "input[type='text'], input:not([type]), input[type='email'], input[type='tel'], input[type='password']"

kryterium(
    "R.4.2",
    "Tło #C2185B (baner, 4 stopki, przyciski bez #id) oraz obraz tulipany.jpg dla bloku głównego",
    wszystkie(
        css_dla("styl.css", b_baner, "background-color", "#C2185B"),
        *(css_dla("styl.css", st, "background-color", "#C2185B") for st in stopki),
        css_dla("styl.css", "rejestracja.html", "background-color", "#C2185B", selektor_html=SEL_PRZYCISK, zakaz_id=True),
        _tlo_obraz_tulipany(),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki biały dla banera, wszystkich stopek, odnośnika i przycisków",
    wszystkie(
        css_dla("styl.css", b_baner, "color", "white"),
        *(css_dla("styl.css", st, "color", "white") for st in stopki),
        css_dla("styl.css", b_stopka3, "color", "white", selektor_html="a"),
        css_dla("styl.css", "rejestracja.html", "color", "white", selektor_html=SEL_PRZYCISK),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość: główny 500px, stopki 240px, pole edycyjne 30px, video 100%",
    wszystkie(
        css_dla("styl.css", b_glowny, "height", "500px"),
        *(css_dla("styl.css", st, "height", "240px") for st in stopki),
        css_dla("styl.css", "rejestracja.html", "height", "30px", selektor_html=SEL_POLE),
        css_dla("styl.css", b_stopka1, "height", "100%", selektor_html="video"),
    ),
)
kryterium(
    "R.4.5",
    "Szerokość: stopki 25%, pole edycyjne 80%, video 100%",
    wszystkie(
        *(css_dla("styl.css", st, "width", "25%", akceptuj_flex_grid=True) for st in stopki),
        css_dla("styl.css", "rejestracja.html", "width", "80%", selektor_html=SEL_POLE),
        css_dla("styl.css", b_stopka1, "width", "100%", selektor_html="video"),
    ),
)
kryterium("R.4.6", "Baner: text-align center", css_dla("styl.css", b_baner, "text-align", "center"))
kryterium(
    "R.4.7",
    "padding 15px (baner), 20px (przyciski), padding-top 20px (selektor p), margin 10px (pole), margin-top 50px / margin-left 60% (przyciski)",
    wszystkie(
        css_dla("styl.css", b_baner, "padding", "15px"),
        css_dla("styl.css", "rejestracja.html", "padding", "20px", selektor_html=SEL_PRZYCISK),
        css("styl.css", "p", "padding-top", "20px"),
        css_dla("styl.css", "rejestracja.html", "margin", "10px", selektor_html=SEL_POLE),
        css_dla("styl.css", "rejestracja.html", "margin-top", "50px", selektor_html=SEL_PRZYCISK),
        css_dla("styl.css", "rejestracja.html", "margin-left", "60%", selektor_html=SEL_PRZYCISK),
    ),
)
kryterium(
    "R.4.8",
    "Styl co najmniej jednego bloku w formularzu: #FCE4EC, 25%, 300px, margin 25px, padding 16px",
    ktorykolwiek(
        *(
            wszystkie(
                css_dla("styl.css", bl, "background-color", "#FCE4EC"),
                css_dla("styl.css", bl, "width", "25%"),
                css_dla("styl.css", bl, "height", "300px"),
                css_dla("styl.css", bl, "margin", "25px"),
                css_dla("styl.css", bl, "padding", "16px"),
            )
            for bl in (b_blok1, b_blok2, b_blok3)
        )
    ),
)
kryterium(
    "R.4.9",
    "Dla 2. i 3. bloku formularza ustawiono visibility: hidden",
    wszystkie(
        css_dla("styl.css", b_blok2, "visibility", "hidden"),
        css_dla("styl.css", b_blok3, "visibility", "hidden"),
    ),
)
kryterium(
    "R.4.10",
    "Brak obramowania dla przycisków (border: none / 0)",
    ktorykolwiek(
        css_dla("styl.css", "rejestracja.html", "border", "none", selektor_html=SEL_PRZYCISK),
        css_dla("styl.css", "rejestracja.html", "border", "0", selektor_html=SEL_PRZYCISK),
        css_dla("styl.css", "rejestracja.html", "border-style", "none", selektor_html=SEL_PRZYCISK),
        css_dla("styl.css", "rejestracja.html", "border-width", "0", selektor_html=SEL_PRZYCISK),
    ),
)

# R.5 Skrypt
kryterium(
    "R.5.1",
    "Skrypt JavaScript podpięty i zawiera instrukcje JS",
    wszystkie(html_skrypt("rejestracja.html"), js_istnieje("rejestracja.html")),
)
recznie("R.5.2", "Po kliknięciu przycisku w 1. bloku ukrywa się blok 1, a blok 2 staje się widoczny")
recznie("R.5.3", "Po kliknięciu przycisku w 2. bloku ukrywa się blok 2, a blok 3 staje się widoczny")
kryterium(
    "R.5.4",
    "Pobranie danych z pól formularza (hasła, imię, nazwisko) funkcjami obiektu document",
    wszystkie(
        js_zawiera("rejestracja.html", r"document\.(getElementById|querySelector|getElementsBy)", regex=True),
        js_zawiera("rejestracja.html", ".value"),
    ),
)
recznie("R.5.5", "Gdy hasła się różnią, alert 'Podane hasła różnią się', w przeciwnym razie brak okna")
recznie("R.5.6", "Po zatwierdzeniu w konsoli komunikat 'Witaj <imie> <nazwisko>'")
recznie("R.5.7", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
