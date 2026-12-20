import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("ee09-2022-01-06", baza="auta", import_sql="auta.sql", uzytkownicy=["Agnieszka"])

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z auta.sql do bazy auta udokumentowany plikiem egzamin.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: utworzenie użytkownika Agnieszka (lub Agnieszka@localhost) z hasłem haslo4",
    wszystkie(
        zapytanie(1, sql_zawiera=r"haslo4"),
        sql_uzytkownik("Agnieszka"),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: średnia roczników samochodów marki opel (2017.5)",
    zapytanie(
        2,
        wierszy=1,
        kolumn=1,
        warunek_wierszy=lambda w: abs(float(w[0][0]) - 2017.5) <= 0.5,
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: marka i imie z połączenia tabel samochody, wypozyczenia i klienci (7 rekordów)",
    zapytanie(
        3,
        wierszy=7,
        kolumn=2,
        nazwy_kolumn=["marka", "imie"],
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: usunięcie kolumny cena z tabeli klasa",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SHOW COLUMNS FROM klasa",
            warunek_wierszy=lambda w: all(r[0].lower() != "cena" for r in w),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = "konfigurator.html"
SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"

b_lewy = blok(s, zawiera_selektor="h1")
b_prawy = blok(s, zawiera_selektor="img[src='gibraltar.jpg']")
b_stopka = blok(s, selektor="footer")

kryterium(
    "R.2.1",
    "Plik gibraltar.jpg przeskalowany z zachowaniem proporcji: 300×300 px (±5 px), JPEG",
    obraz("gibraltar.jpg", szerokosc=300, wysokosc=300, tolerancja=5, format="JPEG"),
)

kryterium("R.2.2", "Witrynę zapisano w pliku konfigurator.html", plik_istnieje("konfigurator.html"))

kryterium("R.2.3", "Standard kodowania polskich znaków w konfigurator.html", html5(s, wymagaj_lang=False))

kryterium("R.2.4", "Tytuł strony: Style w JavaScript", html_tytul(s, "Style w JavaScript"))

kryterium(
    "R.2.5",
    "Podział strony na bloki: lewy, prawy i stopka ze znacznikami sekcji",
    wszystkie(
        html_element(b_lewy, "h1"),
        html_element(b_prawy, "img"),
        html_tekst(b_stopka, None, "Autor:"),
    ),
)

kryterium(
    "R.2.6",
    "Nagłówek h1 'Konfigurator stylu' i paragraf w lewym oraz paragraf 'Lorem ipsum' w prawym",
    wszystkie(
        html_tekst(b_lewy, "h1", "Konfigurator stylu"),
        html_element(b_lewy, "p", min_ile=1),
        html_tekst(b_prawy, "p", "Lorem ipsum"),
    ),
)

kryterium(
    "R.2.7",
    "W bloku lewym 3 przyciski i lista rozwijana <select> z 4 elementami <option>",
    wszystkie(
        html_element(b_lewy, SEL_PRZYCISK, dokladnie=3),
        html_element(b_lewy, "select", dokladnie=1),
        html_element(b_lewy, "select option", dokladnie=4),
    ),
)

kryterium(
    "R.2.8",
    "W bloku lewym pole edycyjne, checkbox i 3 przyciski radio",
    wszystkie(
        html_element(b_lewy, "input[type='text'], input:not([type])", min_ile=1),
        html_element(b_lewy, "input[type='checkbox']", dokladnie=1),
        html_element(b_lewy, "input[type='radio']", dokladnie=3),
    ),
)

kryterium(
    "R.2.9",
    "W bloku prawym obraz gibraltar.jpg z alt='półwysep Gibraltar'",
    wszystkie(
        html_atrybut(b_prawy, "img", "src", "gibraltar.jpg"),
        html_atrybut(b_prawy, "img[src='gibraltar.jpg']", "alt", "półwysep Gibraltar"),
    ),
)

kryterium(
    "R.2.10",
    "W bloku prawym lista punktowana <ul> z 3 elementami <li>",
    wszystkie(
        html_element(b_prawy, "ul"),
        html_element(b_prawy, "ul > li", dokladnie=3),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2a w arkuszu")

kryterium(
    "R.3.2",
    "Pole edycyjne ma domyślną wartość 100% (atrybut value)",
    html_atrybut(b_lewy, "input[type='text'], input:not([type])", "value", "100%"),
)

kryterium(
    "R.3.3",
    "Pole checkbox jest domyślnie zaznaczone (checked)",
    html_atrybut(b_lewy, "input[type='checkbox']", "checked"),
)

def _sprawdz_radio_grupa():
    strona, korzen, blad = sprawdzarka._korzen_dom(b_lewy)
    if blad:
        return False, blad
    radia = korzen.select("input[type='radio']")
    if len(radia) < 2:
        return False, "za mało pól typu radio"
    nazwy = {(r.get("name") or "").strip() for r in radia}
    if len(nazwy) == 1 and next(iter(nazwy)) != "":
        return True, ""
    return False, f"pola radio nie mają wspólnego atrybutu name (znalezione: {nazwy})"

kryterium(
    "R.3.4",
    "Jednocześnie może być zaznaczone tylko jedno pole radio (wspólny atrybut name)",
    _sprawdz_radio_grupa(),
)

kryterium(
    "R.3.5",
    "Zewnętrzny arkusz styl6.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl6.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Georgia",
    css("styl6.css", ["*", "body", "html"], "font-family", "Georgia"),
)

kryterium(
    "R.4.2",
    "Tło: Maroon (lewy, prawy) oraz DimGray (stopka)",
    wszystkie(
        css_dla("styl6.css", b_lewy, "background-color", "Maroon"),
        css_dla("styl6.css", b_prawy, "background-color", "Maroon"),
        css_dla("styl6.css", b_stopka, "background-color", "DimGray"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla bloków lewego, prawego i stopki (lub wszystkich bloków)",
    ktorykolwiek(
        css("styl6.css", ["*", "body", "html"], "color", "white"),
        wszystkie(
            css_dla("styl6.css", b_lewy, "color", "white"),
            css_dla("styl6.css", b_prawy, "color", "white"),
            css_dla("styl6.css", b_stopka, "color", "white"),
        ),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość 600px dla bloku lewego i prawego",
    wszystkie(
        css_dla("styl6.css", b_lewy, "height", "600px"),
        css_dla("styl6.css", b_prawy, "height", "600px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: lewy 30%, prawy 70%",
    wszystkie(
        css_dla("styl6.css", b_lewy, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl6.css", b_prawy, "width", "70%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Paski przewijania w bloku prawym pojawiające się tylko przy przepełnieniu (overflow: auto)",
    ktorykolwiek(
        css_dla("styl6.css", b_prawy, "overflow", "auto"),
        css_dla("styl6.css", b_prawy, "overflow-y", "auto"),
    ),
)

kryterium(
    "R.4.7",
    "Padding 10px dla selektorów p i img",
    wszystkie(
        css("styl6.css", "p", "padding", "10px"),
        css("styl6.css", "img", "padding", "10px"),
    ),
)

recznie("R.4.8", "Obraz i lista wyświetlane obok siebie, paragraf pod nimi (float/clear lub flex/grid)")

kryterium(
    "R.4.9",
    "Obramowanie obrazu: 1px solid white",
    css_dla("styl6.css", b_prawy, "border", "1px solid white", selektor_html="img"),
)

def _sprawdz_kolory_przyciskow():
    strona, korzen, blad = sprawdzarka._korzen_dom(b_lewy)
    if blad:
        return False, blad
    przyciski = korzen.select(SEL_PRZYCISK)
    if len(przyciski) < 3:
        return False, f"znaleziono {len(przyciski)} przycisków, oczekiwano 3"
    oczekiwane = ["Indigo", "SteelBlue", "Olive"]
    reguly, _, blad_css = sprawdzarka._parsuj_css("styl6.css")
    if blad_css:
        return False, blad_css
    braki = []
    for btn, kol in zip(przyciski[:3], oczekiwane):
        znaleziono = False
        for sel, dekl in reguly.items():
            if sprawdzarka._selektor_pasuje_do_tagu(strona.soup, btn, sel):
                if sprawdzarka._sprawdz_dekl(dekl, "background-color", kol):
                    znaleziono = True
                    break
        if not znaleziono:
            braki.append(kol)
    if braki:
        return False, f"brak tła przycisków: {', '.join(braki)}"
    return True, ""

kryterium(
    "R.4.10",
    "Kolory tła przycisków: pierwszy Indigo, drugi SteelBlue, trzeci Olive",
    _sprawdz_kolory_przyciskow(),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt JavaScript
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Do zdarzenia kontrolki przypisano funkcję JavaScript",
    wszystkie(
        html_skrypt(s),
        js_istnieje(s),
        ktorykolwiek(
            html_zdarzenie(s, SEL_PRZYCISK, "onclick"),
            html_zdarzenie(s, "select", "onchange"),
            html_zdarzenie(s, "input", "onclick"),
            html_zdarzenie(s, "input", "onblur"),
            html_zdarzenie(s, "input", "onfocusout"),
        ),
    ),
)

recznie("R.5.2", "Kliknięcie przycisków Indigo/SteelBlue/Olive zmienia kolor tła bloku prawego")
recznie("R.5.3", "Wybór koloru z listy zmienia kolor czcionki w bloku prawym")
recznie("R.5.4", "Wpisanie rozmiaru czcionki i opuszczenie kontrolki zmienia font-size bloku prawego")
recznie("R.5.5", "Checkbox dodaje lub usuwa obramowanie obrazu w bloku prawym")
recznie("R.5.6", "Przyciski radio zmieniają rodzaj punktora listy (dysk, kwadrat, okrąg)")

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
