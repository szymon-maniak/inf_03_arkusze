import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2023-01-01", baza="malarz")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy malarz udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: cena i pojemność czerwonej farby (30, 3)",
    zapytanie(1, wierszy=1, kolumn=2, wszystkie_wiersze=[(30, 3)]),
)


def _sprawdz_ceny_jednostkowe(wiersze):
    ocz = {
        "bialy": 4.0,
        "czerwony": 10.0,
        "niebieski": 35.0 / 3.0,
        "zolty": 5.5,
        "zielony": 7.5,
        "czarny": 25.0,
        "fioletowy": 64.0 / 3.0,
    }
    mapa = {normalizuj_tekst(r[0]): float(r[1]) for r in wiersze}
    if set(mapa.keys()) != set(ocz.keys()):
        return False, f"oczekiwano kolorów {sorted(ocz.keys())}, otrzymano {sorted(mapa.keys())}"
    for k, v in ocz.items():
        if abs(mapa[k] - v) > 0.6:
            return False, f"dla koloru {k} otrzymano {mapa[k]}, oczekiwano ok. {v:.2f}"
    return True, ""


kryterium(
    "R.1.4",
    "Zapytanie 2: kolor i cena jednego litra farby dla wszystkich 7 farb",
    zapytanie(2, wierszy=7, kolumn=2, warunek_wierszy=_sprawdz_ceny_jednostkowe),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: kolor i liczba puszek dla pomieszczenia 3 (zielony 2, czerwony 2)",
    zapytanie(
        3,
        wierszy=2,
        kolumn=2,
        wszystkie_wiersze=[("zielony", 2), ("czerwony", 2)],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: utworzenie widoku pomieszczenie1 (id_sciany, id_farby, liczba_puszek dla id_pomieszczenia=1)",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SELECT id_sciany, id_farby, liczba_puszek FROM pomieszczenie1",
            wierszy=4,
            zawiera_wiersz=[(1, 1, 3), (2, 3, 2), (3, 1, 3), (4, 1, 2)],
        ),
    ),
)

