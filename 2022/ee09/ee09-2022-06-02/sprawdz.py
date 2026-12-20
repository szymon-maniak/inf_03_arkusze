import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2022-06-02", baza="sklep", import_sql="sklep.sql")

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z sklep.sql do bazy sklep udokumentowany plikiem import.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: imie, nazwisko, miasto klientów z Legionowa i Warszawy (4 rekordy)",
    zapytanie(
        1,
        wierszy=4,
        kolumn=3,
        nazwy_kolumn=["imie", "nazwisko", "miasto"],
        zawiera_wiersz=[
            ("Piotr", "Górski", "Legionowo"),
            ("Adam", "Binder", "Warszawa"),
            ("Robert", "Halicki", "Warszawa"),
            ("Alicja", "Warkowska", "Legionowo"),
        ],
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa produktów o cenie brutto > 500 (5 rekordów)",
    zapytanie(
        2,
        wierszy=5,
        kolumn=1,
        nazwy_kolumn=["nazwa"],
        warunek_wierszy=lambda w: (
            {str(r[0]) for r in w} == {"Corei5-7400", "Goodram", "HyperX", "Patriot", "Kingston SSD"},
            f"nazwy: {[r[0] for r in w]}",
        ),
    ),
)


def _srednie(w):
    oczekiwane = {"Procesory": 520, "Płyty_główne": 365, "Pamięci": 602, "Dyski": 376.5}
    akt = {str(r[0]): float(r[1]) for r in w}
    if set(akt) != set(oczekiwane):
        return False, f"kategorie {sorted(akt)}"
    for k, v in oczekiwane.items():
        if abs(akt[k] - v) > 1:
            return False, f"średnia dla {k} to {akt[k]}, oczekiwano ok. {v}"
    return True, ""


kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa kategorii i średnia cena brutto (Procesory 520, Płyty_główne 365, Pamięci 602, Dyski 376/377)",
    zapytanie(3, wierszy=4, kolumn=2, warunek_wierszy=_srednie),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: id_zam, ilosc, wartosc, nazwa dla klienta o id 2 (zamówienia 3, 4, 11)",
    zapytanie(
        4,
        wierszy=3,
        kolumn=4,
        nazwy_kolumn=["id_zam", "ilosc", "wartosc", "nazwa"],
        warunek_wierszy=lambda w: (
            {int(r[0]) for r in w} == {3, 4, 11},
            f"id zamówień: {[r[0] for r in w]}",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = "kolory.html"

b_baner1 = blok(s, zawiera_selektor="h1")
b_baner2 = blok(s, zawiera_selektor="ul")
b_glowny = blok(s, zawiera_selektor="table")
b_stopka = blok(s, zawiera_tekst="Autor:")
b_kontener = rodzic(b_baner1, "kontener całej strony")
b_body = blok(s, selektor="body")

kryterium(
    "R.2.1",
    "Obraz kolory.jpg: szerokość 500 px, wysokość 75 px (±10 px), JPEG",
    wszystkie(
        obraz("kolory.jpg", szerokosc=500, tolerancja=0, format="JPEG"),
        obraz("kolory.jpg", wysokosc=75, tolerancja=10),
    ),
)

kryterium("R.2.2", "Witrynę zapisano w pliku kolory.html", plik_istnieje("kolory.html"))

kryterium("R.2.3", "Kodowanie polskich znaków, <!DOCTYPE html> i język polski (lang='pl')", html5(s))

kryterium("R.2.4", "Tytuł strony: Pomocnik CSS", html_tytul(s, "Pomocnik CSS"))

kryterium(
    "R.2.5",
    "Kontener całej strony z dwoma blokami banera, blokiem głównym i stopką (znaczniki sekcji)",
    wszystkie(
        (b_kontener.tag is not None, "brak kontenera całej strony (bloku nadrzędnego banerów)"),
        html_element(b_kontener, "footer"),
        html_element(b_kontener, "main, section, div, article", min_ile=3),
        (b_baner1.tag is not b_baner2.tag, "oba banery są w tym samym bloku"),
        (b_glowny.tag is not None and b_glowny.tag is not b_baner1.tag, "brak bloku głównego"),
        html_tekst(b_stopka, None, "Autor:"),
    ),
)

kryterium(
    "R.2.6",
    "Baner 1: h1 'Pomocnik CSS'; blok główny: h2 'Podaj składową H koloru w kodzie HSL' i paragraf",
    wszystkie(
        html_tekst(b_baner1, "h1", "Pomocnik CSS"),
        html_tekst(b_glowny, "h2", "Podaj składową H koloru w kodzie HSL"),
        html_element(b_glowny, "p", min_ile=1),
    ),
)

kryterium(
    "R.2.7",
    "W drugim bloku banera lista punktowana (<ul>, <li>): Kolory, Czcionki, Style CSS, Pomoc",
    wszystkie(
        html_element(b_baner2, "ul li", dokladnie=4),
        html_tekst(b_baner2, "ul li", ["Kolory", "Czcionki", "Style CSS", "Pomoc"]),
    ),
)

kryterium(
    "R.2.8",
    "W bloku głównym obraz kolory.jpg z tekstem alternatywnym 'Przestrzeń barw HSL'",
    wszystkie(
        html_atrybut(b_glowny, "img", "src", "kolory.jpg"),
        html_atrybut(b_glowny, "img", "alt", "Przestrzeń barw HSL"),
    ),
)

kryterium(
    "R.2.9",
    "W bloku głównym tabela 4 kolumny × 2 wiersze, pierwszy wiersz połączony (colspan='4'); <table>, <tr>, <td>",
    wszystkie(
        html_tabela(b_glowny, wierszy=2, wymagaj_td=True),
        html_atrybut(b_glowny, "table tr:nth-of-type(1) td", "colspan", "4"),
        html_element(b_glowny, "table tr:nth-of-type(2) td", dokladnie=4),
    ),
)

kryterium(
    "R.2.10",
    "W bloku głównym pole edycyjne i przycisk",
    wszystkie(
        html_element(b_glowny, "input", min_ile=1),
        html_element(b_glowny, "button, input[type='button'], input[type='submit']", min_ile=1),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu (dwa banery obok siebie, blok główny, stopka)")

kryterium(
    "R.3.2",
    "Odnośnik Kolory prowadzi do kolory.html",
    html_link(b_baner2, tekst="Kolory", href="kolory.html"),
)

kryterium(
    "R.3.3",
    "Odnośnik Czcionki prowadzi do czcionki.html lub Style CSS do style.html",
    ktorykolwiek(
        wszystkie(html_link(b_baner2, tekst="Czcionki", href="czcionki.html"), plik_istnieje("czcionki.html")),
        wszystkie(html_link(b_baner2, tekst="Style CSS", href="style.html"), plik_istnieje("style.html")),
    ),
)

kryterium(
    "R.3.4",
    "Odnośnik Pomoc otwiera https://www.w3schools.com/css/ w osobnej karcie (target='_blank')",
    wszystkie(
        html_link(b_baner2, tekst="Pomoc", href="https://www.w3schools.com/css/"),
        html_atrybut(b_baner2, "a[href*='w3schools.com/css']", "target", "_blank"),
    ),
)

kryterium(
    "R.3.5",
    "Dla przycisku zdefiniowano obsługę zdarzenia kliknięcia",
    html_zdarzenie(s, "button, input[type='button'], input[type='submit']", "onclick"),
)

kryterium(
    "R.3.6",
    "Pole edycyjne typu numerycznego z max='360' i placeholder='0 – 360'",
    wszystkie(
        html_atrybut(b_glowny, "input", "type", "number"),
        html_atrybut(b_glowny, "input[type='number']", "max", "360"),
        html_atrybut(b_glowny, "input[type='number']", "placeholder", ["0 – 360", "0 - 360", "0-360", "0 – 360"], tolerancyjnie=True),
    ),
)

kryterium(
    "R.3.7",
    "Zewnętrzny arkusz styl2.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl2.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

def _kontener_lub_body(wlasciwosc, wartosc):
    return ktorykolwiek(
        css_dla("styl2.css", b_kontener, wlasciwosc, wartosc),
        css_dla("styl2.css", b_body, wlasciwosc, wartosc),
    )


kryterium(
    "R.4.1",
    "Krój czcionki Helvetica, sans-serif dla kontenera całej strony lub body",
    _kontener_lub_body("font-family", "Helvetica, sans-serif"),
)

kryterium(
    "R.4.2",
    "Tło Linen (kontener lub body) oraz czarne dla obu banerów i stopki",
    wszystkie(
        _kontener_lub_body("background-color", "Linen"),
        css_dla("styl2.css", b_baner1, "background-color", "black"),
        css_dla("styl2.css", b_baner2, "background-color", "black"),
        css_dla("styl2.css", b_stopka, "background-color", "black"),
    ),
)

kryterium(
    "R.4.3",
    "Kolor czcionki #222 (kontener lub body), biały dla banerów i stopki, #aaa dla odnośnika",
    wszystkie(
        _kontener_lub_body("color", "#222"),
        css_dla("styl2.css", b_baner1, "color", "white"),
        css_dla("styl2.css", b_baner2, "color", "white"),
        css_dla("styl2.css", b_stopka, "color", "white"),
        css_dla("styl2.css", b_baner2, "color", "#aaa", selektor_html="a"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość 100px dla obu banerów; szerokość 90% dla kontenera lub body i 50% dla obu banerów",
    wszystkie(
        css_dla("styl2.css", b_baner1, "height", "100px"),
        css_dla("styl2.css", b_baner2, "height", "100px"),
        _kontener_lub_body("width", "90%"),
        css_dla("styl2.css", b_baner1, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_baner2, "width", "50%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.5",
    "Wyrównanie tekstu do środka dla stopki i selektora td",
    wszystkie(
        css_dla("styl2.css", b_stopka, "text-align", "center"),
        css("styl2.css", "td", "text-align", "center"),
    ),
)

kryterium(
    "R.4.6",
    "Margin: auto (kontener lub body), 40px (table), 10px (li); padding: 20px (blok główny, stopka), 30px (td), 5px (li)",
    wszystkie(
        _kontener_lub_body("margin", "auto"),
        css("styl2.css", "table", "margin", "40px"),
        css("styl2.css", "li", "margin", "10px"),
        css_dla("styl2.css", b_glowny, "padding", "20px"),
        css_dla("styl2.css", b_stopka, "padding", "20px"),
        css("styl2.css", "td", "padding", "30px"),
        css("styl2.css", "li", "padding", "5px"),
    ),
)

kryterium(
    "R.4.7",
    "Pogrubienie dla komórki tabeli (td), brak podkreślenia dla odnośnika",
    wszystkie(
        css("styl2.css", "td", "font-weight", "bold"),
        css_dla("styl2.css", b_baner2, "text-decoration", "none", selektor_html="a"),
    ),
)

kryterium(
    "R.4.8",
    "Dolna linia obramowania 1px solid white dla elementu listy (li)",
    css("styl2.css", "li", "border-bottom", "1px solid white"),
)

kryterium(
    "R.4.9",
    "Dla elementu listy (li) display: inline-block",
    css("styl2.css", "li", "display", "inline-block"),
)

kryterium(
    "R.4.10",
    "Odnośnik :hover: kolor czcionki biały",
    css_dla("styl2.css", b_baner2, "color", "white", selektor_html="a", pseudoklasa=":hover"),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt (JavaScript sprawdzany statycznie w kodzie strony)
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt zapisano w JavaScript i zawiera co najmniej jedną instrukcję",
    wszystkie(html_skrypt(s), js_istnieje(s)),
)

kryterium(
    "R.5.2",
    "Zapisano funkcję wywoływaną po wciśnięciu przycisku",
    wszystkie(
        js_funkcja(s),
        html_zdarzenie(s, "button, input[type='button'], input[type='submit']", "onclick"),
    ),
)

kryterium(
    "R.5.3",
    "Instrukcja pobierania wartości wpisanej w polu edycyjnym",
    js_zawiera(s, r"(getElementById|querySelector|getElementsBy\w+|\.elements)\s*\(.*?\)(\[\d+\])?\s*\.value", regex=True),
)

kryterium(
    "R.5.4",
    "Ustalany jest kolor hsl(<wartość pobrana>, S, 50%), S = 100%, 80%, 60%, 40% lub 20%",
    js_zawiera(s, r"hsl\(.*?\b(100|80|60|40|20)\s*%\s*,\s*50\s*%", regex=True),
)

recznie("R.5.5", "Przynajmniej jeden kolor w formacie hsl widoczny w przeglądarce jako tło dowolnej komórki tabeli")

kryterium(
    "R.5.6",
    "Skrypt ustawia tła komórek: 1. wiersz hsl(H,100%,50%); 2. wiersz hsl(H,80%,50%), (H,60%,50%), (H,40%,50%), (H,20%,50%)",
    wszystkie(*(
        js_zawiera(s, rf"hsl\(.*?\b{n}\s*%\s*,\s*50\s*%", regex=True)
        for n in (100, 80, 60, 40, 20)
    )),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
