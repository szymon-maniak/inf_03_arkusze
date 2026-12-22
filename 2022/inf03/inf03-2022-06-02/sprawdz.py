import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2022-06-02", baza="samochody", uzytkownicy=["jan@localhost"], bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy samochody udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: marka i rocznik niebieskich samochodów (Fiat 2007, Opel 2003)",
    wszystkie(
        zapytanie(
            1,
            wierszy=2,
            kolumn=2,
            wszystkie_wiersze=[("Fiat", 2007), ("Opel", 2003)],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            1,
            "SELECT marka, rocznik FROM samochody WHERE kolor = 'niebieski'",
            przed="UPDATE samochody SET kolor = 'szary' WHERE id = 3; UPDATE samochody SET kolor = 'niebieski' WHERE id = 8",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: liczba samochodów Toyota lub Opel w stanie 'bardzo dobry' (wartość 2)",
    wszystkie(
        zapytanie(2, wartosc=2),
        zapytanie_jak_wzor(
            2,
            "SELECT COUNT(*) FROM samochody WHERE (marka = 'Toyota' OR marka = 'Opel') AND stan = 'bardzo dobry'",
            przed="UPDATE samochody SET stan = 'bardzo dobry' WHERE id IN (5, 7)",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: aktualizacja stanu na 'dobry' dla samochodów starszych niż 2004",
    wszystkie(
        zapytanie(3),
        sql_sprawdz(
            "SELECT id, stan FROM samochody ORDER BY id",
            wszystkie_wiersze=[
                (1, "bardzo dobry"), (2, "dobry"), (3, "bardzo bobry"), (4, "bardzo dobry"),
                (5, "dobry"), (6, "bardzo dobry"), (7, "dobry"), (8, "dobry"),
            ],
        ),
        # rocznik 2004 nie może zostać zmieniony
        zapytanie_jak_wzor(
            3,
            "UPDATE samochody SET stan = 'dobry' WHERE rocznik < 2004",
            przed="UPDATE samochody SET stan = 'uszkodzony' WHERE id = 8; UPDATE samochody SET rocznik = 1999 WHERE id = 1",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: utworzenie użytkownika jan@localhost z hasłem janKowalski1@",
    wszystkie(
        zapytanie(4, sql_zawiera=r"janKowalski1@"),
        sql_haslo("jan", "janKowalski1@", "localhost"),
    ),
)
kryterium(
    "R.1.7",
    "Zapytanie 5: uprawnienia SELECT, INSERT, UPDATE dla jan jedynie na tabeli samochody",
    wszystkie(
        zapytanie(5),
        sql_uprawnienia("jan", ["SELECT", "INSERT", "UPDATE"], tabela="samochody", host="localhost"),
    ),
)

# Bloki stron
b_baner_s = blok("stacja.html", zawiera_selektor="h1")
b_menu_s = blok("stacja.html", zawiera_selektor="a[href='kwerendy.txt']")
b_lewy_s = blok("stacja.html", zawiera_selektor="h2")
b_prawy_s = blok("stacja.html", zawiera_selektor="img[src^='samochod.']")
b_stopka_s = blok("stacja.html", zawiera_tekst="Stronę opracował")

b_baner_o = blok("obliczenia.html", zawiera_selektor="h1")
b_menu_o = blok("obliczenia.html", zawiera_selektor="a[href='kwerendy.txt']")
b_lewy_o = blok("obliczenia.html", zawiera_selektor="h2")
b_prawy_o = blok("obliczenia.html", zawiera_selektor="img[src^='samochod.']")
b_stopka_o = blok("obliczenia.html", zawiera_tekst="Stronę opracował")


def _osobne_bloki(*bloki):
    """Czy bloki strony to różne znaczniki?"""
    return len({id(b.tag) for b in bloki}) == len(bloki), "treść nie jest podzielona na pięć osobnych bloków"


# Skrypt: wpisanie danych do obu pól (kolejno: rodzaj paliwa, liczba litrów) i kliknięcie OBLICZ
POLA = "input:not([type=button]):not([type=submit]):not([type=reset])"
PRZYCISK = "button, input[type=button], input[type=submit]"


def _oblicz(rodzaj, litry):
    """Strona obliczenia.html po kliknięciu OBLICZ; odczyty pól przez skrypt są zapisywane w konsoli."""
    return uruchom_js("obliczenia.html", [
        ("wpisz", (POLA, 0), rodzaj),
        ("wpisz", (POLA, 1), litry),
        ("js", f"""
            window.sprPola = [...document.querySelectorAll('{POLA}')];
            for (const w of ['value', 'valueAsNumber']) {{
                const opis = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, w);
                Object.defineProperty(HTMLInputElement.prototype, w, {{...opis, get() {{
                    if (window.sprPola.includes(this)) console.log('odczyt pola ' + ['rodzaj', 'litry'][window.sprPola.indexOf(this)]);
                    return opis.get.call(this);
                }}}});
            }}"""),
        ("klik", PRZYCISK, "OBLICZ"),
        ("js", "window.sprPola = [];"),
    ])


def _koszt(strona, wartosc):
    """Czy skrypt wyświetlił (na stronie, w alercie lub w konsoli) podany koszt?"""
    wzor = re.compile(rf"(?<![\d.,]){wartosc}(?:[.,]0+)?(?![.,]?\d)")
    return ktorykolwiek(html_tekst(strona, None, wzor), js_komunikat(strona, wzor), js_komunikat(strona, wzor, konsola=True))


s_benzyna = _oblicz(1, 12)  # 48 zł
s_olej = _oblicz(2, 12)  # 42 zł
s_inny = _oblicz(3, 12)  # 0 zł

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "Przynajmniej jedna z grafik home.png / znak.png przeskalowana do 80x80 px (±2 px wys.)",
    ktorykolwiek(
        wszystkie(obraz("home.png", szerokosc=80), obraz("home.png", wysokosc=80, tolerancja=2)),
        wszystkie(obraz("znak.png", szerokosc=80), obraz("znak.png", wysokosc=80, tolerancja=2)),
    ),
)
kryterium(
    "R.2.2",
    "Grafika samochod.png ma przezroczyste tło (PNG)",
    obraz("samochod.png", przezroczyste=True, format="PNG"),
)
kryterium(
    "R.2.3",
    "Pliki stacja.html i obliczenia.html istnieją; na min. jednej DOCTYPE HTML5, lang='pl', charset",
    wszystkie(
        pliki_istnieja("stacja.html", "obliczenia.html"),
        ktorykolwiek(html5("stacja.html"), html5("obliczenia.html")),
    ),
)
kryterium(
    "R.2.4",
    "Tytuł przynajmniej jednej strony: 'Stacja paliw'",
    ktorykolwiek(html_tytul("stacja.html", "Stacja paliw"), html_tytul("obliczenia.html", "Stacja paliw")),
)
kryterium(
    "R.2.5",
    "Podział strony na 5 bloków (baner, menu, lewy, prawy, stopka) ze znacznikami sekcji",
    ktorykolwiek(
        wszystkie(
            html_element(b_baner_s, "h1"),
            html_element(b_menu_s, "a"),
            html_element(b_lewy_s, "h2"),
            html_element(b_prawy_s, "img"),
            html_element(b_stopka_s, "p"),
            _osobne_bloki(b_baner_s, b_menu_s, b_lewy_s, b_prawy_s, b_stopka_s),
        ),
        wszystkie(
            html_element(b_baner_o, "h1"),
            html_element(b_menu_o, "a"),
            html_element(b_lewy_o, "h2"),
            html_element(b_prawy_o, "img"),
            html_element(b_stopka_o, "p"),
            _osobne_bloki(b_baner_o, b_menu_o, b_lewy_o, b_prawy_o, b_stopka_o),
        ),
    ),
)
kryterium(
    "R.2.6",
    "Nagłówki h1 ('Całodobowa stacja paliw'), h2 i paragraf 'Stronę opracował:' w stopce",
    ktorykolwiek(
        wszystkie(
            html_tekst(b_baner_s, "h1", "Całodobowa stacja paliw"),
            html_tekst(b_lewy_s, "h2", "Godziny otwarcia stacji"),
            html_podpis(b_stopka_s, "p", "Stronę opracował:"),
        ),
        wszystkie(
            html_tekst(b_baner_o, "h1", "Całodobowa stacja paliw"),
            html_tekst(b_lewy_o, "h2", "Orientacyjny koszt paliwa"),
            html_podpis(b_stopka_o, "p", "Stronę opracował:"),
        ),
    ),
)
kryterium(
    "R.2.7",
    "Na stacja.html tabela 3x3 z godzinami otwarcia (table, tr, td)",
    wszystkie(
        html_tabela("stacja.html", wierszy=3, kolumn=3, wymagaj_td=True),
        html_wiersze_tabeli(
            "stacja.html",
            [("Dzień", "Od", "Do"), (re.compile(r"^pn\s*[-–—]\s*sb", re.I), ["6:00", "06:00"], "24:00"), ("Nd", ["7:00", "07:00"], "24:00")],
        ),
    ),
)
kryterium(
    "R.2.8",
    "W bloku menu obrazy home.png i znak.png, w bloku prawym obraz samochod (JPG lub PNG)",
    ktorykolwiek(
        wszystkie(
            html_atrybut(b_menu_s, "img", "src", "home.png"),
            html_atrybut(b_menu_s, "img", "src", "znak.png"),
            html_atrybut(b_prawy_s, "img", "src", ("samochod.png", "samochod.jpg")),
        ),
        wszystkie(
            html_atrybut(b_menu_o, "img", "src", "home.png"),
            html_atrybut(b_menu_o, "img", "src", "znak.png"),
            html_atrybut(b_prawy_o, "img", "src", ("samochod.png", "samochod.jpg")),
        ),
    ),
)
kryterium(
    "R.2.9",
    "Obraz samochod ma tekst alternatywny 'samochód'",
    ktorykolwiek(
        html_atrybut(b_prawy_s, "img[src^='samochod.']", "alt", "samochód", tolerancyjnie=True),
        html_atrybut(b_prawy_o, "img[src^='samochod.']", "alt", "samochód", tolerancyjnie=True),
    ),
)
kryterium(
    "R.2.10",
    "Na obliczenia.html w bloku lewym dwa pola edycyjne oraz przycisk 'OBLICZ'",
    wszystkie(
        html_element(b_lewy_o, "input:not([type='button']):not([type='submit'])", min_ile=2),
        ktorykolwiek(
            html_tekst(b_lewy_o, "button", "OBLICZ"),
            html_atrybut(b_lewy_o, "input[type='button'], input[type='submit']", "value", "OBLICZ", tolerancyjnie=True),
        ),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "Kliknięcie home.png otwiera stacja.html, a znak.png otwiera obliczenia.html",
    ktorykolwiek(
        wszystkie(
            html_link("stacja.html", href="stacja.html", zawiera_img="home.png"),
            html_link("stacja.html", href="obliczenia.html", zawiera_img="znak.png"),
        ),
        wszystkie(
            html_link("obliczenia.html", href="stacja.html", zawiera_img="home.png"),
            html_link("obliczenia.html", href="obliczenia.html", zawiera_img="znak.png"),
        ),
    ),
)
kryterium(
    "R.3.3",
    "Odnośnik 'Pobierz dokumenty' prowadzi do kwerendy.txt",
    ktorykolwiek(
        html_link("stacja.html", href="kwerendy.txt", tekst="Pobierz dokumenty"),
        html_link("obliczenia.html", href="kwerendy.txt", tekst="Pobierz dokumenty"),
    ),
)
kryterium(
    "R.3.4",
    "Po kliknięciu OBLICZ wywoływana jest funkcja ze skryptu",
    wszystkie(
        html_zdarzenie("obliczenia.html", "button, input[type='button'], input[type='submit']", "onclick", istnieje_funkcja=True),
        js_funkcja("obliczenia.html"),
        js_bez_bledow(s_benzyna),
    ),
)
kryterium(
    "R.3.5",
    "Przynajmniej jedno pole edycyjne na obliczenia.html jest typu numerycznego",
    html_element("obliczenia.html", "input[type='number']", min_ile=1),
)
kryterium(
    "R.3.6",
    "Działające połączenie z styl2.css, formatowanie jedynie z tego arkusza",
    ktorykolwiek(
        html_arkusz_css("stacja.html", "styl2.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css("obliczenia.html", "styl2.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "*: font-family Cambria i text-align center",
    wszystkie(
        css("styl2.css", "*", "font-family", "Cambria"),
        css("styl2.css", "*", "text-align", "center"),
    ),
)
kryterium(
    "R.4.2",
    "Tło: baner i stopka rgb(120,0,46), menu i prawy rgb(173,20,87), lewy Snow",
    wszystkie(
        css_dla("styl2.css", b_baner_s, "background-color", "rgb(120, 0, 46)"),
        css_dla("styl2.css", b_stopka_s, "background-color", "rgb(120, 0, 46)"),
        css_dla("styl2.css", b_menu_s, "background-color", "rgb(173, 20, 87)"),
        css_dla("styl2.css", b_prawy_s, "background-color", "rgb(173, 20, 87)"),
        css_dla("styl2.css", b_lewy_s, "background-color", "Snow"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki: baner i stopka biały, lewy OliveDrab, selektor a YellowGreen",
    wszystkie(
        css_dla("styl2.css", b_baner_s, "color", "white"),
        css_dla("styl2.css", b_stopka_s, "color", "white"),
        css_dla("styl2.css", b_lewy_s, "color", "OliveDrab"),
        css("styl2.css", "a", "color", "YellowGreen"),
    ),
)
kryterium(
    "R.4.4",
    "Szerokość: lewy 60%, prawy 40%, selektor table 90%",
    wszystkie(
        css_dla("styl2.css", b_lewy_s, "width", "60%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_prawy_s, "width", "40%", akceptuj_flex_grid=True),
        css("styl2.css", "table", "width", "90%"),
    ),
)
kryterium(
    "R.4.5",
    "Wysokość: blok lewy i prawy 322px",
    wszystkie(
        css_dla("styl2.css", b_lewy_s, "height", "322px"),
        css_dla("styl2.css", b_prawy_s, "height", "322px"),
    ),
)
kryterium(
    "R.4.6",
    "padding: 5px baner/stopka, 10px obraz samochodu, 0 50px selektor a; margin 40px obraz samochodu",
    wszystkie(
        css_dla("styl2.css", b_baner_s, "padding", "5px"),
        css_dla("styl2.css", b_stopka_s, "padding", "5px"),
        css_dla("styl2.css", b_prawy_s, "padding", "10px", selektor_html="img"),
        css_dla("styl2.css", b_prawy_s, "margin", "40px", selektor_html="img"),
        css("styl2.css", "a", "padding-top", "0"),
        css("styl2.css", "a", "padding-bottom", "0"),
        css("styl2.css", "a", "padding-left", "50px"),
        css("styl2.css", "a", "padding-right", "50px"),
    ),
)
kryterium(
    "R.4.7",
    "text-align left dla bloków menu i lewego",
    wszystkie(
        css_dla("styl2.css", b_menu_s, "text-align", "left"),
        css_dla("styl2.css", b_lewy_s, "text-align", "left"),
    ),
)
kryterium(
    "R.4.8",
    "font-size 150% dla banera i stopki",
    wszystkie(
        css_dla("styl2.css", b_baner_s, "font-size", "150%"),
        css_dla("styl2.css", b_stopka_s, "font-size", "150%"),
    ),
)
kryterium(
    "R.4.9",
    "Selektory table i td: border 1px solid OliveDrab",
    wszystkie(
        css("styl2.css", "table", "border", "1px solid OliveDrab"),
        css("styl2.css", "td", "border", "1px solid OliveDrab"),
    ),
)
kryterium(
    "R.4.10",
    "Obraz samochodu :hover: border 1px dotted YellowGreen",
    css_dla("styl2.css", b_prawy_s, "border", "1px dotted YellowGreen", selektor_html="img", pseudoklasa="hover"),
)

# R.5 Skrypt JavaScript
kryterium(
    "R.5.1",
    "Skrypt JS podpięty do obliczenia.html i zawiera instrukcje JavaScript",
    wszystkie(html_skrypt("obliczenia.html"), js_istnieje("obliczenia.html")),
)
kryterium(
    "R.5.2",
    "Skrypt pobiera wartości z obu pól edycyjnych (.value)",
    wszystkie(*(js_komunikat(s_benzyna, f"odczyt pola {pole}", konsola=True, dokladnie=True) for pole in ("rodzaj", "litry"))),
)
kryterium(
    "R.5.3",
    "Koszt paliwa = litry * 4 (rodzaj=1) lub litry * 3.5 (rodzaj=2)",
    wszystkie(_koszt(s_benzyna, 48), _koszt(s_olej, 42)),
)
kryterium("R.5.4", "Dla rodzaju paliwa innego niż 1 lub 2 koszt paliwa = 0", _koszt(s_inny, 0))
kryterium(
    "R.5.5",
    "Wyświetlenie wyniku pod przyciskiem OBLICZ wg wzoru 'koszt paliwa: <wartość> zł'",
    wszystkie(*(
        html_tekst_po(s, PRZYCISK, re.compile(rf"koszt paliwa:? ?{ile}(?:[.,]0+)? ?z[łl]", re.I))
        for s, ile in ((s_benzyna, 48), (s_olej, 42), (s_inny, 0))
    )),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
