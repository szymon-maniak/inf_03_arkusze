import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2020-06-05", baza="egzamin2", import_sql="egzamin2.sql", uzytkownicy=["fryzjer"], bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z egzamin2.sql do bazy egzamin2 udokumentowany plikiem egzamin.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: imie i nazwisko z tabeli kadra dla stanowisko = 'fryzjer' (1 rekord: Katarzyna Nowak)",
    wszystkie(
        zapytanie(
            1,
            wierszy=1,
            kolumn=2,
            nazwy_kolumn=["imie", "nazwisko"],
            wszystkie_wiersze=[("Katarzyna", "Nowak")],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            1,
            "SELECT imie, nazwisko FROM kadra WHERE stanowisko = 'fryzjer'",
            przed="UPDATE kadra SET stanowisko = 'fryzjer' WHERE id = 2; UPDATE kadra SET stanowisko = 'stylista' WHERE id = 4",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: liczba rekordów w tabeli uslugi dla usług fryzjerskich (rodzaj = 2) równa 3",
    wszystkie(
        zapytanie(
            2,
            wartosc=3,
            sql_zawiera=[r"COUNT\s*\(", r"rodzaj"],
        ),
        # w danych z arkusza usługi z rodzaj = 2 to dokładnie te z kadra_id = 4
        zapytanie_jak_wzor(
            2,
            "SELECT COUNT(*) FROM uslugi WHERE rodzaj = 2",
            przed="UPDATE uslugi SET rodzaj = 2 WHERE id IN (1, 2)",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: utworzenie użytkownika fryzjer@localhost z hasłem Fryz12",
    wszystkie(
        zapytanie(
            3,
            sql_zawiera=[
                r"CREATE\s+USER",
                r"fryzjer",
                r"localhost",
                r"IDENTIFIED\s+BY\s+['\"]Fryz12['\"]",
            ],
        ),
        sql_uzytkownik("fryzjer", host="localhost"),
        sql_haslo("fryzjer", "Fryz12", host="localhost"),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: nadanie jedynie praw CREATE, ALTER, SELECT do egzamin2.kadra dla fryzjer@localhost",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"GRANT", r"CREATE", r"ALTER", r"SELECT", r"kadra", r"fryzjer"]),
        sql_uprawnienia("fryzjer", ["CREATE", "ALTER", "SELECT"], tabela="kadra", baza="egzamin2", host="localhost"),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s_i = "index.html"
s_f = "fryzura.html"

b_l1_i = blok(s_i, zawiera_tekst="SALON FRYZJERSKI")
b_l2_i = blok(s_i, zawiera_tekst="Kontakt: 111 222 333")
b_p1_i = blok(s_i, zawiera_tekst="MENU")
b_p2_i = blok(s_i, zawiera_selektor="ol")
b_p3_i = blok(s_i, zawiera_selektor="img[src='obraz1.jpg']")
b_st_i = blok(s_i, zawiera_tekst="Autor")
b_kontener_i = rodzic(b_l1_i, "kontener całej strony")

b_l1_f = blok(s_f, zawiera_tekst="SALON FRYZJERSKI")
b_l2_f = blok(s_f, zawiera_tekst="Dziś promocja na strzyżenie włosów")
b_p1_f = blok(s_f, zawiera_tekst="MENU")
b_p2_f = blok(s_f, zawiera_selektor="ol")
b_p3_f = blok(s_f, zawiera_selektor="img[src='obraz1.jpg']")
b_st_f = blok(s_f, zawiera_tekst="Autor")
b_kontener_f = rodzic(b_l1_f, "kontener całej strony")


SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


def _lista_zagniezdzona(b_prawy2):
    if b_prawy2.tag is None:
        return False, "brak drugiego bloku prawego"
    ol = b_prawy2.tag.find("ol")
    if not ol:
        return False, "brak listy numerowanej <ol> w drugim bloku prawym"
    li_glowne = ol.find_all("li", recursive=False)
    if len(li_glowne) != 3:
        return False, f"lista <ol> ma {len(li_glowne)} elementów, oczekiwano 3"
    ul = li_glowne[0].find("ul")
    if not ul:
        return False, "pierwszy element listy <ol> nie ma zagnieżdżonej listy punktowanej <ul>"
    li_wew = ul.find_all("li", recursive=False)
    if len(li_wew) != 4:
        return False, f"lista <ul> ma {len(li_wew)} elementów, oczekiwano 4"
    return True, ""


def _pola_radio_i_przycisk():
    if b_l2_f.tag is None:
        return False, "brak drugiego bloku lewego na fryzura.html"
    radios = b_l2_f.tag.select("input[type='radio']")
    if len(radios) != 4:
        return False, f"na fryzura.html w drugim bloku lewym znaleziono {len(radios)} pól radio, oczekiwano 4"
    nazwy = {(r.get("name") or "").strip() for r in radios}
    if "" in nazwy or len(nazwy) != 1:
        return False, "pola radio nie mają wspólnego niepustego atrybutu name (nie wykluczają się wzajemnie)"
    for el in b_l2_f.tag.select(SEL_PRZYCISK):
        tekst = el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(tekst) == normalizuj_tekst("Odkryj promocję"):
            return True, ""
    return False, "na fryzura.html w drugim bloku lewym brak przycisku 'Odkryj promocję'"


kryterium(
    "R.2.1",
    "obraz1.jpg przeskalowany do wys. 290 px (szer. 232 ±2 px) lub obraz2.jpg do szer. 600 px (wys. 262 ±2 px)",
    ktorykolwiek(
        wszystkie(
            obraz("obraz1.jpg", wysokosc=290, tolerancja=0),
            obraz("obraz1.jpg", szerokosc=232, tolerancja=2),
        ),
        wszystkie(
            obraz("obraz2.jpg", szerokosc=600, tolerancja=0),
            obraz("obraz2.jpg", wysokosc=262, tolerancja=2),
        ),
    ),
)

kryterium(
    "R.2.2",
    "Pliki index.html i fryzura.html oraz na przynajmniej jednej stronie właściwe kodowanie polskich znaków",
    wszystkie(
        plik_istnieje(s_i),
        plik_istnieje(s_f),
        ktorykolwiek(html5(s_i, wymagaj_lang=False), html5(s_f, wymagaj_lang=False)),
    ),
)

kryterium(
    "R.2.3",
    "Tytuł strony 'Usługi fryzjerskie' przynajmniej na jednej stronie",
    ktorykolwiek(html_tytul(s_i, "Usługi fryzjerskie"), html_tytul(s_f, "Usługi fryzjerskie")),
)

kryterium(
    "R.2.4",
    "Podział strony na bloki (znaczniki sekcji): 2 bloki lewe, 3 bloki prawe, stopka",
    ktorykolwiek(
        wszystkie(
            _rozne_bloki(b_l1_i, b_l2_i, b_p1_i, b_p2_i, b_p3_i, b_st_i),
            html_element(s_i, "header, section, div, article, aside, main, nav, footer", min_ile=6),
        ),
        wszystkie(
            _rozne_bloki(b_l1_f, b_l2_f, b_p1_f, b_p2_f, b_p3_f, b_st_f),
            html_element(s_f, "header, section, div, article, aside, main, nav, footer", min_ile=6),
        ),
    ),
)

kryterium(
    "R.2.5",
    "Nagłówki h2 'SALON FRYZJERSKI', h2 'MENU', h5 'Kontakt: 111 222 333', h3 'Dziś promocja na strzyżenie włosów' oraz <p>",
    wszystkie(
        ktorykolwiek(html_tekst(b_l1_i, "h2", "SALON FRYZJERSKI"), html_tekst(b_l1_f, "h2", "SALON FRYZJERSKI")),
        ktorykolwiek(html_tekst(b_p1_i, "h2", "MENU"), html_tekst(b_p1_f, "h2", "MENU")),
        ktorykolwiek(html_tekst(b_l2_i, "h5", "Kontakt: 111 222 333"), html_tekst(b_l2_f, "h5", "Kontakt: 111 222 333")),
        ktorykolwiek(
            html_tekst(b_l2_f, "h3", "Dziś promocja na strzyżenie włosów"),
            html_tekst(b_l2_i, "h3", "Dziś promocja na strzyżenie włosów"),
        ),
        ktorykolwiek(html_element(s_i, "p", min_ile=1), html_element(s_f, "p", min_ile=1)),
    ),
)

kryterium(
    "R.2.6",
    "obraz1.jpg z alt 'Fryzjer' (3. prawy) oraz obraz2.jpg z alt 'Czesanie' (1. lewy)",
    ktorykolwiek(
        wszystkie(
            html_atrybut(b_p3_i, "img", "src", "obraz1.jpg"),
            html_atrybut(b_p3_i, "img[src='obraz1.jpg']", "alt", "Fryzjer"),
            html_atrybut(b_l1_i, "img", "src", "obraz2.jpg"),
            html_atrybut(b_l1_i, "img[src='obraz2.jpg']", "alt", "Czesanie"),
        ),
        wszystkie(
            html_atrybut(b_p3_f, "img", "src", "obraz1.jpg"),
            html_atrybut(b_p3_f, "img[src='obraz1.jpg']", "alt", "Fryzjer"),
            html_atrybut(b_l1_f, "img", "src", "obraz2.jpg"),
            html_atrybut(b_l1_f, "img[src='obraz2.jpg']", "alt", "Czesanie"),
        ),
    ),
)

kryterium(
    "R.2.7",
    "W 2. bloku prawym lista numerowana <ol> z 3 elementami i zagnieżdżoną listą <ul> z 4 elementami w 1. elemencie",
    ktorykolwiek(_lista_zagniezdzona(b_p2_i), _lista_zagniezdzona(b_p2_f)),
)

kryterium(
    "R.2.8",
    "Na fryzura.html w 2. bloku lewym 4 wzajemnie wykluczające się pola radio oraz przycisk 'Odkryj promocję'",
    _pola_radio_i_przycisk(),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu strony w przeglądarce w pełni zgodny z Obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'Strzyżenie' prowadzi do fryzura.html (ścieżka względna)",
    ktorykolwiek(
        html_link(s_i, href="fryzura.html", tekst="Strzyżenie", wzgledna=True),
        html_link(s_f, href="fryzura.html", tekst="Strzyżenie", wzgledna=True),
    ),
)

kryterium(
    "R.3.3",
    "Odnośnik 'SALON FRYZJERSKI' prowadzi do index.html (ścieżka względna)",
    ktorykolwiek(
        html_link(s_i, href="index.html", tekst="SALON FRYZJERSKI", wzgledna=True),
        html_link(s_f, href="index.html", tekst="SALON FRYZJERSKI", wzgledna=True),
    ),
)

kryterium(
    "R.3.4",
    "Po wciśnięciu przycisku wywoływana jest funkcja zapisana skryptem",
    html_zdarzenie(b_l2_f, SEL_PRZYCISK, "onclick", istnieje_funkcja=True),
)

kryterium(
    "R.3.5",
    "Połączenie z zewnętrznym arkuszem styl2.css jako jedynym źródłem formatowania, poprawne selektory",
    ktorykolwiek(
        html_arkusz_css(s_i, "styl2.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(s_f, "styl2.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Helvetica",
    ktorykolwiek(
        css("styl2.css", ["*", "body", "html"], "font-family", "Helvetica"),
        css_dla("styl2.css", b_kontener_i, "font-family", "Helvetica"),
        css_dla("styl2.css", b_kontener_f, "font-family", "Helvetica"),
    ),
)

kryterium(
    "R.4.2",
    "Kolor tła: SteelBlue dla 1. i 2. prawego bloku oraz stopki, Snow dla pozostałych bloków",
    wszystkie(
        css_dla("styl2.css", b_p1_i, "background-color", "SteelBlue"),
        css_dla("styl2.css", b_p2_i, "background-color", "SteelBlue"),
        css_dla("styl2.css", b_st_i, "background-color", "SteelBlue"),
        css_dla("styl2.css", b_l1_i, "background-color", "Snow"),
        css_dla("styl2.css", b_l2_i, "background-color", "Snow"),
        css_dla("styl2.css", b_p3_i, "background-color", "Snow"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla pierwszego i drugiego prawego bloku oraz stopki",
    wszystkie(
        css_dla("styl2.css", b_p1_i, "color", "white"),
        css_dla("styl2.css", b_p2_i, "color", "white"),
        css_dla("styl2.css", b_st_i, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość bloków: lewe 400px, prawe kolejno 150px, 350px, 300px",
    wszystkie(
        css_dla("styl2.css", b_l1_i, "height", "400px"),
        css_dla("styl2.css", b_l2_i, "height", "400px"),
        css_dla("styl2.css", b_p1_i, "height", "150px"),
        css_dla("styl2.css", b_p2_i, "height", "350px"),
        css_dla("styl2.css", b_p3_i, "height", "300px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość bloków: lewe 70%, prawe 30%",
    wszystkie(
        css_dla("styl2.css", b_l1_i, "width", "70%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_l2_i, "width", "70%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_p1_i, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_p2_i, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_p3_i, "width", "30%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla 1. lewego oraz 1. i 3. prawego bloku",
    wszystkie(
        css_dla("styl2.css", b_l1_i, "text-align", "center"),
        css_dla("styl2.css", b_p1_i, "text-align", "center"),
        css_dla("styl2.css", b_p3_i, "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Rozmiar czcionki 150% dla drugiego lewego bloku",
    css_dla("styl2.css", b_l2_i, "font-size", "150%"),
)

kryterium(
    "R.4.8",
    "Styl dla nagłówka h2: rozmiar czcionki 250%",
    ktorykolwiek(
        css("styl2.css", "h2", "font-size", "250%"),
        css_dla("styl2.css", s_i, "font-size", "250%", selektor_html="h2", wszystkie=True),
    ),
)

kryterium(
    "R.4.9",
    "Styl dla obrazu: marginesy wewnętrzne (padding) 4px",
    ktorykolwiek(
        css("styl2.css", "img", "padding", "4px"),
        css_dla("styl2.css", s_i, "padding", "4px", selektor_html="img", wszystkie=True),
    ),
)

kryterium(
    "R.4.10",
    "Styl dla obrazu z pseudoklasą hover: padding 3px, obramowanie 1px solid SteelBlue",
    wszystkie(
        ktorykolwiek(
            css("styl2.css", "img:hover", "padding", "3px"),
            css_dla("styl2.css", s_i, "padding", "3px", selektor_html="img", pseudoklasa="hover", wszystkie=True),
        ),
        ktorykolwiek(
            css("styl2.css", "img:hover", "border", "1px solid SteelBlue"),
            css_dla("styl2.css", s_i, "border", "1px solid SteelBlue", selektor_html="img", pseudoklasa="hover", wszystkie=True),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt (uruchamiany w przeglądarce)
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt napisano w języku JavaScript (po stronie przeglądarki)",
    js_istnieje(s_f),
)

# Kolejne pola radio: Krótkie, Średnie, Półdługie, Długie
CENY = [25, 30, 40, 50]


def _wypisane(strona):
    """Kwoty wypisane przez skrypt, czyli liczby, których nie było na stronie przed wciśnięciem przycisku."""
    if strona.blad or strona.soup.body is None:
        return set()
    przed = blok(s_f, selektor="body").tag.get_text(" ")
    po = " ".join([strona.soup.body.get_text(" "), *strona.alerty])
    wzor = r"\d+(?:[.,]\d+)?"
    return {float(x.replace(",", ".")) for x in Counter(re.findall(wzor, po)) - Counter(re.findall(wzor, przed))}


# Strona fryzura.html po wybraniu kolejnych pól radio i wciśnięciu przycisku
s_wybrane = [uruchom_js(s_f, [("zaznacz", ("input[type='radio']", nr)), ("klik", SEL_PRZYCISK)]) for nr in range(4)]


def _sprawdza_wybor():
    """Czy cena zależy od wybranego pola (przy odwróconych warunkach dla czterech pól są najwyżej dwie różne ceny)?"""
    if s_wybrane[0].blad:
        return False, s_wybrane[0].blad
    rozne = {frozenset(_wypisane(s)) for s in s_wybrane} - {frozenset()}
    return len(rozne) >= 3, "wypisana cena nie zależy od wybranego pola radio"


def _cena_z_tabeli():
    for s, cena in zip(s_wybrane, CENY):
        if s.blad:
            return False, s.blad
        if _wypisane(s) != {cena}:
            return False, f"fryzura.html: skrypt nie wypisał ceny {cena} (wypisane liczby: {sorted(_wypisane(s))})"
    return True, ""


kryterium(
    "R.5.2",
    "Skrypt sprawdza instrukcją warunkową lub wyboru, które pole radio jest zaznaczone",
    wszystkie(
        js_zawiera(s_f, r"\.checked|:checked", regex=True),
        js_zawiera(s_f, r"\b(?:if|switch)\s*\(|\?", regex=True),
        _sprawdza_wybor(),
    ),
)

kryterium(
    "R.5.3",
    "Skrypt ustala cenę strzyżenia zgodnie z tabelą (25, 30, 40, 50)",
    _cena_z_tabeli(),
)

kryterium(
    "R.5.4",
    "Skrypt wypisuje wynik pod przyciskiem wg wzoru 'Cena strzyżenia: <wartość>'",
    wszystkie(
        html_tekst_po(s_wybrane[2], SEL_PRZYCISK, re.compile(r"Cena strzy[zż]enia: ?\d+", re.I)),
        (not s_wybrane[2].wyslano, "przycisk wysyła formularz, więc strona się przeładowuje i wynik znika"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
