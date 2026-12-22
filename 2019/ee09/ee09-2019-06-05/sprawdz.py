import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("ee09-2019-06-05", baza="ciagi", import_sql="baza1.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza1.sql do bazy ciagi udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwisko i rok_urodzenia z matematycy dla rok_urodzenia < 1800 (4 rekordy)",
    wszystkie(
        zapytanie(
            1,
            wierszy=4,
            kolumn=2,
            nazwy_kolumn=["nazwisko", "rok_urodzenia"],
            wszystkie_wiersze=[
                ("Fibonacci", 1175),
                ("Cauchy", 1789),
                ("Euler", 1707),
                ("Leibniz", 1646),
            ],
            kolejnosc=False,
        ),
        # w danych z arkusza nie ma lat urodzenia między 1789 a 1892
        zapytanie_jak_wzor(
            1,
            "SELECT nazwisko, rok_urodzenia FROM matematycy WHERE rok_urodzenia < 1800",
            przed="UPDATE matematycy SET rok_urodzenia = 1800 WHERE id = 5; UPDATE matematycy SET rok_urodzenia = 1799 WHERE id = 1",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: id, imie, nazwisko z matematycy dla liczba_publikacji > 5 i < 20 (2 rekordy)",
    wszystkie(
        zapytanie(
            2,
            wierszy=2,
            kolumn=3,
            nazwy_kolumn=["id", "imie", "nazwisko"],
            wszystkie_wiersze=[
                (2, "Leonardo", "Fibonacci"),
                (3, "Augustin", "Cauchy"),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT id, imie, nazwisko FROM matematycy WHERE liczba_publikacji > 5 AND liczba_publikacji < 20",
            przed="UPDATE matematycy SET liczba_publikacji = CASE id WHEN 1 THEN 19 WHEN 2 THEN 20 WHEN 4 THEN 6 WHEN 5 THEN 5 ELSE 10 END",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: MAX(liczba_publikacji) z matematycy dla rok_urodzenia > 1800 (wartość 20)",
    wszystkie(
        zapytanie(3, wartosc=20),
        # w danych z arkusza nie ma lat urodzenia między 1789 a 1892
        zapytanie_jak_wzor(
            3,
            "SELECT MAX(liczba_publikacji) FROM matematycy WHERE rok_urodzenia > 1800",
            przed="UPDATE matematycy SET rok_urodzenia = 1800 WHERE id = 5; UPDATE matematycy SET rok_urodzenia = 1801 WHERE id = 4",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: usunięcie tabeli typy (DROP TABLE typy)",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"DROP\s+TABLE\s+(?:IF\s+EXISTS\s+)?`?typy`?"]),
        sql_sprawdz("SHOW TABLES LIKE 'typy'", wierszy=0),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s_l = "liczby.html"
s_f = "fib.html"

b_b1_l = blok(s_l, zawiera_tekst="Poznaj Ciągi Liczbowe")
b_b2_l = blok(s_l, zawiera_selektor="h5 a[href='liczby.html'], a[href='liczby.html'] h5")
if b_b2_l.tag is None:
    b_b2_l = blok(s_l, zawiera_tekst="Ciągi arytmetyczne")
b_b3_l = blok(s_l, zawiera_selektor="h5 a[href='fib.html'], a[href='fib.html'] h5")
if b_b3_l.tag is None:
    b_b3_l = blok(s_l, zawiera_tekst="Ciąg Fibonacciego")
b_b4_l = blok(s_l, zawiera_selektor="img[src='obraz1.png']")
b_l_l = blok(s_l, zawiera_selektor="ol")
b_p_l = blok(s_l, zawiera_tekst="Generowanie ciągu arytmetycznego")
b_stop_l = blok(s_l, zawiera_tekst="Autor")

b_b1_f = blok(s_f, zawiera_tekst="Poznaj Ciągi Liczbowe")
b_b2_f = blok(s_f, zawiera_selektor="h5 a[href='liczby.html'], a[href='liczby.html'] h5")
if b_b2_f.tag is None:
    b_b2_f = blok(s_f, zawiera_tekst="Ciągi arytmetyczne")
b_b3_f = blok(s_f, zawiera_selektor="h5 a[href='fib.html'], a[href='fib.html'] h5")
if b_b3_f.tag is None:
    b_b3_f = blok(s_f, zawiera_tekst="Ciąg Fibonacciego")
b_b4_f = blok(s_f, zawiera_selektor="img[src='obraz1.png']")
b_l_f = blok(s_f, zawiera_selektor="ol")
b_p_f = blok(s_f, zawiera_selektor="img[src='obraz2.jpg']")
b_stop_f = blok(s_f, zawiera_tekst="Autor")

b_kont_l = rodzic(b_b1_l, "kontener strony liczby.html")


SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"
SEL_POLE = "input:not([type='button']):not([type='submit']):not([type='reset'])"


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


def _przycisk_generuj():
    if b_p_l.tag is None:
        return False, "brak bloku prawego na liczby.html"
    for el in b_p_l.tag.select(SEL_PRZYCISK):
        etyk = el.get("value") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(etyk) == "generuj ciag":
            return True, ""
    return False, "liczby.html: brak przycisku o treści 'Generuj ciąg'"


def _kolor_szary_pol():
    """Czy KAŻDE pole edycyjne ma w styl2.css szary kolor czcionki (dowolny odcień)?"""
    reguly, _, blad = sprawdzarka._parsuj_css("styl2.css")
    if blad:
        return False, blad
    pola = b_p_l.tag.select(SEL_POLE) if b_p_l.tag is not None else []
    if not pola:
        return False, "brak pól edycyjnych"
    # domyślny kolor całej strony (#2F2F2F) też jest szary, a ma być ustawiony dla pola
    wlasne = [(sel, dekl) for sel, dekl in reguly.items() if sel.strip() != "*"]
    for nr, pole in enumerate(pola, start=1):
        kolor = ""
        for dekl in sprawdzarka._deklaracje_tagu(wlasne, b_p_l.strona.soup, pole):
            kolor = dekl.get("color", kolor)
        k = sprawdzarka._parsuj_kolor(kolor)
        if k is None or max(k[:3]) - min(k[:3]) > 15 or not 30 <= k[0] <= 230:
            return False, f"w styl2.css pole edycyjne nr {nr} nie ma szarego koloru czcionki"
    return True, ""


kryterium(
    "R.2.1",
    "obraz1.png: wys. 80 px, szer. 130 px (±5 px), przezroczystość; obraz2.jpg: wys. 450 px, szer. 802 px (±5 px)",
    wszystkie(
        obraz("obraz1.png", wysokosc=80, tolerancja=0, przezroczyste=True, format="PNG"),
        obraz("obraz1.png", szerokosc=130, tolerancja=5),
        obraz("obraz2.jpg", wysokosc=450, tolerancja=0),
        obraz("obraz2.jpg", szerokosc=802, tolerancja=5),
    ),
)

kryterium(
    "R.2.2",
    "Pliki liczby.html i fib.html oraz standard kodowania polskich znaków",
    wszystkie(
        pliki_istnieja(s_l, s_f),
        ktorykolwiek(html5(s_l, wymagaj_lang=False), html5(s_f, wymagaj_lang=False)),
    ),
)

kryterium(
    "R.2.3",
    "Tytuł przynajmniej jednej strony: Ciągi liczbowe",
    ktorykolwiek(html_tytul(s_l, "Ciągi liczbowe"), html_tytul(s_f, "Ciągi liczbowe")),
)

kryterium(
    "R.2.4",
    "Podział strony na bloki (znaczniki sekcji): 4 bloki banera, lewy, prawy, stopka",
    ktorykolwiek(
        wszystkie(
            _rozne_bloki(b_b1_l, b_b2_l, b_b3_l, b_b4_l, b_l_l, b_p_l, b_stop_l),
            html_element(s_l, "header, section, div, article, aside, main, nav, footer", min_ile=7),
        ),
        wszystkie(
            _rozne_bloki(b_b1_f, b_b2_f, b_b3_f, b_b4_f, b_l_f, b_p_f, b_stop_f),
            html_element(s_f, "header, section, div, article, aside, main, nav, footer", min_ile=7),
        ),
    ),
)

kryterium(
    "R.2.5",
    "h2 'Poznaj Ciągi Liczbowe', h5 'Ciągi arytmetyczne' i 'Ciąg Fibonacciego', paragraf w stopce, h2 'Generowanie ciągu arytmetycznego'",
    wszystkie(
        ktorykolwiek(html_tekst(b_b1_l, "h2", "Poznaj Ciągi Liczbowe"), html_tekst(b_b1_f, "h2", "Poznaj Ciągi Liczbowe")),
        ktorykolwiek(html_tekst(b_b2_l, "h5", "Ciągi arytmetyczne"), html_tekst(b_b2_f, "h5", "Ciągi arytmetyczne")),
        ktorykolwiek(html_tekst(b_b3_l, "h5", "Ciąg Fibonacciego"), html_tekst(b_b3_f, "h5", "Ciąg Fibonacciego")),
        ktorykolwiek(html_element(b_stop_l, "p", min_ile=1), html_element(b_stop_f, "p", min_ile=1)),
        html_tekst(b_p_l, "h2", "Generowanie ciągu arytmetycznego"),
    ),
)

kryterium(
    "R.2.6",
    "obraz1.png (4. blok banera) oraz obraz2.jpg (prawy na fib.html), oba z alt 'Fibonacci'",
    wszystkie(
        ktorykolwiek(
            wszystkie(
                html_atrybut(b_b4_l, "img", "src", "obraz1.png"),
                html_atrybut(b_b4_l, "img[src='obraz1.png']", "alt", "Fibonacci"),
            ),
            wszystkie(
                html_atrybut(b_b4_f, "img", "src", "obraz1.png"),
                html_atrybut(b_b4_f, "img[src='obraz1.png']", "alt", "Fibonacci"),
            ),
        ),
        html_atrybut(b_p_f, "img", "src", "obraz2.jpg"),
        html_atrybut(b_p_f, "img[src='obraz2.jpg']", "alt", "Fibonacci"),
    ),
)

kryterium(
    "R.2.7",
    "W bloku lewym lista numerowana <ol>, <li> z 3 elementami",
    ktorykolwiek(
        wszystkie(
            html_element(b_l_l, "ol", min_ile=1),
            html_element(b_l_l, "ol li", dokladnie=3),
            html_tekst(b_l_l, "ol li", ["ciągi arytmetyczne", "ciągi geometryczne", "ciąg Fibonacciego"]),
        ),
        wszystkie(
            html_element(b_l_f, "ol", min_ile=1),
            html_element(b_l_f, "ol li", dokladnie=3),
            html_tekst(b_l_f, "ol li", ["ciągi arytmetyczne", "ciągi geometryczne", "ciąg Fibonacciego"]),
        ),
    ),
)

kryterium(
    "R.2.8",
    "Na liczby.html w bloku prawym trzy pola typu number oraz przycisk 'Generuj ciąg'",
    wszystkie(
        html_element(b_p_l, "input[type='number']", dokladnie=3),
        _przycisk_generuj(),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu strony w przeglądarce w pełni zgodny z obrazem 1 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'Ciągi arytmetyczne' otwiera liczby.html",
    ktorykolwiek(
        html_link(s_l, href="liczby.html", tekst="Ciągi arytmetyczne", wzgledna=True),
        html_link(s_f, href="liczby.html", tekst="Ciągi arytmetyczne", wzgledna=True),
    ),
)

kryterium(
    "R.3.3",
    "Odnośnik 'Ciąg Fibonacciego' otwiera fib.html",
    ktorykolwiek(
        html_link(s_l, href="fib.html", tekst="Ciąg Fibonacciego", wzgledna=True),
        html_link(s_f, href="fib.html", tekst="Ciąg Fibonacciego", wzgledna=True),
    ),
)

kryterium(
    "R.3.4",
    "Na liczby.html po wciśnięciu przycisku wywoływana jest funkcja ze skryptu",
    html_zdarzenie(b_p_l, SEL_PRZYCISK, "onclick", istnieje_funkcja=True),
)

kryterium(
    "R.3.5",
    "Połączenie z zewnętrznym arkuszem styl2.css jako jedynym źródłem formatowania",
    ktorykolwiek(
        html_arkusz_css(s_l, "styl2.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(s_f, "styl2.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Verdana",
    ktorykolwiek(
        css("styl2.css", ["*", "body", "html"], "font-family", "Verdana"),
        css_dla("styl2.css", b_kont_l, "font-family", "Verdana"),
    ),
)

kryterium(
    "R.4.2",
    "Tło #DCDCDC dla bloków banera i stopki oraz #808080 dla bloku lewego i prawego",
    wszystkie(
        css_dla("styl2.css", b_b1_l, "background-color", "#DCDCDC"),
        css_dla("styl2.css", b_b2_l, "background-color", "#DCDCDC"),
        css_dla("styl2.css", b_b3_l, "background-color", "#DCDCDC"),
        css_dla("styl2.css", b_b4_l, "background-color", "#DCDCDC"),
        css_dla("styl2.css", b_stop_l, "background-color", "#DCDCDC"),
        css_dla("styl2.css", b_l_l, "background-color", "#808080"),
        css_dla("styl2.css", b_p_l, "background-color", "#808080"),
    ),
)

kryterium(
    "R.4.3",
    "Domyślny kolor czcionki #2F2F2F dla całej strony",
    ktorykolwiek(
        css("styl2.css", ["*", "body", "html"], "color", "#2F2F2F"),
        css_dla("styl2.css", b_kont_l, "color", "#2F2F2F"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość bloków banera 80px oraz bloku lewego i prawego 450px",
    wszystkie(
        css_dla("styl2.css", b_b1_l, "height", "80px"),
        css_dla("styl2.css", b_b2_l, "height", "80px"),
        css_dla("styl2.css", b_b3_l, "height", "80px"),
        css_dla("styl2.css", b_b4_l, "height", "80px"),
        css_dla("styl2.css", b_l_l, "height", "450px"),
        css_dla("styl2.css", b_p_l, "height", "450px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość banera 1: 55%, banera 2,3,4: 15%, lewego: 30%, prawego: 70%",
    wszystkie(
        css_dla("styl2.css", b_b1_l, "width", "55%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_b2_l, "width", "15%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_b3_l, "width", "15%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_b4_l, "width", "15%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_l_l, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl2.css", b_p_l, "width", "70%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla 1. bloku banera oraz stopki",
    wszystkie(
        css_dla("styl2.css", b_b1_l, "text-align", "center"),
        css_dla("styl2.css", b_stop_l, "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Nagłówek h5: color #808080, border 1px solid #808080, margin 7px, padding 10px, font-size 80%",
    wszystkie(
        css("styl2.css", "h5", "color", "#808080"),
        css("styl2.css", "h5", "border", "1px solid #808080"),
        css("styl2.css", "h5", "margin", "7px"),
        css("styl2.css", "h5", "padding", "10px"),
        css("styl2.css", "h5", "font-size", "80%"),
    ),
)

kryterium(
    "R.4.8",
    "Szary kolor czcionki (dowolny odcień) dla pola edycyjnego",
    _kolor_szary_pol(),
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


def _generuj(a1, r, n):
    """Strona liczby.html po wpisaniu pierwszego wyrazu, różnicy i liczby wyrazów oraz wciśnięciu przycisku."""
    return uruchom_js(s_l, [
        ("js", _SLEDZ_ODCZYT),
        ("wpisz", (SEL_POLE, 0), a1),
        ("wpisz", (SEL_POLE, 1), r),
        ("wpisz", (SEL_POLE, 2), n),
        ("klik", SEL_PRZYCISK),
        ("js", _ZAPISZ_ODCZYT),
    ])


def _ma_ciag(strona, a1, r, n):
    """Czy skrypt wypisał (na stronie lub w komunikacie) kolejno dokładnie n wyrazów ciągu?"""
    if strona.blad:
        return False, strona.blad
    liczby = [int(x) for x in re.findall(r"\d+", " ".join([strona.soup.body.get_text(" "), *strona.alerty]))]
    wyrazy = [a1 + i * r for i in range(n)]
    ok = any(
        liczby[i:i + n] == wyrazy and liczby[i + n:i + n + 1] != [a1 + n * r]
        for i in range(len(liczby))
    )
    return ok, f"dla danych {a1}, {r}, {n} skrypt nie wypisał ciągu {', '.join(map(str, wyrazy))}"


# Dane z przykładu w arkuszu i drugi zestaw
s_ciag = _generuj(40, 3, 9)
s_ciag2 = _generuj(7, 5, 4)


kryterium(
    "R.5.1",
    "Skrypt napisano w języku JavaScript (po stronie przeglądarki)",
    js_istnieje(s_l),
)

kryterium(
    "R.5.2",
    "Skrypt pobiera wartości z trzech pól edycyjnych",
    wszystkie(
        js_zawiera(s_l, r"\.value", regex=True),
        js_zawiera(s_l, r"getElementById|querySelector|getElementsBy", regex=True),
        html_element(s_ciag, f"{SEL_POLE}[data-pobrano]", dokladnie=3),
    ),
)

kryterium(
    "R.5.3",
    "Skrypt generuje ciąg uwzględniając wyraz początkowy, różnicę i liczbę wyrazów",
    wszystkie(_ma_ciag(s_ciag, 40, 3, 9), _ma_ciag(s_ciag2, 7, 5, 4)),
)

kryterium(
    "R.5.4",
    "Skrypt na liczby.html wypisuje wynik wg wzoru: 'Ciąg arytmetyczny zawiera wyrazy: <wyraz1>, <wyraz2>, ...'",
    wszystkie(
        html_tekst_po(s_ciag, SEL_PRZYCISK, re.compile(r"ci[aą]g arytmetyczny zawiera wyrazy: ?-?\d+(?: ?, ?-?\d+)+", re.I)),
        (not s_ciag.wyslano, "przycisk wysyła formularz, więc strona się przeładowuje i wynik znika"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
