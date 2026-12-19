import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-06-08", baza="klienci")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy klienci udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: imie i nazwisko osób urodzonych po 2000 r. (3 rekordy)",
    zapytanie(
        1,
        wierszy=3,
        kolumn=2,
        nazwy_kolumn=["imie", "nazwisko"],
        wszystkie_wiersze=[
            ("Anna", "Kowalewska"),
            ("Ewa", "Kowalska"),
            ("Andrzej", "Nowak"),
        ],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: unikalne nazwy miast rosnąco (Kraków, Poznań, Warszawa, Wrocław)",
    zapytanie(
        2,
        wierszy=4,
        kolumn=1,
        wszystkie_wiersze=[
            ("Kraków",),
            ("Poznań",),
            ("Warszawa",),
            ("Wrocław",),
        ],
        kolejnosc=True,
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: imie, nazwisko i numer telefonu (9 rekordów, po 2 dla Anny Kowalewskiej i Anny Nowak)",
    zapytanie(
        3,
        wierszy=9,
        kolumn=3,
        zawiera_wiersz=[
            ("Anna", "Kowalewska", "111222333"),
            ("Anna", "Kowalewska", "223344556"),
            ("Anna", "Nowak", "223344555"),
            ("Anna", "Nowak", "123456789"),
        ],
    ),
)


def _kolumna_po_numer(wiersze):
    nazwy = [str(r[0]).lower() for r in wiersze]
    if "numermieszkania" not in nazwy or "numer" not in nazwy:
        return False, f"brak kolumny numerMieszkania lub numer w tabeli adresy: {nazwy}"
    if nazwy.index("numermieszkania") != nazwy.index("numer") + 1:
        return False, f"kolumna numerMieszkania nie znajduje się bezpośrednio po numer: {nazwy}"
    return True, ""


kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie kolumny numerMieszkania typu całkowitego do adresy po kolumnie numer",
    wszystkie(
        zapytanie(4),
        sql_tabela_istnieje("adresy", kolumny={"numerMieszkania": "int"}),
        sql_sprawdz("SHOW COLUMNS FROM adresy", warunek_wierszy=_kolumna_po_numer),
    ),
)

# Bloki strony
b_baner = blok("rejestracja.html", selektor="header")
b_stopka = blok("rejestracja.html", selektor="footer")
b_boczny = blok("rejestracja.html", zawiera_tekst="Sprawdź promocje")
b_glowny = blok("rejestracja.html", selektor="main")
if b_glowny.tag is None:
    b_glowny = blok("rejestracja.html", zawiera_tekst="Klient")
b_k1 = blok("rejestracja.html", zawiera_tekst="Data urodzenia")
b_k2 = blok("rejestracja.html", zawiera_tekst="Ulica")
b_k3 = blok("rejestracja.html", zawiera_tekst="Numer komórkowy")
bloki_kontrolek = [b_k1, b_k2, b_k3]


def _znajdz_pasek_postepu():
    s, blad = sprawdzarka._wczytaj_strone("rejestracja.html")
    if blad:
        return ElementRef(None, None, "pasek postępu"), ElementRef(None, None, "pasek wewnętrzny")
    body = s.soup.body or s.soup
    for el in body.find_all(["section", "div", "aside"]):
        if el.get_text(strip=True):
            continue
        if el.find(["img", "table", "input", "button"]):
            continue
        dzieci = [d for d in el.find_all(["section", "div"], recursive=False) if not d.get_text(strip=True)]
        if len(dzieci) == 1:
            return ElementRef(s, el, "blok paska postępu"), ElementRef(s, dzieci[0], "wewnętrzny pasek postępu")
    return ElementRef(s, None, "blok paska postępu"), ElementRef(s, None, "wewnętrzny pasek postępu")


