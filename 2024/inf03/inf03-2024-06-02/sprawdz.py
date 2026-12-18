import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2024-06-02", baza="chat", uzytkownicy=["uczestnik@localhost"])

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy chat udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: wstawienie do logowanie (3, 'Jeremi', 'Jer123')",
    wszystkie(
        zapytanie(1),
        sql_sprawdz(
            "SELECT id, nick, haslo FROM logowanie WHERE id = 3",
            zawiera_wiersz=(3, "Jeremi", "Jer123"),
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: średni rok urodzenia zaokrąglony w dół (2001), alias 'Średni rok urodzenia'",
    zapytanie(2, wartosc=2001, nazwy_kolumn=["Średni rok urodzenia"]),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: imię, nazwisko, nick, hasło dla imion na 'J' (2 rekordy)",
    zapytanie(
        3,
        wierszy=2,
        kolumn=4,
        wszystkie_wiersze=[
            ("Jolanta", "Nowak", "Jolka", "Jol123"),
            ("Jeremi", "Kowalski", "Jeremi", "Jer123"),
        ],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: utworzenie użytkownika uczestnik@localhost z hasłem Ucz123&",
    wszystkie(
        zapytanie(4, sql_zawiera=r"Ucz123&"),
        sql_uzytkownik("uczestnik", "localhost"),
    ),
)
kryterium(
    "R.1.7",
    "Zapytanie 5: uprawnienia SELECT i UPDATE jedynie dla tabeli uczestnicy",
    wszystkie(
        zapytanie(5),
        sql_uprawnienia("uczestnik", ["SELECT", "UPDATE"], tabela="uczestnicy", host="localhost"),
    ),
)

# Bloki strony
b_baner = blok("chat.html", selektor="header")
b_stopka = blok("chat.html", selektor="footer")
b_boczny = blok("chat.html", zawiera_tekst="Uczestnicy")
b_glowny = blok("chat.html", zawiera_selektor="input")
b_jolka = blok("chat.html", zawiera_tekst="Cześć idziesz jutro do kina")
b_krzysiek = blok("chat.html", zawiera_tekst="Tak! A ty?")
b_chat = rodzic(b_jolka, "okno chatu")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "Jolka.jpg ma dokładnie 70x70 px (format JPG)",
    obraz("Jolka.jpg", 70, 70, format="JPG"),
)
kryterium(
    "R.2.2",
    "chat.html: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(plik_istnieje("chat.html"), html5("chat.html")),
)
kryterium("R.2.3", "Tytuł strony 'Chat'", html_tytul("chat.html", "Chat"))
kryterium(
    "R.2.4",
    "Podział strony na baner (header), boczny, główny, stopkę (footer) ze znacznikami semantycznymi",
    wszystkie(
        html_semantyczne("chat.html", ["header", "footer"]),
        ktorykolwiek(
            html_semantyczne("chat.html", ["aside"]),
            html_semantyczne("chat.html", ["nav"]),
            html_semantyczne("chat.html", ["section"]),
        ),
        ktorykolwiek(
            html_semantyczne("chat.html", ["main"]),
            html_semantyczne("chat.html", ["article"]),
            html_semantyczne("chat.html", ["section"]),
        ),
    ),
)
kryterium(
    "R.2.5",
    "Nagłówki h2/h3/h5 oraz paragrafy w bloku bocznym i oknie chatu",
    wszystkie(
        html_tekst(b_baner, "h2", "Chat"),
        html_tekst(b_boczny, "h3", ["Chaty", "Uczestnicy"]),
        html_element(b_boczny, "p", min_ile=2),
        html_tekst(b_stopka, "h5", "Chat wykonał:"),
        html_element(b_chat, "p", min_ile=2),
    ),
)
kryterium(
    "R.2.6",
    "W oknie chatu i bloku bocznym umieszczono obrazy Jolka.jpg i Krzysiek.jpg",
    wszystkie(
        html_atrybut(b_boczny, "img", "src", "Jolka.jpg"),
        html_atrybut(b_boczny, "img", "src", "Krzysiek.jpg"),
        html_atrybut(b_chat, "img", "src", "Jolka.jpg"),
        html_atrybut(b_chat, "img", "src", "Krzysiek.jpg"),
    ),
)
kryterium(
    "R.2.7",
    "W bloku bocznym teksty alt: 'Jolanta Nowak' dla Jolka.jpg i 'Krzysztof Łukasiński' dla Krzysiek.jpg",
    wszystkie(
        html_atrybut(b_boczny, "img[src='Jolka.jpg']", "alt", "Jolanta Nowak", tolerancyjnie=True),
        html_atrybut(b_boczny, "img[src='Krzysiek.jpg']", "alt", "Krzysztof Łukasiński", tolerancyjnie=True),
    ),
)
kryterium(
    "R.2.8",
    "W bloku bocznym lista <ul> (2 elementy), drugi zagnieżdża <ol> (4 elementy)",
    wszystkie(
        html_element(b_boczny, "ul", dokladnie=1),
        html_element(b_boczny, "ul > li", dokladnie=2),
        html_element(b_boczny, "ul > li > ol", dokladnie=1),
        html_element(b_boczny, "ul > li > ol > li", dokladnie=4),
    ),
)
kryterium(
    "R.2.9",
    "W bloku głównym pole edycyjne oraz przyciski 'Wyślij' i 'Generuj losową odpowiedź'",
    wszystkie(
        ktorykolwiek(
            html_element(b_glowny, "input[type='text']"),
            html_element(b_glowny, "input:not([type])"),
        ),
        ktorykolwiek(
            html_tekst(b_glowny, "button", "Wyślij"),
            html_atrybut(b_glowny, "input[type='button'], input[type='submit']", "value", "Wyślij", tolerancyjnie=True),
        ),
        ktorykolwiek(
            html_tekst(b_glowny, "button", "Generuj losową odpowiedź"),
            html_atrybut(
                b_glowny,
                "input[type='button'], input[type='submit']",
                "value",
                "Generuj losową odpowiedź",
                tolerancyjnie=True,
            ),
        ),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "W bloku głównym zdefiniowano blok okna chatu zawierający dwa bloki wypowiedzi",
    wszystkie(
        html_element(b_chat, "img", dokladnie=2),
        html_tekst(b_jolka, "p", "Cześć idziesz jutro do kina"),
        html_tekst(b_krzysiek, "p", "Tak! A ty?"),
    ),
)
kryterium(
    "R.3.3",
    "Obraz w wypowiedzi Jolanty opływany z prawej (float: left), Krzysztofa z lewej (float: right)",
    wszystkie(
        css_dla("styl.css", b_jolka, "float", "left", selektor_html="img"),
        css_dla("styl.css", b_krzysiek, "float", "right", selektor_html="img"),
    ),
)
kryterium(
    "R.3.4",
    "Zdarzenie kliknięcia przycisku odwołujące się do funkcji w skrypcie",
    wszystkie(
        html_zdarzenie("chat.html", "button, input[type='button'], input[type='submit']", "onclick"),
        js_funkcja("chat.html"),
    ),
)
kryterium(
    "R.3.5",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css("chat.html", "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Garamond", css("styl.css", "*", "font-family", "Garamond"))
kryterium(
    "R.4.2",
    "Tło Tomato (baner, stopka, przyciski), Coral (boczny), kolor czcionki biały (baner, stopka)",
    wszystkie(
        css_dla("styl.css", b_baner, "background-color", "Tomato"),
        css_dla("styl.css", b_stopka, "background-color", "Tomato"),
        css_dla("styl.css", "chat.html", "background-color", "Tomato", selektor_html="button"),
        css_dla("styl.css", b_boczny, "background-color", "Coral"),
        css_dla("styl.css", b_baner, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white"),
    ),
)
kryterium(
    "R.4.3",
    "Wysokość: baner 80px, główny 600px, boczny 680px, okno chatu 470px",
    wszystkie(
        css_dla("styl.css", b_baner, "height", "80px"),
        css_dla("styl.css", b_glowny, "height", "600px"),
        css_dla("styl.css", b_boczny, "height", "680px"),
        css_dla("styl.css", b_chat, "height", "470px"),
    ),
)
kryterium(
    "R.4.4",
    "Szerokość: baner 80%, główny 80%, boczny 20%, pole edycyjne 500px",
    wszystkie(
        css_dla("styl.css", b_baner, "width", "80%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_glowny, "width", "80%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_boczny, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl.css", "chat.html", "width", "500px", selektor_html="input"),
    ),
)
kryterium(
    "R.4.5",
    "text-align center dla banera i stopki, font-weight bold dla przycisków",
    wszystkie(
        css_dla("styl.css", b_baner, "text-align", "center"),
        css_dla("styl.css", b_stopka, "text-align", "center"),
        css_dla("styl.css", "chat.html", "font-weight", "bold", selektor_html="button"),
    ),
)
kryterium(
    "R.4.6",
    "padding L/P 10px dla selektora img, 5px dla przycisków, margin 15px dla okna chatu",
    wszystkie(
        css("styl.css", "img", "padding-left", "10px"),
        css("styl.css", "img", "padding-right", "10px"),
        css_dla("styl.css", "chat.html", "padding", "5px", selektor_html="button"),
        css_dla("styl.css", b_chat, "margin", "15px"),
    ),
)
kryterium(
    "R.4.7",
    "border 1px solid Tomato i overflow scroll dla chatu, border 1px solid DarkRed dla przycisków",
    wszystkie(
        css_dla("styl.css", b_chat, "border", "1px solid Tomato"),
        css_dla("styl.css", b_chat, "overflow", "scroll"),
        css_dla("styl.css", "chat.html", "border", "1px solid DarkRed", selektor_html="button"),
    ),
)
kryterium("R.4.8", "img: border-radius 50%", css("styl.css", "img", "border-radius", "50%"))
kryterium(
    "R.4.9",
    "Bloki wypowiedzi (klasa, bez #id): border-radius 5px, width 90%, height 70px, margin 2%, padding 3px",
    wszystkie(
        css_dla("styl.css", b_jolka, "border-radius", "5px", zakaz_id=True),
        css_dla("styl.css", b_jolka, "width", "90%", zakaz_id=True),
        css_dla("styl.css", b_jolka, "height", "70px", zakaz_id=True),
        css_dla("styl.css", b_jolka, "margin", "2%", zakaz_id=True),
        css_dla("styl.css", b_jolka, "padding", "3px", zakaz_id=True),
        css_dla("styl.css", b_krzysiek, "border-radius", "5px", zakaz_id=True),
        css_dla("styl.css", b_krzysiek, "width", "90%", zakaz_id=True),
        css_dla("styl.css", b_krzysiek, "height", "70px", zakaz_id=True),
        css_dla("styl.css", b_krzysiek, "margin", "2%", zakaz_id=True),
        css_dla("styl.css", b_krzysiek, "padding", "3px", zakaz_id=True),
    ),
)
kryterium(
    "R.4.10",
    "Tło wypowiedzi Jolanty #EEE, Krzysztofa #CCC i wyrównanie do prawej",
    wszystkie(
        css_dla("styl.css", b_jolka, "background-color", "#EEE"),
        css_dla("styl.css", b_krzysiek, "background-color", "#CCC"),
        css_dla("styl.css", b_krzysiek, "text-align", "right"),
    ),
)

# R.5 Skrypt JavaScript
kryterium(
    "R.5.1",
    "Skrypt JS podpięty i zawiera instrukcje JavaScript",
    wszystkie(html_skrypt("chat.html"), js_istnieje("chat.html")),
)
kryterium(
    "R.5.2",
    "Funkcja przycisku Wyślij pobiera dane z pola edycyjnego (.value)",
    js_zawiera("chat.html", ".value"),
)
recznie("R.5.3", "Po kliknięciu Wyślij wpisany tekst wyświetla się w oknie chatu")
recznie("R.5.4", "Wypowiedź z przycisku Wyślij jest formatowana jako wypowiedź Jolanty (obraz Jolka.jpg + paragraf)")
kryterium(
    "R.5.5",
    "Przewijanie okna chatu do nowo wstawionej wypowiedzi (scrollIntoView / scrollTop)",
    js_zawiera("chat.html", r"scrollIntoView|scrollTop", regex=True),
)
kryterium(
    "R.5.6",
    "W kodzie JS zdefiniowano tablicę z 9 wypowiedziami Krzysztofa",
    js_tablica("chat.html", dokladnie=9),
)
recznie("R.5.7", "Przycisk Generuj losową odpowiedź losuje indeks 0..8 i wyświetla wypowiedź w oknie chatu")
recznie("R.5.8", "Wypowiedź z przycisku Generuj jest formatowana jako wypowiedź Krzysztofa")
recznie("R.5.9", "Znaczące nazewnictwo zmiennych i funkcji w kodzie JS")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
