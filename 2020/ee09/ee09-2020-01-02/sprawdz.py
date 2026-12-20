import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2020-01-02", baza="samochody", import_sql="baza.sql", uzytkownicy=["joanna"])

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza.sql do bazy samochody udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: model, kolor, stan z tabeli samochody dla rocznik > 2010 (4 rekordy)",
    zapytanie(
        1,
        wierszy=4,
        kolumn=3,
        nazwy_kolumn=["model", "kolor", "stan"],
        wszystkie_wiersze=[
            ("Punto", "czerwony", "bardzo dobry"),
            ("Corsa", "grafitowy", "bardzo dobry"),
            ("Corolla", "czerwony", "bardzo dobry"),
            ("Corolla", "szary", "dobry"),
        ],
        kolejnosc=False,
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: zmiana koloru na 'ciemny niebieski' dla modelu 'Yaris' w tabeli samochody",
    wszystkie(
        zapytanie(2, sql_zawiera=[r"UPDATE\s+`?samochody`?", r"SET", r"kolor", r"Yaris"]),
        sql_sprawdz(
            "SELECT kolor FROM samochody WHERE model = 'Yaris'",
            wierszy=1,
            warunek_wierszy=lambda w: (
                "ciem" in normalizuj_tekst(w[0][0]) and "nieb" in normalizuj_tekst(w[0][0]),
                f"kolor Yaris to {w[0][0]!r}, oczekiwano 'ciemny niebieski'",
            ),
        ),
        sql_sprawdz(
            "SELECT COUNT(*) FROM samochody WHERE model != 'Yaris' AND kolor LIKE '%ciem%'",
            wartosc=0,
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: utworzenie użytkownika joanna na localhost z hasłem joan87$",
    wszystkie(
        zapytanie(3, sql_zawiera=[r"CREATE\s+USER", r"joanna", r"localhost", r"joan87\$"]),
        sql_uzytkownik("joanna", host="localhost"),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: nadanie użytkownikowi joanna praw CREATE i ALTER dla tabeli samochody",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"GRANT", r"CREATE", r"ALTER", r"samochody", r"joanna"]),
        sql_uprawnienia("joanna", ["CREATE", "ALTER"], tabela="samochody", host="localhost", tylko_te=True),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s_i = "index.html"
s_k = "kalkulacja.html"

b_baner_i = blok(s_i, zawiera_tekst="Witamy na stacji paliw!")
b_lewy_i = blok(s_i, zawiera_selektor="img[src='home.png']")
b_prawy_i = blok(s_i, zawiera_selektor="img[src='samochod.png']")
b_glowny_i = blok(s_i, zawiera_selektor="table")
if b_glowny_i.tag is None:
    b_glowny_i = blok(s_i, zawiera_tekst="Oferujemy paliwa")
b_sl_i = blok(s_i, zawiera_tekst="Stronę opracował")
b_sp_i = blok(s_i, zawiera_tekst="Tu pobierzesz zapytania")
b_kontener_i = rodzic(b_baner_i, "kontener strony index.html")

b_baner_k = blok(s_k, zawiera_tekst="Witamy na stacji paliw!")
b_lewy_k = blok(s_k, zawiera_selektor="img[src='home.png']")
b_prawy_k = blok(s_k, zawiera_selektor="img[src='samochod.png']")
b_glowny_k = blok(s_k, zawiera_tekst="Oblicz, ile litrów musisz zatankować")
b_sl_k = blok(s_k, zawiera_tekst="Stronę opracował")
b_sp_k = blok(s_k, zawiera_tekst="Tu pobierzesz zapytania")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


def _przycisk_oblicz():
    if b_glowny_k.tag is None:
        return False, "brak bloku głównego na kalkulacja.html"
    for el in b_glowny_k.tag.select("button, input[type='button'], input[type='submit']"):
        etyk = el.get("value") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(etyk) == "oblicz":
            return True, ""
    return False, "kalkulacja.html: brak przycisku o treści 'OBLICZ'"


kryterium(
    "R.2.1",
    "Plik samochod.png przeskalowany z zachowaniem proporcji: wysokość 250 px, szerokość 339 px (±5 px)",
    wszystkie(
        obraz("samochod.png", wysokosc=250, tolerancja=0),
        obraz("samochod.png", szerokosc=339, tolerancja=5),
    ),
)

kryterium(
    "R.2.2",
    "Pliki index.html i kalkulacja.html oraz standard kodowania polskich znaków",
    wszystkie(
        pliki_istnieja(s_i, s_k),
        ktorykolwiek(html5(s_i, wymagaj_lang=False), html5(s_k, wymagaj_lang=False)),
    ),
)

kryterium(
    "R.2.3",
    "Tytuł przynajmniej jednej strony: Nasza stacja paliw",
    ktorykolwiek(html_tytul(s_i, "Nasza stacja paliw"), html_tytul(s_k, "Nasza stacja paliw")),
)

kryterium(
    "R.2.4",
    "Podział przynajmniej jednej strony na bloki (znaczniki sekcji): baner, lewy, prawy, główny, stopka lewa i prawa",
    ktorykolwiek(
        wszystkie(
            _rozne_bloki(b_baner_i, b_lewy_i, b_prawy_i, b_glowny_i, b_sl_i, b_sp_i),
            html_element(s_i, "header, section, div, article, aside, main, nav, footer", min_ile=6),
        ),
        wszystkie(
            _rozne_bloki(b_baner_k, b_lewy_k, b_prawy_k, b_glowny_k, b_sl_k, b_sp_k),
            html_element(s_k, "header, section, div, article, aside, main, nav, footer", min_ile=6),
        ),
    ),
)

kryterium(
    "R.2.5",
    "h2 'Witamy na stacji paliw!' (baner), h2 'Oferujemy paliwa:' lub 'Oblicz, ile litrów musisz zatankować' (główny) oraz paragraf w stopce lewej",
    ktorykolwiek(
        wszystkie(
            html_tekst(b_baner_i, "h2", "Witamy na stacji paliw!"),
            html_tekst(b_glowny_i, "h2", "Oferujemy paliwa:"),
            html_element(b_sl_i, "p", min_ile=1),
        ),
        wszystkie(
            html_tekst(b_baner_k, "h2", "Witamy na stacji paliw!"),
            html_tekst(b_glowny_k, "h2", "Oblicz, ile litrów musisz zatankować"),
            html_element(b_sl_k, "p", min_ile=1),
        ),
    ),
)

kryterium(
    "R.2.6",
    "W bloku prawym obraz samochod.png z tekstem alternatywnym 'grafika: samochód'",
    ktorykolwiek(
        wszystkie(
            html_atrybut(b_prawy_i, "img", "src", "samochod.png"),
            html_atrybut(b_prawy_i, "img[src='samochod.png']", "alt", "grafika: samochód"),
        ),
        wszystkie(
            html_atrybut(b_prawy_k, "img", "src", "samochod.png"),
            html_atrybut(b_prawy_k, "img[src='samochod.png']", "alt", "grafika: samochód"),
        ),
    ),
)

kryterium(
    "R.2.7",
    "Na index.html w bloku głównym tabela 3x2 (<table>, <tr>, <td>) z ofertą paliw",
    wszystkie(
        html_tabela(b_glowny_i, wierszy=3, kolumn=2, wymagaj_td=True),
        html_tekst(b_glowny_i, "table td, table th", ["Rodzaj", "Cena", "Benzyna", "4 zł", "Olej napędowy", "3,8 zł"]),
    ),
)

kryterium(
    "R.2.8",
    "Na kalkulacja.html w bloku głównym dwa pola edycyjne i przycisk 'OBLICZ'",
    wszystkie(
        html_element(b_glowny_k, "input:not([type='button']):not([type='submit']):not([type='reset'])", dokladnie=2),
        _przycisk_oblicz(),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Strona po uruchomieniu w przeglądarce ma układ w pełni zgodny z obrazem 1 w arkuszu")

kryterium(
    "R.3.2",
    "Obraz home.png jest odnośnikiem do index.html, a znak.png do kalkulacja.html",
    ktorykolwiek(
        wszystkie(
            html_link(s_i, href="index.html", zawiera_img="home.png", wzgledna=True),
            html_link(s_i, href="kalkulacja.html", zawiera_img="znak.png", wzgledna=True),
        ),
        wszystkie(
            html_link(s_k, href="index.html", zawiera_img="home.png", wzgledna=True),
            html_link(s_k, href="kalkulacja.html", zawiera_img="znak.png", wzgledna=True),
        ),
    ),
)

kryterium(
    "R.3.3",
    "Odnośnik 'Tu pobierzesz zapytania' otwiera/pobiera plik kwerendy.txt",
    ktorykolwiek(
        html_link(s_i, href="kwerendy.txt", tekst="Tu pobierzesz zapytania", wzgledna=True),
        html_link(s_k, href="kwerendy.txt", tekst="Tu pobierzesz zapytania", wzgledna=True),
    ),
)

kryterium(
    "R.3.4",
    "Po wciśnięciu przycisku wywoływana jest funkcja ze skryptu",
    html_zdarzenie(b_glowny_k, "button, input[type='button'], input[type='submit']", "onclick"),
)

kryterium(
    "R.3.5",
    "Pola edycyjne na kalkulacja.html są typu numerycznego (number)",
    html_element(b_glowny_k, "input[type='number']", dokladnie=2),
)

kryterium(
    "R.3.6",
    "Połączenie z zewnętrznym arkuszem styl4.css jako jedynym źródłem formatowania",
    ktorykolwiek(
        html_arkusz_css(s_i, "styl4.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(s_k, "styl4.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Arial",
    ktorykolwiek(
        css("styl4.css", ["*", "body", "html"], "font-family", "Arial"),
        css_dla("styl4.css", b_kontener_i, "font-family", "Arial"),
    ),
)

kryterium(
    "R.4.2",
    "Tło rgb(255, 127, 80) dla bloków lewy, prawy, stopki lewej i prawej oraz rgb(220, 220, 220) dla banera i głównego",
    wszystkie(
        css_dla("styl4.css", b_lewy_i, "background-color", "rgb(255, 127, 80)"),
        css_dla("styl4.css", b_prawy_i, "background-color", "rgb(255, 127, 80)"),
        css_dla("styl4.css", b_sl_i, "background-color", "rgb(255, 127, 80)"),
        css_dla("styl4.css", b_sp_i, "background-color", "rgb(255, 127, 80)"),
        css_dla("styl4.css", b_baner_i, "background-color", "rgb(220, 220, 220)"),
        css_dla("styl4.css", b_glowny_i, "background-color", "rgb(220, 220, 220)"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla wszystkich bloków lewych i prawych",
    wszystkie(
        css_dla("styl4.css", b_lewy_i, "color", "white"),
        css_dla("styl4.css", b_prawy_i, "color", "white"),
        css_dla("styl4.css", b_sl_i, "color", "white"),
        css_dla("styl4.css", b_sp_i, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość: blok lewy i prawy 410px, stopka lewa i prawa 100px",
    wszystkie(
        css_dla("styl4.css", b_lewy_i, "height", "410px"),
        css_dla("styl4.css", b_prawy_i, "height", "410px"),
        css_dla("styl4.css", b_sl_i, "height", "100px"),
        css_dla("styl4.css", b_sp_i, "height", "100px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość wszystkich bloków lewych i prawych: 50%",
    wszystkie(
        css_dla("styl4.css", b_lewy_i, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_prawy_i, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_sl_i, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_sp_i, "width", "50%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla bloku banera i głównego",
    wszystkie(
        css_dla("styl4.css", b_baner_i, "text-align", "center"),
        css_dla("styl4.css", b_glowny_i, "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Marginesy wewnętrzne (padding) dla bloku banera i głównego: 20px",
    wszystkie(
        css_dla("styl4.css", b_baner_i, "padding", "20px"),
        css_dla("styl4.css", b_glowny_i, "padding", "20px"),
    ),
)

kryterium(
    "R.4.8",
    "Styl table i td: obramowanie 1px solid rgb(255, 127, 80)",
    wszystkie(
        css("styl4.css", "table", "border", "1px solid rgb(255, 127, 80)"),
        css("styl4.css", "td", "border", "1px solid rgb(255, 127, 80)"),
    ),
)

kryterium(
    "R.4.9",
    "Styl table i td: marginesy wewnętrzne (padding) 10px",
    wszystkie(
        css("styl4.css", "table", "padding", "10px"),
        css("styl4.css", "td", "padding", "10px"),
    ),
)

kryterium(
    "R.4.10",
    "Styl odnośnika: biały kolor czcionki",
    css("styl4.css", "a", "color", "white"),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt napisano w języku JavaScript (po stronie przeglądarki) na kalkulacja.html",
    js_istnieje(s_k),
)

kryterium(
    "R.5.2",
    "Skrypt pobiera wartości z obu pól edycyjnych",
    wszystkie(
        js_zawiera(s_k, r"\.value", regex=True),
        js_zawiera(s_k, r"getElementById|querySelector|getElementsBy", regex=True),
    ),
)

kryterium(
    "R.5.3",
    "Skrypt oblicza ilość potrzebnego paliwa na podstawie drogi i spalania (np. droga * spalanie / 100)",
    wszystkie(
        js_zawiera(s_k, r"\*", regex=True),
        js_zawiera(s_k, r"/\s*100\b|\*\s*0\.01\b", regex=True),
    ),
)

kryterium(
    "R.5.4",
    "Skrypt wypisuje wynik pod przyciskiem wg wzoru: 'Potrzebujesz: <wartość> litrów paliwa'",
    wszystkie(
        js_zawiera(s_k, r"innerHTML|textContent|innerText", regex=True),
        js_zawiera(s_k, r"Potrzebujesz:", regex=True, bez_wielkosci=True),
        js_zawiera(s_k, r"litr[oó]w paliwa", regex=True, bez_wielkosci=True),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