# Bloki stron
b_baner = blok("mieszamy.html", selektor="header")
b_stopka = blok("mieszamy.html", selektor="footer")
b_lewy = blok("mieszamy.html", zawiera_tekst="Menu")
b_srodkowy_m = blok("mieszamy.html", zawiera_tekst="Barwy i ich pochodne")
b_prawy = blok("mieszamy.html", zawiera_selektor="img[src='obraz.png']")
b_srodkowy_c = blok("cena.html", zawiera_tekst="Zapotrzebowanie na farbę")
SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "obraz.png przeskalowano do dokładnych wymiarów 300x300 px (efekt pikselizacji - wizualnie)",
    obraz("obraz.png", 300, 300, format="PNG"),
)
kryterium(
    "R.2.2",
    "mieszamy.html i cena.html: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(
        plik_istnieje("mieszamy.html"),
        plik_istnieje("cena.html"),
        ktorykolwiek(html5("mieszamy.html"), html5("cena.html")),
    ),
)
kryterium(
    "R.2.3",
    "Tytuł strony 'malarz'",
    ktorykolwiek(html_tytul("mieszamy.html", "malarz"), html_tytul("cena.html", "malarz")),
)
kryterium(
    "R.2.4",
    "Podział strony na baner, lewy, środkowy, prawy i stopkę ze znacznikami sekcji",
    wszystkie(
        html_element(b_baner, "h1"),
        html_element(b_lewy, "ul"),
        html_element(b_srodkowy_m, "table"),
        html_element(b_prawy, "img"),
        html_element(b_stopka, "h3"),
    ),
)
kryterium(
    "R.2.5",
    "Nagłówki h1 (baner), h2 (Menu oraz Barwy/Zapotrzebowanie), h3 ('MALARZ') i paragraf w stopce",
    wszystkie(
        html_tekst(b_baner, "h1", "Malowanie pokoi i biur"),
        html_tekst(b_lewy, "h2", "Menu"),
        ktorykolwiek(
            html_tekst(b_srodkowy_m, "h2", "Barwy i ich pochodne"),
            html_tekst(b_srodkowy_c, "h2", "Zapotrzebowanie na farbę"),
        ),
        html_tekst(b_stopka, "h3", "MALARZ"),
        html_element(b_stopka, "p", min_ile=1),
    ),
)
kryterium(
    "R.2.6",
    "W bloku lewym lista punktowana <ul> z dwoma elementami <li>",
    wszystkie(
        html_element(b_lewy, "ul", dokladnie=1),
        html_element(b_lewy, "ul > li", dokladnie=2),
    ),
)
kryterium(
    "R.2.7",
    "W bloku prawym obraz obraz.png z alt='Próbki farb'",
    wszystkie(
        html_atrybut(b_prawy, "img", "src", "obraz.png"),
        html_atrybut(b_prawy, "img[src='obraz.png']", "alt", "Próbki farb", tolerancyjnie=True),
    ),
)
kryterium(
    "R.2.8",
    "W bloku środkowym mieszamy.html tabela 3x3 (<table>, <tr>, <td>)",
    wszystkie(
        html_tabela(b_srodkowy_m, wierszy=3, wymagaj_td=True),
        html_element(b_srodkowy_m, "table td", dokladnie=6),
    ),
)
kryterium(
    "R.2.9",
    "Komórki nagłówkowe <th> w pierwszym wierszu, pierwsza z colspan='2'",
    wszystkie(
        html_element(b_srodkowy_m, "table th", dokladnie=2),
        html_atrybut(b_srodkowy_m, "table th", "colspan", "2"),
    ),
)
kryterium(
    "R.2.10",
    "W bloku środkowym cena.html pole edycyjne, przycisk oraz indeks górny <sup> dla m²",
    wszystkie(
        html_element(b_srodkowy_c, "input", min_ile=1),
        html_element(b_srodkowy_c, SEL_PRZYCISK, min_ile=1),
        html_tekst(b_srodkowy_c, "sup", "2"),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "Odnośnik 'Mieszamy' -> mieszamy.html oraz 'Wyceniamy' -> cena.html",
    wszystkie(
        html_link("mieszamy.html", href="mieszamy.html", tekst="Mieszamy"),
        html_link("mieszamy.html", href="cena.html", tekst="Wyceniamy"),
    ),
)
kryterium("R.3.3", "Pole edycyjne w cena.html jest typu numerycznego (number)", html_element(b_srodkowy_c, "input[type='number']", min_ile=1))
kryterium(
    "R.3.4",
    "Dla przycisku zdefiniowano obsługę zdarzenia kliknięcia (onclick / addEventListener)",
    html_zdarzenie("cena.html", SEL_PRZYCISK, "onclick"),
)
kryterium(
    "R.3.5",
    "Działające połączenie z styl_1.css, formatowanie jedynie z tego arkusza",
    ktorykolwiek(
        html_arkusz_css("mieszamy.html", "styl_1.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css("cena.html", "styl_1.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Cambria", css("styl_1.css", "*", "font-family", "Cambria"))
kryterium(
    "R.4.2",
    "Tło #829EB9 (baner, stopka), #B3C6D9 (lewy, prawy), #E0E9F1 (środkowy)",
    wszystkie(
        css_dla("styl_1.css", b_baner, "background-color", "#829EB9"),
        css_dla("styl_1.css", b_stopka, "background-color", "#829EB9"),
        css_dla("styl_1.css", b_lewy, "background-color", "#B3C6D9"),
        css_dla("styl_1.css", b_prawy, "background-color", "#B3C6D9"),
        css_dla("styl_1.css", b_srodkowy_m, "background-color", "#E0E9F1"),
    ),
)
kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera i stopki",
    wszystkie(
        css_dla("styl_1.css", b_baner, "color", "white"),
        css_dla("styl_1.css", b_stopka, "color", "white"),
    ),
)
kryterium(
    "R.4.4",
    "Szerokość: lewy i prawy 25%, środkowy 50%, selektor table 80%, selektor img 100%",
    wszystkie(
        css_dla("styl_1.css", b_lewy, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl_1.css", b_prawy, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl_1.css", b_srodkowy_m, "width", "50%", akceptuj_flex_grid=True),
        css("styl_1.css", "table", "width", "80%"),
        css("styl_1.css", "img", "width", "100%"),
    ),
)
kryterium(
    "R.4.5",
    "Wysokość 400px dla bloków lewego, środkowego i prawego",
    wszystkie(
        css_dla("styl_1.css", b_lewy, "height", "400px"),
        css_dla("styl_1.css", b_srodkowy_m, "height", "400px"),
        css_dla("styl_1.css", b_prawy, "height", "400px"),
    ),
)
kryterium(
    "R.4.6",
    "padding 10px (baner, stopka), padding-top 100px (lewy, środkowy, prawy), margin auto (table)",
    wszystkie(
        css_dla("styl_1.css", b_baner, "padding", "10px"),
        css_dla("styl_1.css", b_stopka, "padding", "10px"),
        css_dla("styl_1.css", b_lewy, "padding-top", "100px"),
        css_dla("styl_1.css", b_srodkowy_m, "padding-top", "100px"),
        css_dla("styl_1.css", b_prawy, "padding-top", "100px"),
        css("styl_1.css", "table", "margin", "auto"),
    ),
)
kryterium(
    "R.4.7",
    "text-align center dla banera, stopki i bloku środkowego",
    wszystkie(
        css_dla("styl_1.css", b_baner, "text-align", "center"),
        css_dla("styl_1.css", b_stopka, "text-align", "center"),
        css_dla("styl_1.css", b_srodkowy_m, "text-align", "center"),
    ),
)
kryterium(
    "R.4.8",
    "Selektory table i td: border 1px solid DimGray oraz border-collapse collapse",
    wszystkie(
        css("styl_1.css", "table", "border", "1px solid DimGray"),
        css("styl_1.css", "td", "border", "1px solid DimGray"),
        css("styl_1.css", "table", "border-collapse", "collapse"),
    ),
)
kryterium(
    "R.4.9",
    "td:hover: background-color SteelBlue i color white",
    wszystkie(
        css("styl_1.css", "td:hover", "background-color", "SteelBlue"),
        css("styl_1.css", "td:hover", "color", "white"),
    ),
)
kryterium("R.4.10", "Selektor img: border-radius 20px", css("styl_1.css", "img", "border-radius", "20px"))

# R.5 Skrypt
kryterium(
    "R.5.1",
    "Skrypt JavaScript w cena.html istnieje i zawiera instrukcje JS",
    wszystkie(html_skrypt("cena.html"), js_istnieje("cena.html")),
)
kryterium("R.5.2", "Skrypt pobiera wartość powierzchni z pola edycyjnego (.value)", js_zawiera("cena.html", ".value"))
kryterium("R.5.3", "Dzielenie powierzchni przez 4", js_zawiera("cena.html", r"/\s*4\b", regex=True))
kryterium("R.5.4", "Zaokrąglenie liczby puszek w górę (Math.ceil)", js_zawiera("cena.html", r"Math\.ceil", regex=True))
recznie("R.5.5", "Pod przyciskiem wyświetla się wynik: 'Liczba potrzebnych puszek: <wynik>'")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
