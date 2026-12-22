import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2020-06-04", baza="egzamin1", import_sql="egzamin.sql", uzytkownicy=["kosmetyczka"], bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z egzamin.sql do bazy egzamin1 udokumentowany plikiem egzamin.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa i cena z tabeli uslugi dla cena < 30 (3 rekordy: Masaz twarzy 20, Regulacja brwi 5, Henna 10)",
    wszystkie(
        zapytanie(
            1,
            wierszy=3,
            kolumn=2,
            nazwy_kolumn=["nazwa", "cena"],
            wszystkie_wiersze=[
                ("Masaz twarzy", 20),
                ("Regulacja brwi", 5),
                ("Henna", 10),
            ],
            kolejnosc=False,
        ),
        # ceny 29 i 30 dla innych usług niż w danych z arkusza
        zapytanie_jak_wzor(
            1,
            "SELECT nazwa, cena FROM uslugi WHERE cena < 30",
            przed="UPDATE uslugi SET cena = 30 WHERE id = 4; UPDATE uslugi SET cena = 29 WHERE id = 6",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: suma ceny dla usług kosmetycznych (rodzaj = 1) równa 180",
    wszystkie(
        zapytanie(
            2,
            wartosc=180,
            sql_zawiera=[r"SUM\s*\(\s*`?cena`?\s*\)", r"rodzaj"],
        ),
        # w danych z arkusza usługi z rodzaj = 1 to dokładnie te z kadra_id = 2
        zapytanie_jak_wzor(
            2,
            "SELECT SUM(cena) FROM uslugi WHERE rodzaj = 1",
            przed="UPDATE uslugi SET rodzaj = 1 WHERE id = 5; UPDATE uslugi SET rodzaj = 2 WHERE id = 8",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: utworzenie użytkownika kosmetyczka@localhost z hasłem Kosmet34",
    wszystkie(
        zapytanie(
            3,
            sql_zawiera=[
                r"CREATE\s+USER",
                r"kosmetyczka",
                r"localhost",
                r"IDENTIFIED\s+BY\s+['\"]Kosmet34['\"]",
            ],
        ),
        sql_uzytkownik("kosmetyczka", host="localhost"),
        sql_haslo("kosmetyczka", "Kosmet34", host="localhost"),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: nadanie praw SELECT i INSERT do egzamin1.uslugi użytkownikowi kosmetyczka@localhost",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"GRANT", r"SELECT", r"INSERT", r"uslugi", r"kosmetyczka"]),
        sql_uprawnienia("kosmetyczka", ["SELECT", "INSERT"], tabela="uslugi", baza="egzamin1", host="localhost"),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s_i = "index.html"
s_t = "twarz.html"

b_l1_i = blok(s_i, zawiera_tekst="W ofercie")
b_l2_i = blok(s_i, zawiera_selektor="img[src='obraz1.jpg']")
b_p1_i = blok(s_i, zawiera_tekst="Salon Kosmetyczny")
b_p2_i = blok(s_i, zawiera_selektor="img[src='obraz2.jpg']")
b_st_i = blok(s_i, zawiera_tekst="Autor")
b_kontener_i = rodzic(b_l1_i, "kontener całej strony")

b_l1_t = blok(s_t, zawiera_tekst="W ofercie")
b_l2_t = blok(s_t, zawiera_selektor="img[src='obraz1.jpg']")
b_p1_t = blok(s_t, zawiera_tekst="Salon Kosmetyczny")
b_p2_t = blok(s_t, zawiera_tekst="Sprawdź cenę swojej wizyty")
b_st_t = blok(s_t, zawiera_tekst="Autor")
b_kontener_t = rodzic(b_l1_t, "kontener całej strony")


SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


def _lista_zagniezdzona(b_lewy1):
    if b_lewy1.tag is None:
        return False, "brak pierwszego bloku lewego"
    ul = b_lewy1.tag.find("ul")
    if not ul:
        return False, "brak listy punktowej <ul> w pierwszym bloku lewym"
    li_glowne = ul.find_all("li", recursive=False)
    if len(li_glowne) != 3:
        return False, f"lista <ul> ma {len(li_glowne)} elementów, oczekiwano 3"
    ol = li_glowne[0].find("ol")
    if not ol:
        return False, "pierwszy element listy <ul> nie ma zagnieżdżonej listy numerowanej <ol>"
    li_wew = ol.find_all("li", recursive=False)
    if len(li_wew) != 3:
        return False, f"lista <ol> ma {len(li_wew)} elementów, oczekiwano 3"
    return True, ""


def _przycisk_sprawdz_cene():
    if b_p2_t.tag is None:
        return False, "brak drugiego bloku prawego na twarz.html"
    for el in b_p2_t.tag.select(SEL_PRZYCISK):
        tekst = el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(tekst) == normalizuj_tekst("Sprawdź cenę"):
            return True, ""
    return False, "na twarz.html w drugim bloku prawym brak przycisku 'Sprawdź cenę'"


kryterium(
    "R.2.1",
    "obraz1.jpg przeskalowany do wys. 250 px (szer. 200 ±2 px) lub obraz2.jpg do szer. 800 px (wys. 339 ±2 px)",
    ktorykolwiek(
        wszystkie(
            obraz("obraz1.jpg", wysokosc=250, tolerancja=0),
            obraz("obraz1.jpg", szerokosc=200, tolerancja=2),
        ),
        wszystkie(
            obraz("obraz2.jpg", szerokosc=800, tolerancja=0),
            obraz("obraz2.jpg", wysokosc=339, tolerancja=2),
        ),
    ),
)

kryterium(
    "R.2.2",
    "Pliki index.html i twarz.html oraz na przynajmniej jednej stronie właściwe kodowanie polskich znaków",
    wszystkie(
        plik_istnieje(s_i),
        plik_istnieje(s_t),
        ktorykolwiek(html5(s_i, wymagaj_lang=False), html5(s_t, wymagaj_lang=False)),
    ),
)

kryterium(
    "R.2.3",
    "Tytuł strony 'Usługi kosmetyczne' przynajmniej na jednej stronie",
    ktorykolwiek(html_tytul(s_i, "Usługi kosmetyczne"), html_tytul(s_t, "Usługi kosmetyczne")),
)

kryterium(
    "R.2.4",
    "Podział strony na bloki (znaczniki sekcji): 2 bloki lewe, 2 bloki prawe, stopka",
    ktorykolwiek(
        wszystkie(
            _rozne_bloki(b_l1_i, b_l2_i, b_p1_i, b_p2_i, b_st_i),
            html_element(s_i, "header, section, div, article, aside, main, nav, footer", min_ile=5),
        ),
        wszystkie(
            _rozne_bloki(b_l1_t, b_l2_t, b_p1_t, b_p2_t, b_st_t),
            html_element(s_t, "header, section, div, article, aside, main, nav, footer", min_ile=5),
        ),
    ),
)

kryterium(
    "R.2.5",
    "Nagłówki h2 'W ofercie', h1 'Salon Kosmetyczny', h4 'Telefon: 111 222 333', h2 'Sprawdź cenę swojej wizyty' oraz <p>",
    wszystkie(
        ktorykolwiek(html_tekst(b_l1_i, "h2", "W ofercie"), html_tekst(b_l1_t, "h2", "W ofercie")),
        ktorykolwiek(html_tekst(b_p1_i, "h1", "Salon Kosmetyczny"), html_tekst(b_p1_t, "h1", "Salon Kosmetyczny")),
        ktorykolwiek(html_tekst(b_p2_i, "h4", "Telefon: 111 222 333"), html_tekst(b_p2_t, "h4", "Telefon: 111 222 333")),
        ktorykolwiek(html_tekst(b_p2_t, "h2", "Sprawdź cenę swojej wizyty"), html_tekst(b_p2_i, "h2", "Sprawdź cenę swojej wizyty")),
        ktorykolwiek(html_element(s_i, "p", min_ile=1), html_element(s_t, "p", min_ile=1)),
    ),
)

kryterium(
    "R.2.6",
    "obraz1.jpg z alt 'Kosmetyczka' (2. lewy) oraz obraz2.jpg z alt 'Zabiegi kosmetyczne' (2. prawy na index.html)",
    wszystkie(
        ktorykolwiek(
            wszystkie(
                html_atrybut(b_l2_i, "img", "src", "obraz1.jpg"),
                html_atrybut(b_l2_i, "img[src='obraz1.jpg']", "alt", "Kosmetyczka"),
            ),
            wszystkie(
                html_atrybut(b_l2_t, "img", "src", "obraz1.jpg"),
                html_atrybut(b_l2_t, "img[src='obraz1.jpg']", "alt", "Kosmetyczka"),
            ),
        ),
        html_atrybut(b_p2_i, "img", "src", "obraz2.jpg"),
        html_atrybut(b_p2_i, "img[src='obraz2.jpg']", "alt", "Zabiegi kosmetyczne"),
    ),
)

kryterium(
    "R.2.7",
    "W 1. bloku lewym lista punktowa <ul> z 3 elementami i zagnieżdżoną listą <ol> z 3 elementami w 1. elemencie",
    ktorykolwiek(_lista_zagniezdzona(b_l1_i), _lista_zagniezdzona(b_l1_t)),
)

kryterium(
    "R.2.8",
    "Na twarz.html w 2. bloku prawym 4 pola checkbox oraz przycisk 'Sprawdź cenę'",
    wszystkie(
        html_element(b_p2_t, "input[type='checkbox']", dokladnie=4),
        _przycisk_sprawdz_cene(),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu strony w przeglądarce w pełni zgodny z Obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'Zabiegi na twarz' prowadzi do twarz.html (ścieżka względna)",
    ktorykolwiek(
        html_link(s_i, href="twarz.html", tekst="Zabiegi na twarz", wzgledna=True),
        html_link(s_t, href="twarz.html", tekst="Zabiegi na twarz", wzgledna=True),
    ),
)

kryterium(
    "R.3.3",
    "Odnośnik 'Do strony głównej' prowadzi do index.html (ścieżka względna)",
    ktorykolwiek(
        html_link(s_i, href="index.html", tekst="Do strony głównej", wzgledna=True),
        html_link(s_t, href="index.html", tekst="Do strony głównej", wzgledna=True),
    ),
)

kryterium(
    "R.3.4",
    "Po wciśnięciu przycisku wywoływana jest funkcja zapisana skryptem",
    html_zdarzenie(b_p2_t, SEL_PRZYCISK, "onclick", istnieje_funkcja=True),
)

kryterium(
    "R.3.5",
    "Połączenie z zewnętrznym arkuszem styl.css jako jedynym źródłem formatowania, poprawne selektory",
    ktorykolwiek(
        html_arkusz_css(s_i, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(s_t, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Garamond",
    ktorykolwiek(
        css("styl.css", ["*", "body", "html"], "font-family", "Garamond"),
        css_dla("styl.css", b_kontener_i, "font-family", "Garamond"),
        css_dla("styl.css", b_kontener_t, "font-family", "Garamond"),
    ),
)

kryterium(
    "R.4.2",
    "Kolor tła: Indigo dla 1. bloku prawego i stopki, Lavender dla pozostałych bloków",
    wszystkie(
        css_dla("styl.css", b_p1_i, "background-color", "Indigo"),
        css_dla("styl.css", b_st_i, "background-color", "Indigo"),
        css_dla("styl.css", b_l1_i, "background-color", "Lavender"),
        css_dla("styl.css", b_l2_i, "background-color", "Lavender"),
        css_dla("styl.css", b_p2_i, "background-color", "Lavender"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla pierwszego bloku prawego i stopki",
    wszystkie(
        css_dla("styl.css", b_p1_i, "color", "white"),
        css_dla("styl.css", b_st_i, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość bloków: lewe 500px i 300px, prawe 150px i 650px",
    wszystkie(
        css_dla("styl.css", b_l1_i, "height", "500px"),
        css_dla("styl.css", b_l2_i, "height", "300px"),
        css_dla("styl.css", b_p1_i, "height", "150px"),
        css_dla("styl.css", b_p2_i, "height", "650px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość bloków: lewe 25%, prawe 75%",
    wszystkie(
        css_dla("styl.css", b_l1_i, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_l2_i, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_p1_i, "width", "75%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_p2_i, "width", "75%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu: do środka dla bloków prawych, do prawej dla stopki",
    wszystkie(
        css_dla("styl.css", b_p1_i, "text-align", "center"),
        css_dla("styl.css", b_p2_i, "text-align", "center"),
        css_dla("styl.css", b_st_i, "text-align", "right"),
    ),
)

kryterium(
    "R.4.7",
    "Rozmiar czcionki 200% dla bloków prawych",
    wszystkie(
        css_dla("styl.css", b_p1_i, "font-size", "200%"),
        css_dla("styl.css", b_p2_i, "font-size", "200%"),
    ),
)

kryterium(
    "R.4.8",
    "Styl dla listy punktowanej: punktor to kwadrat (square)",
    ktorykolwiek(
        css("styl.css", "ul", "list-style-type", "square"),
        css("styl.css", "ul", "list-style", "square"),
        css_dla("styl.css", b_l1_i, "list-style-type", "square", selektor_html="ul"),
        css_dla("styl.css", b_l1_i, "list-style", "square", selektor_html="ul"),
    ),
)

kryterium(
    "R.4.9",
    "Styl dla obrazu: padding 5px, margin 10px",
    wszystkie(
        ktorykolwiek(
            css("styl.css", "img", "padding", "5px"),
            css_dla("styl.css", s_i, "padding", "5px", selektor_html="img", wszystkie=True),
        ),
        ktorykolwiek(
            css("styl.css", "img", "margin", "10px"),
            css_dla("styl.css", s_i, "margin", "10px", selektor_html="img", wszystkie=True),
        ),
    ),
)

kryterium(
    "R.4.10",
    "Styl dla obrazu z pseudoklasą hover: padding 4px, obramowanie 1px solid Indigo",
    wszystkie(
        ktorykolwiek(
            css("styl.css", "img:hover", "padding", "4px"),
            css_dla("styl.css", s_i, "padding", "4px", selektor_html="img", pseudoklasa="hover", wszystkie=True),
        ),
        ktorykolwiek(
            css("styl.css", "img:hover", "border", "1px solid Indigo"),
            css_dla("styl.css", s_i, "border", "1px solid Indigo", selektor_html="img", pseudoklasa="hover", wszystkie=True),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt (uruchamiany w przeglądarce)
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt napisano w języku JavaScript (po stronie przeglądarki)",
    js_istnieje(s_t),
)

# Kolejne pola checkbox: Piling, Maska, Masaż twarzy, Regulacja brwi
CENY = [45, 30, 20, 5]


def _zaznacz(*pola):
    """Strona twarz.html po zaznaczeniu pól checkbox o podanych numerach i wciśnięciu przycisku."""
    kroki = [("zaznacz" if nr in pola else "odznacz", ("input[type='checkbox']", nr)) for nr in range(4)]
    return uruchom_js(s_t, [*kroki, ("klik", SEL_PRZYCISK)])


def _wypisane(strona):
    """Kwoty wypisane przez skrypt, czyli liczby, których nie było na stronie przed wciśnięciem przycisku."""
    if strona.blad or strona.soup.body is None:
        return set()
    przed = blok(s_t, selektor="body").tag.get_text(" ")
    po = " ".join([strona.soup.body.get_text(" "), *strona.alerty])
    wzor = r"\d+(?:[.,]\d+)?"
    return {float(x.replace(",", ".")) for x in Counter(re.findall(wzor, po)) - Counter(re.findall(wzor, przed))}


s_zadne = _zaznacz()
s_jedno = [_zaznacz(nr) for nr in range(4)]
s_wszystkie = _zaznacz(0, 1, 2, 3)


def _sprawdza_stan_pola():
    """Czy zaznaczenie przynajmniej jednego pola zwiększa sumę (przy odwróconym warunku ją zmniejsza)?"""
    if s_zadne.blad:
        return False, s_zadne.blad
    bez_pol = max(_wypisane(s_zadne), default=0)
    return any(max(_wypisane(s), default=0) > bez_pol for s in s_jedno), "zaznaczenie pola checkbox nie zwiększa sumy"


def _suma_zaznaczonych():
    for s, suma in [*zip(s_jedno, CENY), (s_wszystkie, sum(CENY))]:
        if s.blad:
            return False, s.blad
        if suma not in _wypisane(s):
            return False, f"twarz.html: skrypt nie wypisał sumy {suma} (wypisane liczby: {sorted(_wypisane(s))})"
    return True, ""


kryterium(
    "R.5.2",
    "Skrypt pobiera stan pola checkbox i sprawdza go instrukcją warunkową lub wyboru",
    wszystkie(
        js_zawiera(s_t, r"\.checked|:checked", regex=True),
        js_zawiera(s_t, r"\b(?:if|switch)\s*\(|\?", regex=True),
        _sprawdza_stan_pola(),
    ),
)

kryterium(
    "R.5.3",
    "Skrypt liczy sumę zaznaczonych pól checkbox zgodnie z cenami (45, 30, 20, 5)",
    _suma_zaznaczonych(),
)

kryterium(
    "R.5.4",
    "Skrypt wypisuje wynik pod przyciskiem wg wzoru 'Cena zabiegów: <suma>'",
    wszystkie(
        html_tekst_po(s_wszystkie, SEL_PRZYCISK, re.compile(r"Cena zabieg[oó]w: ?\d+", re.I)),
        (not s_wszystkie.wyslano, "przycisk wysyła formularz, więc strona się przeładowuje i wynik znika"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
