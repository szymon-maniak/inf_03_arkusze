import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2023-01-03", baza="gazeta", import_sql="gazeta.sql")

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z gazeta.sql do bazy gazeta udokumentowany plikiem import.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: id i tytul z tabeli ogloszenia posortowane rosnąco po tytul (id: 3, 1, 5, 2, 4)",
    zapytanie(
        1,
        wierszy=5,
        kolumn=2,
        nazwy_kolumn=["id", "tytul"],
        wszystkie_wiersze=[
            (3, "Buick"),
            (1, "Daniel Craig. Biografia"),
            (5, "Imagine Dragons"),
            (2, "Selekcja"),
            (4, "Tytus, Romek i Atomek"),
        ],
        kolejnosc=True,
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: tytul z tabeli ogloszenia dla kategoria=1 i podkategoria=13",
    zapytanie(
        2,
        wierszy=2,
        kolumn=1,
        nazwy_kolumn=["tytul"],
        wszystkie_wiersze=[("Selekcja",), ("Buick",)],
        kolejnosc=False,
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: aktualizacja podkategoria=1 dla rekordu o id=5 w tabeli ogloszenia",
    wszystkie(
        zapytanie(3),
        sql_sprawdz(
            "SELECT podkategoria FROM ogloszenia WHERE id = 5",
            wartosc=1,
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: usunięcie kolumny uzytkownik_id z tabeli ogloszenia",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SHOW COLUMNS FROM ogloszenia",
            warunek_wierszy=lambda w: all(r[0].lower() != "uzytkownik_id" for r in w),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = "informacje.html"
SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"

b_baner = blok(s, zawiera_selektor="h1")
b_artykuly = blok(s, zawiera_tekst="Sekcja wiadomości z kraju")
b_stopka_red = blok(s, zawiera_tekst="Zespół")

b_art1 = blok(s, zawiera_tekst="Szczepimy seniorów")
b_art2 = blok(s, zawiera_tekst="Stoch i Kubacki")
b_art3 = blok(s, zawiera_tekst="Dzień Babci")
b_art4 = blok(s, zawiera_tekst="Zaginione")

kryterium(
    "R.2.1",
    "Plik obraz.jpg przeskalowany dokładnie do 250×250 px, JPEG",
    obraz("obraz.jpg", szerokosc=250, wysokosc=250, tolerancja=0, format="JPEG"),
)

kryterium("R.2.2", "Witrynę zapisano w pliku informacje.html", plik_istnieje("informacje.html"))

kryterium("R.2.3", "HTML5, kodowanie polskich znaków, język polski", html5(s))

kryterium("R.2.4", "Tytuł strony: Gazeta", html_tytul(s, "Gazeta"))

kryterium(
    "R.2.5",
    "Podział strony na bloki: baner, artykuły i stopka redakcyjna ze znacznikami sekcji",
    wszystkie(
        html_element(b_baner, "h1"),
        html_element(b_artykuly, SEL_PRZYCISK, min_ile=1),
        html_element(b_stopka_red, "table"),
    ),
)

kryterium(
    "R.2.6",
    "Nagłówki h1 w banerze, h2 w artykułach, h5 i h3 w stopce redakcyjnej oraz paragraf",
    wszystkie(
        html_tekst(b_baner, "h1", "Gazeta codzienna"),
        html_element(b_artykuly, "h2", min_ile=1),
        html_tekst(b_stopka_red, "h5", "Jan Nowak"),
        html_tekst(b_stopka_red, "h5", "Redaktor naczelny gazety codziennej"),
        html_tekst(b_stopka_red, "h3", "Zespół"),
        html_element(s, "p", min_ile=1),
    ),
)

kryterium(
    "R.2.7",
    "W stopce redakcyjnej tabela 4×2 (<table>, <tr>, <td>)",
    html_tabela(b_stopka_red, wierszy=4, kolumn=2, wymagaj_td=True),
)

kryterium(
    "R.2.8",
    "W stopce redakcyjnej obraz obraz.jpg z tekstem alternatywnym 'redaktor naczelny'",
    wszystkie(
        html_atrybut(b_stopka_red, "img", "src", "obraz.jpg"),
        html_atrybut(b_stopka_red, "img[src='obraz.jpg']", "alt", "redaktor naczelny"),
    ),
)

kryterium(
    "R.2.9",
    "W stopce redakcyjnej cytat w znaczniku <blockquote>, <q> lub <cite>",
    html_element(b_stopka_red, "blockquote, q, cite"),
)

kryterium(
    "R.2.10",
    "W bloku artykułów umieszczono cztery przyciski",
    html_element(b_artykuly, SEL_PRZYCISK, dokladnie=4),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik do http://dziennikarz.pl/ (lub https) otwierany w nowej karcie przeglądarki",
    wszystkie(
        html_element(s, "a[href*='dziennikarz.pl']"),
        html_atrybut(s, "a[href*='dziennikarz.pl']", "target", "_blank"),
    ),
)

kryterium(
    "R.3.3",
    "Dla przycisku zdefiniowano obsługę zdarzenia kliknięcia",
    html_zdarzenie(s, SEL_PRZYCISK, "onclick"),
)

kryterium(
    "R.3.4",
    "Zewnętrzny arkusz styl3.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl3.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Selektor strony (body/html/*): Georgia i kolor tła AliceBlue",
    wszystkie(
        css("styl3.css", ["body", "html", "*"], "font-family", "Georgia"),
        css("styl3.css", ["body", "html", "*"], "background-color", "AliceBlue"),
    ),
)

kryterium(
    "R.4.2",
    "Tło: #A00037 (baner), #D81B60 (stopka redakcyjna i przyciski)",
    wszystkie(
        css_dla("styl3.css", b_baner, "background-color", "#A00037"),
        css_dla("styl3.css", b_stopka_red, "background-color", "#D81B60"),
        css_dla("styl3.css", b_artykuly, "background-color", "#D81B60", selektor_html=SEL_PRZYCISK),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera, stopki redakcyjnej i przycisków",
    wszystkie(
        css_dla("styl3.css", b_baner, "color", "white"),
        css_dla("styl3.css", b_stopka_red, "color", "white"),
        css_dla("styl3.css", b_artykuly, "color", "white", selektor_html=SEL_PRZYCISK),
    ),
)

kryterium(
    "R.4.4",
    "Szerokość: 70% dla bloku artykułów i 20% dla bloku stopki redakcyjnej",
    wszystkie(
        css_dla("styl3.css", b_artykuly, "width", "70%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_stopka_red, "width", "20%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.5",
    "Margin: 20px (przyciski), 10px (stopka), 0 (cytat, h5); padding: 3px (baner), 15px (przyciski), 5px (stopka)",
    wszystkie(
        css_dla("styl3.css", b_artykuly, "margin", "20px", selektor_html=SEL_PRZYCISK),
        css_dla("styl3.css", b_stopka_red, "margin", "10px"),
        css("styl3.css", ["blockquote", "q", "cite"], "margin", ["0", "0px"]),
        css("styl3.css", "h5", "margin", ["0", "0px"]),
        css_dla("styl3.css", b_baner, "padding", "3px"),
        css_dla("styl3.css", b_artykuly, "padding", "15px", selektor_html=SEL_PRZYCISK),
        css_dla("styl3.css", b_stopka_red, "padding", "5px"),
    ),
)

kryterium(
    "R.4.6",
    "Cień dla stopki redakcyjnej: 15px 15px 12px DimGrey/DimGray",
    css_dla(
        "styl3.css",
        b_stopka_red,
        "box-shadow",
        [
            "15px 15px 12px DimGrey",
            "15px 15px 12px DimGray",
            "15px 15px 12px 0 DimGrey",
            "15px 15px 12px 0 DimGray",
            "15px 15px 12px 0px DimGrey",
            "15px 15px 12px 0px DimGray",
            "15px 15px 12px #696969",
        ],
    ),
)

kryterium(
    "R.4.7",
    "Wysokość 100% (img), szerokość 100% (przyciski, img) oraz 95% (selektor table)",
    wszystkie(
        css("styl3.css", "img", "height", "100%"),
        css("styl3.css", "img", "width", "100%"),
        css_dla("styl3.css", b_artykuly, "width", "100%", selektor_html=SEL_PRZYCISK),
        css("styl3.css", "table", "width", "95%"),
    ),
)

def _sprawdz_r48():
    cechy = [
        ("text-align: center dla banera", css_dla("styl3.css", b_baner, "text-align", "center")),
        ("text-align: center dla cytatu", css("styl3.css", ["blockquote", "q", "cite"], "text-align", "center")),
        ("text-align: center dla h5", css("styl3.css", "h5", "text-align", "center")),
        ("font-size: 150% dla banera", css_dla("styl3.css", b_baner, "font-size", "150%")),
        ("font-style: italic dla h5", css("styl3.css", "h5", "font-style", ["italic", "oblique"])),
        ("font-style: italic dla cytatu", css("styl3.css", ["blockquote", "q", "cite"], "font-style", ["italic", "oblique"])),
    ]
    spelnione = sum(1 for _, (ok, _) in cechy if ok)
    if spelnione >= 4:
        return True, ""
    braki = [nazwa for nazwa, (ok, _) in cechy if not ok]
    return False, f"spełniono tylko {spelnione}/6 cech (wymagane min. 4); brak: {', '.join(braki)}"

kryterium(
    "R.4.8",
    "Wyrównanie do środka (baner, cytat, h5), rozmiar 150% (baner), kursywa (h5, cytat) – min. 4 z 6",
    _sprawdz_r48(),
)

kryterium(
    "R.4.9",
    "Cztery bloki artykułu początkowo niewyświetlane (display: none)",
    wszystkie(
        css_dla("styl3.css", b_art1, "display", "none"),
        css_dla("styl3.css", b_art2, "display", "none"),
        css_dla("styl3.css", b_art3, "display", "none"),
        css_dla("styl3.css", b_art4, "display", "none"),
    ),
)

kryterium(
    "R.4.10",
    "Selektor table: margin auto oraz obramowanie 1px solid AliceBlue",
    wszystkie(
        css("styl3.css", "table", "margin", "auto"),
        css("styl3.css", "table", "border", "1px solid AliceBlue"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt JavaScript
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt JavaScript istnieje i zawiera instrukcje JS",
    wszystkie(html_skrypt(s), js_istnieje(s)),
)

kryterium(
    "R.5.2",
    "Funkcja JS zmieniająca właściwość display bloku artykułu (getElementBy... / querySelector)",
    wszystkie(
        js_zawiera(s, r"\bfunction\s+\w+|=>", regex=True),
        js_zawiera(s, r"getElementBy|querySelector", regex=True),
        js_zawiera(s, r"\.display\b|visibility|hidden|classList", regex=True),
    ),
)

recznie("R.5.3", "Po wybraniu przynajmniej jednego przycisku wyświetla się pod nim treść artykułu")
recznie("R.5.4", "Wybranie innego przycisku ukrywa dotychczas wyświetlany artykuł")
recznie("R.5.5", "Wszystkie cztery przyciski obsługują wyświetlanie i ukrywanie artykułów")

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
