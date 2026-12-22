import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2019-06-02", baza="samochody", import_sql="baza.sql", uzytkownicy=["andrzej@localhost"])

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
    "Zapytanie 1: marka i model z tabeli samochody dla kolor = 'czerwony' (3 rekordy)",
    zapytanie(
        1,
        wierszy=3,
        kolumn=2,
        nazwy_kolumn=["marka", "model"],
        wszystkie_wiersze=[
            ("Fiat", "Punto"),
            ("Fiat", "Punto"),
            ("Toyota", "Corolla"),
        ],
        kolejnosc=False,
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: UPDATE samochody SET stan = 'dobry' WHERE rocznik = 2003",
    wszystkie(
        zapytanie(2, sql_zawiera=[r"UPDATE\s+`?samochody`?\s+SET\s+`?stan`?\s*=\s*['\"]dobry['\"]\s+WHERE\s+`?rocznik`?\s*(?:=|LIKE)\s*['\"]?2003['\"]?"]),
        sql_sprawdz("SELECT stan FROM samochody WHERE rocznik = 2003", wartosc="dobry"),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: utworzenie użytkownika andrzej@localhost z hasłem andrzej1@",
    wszystkie(
        zapytanie(3, sql_zawiera=[r"CREATE\s+USER\s+['\"`]?andrzej['\"`]?@['\"`]?localhost['\"`]?\s+IDENTIFIED\s+BY\s+['\"]andrzej1@['\"]"]),
        sql_uzytkownik("andrzej", "localhost"),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: nadanie użytkownikowi andrzej@localhost wyłącznie SELECT, UPDATE na tabeli samochody",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"GRANT\s+SELECT\s*,\s*UPDATE|GRANT\s+UPDATE\s*,\s*SELECT"]),
        sql_uprawnienia("andrzej", ["SELECT", "UPDATE"], tabela="samochody", baza="samochody", host="localhost", tylko_te=True),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s_st = "stacja.html"
s_obl = "obliczenia.html"

b_bl_st = blok(s_st, zawiera_tekst="Stacja Paliw")
b_bp_st = blok(s_st, zawiera_selektor="img[src='home.png']")
b_gl_st = blok(s_st, zawiera_tekst="Godziny otwarcia stacji paliw")
b_l_st = blok(s_st, zawiera_tekst="Pobierz kwerendy")
b_p_st = blok(s_st, zawiera_selektor="img[src='samochod.png']")
b_stop_st = blok(s_st, zawiera_tekst="Stronę opracował")

b_bl_obl = blok(s_obl, zawiera_tekst="Stacja Paliw")
b_bp_obl = blok(s_obl, zawiera_selektor="img[src='home.png']")
b_gl_obl = blok(s_obl, zawiera_tekst="Oblicz koszt paliwa")
b_l_obl = blok(s_obl, zawiera_tekst="Pobierz kwerendy")
b_p_obl = blok(s_obl, zawiera_selektor="img[src='samochod.png']")
b_stop_obl = blok(s_obl, zawiera_tekst="Stronę opracował")

b_kont_st = rodzic(b_bl_st, "kontener strony stacja.html")


SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"
SEL_POLE = "input:not([type='button']):not([type='submit']):not([type='reset'])"


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


def _przycisk_oblicz(el_ref):
    if el_ref.tag is None:
        return False, f"brak bloku ({el_ref.opis})"
    for el in el_ref.tag.select(SEL_PRZYCISK):
        etyk = el.get("value") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(etyk) == "oblicz":
            return True, ""
    return False, f"{el_ref.strona.nazwa}: brak przycisku o treści 'OBLICZ'"


def _tabela_godziny():
    if b_gl_st.tag is None:
        return False, f"brak bloku ({b_gl_st.opis})"
    tab = b_gl_st.tag.find("table")
    if not tab:
        return False, "brak tabeli w bloku głównym stacja.html"
    oczekiwane = [
        ["dzien", "od", "do"],
        ["pn - sb", "6:00", "24:00"],
        ["nd", "7:00", "24:00"],
    ]
    tr_list = tab.find_all("tr")
    if len(tr_list) != 3:
        return False, f"tabela ma {len(tr_list)} wierszy, oczekiwano 3"
    for idx, (tr, ocz_w) in enumerate(zip(tr_list, oczekiwane), start=1):
        kom = [normalizuj_tekst(c.get_text(" ", strip=True)) for c in tr.find_all(["td", "th"], recursive=False)]
        if kom != ocz_w:
            return False, f"wiersz {idx} tabeli to {kom}, oczekiwano {ocz_w}"
    return True, ""


kryterium(
    "R.2.1",
    "Plik samochod.png przeskalowany z zachowaniem proporcji: wysokość 200 px, szerokość 271 px (±5 px)",
    wszystkie(
        obraz("samochod.png", wysokosc=200, tolerancja=0),
        obraz("samochod.png", szerokosc=271, tolerancja=5),
    ),
)

kryterium(
    "R.2.2",
    "Pliki stacja.html i obliczenia.html oraz na przynajmniej jednej stronie standard kodowania polskich znaków",
    wszystkie(
        pliki_istnieja(s_st, s_obl),
        ktorykolwiek(html5(s_st, wymagaj_lang=False), html5(s_obl, wymagaj_lang=False)),
    ),
)

kryterium(
    "R.2.3",
    "Tytuł przynajmniej jednej strony: Stacja paliw",
    ktorykolwiek(html_tytul(s_st, "Stacja paliw"), html_tytul(s_obl, "Stacja paliw")),
)

kryterium(
    "R.2.4",
    "Układ przynajmniej jednej strony: baner-lewy, baner-prawy, główny, lewy, prawy, stopka (znaczniki sekcji)",
    ktorykolwiek(
        wszystkie(
            _rozne_bloki(b_bl_st, b_bp_st, b_gl_st, b_l_st, b_p_st, b_stop_st),
            html_element(s_st, "header, section, div, article, aside, main, nav, footer", min_ile=6),
        ),
        wszystkie(
            _rozne_bloki(b_bl_obl, b_bp_obl, b_gl_obl, b_l_obl, b_p_obl, b_stop_obl),
            html_element(s_obl, "header, section, div, article, aside, main, nav, footer", min_ile=6),
        ),
    ),
)

kryterium(
    "R.2.5",
    "h1 'Stacja Paliw' (baner-lewy), h3 'Godziny otwarcia stacji paliw' i 'Oblicz koszt paliwa', paragraf z PESEL (stopka)",
    wszystkie(
        ktorykolwiek(html_tekst(b_bl_st, "h1", "Stacja Paliw"), html_tekst(b_bl_obl, "h1", "Stacja Paliw")),
        html_tekst(b_gl_st, "h3", "Godziny otwarcia stacji paliw"),
        html_tekst(b_gl_obl, "h3", "Oblicz koszt paliwa"),
        ktorykolwiek(
            html_podpis(b_stop_st, "p", "Stronę opracował:"),
            html_podpis(b_stop_obl, "p", "Stronę opracował:"),
        ),
    ),
)

kryterium(
    "R.2.6",
    "W bloku prawym obraz samochod.png z tekstem alternatywnym 'samochód'",
    ktorykolwiek(
        wszystkie(
            html_atrybut(b_p_st, "img", "src", "samochod.png"),
            html_atrybut(b_p_st, "img[src='samochod.png']", "alt", "samochód"),
        ),
        wszystkie(
            html_atrybut(b_p_obl, "img", "src", "samochod.png"),
            html_atrybut(b_p_obl, "img[src='samochod.png']", "alt", "samochód"),
        ),
    ),
)

kryterium(
    "R.2.7",
    "Na stacja.html w bloku głównym tabela 3x3 zgodna z obrazem 2 arkusza",
    wszystkie(
        html_tabela(b_gl_st, wierszy=3, kolumn=3, wymagaj_td=True),
        _tabela_godziny(),
    ),
)

kryterium(
    "R.2.8",
    "Na obliczenia.html w bloku głównym dwa pola edycyjne oraz przycisk 'OBLICZ'",
    wszystkie(
        html_element(b_gl_obl, SEL_POLE, dokladnie=2),
        _przycisk_oblicz(b_gl_obl),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu strony w przeglądarce w pełni zgodny z obrazem 1 w arkuszu")

kryterium(
    "R.3.2",
    "Obraz home.png prowadzi do stacja.html oraz obraz znak.png prowadzi do obliczenia.html",
    ktorykolwiek(
        wszystkie(
            html_link(s_st, href="stacja.html", wzgledna=True, zawiera_img="home.png"),
            html_link(s_st, href="obliczenia.html", wzgledna=True, zawiera_img="znak.png"),
        ),
        wszystkie(
            html_link(s_obl, href="stacja.html", wzgledna=True, zawiera_img="home.png"),
            html_link(s_obl, href="obliczenia.html", wzgledna=True, zawiera_img="znak.png"),
        ),
    ),
)

kryterium(
    "R.3.3",
    "Odnośnik 'Pobierz kwerendy' do pliku kwerendy.txt",
    ktorykolwiek(
        html_link(s_st, href="kwerendy.txt", tekst="Pobierz kwerendy", wzgledna=True),
        html_link(s_obl, href="kwerendy.txt", tekst="Pobierz kwerendy", wzgledna=True),
    ),
)

kryterium(
    "R.3.4",
    "Na obliczenia.html po wciśnięciu przycisku OBLICZ wywoływana jest funkcja ze skryptu",
    html_zdarzenie(b_gl_obl, SEL_PRZYCISK, "onclick", istnieje_funkcja=True),
)

kryterium(
    "R.3.5",
    "Na obliczenia.html pola edycyjne są typu numerycznego (number)",
    html_element(b_gl_obl, "input[type='number']", dokladnie=2),
)

kryterium(
    "R.3.6",
    "Przynajmniej jedna strona podłączona do zewnętrznego arkusza styl3.css (jedyne źródło formatowania)",
    ktorykolwiek(
        html_arkusz_css(s_st, "styl3.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(s_obl, "styl3.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Helvetica",
    ktorykolwiek(
        css("styl3.css", ["*", "body", "html"], "font-family", "Helvetica"),
        css_dla("styl3.css", b_kont_st, "font-family", "Helvetica"),
    ),
)

kryterium(
    "R.4.2",
    "Tło rgb(130, 69, 85) dla bloków lewych i prawych oraz rgb(240, 234, 226) dla głównego i stopki",
    wszystkie(
        css_dla("styl3.css", b_bl_st, "background-color", "rgb(130, 69, 85)"),
        css_dla("styl3.css", b_bp_st, "background-color", "rgb(130, 69, 85)"),
        css_dla("styl3.css", b_l_st, "background-color", "rgb(130, 69, 85)"),
        css_dla("styl3.css", b_p_st, "background-color", "rgb(130, 69, 85)"),
        css_dla("styl3.css", b_gl_st, "background-color", "rgb(240, 234, 226)"),
        css_dla("styl3.css", b_stop_st, "background-color", "rgb(240, 234, 226)"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla wszystkich bloków lewych i prawych",
    wszystkie(
        css_dla("styl3.css", b_bl_st, "color", "white"),
        css_dla("styl3.css", b_bp_st, "color", "white"),
        css_dla("styl3.css", b_l_st, "color", "white"),
        css_dla("styl3.css", b_p_st, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość wszystkich bloków lewych i prawych na 200px",
    wszystkie(
        css_dla("styl3.css", b_bl_st, "height", "200px"),
        css_dla("styl3.css", b_bp_st, "height", "200px"),
        css_dla("styl3.css", b_l_st, "height", "200px"),
        css_dla("styl3.css", b_p_st, "height", "200px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość bloków lewych na 30% oraz prawych na 70%",
    wszystkie(
        css_dla("styl3.css", b_bl_st, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_l_st, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_bp_st, "width", "70%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_p_st, "width", "70%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla wszystkich bloków lewych i prawych",
    wszystkie(
        css_dla("styl3.css", b_bl_st, "text-align", "center"),
        css_dla("styl3.css", b_bp_st, "text-align", "center"),
        css_dla("styl3.css", b_l_st, "text-align", "center"),
        css_dla("styl3.css", b_p_st, "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Marginesy wewnętrzne (padding) dla bloku głównego i stopki na 120px",
    wszystkie(
        css_dla("styl3.css", b_gl_st, "padding", "120px"),
        css_dla("styl3.css", b_stop_st, "padding", "120px"),
    ),
)

kryterium(
    "R.4.8",
    "Tabela i komórki tabeli: border 1px solid rgb(130, 69, 85), color rgb(130, 69, 85), padding 10px",
    wszystkie(
        css_dla("styl3.css", s_st, "border", "1px solid rgb(130, 69, 85)", selektor_html="table"),
        css_dla("styl3.css", s_st, "border", "1px solid rgb(130, 69, 85)", selektor_html="td", wszystkie=True),
        css_dla("styl3.css", s_st, "color", "rgb(130, 69, 85)", selektor_html="table"),
        css_dla("styl3.css", s_st, "color", "rgb(130, 69, 85)", selektor_html="td", wszystkie=True),
        css_dla("styl3.css", s_st, "padding", "10px", selektor_html="table"),
        css_dla("styl3.css", s_st, "padding", "10px", selektor_html="td", wszystkie=True),
    ),
)

kryterium(
    "R.4.9",
    "Kolor czcionki rgb(240, 234, 226) dla odnośnika",
    ktorykolwiek(
        css("styl3.css", "a", "color", "rgb(240, 234, 226)"),
        css_dla("styl3.css", b_l_st, "color", "rgb(240, 234, 226)", selektor_html="a", wszystkie=True),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt (uruchamiany w przeglądarce)
# ---------------------------------------------------------------------------

# Oznacza pola, których wartość odczytuje skrypt
_SLEDZ_ODCZYT = """
for (const w of ['value', 'valueAsNumber']) {
    const d = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, w);
    Object.defineProperty(HTMLInputElement.prototype, w, {...d, get() { this.dataset.odczyt = 1; return d.get.call(this); }});
}
"""
_ZAPISZ_ODCZYT = "document.querySelectorAll('[data-odczyt]').forEach(e => { e.dataset.pobrano = 1; });"


def _oblicz(rodzaj, litry):
    """Strona obliczenia.html po wpisaniu rodzaju paliwa i liczby litrów oraz wciśnięciu przycisku OBLICZ."""
    return uruchom_js(s_obl, [
        ("js", _SLEDZ_ODCZYT),
        ("wpisz", (SEL_POLE, 0), rodzaj),
        ("wpisz", (SEL_POLE, 1), litry),
        ("klik", SEL_PRZYCISK, "OBLICZ"),
        ("js", _ZAPISZ_ODCZYT),
    ])


def _liczby(tekst):
    return Counter(float(x.replace(",", ".")) for x in re.findall(r"\d+(?:[.,]\d+)?", tekst))


def _koszt(strona, oczekiwany):
    """Czy wśród liczb wypisanych przez skrypt (na stronie lub w komunikacie) jest oczekiwany koszt?"""
    if strona.blad:
        return False, strona.blad
    przed = blok(s_obl, selektor="body").tag.get_text(" ")
    nowe = _liczby(" ".join([strona.soup.body.get_text(" "), *strona.alerty])) - _liczby(przed)
    return (
        any(abs(x - oczekiwany) < 0.001 for x in nowe),
        f"{strona.nazwa}: skrypt nie wypisał kosztu {oczekiwany} (wypisane liczby: {sorted(nowe)})",
    )


s_benzyna = _oblicz(1, 10)
s_olej = _oblicz(2, 7)
s_inne = [_oblicz(3, 10), _oblicz(0, 7)]

kryterium(
    "R.5.1",
    "Skrypt napisano w języku JavaScript (po stronie przeglądarki)",
    js_istnieje(s_obl),
)

kryterium(
    "R.5.2",
    "Skrypt pobiera wartości z obu pól edycyjnych",
    wszystkie(
        js_zawiera(s_obl, r"\.value", regex=True),
        js_zawiera(s_obl, r"getElementById|querySelector|getElementsBy", regex=True),
        html_element(s_benzyna, f"{SEL_POLE}[data-pobrano]", dokladnie=2),
    ),
)

kryterium(
    "R.5.3",
    "Koszt paliwa obliczany jako iloczyn litrów i 4 (rodzaj 1) lub 3.5 (rodzaj 2)",
    wszystkie(_koszt(s_benzyna, 40), _koszt(s_olej, 24.5)),
)

kryterium(
    "R.5.4",
    "Dla innego rodzaju paliwa niż 1 i 2 koszt paliwa wynosi 0",
    wszystkie(*(_koszt(s, 0) for s in s_inne)),
)

kryterium(
    "R.5.5",
    "Skrypt wypisuje wynik pod przyciskiem OBLICZ wg wzoru: 'koszt paliwa: <wartość> zł'",
    wszystkie(
        html_tekst_po(s_benzyna, SEL_PRZYCISK, re.compile(r"koszt paliwa: ?\d+([.,]\d+)? ?z[łl]", re.I)),
        (not s_benzyna.wyslano, "przycisk wysyła formularz, więc strona się przeładowuje i wynik znika"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
