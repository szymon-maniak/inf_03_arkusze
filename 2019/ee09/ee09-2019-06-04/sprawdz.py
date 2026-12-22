import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("ee09-2019-06-04", baza="arytmetyka", import_sql="baza1.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza1.sql do bazy arytmetyka udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: imie i nazwisko z tabeli matematycy dla rok_urodzenia > 1700 (3 rekordy)",
    wszystkie(
        zapytanie(
            1,
            wierszy=3,
            kolumn=2,
            nazwy_kolumn=["imie", "nazwisko"],
            wszystkie_wiersze=[
                ("Stefan", "Banach"),
                ("Augustin", "Cauchy"),
                ("Leonard", "Euler"),
            ],
            kolejnosc=False,
        ),
        # w danych z arkusza nie ma lat urodzenia między 1646 a 1707
        zapytanie_jak_wzor(
            1,
            "SELECT imie, nazwisko FROM matematycy WHERE rok_urodzenia > 1700",
            przed="UPDATE matematycy SET rok_urodzenia = 1700 WHERE id = 5; UPDATE matematycy SET rok_urodzenia = 1701 WHERE id = 2",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: id i nazwisko z tabeli matematycy dla liczba_publikacji > 10 i < 30 (2 rekordy)",
    wszystkie(
        zapytanie(
            2,
            wierszy=2,
            kolumn=2,
            nazwy_kolumn=["id", "nazwisko"],
            wszystkie_wiersze=[
                (1, "Banach"),
                (2, "Fibonacci"),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT id, nazwisko FROM matematycy WHERE liczba_publikacji > 10 AND liczba_publikacji < 30",
            przed="UPDATE matematycy SET liczba_publikacji = 11 WHERE id = 5; UPDATE matematycy SET liczba_publikacji = 29 WHERE id = 1",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: łączna liczba publikacji (SUM) dla rok_urodzenia > 1750 (wartość 30)",
    wszystkie(
        zapytanie(3, wartosc=30),
        # w danych z arkusza nie ma lat urodzenia między 1707 a 1789
        zapytanie_jak_wzor(
            3,
            "SELECT SUM(liczba_publikacji) FROM matematycy WHERE rok_urodzenia > 1750",
            przed="UPDATE matematycy SET rok_urodzenia = 1750 WHERE id = 4; UPDATE matematycy SET rok_urodzenia = 1751 WHERE id = 5",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: utworzenie tabeli publikacje (id int PK NOT NULL AUTO_INCREMENT, tytul tekst, rok int)",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?`?publikacje`?"]),
        sql_tabela_istnieje(
            "publikacje",
            kolumny={"id": "int", "tytul": "tekst", "rok": "int"},
            klucz_glowny="id",
        ),
        sql_sprawdz(
            "SHOW COLUMNS FROM publikacje WHERE Field = 'id'",
            warunek_wierszy=lambda w: (
                bool(w)
                and str(w[0][2]).upper() == "NO"
                and "auto_increment" in str(w[0][5]).lower(),
                "kolumna id nie ma NOT NULL i/lub AUTO_INCREMENT",
            ),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s_dz = "dzialania.html"
s_mn = "mnozenie.html"

b_b1_dz = blok(s_dz, zawiera_selektor="img[src='logo.jpg']")
b_b2_dz = blok(s_dz, zawiera_tekst="Pomocnik Matematyczny")
b_b3_dz = blok(s_dz, zawiera_selektor="h4 a[href='dzialania.html'], a[href='dzialania.html'] h4")
if b_b3_dz.tag is None:
    b_b3_dz = blok(s_dz, zawiera_tekst="Działania")
b_b4_dz = blok(s_dz, zawiera_selektor="h4 a[href='mnozenie.html'], a[href='mnozenie.html'] h4")
if b_b4_dz.tag is None:
    b_b4_dz = blok(s_dz, zawiera_tekst="Tabliczka mnożenia")
b_l_dz = blok(s_dz, zawiera_tekst="Proste działania")
b_p_dz = blok(s_dz, zawiera_selektor="ul")
b_stop_dz = blok(s_dz, zawiera_tekst="Autor")

b_b1_mn = blok(s_mn, zawiera_selektor="img[src='logo.jpg']")
b_b2_mn = blok(s_mn, zawiera_tekst="Pomocnik Matematyczny")
b_b3_mn = blok(s_mn, zawiera_selektor="h4 a[href='dzialania.html'], a[href='dzialania.html'] h4")
if b_b3_mn.tag is None:
    b_b3_mn = blok(s_mn, zawiera_tekst="Działania")
b_b4_mn = blok(s_mn, zawiera_selektor="h4 a[href='mnozenie.html'], a[href='mnozenie.html'] h4")
if b_b4_mn.tag is None:
    b_b4_mn = blok(s_mn, zawiera_tekst="Tabliczka mnożenia")
b_l_mn = blok(s_mn, zawiera_selektor="img[src='obraz2.jpg']")
b_p_mn = blok(s_mn, zawiera_selektor="ul")
b_stop_mn = blok(s_mn, zawiera_tekst="Autor")

b_kont_dz = rodzic(b_b1_dz, "kontener strony dzialania.html")


SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"
SEL_POLE = "input:not([type='button']):not([type='submit']):not([type='reset'])"


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


def _przyciski_dzialan():
    if b_l_dz.tag is None:
        return False, "brak bloku lewego na dzialania.html"
    etykiety = []
    for el in b_l_dz.tag.select(SEL_PRZYCISK):
        e = el.get("value") if el.name == "input" else el.get_text(" ", strip=True)
        etykiety.append((e or "").strip())
    wymagane = ["+", "-", "*", "/", "A^B"]
    braki = [w for w in wymagane if not any(e.upper() == w.upper() for e in etykiety)]
    if braki:
        return False, f"brak przycisków: {', '.join(braki)} (znaleziono: {etykiety})"
    return True, ""


def _kolor_pomaranczowy_pol():
    """Czy KAŻDE pole edycyjne ma w styl.css pomarańczowy kolor czcionki (dowolny odcień)?"""
    reguly, _, blad = sprawdzarka._parsuj_css("styl.css")
    if blad:
        return False, blad
    pola = b_l_dz.tag.select(SEL_POLE) if b_l_dz.tag is not None else []
    if not pola:
        return False, "brak pól edycyjnych"
    for nr, pole in enumerate(pola, start=1):
        kolor = ""
        for dekl in sprawdzarka._deklaracje_tagu(list(reguly.items()), b_l_dz.strona.soup, pole):
            kolor = dekl.get("color", kolor)
        k = sprawdzarka._parsuj_kolor(kolor)
        if k is None or not (k[0] >= 180 and k[0] > k[1] >= 50 and k[1] > k[2] and k[2] <= 150):
            return False, f"w styl.css pole edycyjne nr {nr} nie ma pomarańczowego koloru czcionki"
    return True, ""


kryterium(
    "R.2.1",
    "logo.jpg: wys. 100 px, szer. 152 px (±5 px); obraz2.jpg: wys. 500 px, szer. 806 px (±5 px)",
    wszystkie(
        obraz("logo.jpg", wysokosc=100, tolerancja=0),
        obraz("logo.jpg", szerokosc=152, tolerancja=5),
        obraz("obraz2.jpg", wysokosc=500, tolerancja=0),
        obraz("obraz2.jpg", szerokosc=806, tolerancja=5),
    ),
)

kryterium(
    "R.2.2",
    "Pliki dzialania.html i mnozenie.html oraz standard kodowania polskich znaków",
    wszystkie(
        pliki_istnieja(s_dz, s_mn),
        ktorykolwiek(html5(s_dz, wymagaj_lang=False), html5(s_mn, wymagaj_lang=False)),
    ),
)

kryterium(
    "R.2.3",
    "Tytuł przynajmniej jednej strony: Działania matematyczne",
    ktorykolwiek(html_tytul(s_dz, "Działania matematyczne"), html_tytul(s_mn, "Działania matematyczne")),
)

kryterium(
    "R.2.4",
    "Podział strony na bloki (znaczniki sekcji): 4 bloki banera, lewy, prawy, stopka",
    ktorykolwiek(
        wszystkie(
            _rozne_bloki(b_b1_dz, b_b2_dz, b_b3_dz, b_b4_dz, b_l_dz, b_p_dz, b_stop_dz),
            html_element(s_dz, "header, section, div, article, aside, main, nav, footer", min_ile=7),
        ),
        wszystkie(
            _rozne_bloki(b_b1_mn, b_b2_mn, b_b3_mn, b_b4_mn, b_l_mn, b_p_mn, b_stop_mn),
            html_element(s_mn, "header, section, div, article, aside, main, nav, footer", min_ile=7),
        ),
    ),
)

kryterium(
    "R.2.5",
    "h1 'Pomocnik Matematyczny', h4 'Działania' i 'Tabliczka mnożenia', h3 'Proste działania', paragraf w stopce",
    wszystkie(
        ktorykolwiek(html_tekst(b_b2_dz, "h1", "Pomocnik Matematyczny"), html_tekst(b_b2_mn, "h1", "Pomocnik Matematyczny")),
        ktorykolwiek(html_tekst(b_b3_dz, "h4", "Działania"), html_tekst(b_b3_mn, "h4", "Działania")),
        ktorykolwiek(html_tekst(b_b4_dz, "h4", "Tabliczka mnożenia"), html_tekst(b_b4_mn, "h4", "Tabliczka mnożenia")),
        html_tekst(b_l_dz, "h3", "Proste działania"),
        ktorykolwiek(html_element(b_stop_dz, "p", min_ile=1), html_element(b_stop_mn, "p", min_ile=1)),
    ),
)

kryterium(
    "R.2.6",
    "logo.jpg (alt 'matematyka') w 1. bloku banera oraz obraz2.jpg (alt 'tabliczka mnożenia') w lewym na mnozenie.html",
    wszystkie(
        ktorykolwiek(
            wszystkie(
                html_atrybut(b_b1_dz, "img", "src", "logo.jpg"),
                html_atrybut(b_b1_dz, "img[src='logo.jpg']", "alt", "matematyka"),
            ),
            wszystkie(
                html_atrybut(b_b1_mn, "img", "src", "logo.jpg"),
                html_atrybut(b_b1_mn, "img[src='logo.jpg']", "alt", "matematyka"),
            ),
        ),
        html_atrybut(b_l_mn, "img", "src", "obraz2.jpg"),
        html_atrybut(b_l_mn, "img[src='obraz2.jpg']", "alt", "tabliczka mnożenia"),
    ),
)

kryterium(
    "R.2.7",
    "W bloku prawym lista punktowana <ul>, <li> z 5 działaniami",
    ktorykolwiek(
        wszystkie(
            html_element(b_p_dz, "ul", min_ile=1),
            html_element(b_p_dz, "ul li", dokladnie=5),
            html_tekst(b_p_dz, "ul li", ["dodawanie", "odejmowanie", "mnożenie", "dzielenie", "potęgowanie"]),
        ),
        wszystkie(
            html_element(b_p_mn, "ul", min_ile=1),
            html_element(b_p_mn, "ul li", dokladnie=5),
            html_tekst(b_p_mn, "ul li", ["dodawanie", "odejmowanie", "mnożenie", "dzielenie", "potęgowanie"]),
        ),
    ),
)

kryterium(
    "R.2.8",
    "Na dzialania.html w bloku lewym dwa pola edycyjne i 5 przycisków: +, -, *, /, A^B",
    wszystkie(
        html_element(b_l_dz, SEL_POLE, dokladnie=2),
        _przyciski_dzialan(),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu strony w przeglądarce w pełni zgodny z obrazem 1 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'Działania' otwiera dzialania.html",
    ktorykolwiek(
        html_link(s_dz, href="dzialania.html", tekst="Działania", wzgledna=True),
        html_link(s_mn, href="dzialania.html", tekst="Działania", wzgledna=True),
    ),
)

kryterium(
    "R.3.3",
    "Odnośnik 'Tabliczka mnożenia' otwiera mnozenie.html",
    ktorykolwiek(
        html_link(s_dz, href="mnozenie.html", tekst="Tabliczka mnożenia", wzgledna=True),
        html_link(s_mn, href="mnozenie.html", tekst="Tabliczka mnożenia", wzgledna=True),
    ),
)

kryterium(
    "R.3.4",
    "Na dzialania.html po wciśnięciu przycisku wywoływana jest funkcja ze skryptu",
    html_zdarzenie(b_l_dz, SEL_PRZYCISK, "onclick", istnieje_funkcja=True),
)

kryterium(
    "R.3.5",
    "Połączenie z zewnętrznym arkuszem styl.css jako jedynym źródłem formatowania",
    ktorykolwiek(
        html_arkusz_css(s_dz, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(s_mn, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Tahoma",
    ktorykolwiek(
        css("styl.css", ["*", "body", "html"], "font-family", "Tahoma"),
        css_dla("styl.css", b_kont_dz, "font-family", "Tahoma"),
    ),
)

kryterium(
    "R.4.2",
    "Kolor tła #983713 dla bloków banera i stopki oraz #FF7F50 dla bloku lewego i prawego",
    wszystkie(
        css_dla("styl.css", b_b1_dz, "background-color", "#983713"),
        css_dla("styl.css", b_b2_dz, "background-color", "#983713"),
        css_dla("styl.css", b_b3_dz, "background-color", "#983713"),
        css_dla("styl.css", b_b4_dz, "background-color", "#983713"),
        css_dla("styl.css", b_stop_dz, "background-color", "#983713"),
        css_dla("styl.css", b_l_dz, "background-color", "#FF7F50"),
        css_dla("styl.css", b_p_dz, "background-color", "#FF7F50"),
    ),
)

kryterium(
    "R.4.3",
    "Domyślny biały kolor czcionki dla całej strony",
    ktorykolwiek(
        css("styl.css", ["*", "body", "html"], "color", "white"),
        css_dla("styl.css", b_kont_dz, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość bloków banera 100px oraz bloku lewego i prawego 500px",
    wszystkie(
        css_dla("styl.css", b_b1_dz, "height", "100px"),
        css_dla("styl.css", b_b2_dz, "height", "100px"),
        css_dla("styl.css", b_b3_dz, "height", "100px"),
        css_dla("styl.css", b_b4_dz, "height", "100px"),
        css_dla("styl.css", b_l_dz, "height", "500px"),
        css_dla("styl.css", b_p_dz, "height", "500px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość banera 1,3,4: 17%, banera 2: 49%, lewego: 80%, prawego: 20%",
    wszystkie(
        css_dla("styl.css", b_b1_dz, "width", "17%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_b3_dz, "width", "17%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_b4_dz, "width", "17%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_b2_dz, "width", "49%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_l_dz, "width", "80%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_p_dz, "width", "20%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla 2. bloku banera oraz do prawej dla stopki",
    wszystkie(
        css_dla("styl.css", b_b2_dz, "text-align", "center"),
        css_dla("styl.css", b_stop_dz, "text-align", "right"),
    ),
)

kryterium(
    "R.4.7",
    "Przyciski: tło #D3D3D3, kolor #2F2F2F, border 2px solid #2F2F2F, margin 5px, padding 10px 30px",
    wszystkie(
        css_dla("styl.css", b_l_dz, "background-color", "#D3D3D3", selektor_html=SEL_PRZYCISK, wszystkie=True),
        css_dla("styl.css", b_l_dz, "color", "#2F2F2F", selektor_html=SEL_PRZYCISK, wszystkie=True),
        css_dla("styl.css", b_l_dz, "border", "2px solid #2F2F2F", selektor_html=SEL_PRZYCISK, wszystkie=True),
        css_dla("styl.css", b_l_dz, "margin", "5px", selektor_html=SEL_PRZYCISK, wszystkie=True),
        css_dla("styl.css", b_l_dz, "padding-top", "10px", selektor_html=SEL_PRZYCISK, wszystkie=True),
        css_dla("styl.css", b_l_dz, "padding-bottom", "10px", selektor_html=SEL_PRZYCISK, wszystkie=True),
        css_dla("styl.css", b_l_dz, "padding-left", "30px", selektor_html=SEL_PRZYCISK, wszystkie=True),
        css_dla("styl.css", b_l_dz, "padding-right", "30px", selektor_html=SEL_PRZYCISK, wszystkie=True),
    ),
)

kryterium(
    "R.4.8",
    "Pomarańczowy kolor czcionki (dowolny odcień) dla pola edycyjnego",
    _kolor_pomaranczowy_pol(),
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
_OSTATNI_PRZYCISK = f'[...document.querySelectorAll("{SEL_PRZYCISK}")].at(-1).dataset.ostatni = 1;'

# Wyniki działań na liczbach A = 9 i B = 2
WYNIKI = {"+": 11, "-": 7, "*": 18, "/": 4.5, "A^B": 81}

# Strona dzialania.html po wpisaniu liczb i wciśnięciu kolejnych przycisków
s_wyniki = {
    znak: uruchom_js(s_dz, [
        ("js", _SLEDZ_ODCZYT),
        ("wpisz", (SEL_POLE, 0), 9),
        ("wpisz", (SEL_POLE, 1), 2),
        ("klik", SEL_PRZYCISK, znak),
        ("js", _ZAPISZ_ODCZYT),
        ("js", _OSTATNI_PRZYCISK),
    ])
    for znak in WYNIKI
}


def _liczby(tekst):
    return Counter(float(x.replace(",", ".")) for x in re.findall(r"-?\d+(?:[.,]\d+)?", tekst))


def _dzialanie(znak):
    """Czy po wciśnięciu przycisku skrypt wypisał poprawny wynik (na stronie lub w komunikacie)?"""
    strona = s_wyniki[znak]
    if strona.blad:
        return False, strona.blad
    przed = blok(s_dz, selektor="body").tag.get_text(" ")
    nowe = _liczby(" ".join([strona.soup.body.get_text(" "), *strona.alerty])) - _liczby(przed)
    return (
        any(abs(x - WYNIKI[znak]) < 0.001 for x in nowe),
        f"przycisk {znak}: dla liczb 9 i 2 skrypt nie wypisał wyniku {WYNIKI[znak]} (wypisane liczby: {sorted(nowe)})",
    )


def _wynik_pod_przyciskami(strona):
    return wszystkie(
        html_tekst_po(strona, "[data-ostatni]", re.compile(r"Wynik: ?-?\d", re.I)),
        (not strona.wyslano, "przycisk wysyła formularz, więc strona się przeładowuje i wynik znika"),
    )


kryterium(
    "R.5.1",
    "Skrypt napisano w języku JavaScript (po stronie przeglądarki)",
    js_istnieje(s_dz),
)

kryterium(
    "R.5.2",
    "Skrypt pobiera wartości z obu pól edycyjnych",
    wszystkie(
        js_zawiera(s_dz, r"\.value", regex=True),
        js_zawiera(s_dz, r"getElementById|querySelector|getElementsBy", regex=True),
        ktorykolwiek(*(html_element(s, f"{SEL_POLE}[data-pobrano]", dokladnie=2) for s in s_wyniki.values())),
    ),
)

kryterium(
    "R.5.3",
    "Dla przynajmniej jednego przycisku skrypt realizuje odpowiednie działanie na dwóch liczbach",
    ktorykolwiek(*(_dzialanie(znak) for znak in WYNIKI)),
)

kryterium(
    "R.5.4",
    "Skrypt wykonuje działania: dodawania, odejmowania, mnożenia, dzielenia i potęgowania",
    wszystkie(*(_dzialanie(znak) for znak in WYNIKI)),
)

kryterium(
    "R.5.5",
    "Skrypt pod przyciskami wypisuje wynik wg wzoru: 'Wynik: <wartość>'",
    ktorykolwiek(*(_wynik_pod_przyciskami(s) for s in s_wyniki.values())),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