b_pasek, b_pasek_wew = _znajdz_pasek_postepu()

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "obraz.png przeskalowano do wysokości 200 px, jest przezroczysty (format PNG)",
    obraz("obraz.png", wysokosc=200, przezroczyste=True, format="PNG"),
)
kryterium(
    "R.2.2",
    "rejestracja.html: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(plik_istnieje("rejestracja.html"), html5("rejestracja.html")),
)
kryterium("R.2.3", "Tytuł strony 'Sklep - rejestracja'", html_tytul("rejestracja.html", "Sklep - rejestracja"))
kryterium(
    "R.2.4",
    "Podział strony na bloki (boczny, baner, główny, pasek postępu, stopka) ze znacznikami semantycznymi",
    wszystkie(
        html_semantyczne("rejestracja.html", ["header", "footer"]),
        ktorykolwiek(
            html_semantyczne("rejestracja.html", ["aside"]),
            html_semantyczne("rejestracja.html", ["section"]),
            html_semantyczne("rejestracja.html", ["main"]),
        ),
        (b_pasek.tag is not None, "nie znaleziono bloku paska postępu z pustym blokiem wewnętrznym"),
    ),
)
kryterium(
    "R.2.5",
    "Nagłówki h2 ('Sprawdź promocje'), h1 ('Zarejestruj się w sklepie'), h4 w stopce",
    wszystkie(
        html_tekst(b_boczny, "h2", "Sprawdź promocje"),
        html_tekst(b_baner, "h1", "Zarejestruj się w sklepie"),
        html_tekst(b_stopka, "h4", "Rejestrację do sklepu wykonał:"),
    ),
)
kryterium(
    "R.2.6",
    "W bloku bocznym obraz 'obraz' (PNG/JPG) z alt='promocje'",
    wszystkie(
        ktorykolwiek(
            html_atrybut(b_boczny, "img", "src", "obraz.png"),
            html_atrybut(b_boczny, "img", "src", "obraz.jpg"),
        ),
        html_atrybut(b_boczny, "img", "alt", "promocje", tolerancyjnie=True),
    ),
)
kryterium(
    "R.2.7",
    "W bloku bocznym tabela (co?, ile taniej?, ubrania 15%, buty 25%) z <th> i <td>",
    wszystkie(
        html_tabela(b_boczny, wierszy=3, kolumn=2, wymagaj_th=True, wymagaj_td=True),
        html_tekst(b_boczny, "table th", ["co?", "ile taniej?"]),
        html_tekst(b_boczny, "table td", ["ubrania", "15%", "buty", "25%"]),
    ),
)
SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"
kryterium(
    "R.2.8",
    "W bloku głównym trzy przyciski: 'Klient', 'Adres', 'Kontakt'",
    wszystkie(
        ktorykolwiek(
            html_tekst(b_glowny, "button", "Klient"),
            html_atrybut(b_glowny, "input[type='button'], input[type='submit']", "value", "Klient", tolerancyjnie=True),
        ),
        ktorykolwiek(
            html_tekst(b_glowny, "button", "Adres"),
            html_atrybut(b_glowny, "input[type='button'], input[type='submit']", "value", "Adres", tolerancyjnie=True),
        ),
        ktorykolwiek(
            html_tekst(b_glowny, "button", "Kontakt"),
            html_atrybut(b_glowny, "input[type='button'], input[type='submit']", "value", "Kontakt", tolerancyjnie=True),
        ),
    ),
)
kryterium(
    "R.2.9",
    "W bloku głównym 3 bloki, w każdym co najmniej jedno pole edycyjne i podpis w <p>",
    wszystkie(
        *(
            wszystkie(
                html_element(bk, "input", min_ile=1),
                html_element(bk, "p", min_ile=1),
            )
            for bk in bloki_kontrolek
        )
    ),
)
kryterium(
    "R.2.10",
    "W trzecim bloku przycisk 'Zatwierdź dane'",
    ktorykolwiek(
        html_tekst(b_k3, "button", "Zatwierdź dane"),
        html_atrybut(b_k3, "input[type='button'], input[type='submit']", "value", "Zatwierdź dane", tolerancyjnie=True),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")


def _ile_pol_tekstowych(blok_ref):
    if blok_ref.tag is None:
        return 0
    return sum(
        1 for el in blok_ref.tag.find_all("input")
        if (el.get("type") or "text").strip().lower() == "text"
    )


kryterium(
    "R.3.2",
    "1. blok: 2 pola tekstowe, 1 pole typu date oraz placeholder 'Wpisz dane...'",
    wszystkie(
        (_ile_pol_tekstowych(b_k1) == 2, f"w 1. bloku znaleziono {_ile_pol_tekstowych(b_k1)} pól tekstowych, oczekiwano 2"),
        html_element(b_k1, "input[type='date']", dokladnie=1),
        html_atrybut(b_k1, "input", "placeholder", "Wpisz dane...", tolerancyjnie=True),
    ),
)
kryterium(
    "R.3.3",
    "2. blok: 2 pola tekstowe i 1 pole typu number",
    wszystkie(
        (_ile_pol_tekstowych(b_k2) == 2, f"w 2. bloku znaleziono {_ile_pol_tekstowych(b_k2)} pól tekstowych, oczekiwano 2"),
        html_element(b_k2, "input[type='number']", dokladnie=1),
    ),
)
kryterium(
    "R.3.4",
    "3. blok: 1 pole typu tel i 1 pole typu checkbox",
    wszystkie(
        html_element(b_k3, "input[type='tel']", dokladnie=1),
        html_element(b_k3, "input[type='checkbox']", dokladnie=1),
    ),
)
kryterium(
    "R.3.5",
    "Co najmniej jedno pole edycyjne ma zdarzenie onblur/onfocusout z przypisaną funkcją",
    wszystkie(
        ktorykolwiek(
            html_zdarzenie("rejestracja.html", "input", "onblur"),
            html_zdarzenie("rejestracja.html", "input", "onfocusout"),
        ),
        js_funkcja("rejestracja.html"),
    ),
)
kryterium(
    "R.3.6",
    "Co najmniej jeden przycisk zakładek ma zdarzenie onclick z przypisaną funkcją",
    wszystkie(
        html_zdarzenie(b_glowny, SEL_PRZYCISK, "onclick"),
        js_funkcja("rejestracja.html"),
    ),
)
kryterium(
    "R.3.7",
    "Przycisk zatwierdzenia danych ma zdarzenie onclick z przypisaną funkcją",
    wszystkie(
        html_zdarzenie(b_k3, SEL_PRZYCISK, "onclick"),
        js_funkcja("rejestracja.html"),
    ),
)
kryterium(
    "R.3.8",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css("rejestracja.html", "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Cambria", css("styl.css", "*", "font-family", "Cambria"))
kryterium(
    "R.4.2",
    "Tło: Linen (body), SteelBlue (boczny, baner, stopka, przyciski), LightGrey (pasek), LightBlue (bloki kontrolek)",
    wszystkie(
        css("styl.css", "body", "background-color", "Linen"),
        css_dla("styl.css", b_boczny, "background-color", "SteelBlue"),
        css_dla("styl.css", b_baner, "background-color", "SteelBlue"),
        css_dla("styl.css", b_stopka, "background-color", "SteelBlue"),
        css_dla("styl.css", b_glowny, "background-color", "SteelBlue", selektor_html=SEL_PRZYCISK),
        css_dla("styl.css", b_pasek, "background-color", "LightGrey"),
        *(css_dla("styl.css", bk, "background-color", "LightBlue") for bk in bloki_kontrolek),
    ),
)
kryterium(
    "R.4.3",
    "Biały kolor czcionki dla bocznego, banera, stopki i przycisków",
    wszystkie(
        css_dla("styl.css", b_boczny, "color", "white"),
        css_dla("styl.css", b_baner, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white"),
        css_dla("styl.css", b_glowny, "color", "white", selektor_html=SEL_PRZYCISK),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość: boczny 510px, baner 80px, główny 400px, pasek postępu 30px",
    wszystkie(
        css_dla("styl.css", b_boczny, "height", "510px"),
        css_dla("styl.css", b_baner, "height", "80px"),
        css_dla("styl.css", b_glowny, "height", "400px"),
        ktorykolwiek(
            css_dla("styl.css", b_pasek_wew, "height", "30px"),
            css_dla("styl.css", b_pasek, "height", "30px"),
        ),
    ),
)
kryterium(
    "R.4.5",
    "Szerokość: boczny 25%, baner/główny/pasek 73%, przyciski 20%, tabela 100%",
    wszystkie(
        css_dla("styl.css", b_boczny, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_baner, "width", "73%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_glowny, "width", "73%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_pasek, "width", "73%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_glowny, "width", "20%", selektor_html=SEL_PRZYCISK),
        css_dla("styl.css", b_boczny, "width", "100%", selektor_html="table"),
    ),
)
kryterium(
    "R.4.6",
    "text-align center (boczny, baner, stopka) oraz font-size 130% dla przycisków",
    wszystkie(
        css_dla("styl.css", b_boczny, "text-align", "center"),
        css_dla("styl.css", b_baner, "text-align", "center"),
        css_dla("styl.css", b_stopka, "text-align", "center"),
        css_dla("styl.css", b_glowny, "font-size", "130%", selektor_html=SEL_PRZYCISK),
    ),
)
kryterium(
    "R.4.7",
    "padding 15px (przyciski), 10px (bloki kontrolek); margin boczny 0 1%, przyciski top 30px, kontrolki right 80px, pasek bottom 10px",
    wszystkie(
        css_dla("styl.css", b_glowny, "padding", "15px", selektor_html=SEL_PRZYCISK),
        *(css_dla("styl.css", bk, "padding", "10px") for bk in bloki_kontrolek),
        css_dla("styl.css", b_boczny, "margin-top", "0"),
        css_dla("styl.css", b_boczny, "margin-bottom", "0"),
        css_dla("styl.css", b_boczny, "margin-left", "1%"),
        css_dla("styl.css", b_boczny, "margin-right", "1%"),
        css_dla("styl.css", b_glowny, "margin-top", "30px", selektor_html=SEL_PRZYCISK),
        *(css_dla("styl.css", bk, "margin-right", "80px") for bk in bloki_kontrolek),
        css_dla("styl.css", b_pasek, "margin-bottom", "10px"),
    ),
)
kryterium(
    "R.4.8",
    "Blok boczny: box-shadow 4px 4px 5px DimGray",
    css_dla("styl.css", b_boczny, "box-shadow", "4px 4px 5px DimGray"),
)
kryterium(
    "R.4.9",
    "Obramowanie tabeli 1px dotted Navy oraz brak obramowania dla przycisków",
    wszystkie(
        css_dla("styl.css", b_boczny, "border", "1px dotted Navy", selektor_html="table"),
        ktorykolwiek(
            css_dla("styl.css", b_glowny, "border", "none", selektor_html=SEL_PRZYCISK),
            css_dla("styl.css", b_glowny, "border", "0", selektor_html=SEL_PRZYCISK),
            css_dla("styl.css", b_glowny, "border-style", "none", selektor_html=SEL_PRZYCISK),
            css_dla("styl.css", b_glowny, "border-width", "0", selektor_html=SEL_PRZYCISK),
        ),
    ),
)
kryterium(
    "R.4.10",
    "Hover na przycisku zmienia tło na Navy",
    css_dla("styl.css", b_glowny, "background-color", "Navy", selektor_html=SEL_PRZYCISK, pseudoklasa="hover"),
)

# R.5 Skrypt
kryterium(
    "R.5.1",
    "Skrypt JavaScript podpięty i zawiera instrukcje JS",
    wszystkie(html_skrypt("rejestracja.html"), js_istnieje("rejestracja.html")),
)
kryterium(
    "R.5.2",
    "W stanie początkowym pasek postępu ma szerokość 4% (w CSS lub skrypcie)",
    ktorykolwiek(
        css_dla("styl.css", b_pasek_wew, "width", "4%"),
        js_zawiera("rejestracja.html", r"\b4\b", regex=True),
    ),
)
recznie("R.5.3", "Po opuszczeniu pola edycyjnego pasek postępu zwiększa swoją szerokość o 12%")
kryterium(
    "R.5.4",
    "Szerokość paska postępu ograniczona warunkiem do maks. 100%",
    wszystkie(
        js_zawiera("rejestracja.html", r"\b100\b", regex=True),
        js_zawiera("rejestracja.html", r"\bif\s*\(|Math\.min|\?", regex=True),
    ),
)
kryterium(
    "R.5.5",
    "W stanie początkowym widoczny 1. blok kontrolek, a 2. i 3. ukryte (CSS lub skrypt)",
    ktorykolwiek(
        wszystkie(
            ktorykolwiek(
                css_dla("styl.css", b_k2, "display", "none"),
                css_dla("styl.css", b_k2, "visibility", "hidden"),
            ),
            ktorykolwiek(
                css_dla("styl.css", b_k3, "display", "none"),
                css_dla("styl.css", b_k3, "visibility", "hidden"),
            ),
        ),
        js_zawiera("rejestracja.html", r"\.style\.(?:display|visibility)", regex=True),
    ),
)
recznie("R.5.6", "Kliknięcie przycisku zakładki pokazuje odpowiadający blok, a pozostałe ukrywa")
recznie("R.5.7", "Kliknięcie przycisku zatwierdzającego wyświetla w konsoli wartości wpisane w pola")
kryterium(
    "R.5.8",
    "W funkcji zatwierdzającej odwołania do pól edycyjnych i pola wyboru oraz wypisanie w konsoli",
    wszystkie(
        js_zawiera("rejestracja.html", r"document\.(getElementById|querySelector|getElementsBy)", regex=True),
        js_zawiera("rejestracja.html", "console.log"),
    ),
)
recznie("R.5.9", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
