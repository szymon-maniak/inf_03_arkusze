"""Sprawdzarka e14-2020-01-01."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2020-01-01", baza="sklep", import_sql="baza.sql", bez_komentarzy=True)

S = "index.php"
CSS = "styl8.css"

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

# Dodatkowe podzespoły (id, typ, producent, nazwa, opis, dostępność, cena): w danych z arkusza podzespoły
# tańsze niż 1000 zł kosztują do 575, a dostępne podzespoły firmy Intel to dwa pierwsze rekordy
NOWE = """INSERT INTO podzespoly VALUES
    (20, 5, 1, 'Arc Test', 'Karta testowa', 1, 950), (21, 1, 1, 'Core Test', 'Procesor testowy', 0, 620),
    (22, 6, 8, 'SSD Test', 'Dysk testowy', 1, 999), (23, 2, 2, 'RAM Test', 'RAM testowy', 1, 1001)"""
ZAPYTANIE_1 = "SELECT id, nazwa, opis, cena FROM podzespoly WHERE cena < 1000"

recznie("R.1.1", "Import tabel do bazy sklep udokumentowany zrzutem import.jpg")

kryterium("R.1.2", "Plik kwerendy.txt z zapytaniami SQL (4 zapytania)", kwerendy_istnieja(4))

kryterium(
    "R.1.3",
    "Zapytanie 1: id, nazwa, opis, cena podzespołów tańszych niż 1000 zł (9 rekordów: id 2, 4, 5, 6, 7, 9, 10, 11, 12)",
    wszystkie(
        zapytanie(
            1,
            wierszy=9,
            kolumn=4,
            nazwy_kolumn=["id", "nazwa", "opis", "cena"],
            warunek_wierszy=lambda w: {int(r[0]) for r in w} == {2, 4, 5, 6, 7, 9, 10, 11, 12},
        ),
        zapytanie_jak_wzor(1, ZAPYTANIE_1, przed=NOWE),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa i opis dostępnych podzespołów firmy Intel (Core i5-7640X, Core i3-6300)",
    wszystkie(
        zapytanie(
            2,
            wierszy=2,
            kolumn=2,
            nazwy_kolumn=["nazwa", "opis"],
            warunek_wierszy=lambda w: {str(r[0]) for r in w} == {"Core i5-7640X", "Core i3-6300"},
        ),
        zapytanie_jak_wzor(2, "SELECT nazwa, opis FROM podzespoly WHERE dostepnosc = 1 AND producenci_id = 1", przed=NOWE),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa podzespołu i nazwa producenta (relacja) – 12 rekordów",
    wszystkie(
        zapytanie(3, wierszy=12, kolumn=2, zawiera_wiersz=[("Core i5-7640X", "Intel"), ("X6 FX-6350", "AMD")]),
        zapytanie_jak_wzor(
            3,
            "SELECT podzespoly.nazwa, producenci.nazwa FROM podzespoly JOIN producenci ON podzespoly.producenci_id = producenci.id",
            przed=NOWE,
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: nazwa producenta 'Patriot' zapisana wielkimi literami 'PATRIOT' (pozostałe nazwy bez zmian)",
    wszystkie(
        zapytanie(4, sql_zawiera=r"UPDATE\s+`?producenci`?|DELETE|INSERT"),
        sql_sprawdz(
            "SELECT nazwa FROM producenci",
            wszystkie_wiersze=[("Intel",), ("AMD",), ("ADATA",), ("WD",), ("Kingstone",), ("PATRIOT",), ("ASUS",)],
            kolejnosc=False,
            dokladnie=True,
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

strona = pobierz_php(S)

b_menu = blok(strona, zawiera_selektor="a[href='procesory.html']")
b_logo = blok(strona, zawiera_selektor="h2")
b_glowny = blok(strona, zawiera_selektor="table")
b_s1 = blok(strona, zawiera_selektor="img")
b_s2 = blok(strona, zawiera_selektor="h4")


def _kolejne(ref, ile):
    """Zwraca kolejne rodzeństwo bloku (ElementRef)."""
    wyn = []
    t = ref.tag
    for _ in range(ile):
        t = t.find_next_sibling() if t is not None else None
        wyn.append(ElementRef(ref.strona, t, "blok stopki"))
    return wyn


b_s3, b_s4 = _kolejne(b_s2, 2)
STOPKI = (b_s1, b_s2, b_s3, b_s4)
GORNE = (b_menu, b_logo)


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 7 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium("R.2.1", "Obraz scalak.jpg: wysokość 150px, szerokość 225px (±5px), zachowane proporcje", obraz("scalak.jpg", szerokosc=225, wysokosc=150, tolerancja_szer=5))

kryterium(
    "R.2.2",
    "Witryna w pliku index.php z kodowaniem polskich znaków",
    wszystkie(plik_istnieje(S), html5(strona, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False)),
)

_istn = [plik_istnieje(n)[0] for n in ("grafika.html", "procesory.html", "ram.html")]
kryterium(
    "R.2.3",
    "Istnieją co najmniej 2 z 3 plików: grafika.html, procesory.html, ram.html",
    (sum(_istn) >= 2, f"istnieje {sum(_istn)} z 3 plików (grafika.html, procesory.html, ram.html)"),
)

kryterium("R.2.4", "Tytuł strony: 'Nasz sklep komputerowy'", html_tytul(strona, "Nasz sklep komputerowy"))

_ok_b, _pow_b = _rozne_bloki(*GORNE, b_glowny, *STOPKI)
_opis_25 = "Podział na bloki: u góry menu i logo, blok główny, na dole cztery bloki stopki (znaczniki sekcji)"
if _ok_b:
    recznie("R.2.5", _opis_25)
else:
    kryterium("R.2.5", _opis_25, (False, _pow_b))

kryterium(
    "R.2.6",
    "Blok logo: h2 'Podzespoły komputerowe'; blok główny: h1 'Dzisiejsze promocje'; drugi blok stopki: h4 'Nasz Sklep Komputerowy'; przynajmniej jeden akapit w stopce",
    wszystkie(
        html_tekst(b_logo, "h2", "Podzespoły komputerowe"),
        html_tekst(b_glowny, "h1", "Dzisiejsze promocje"),
        html_tekst(b_s2, "h4", "Nasz Sklep Komputerowy"),
        ktorykolwiek(*[html_element(b, "p", min_ile=1) for b in STOPKI]),
    ),
)

kryterium("R.2.7", "Blok główny: tabela o 4 kolumnach (table, tr, td)", html_tabela(b_glowny, "table", kolumn=4, wymagaj_td=True))


def _naglowek_tabeli():
    if b_glowny.tag is None:
        return False, "nie znaleziono bloku głównego"
    t = b_glowny.tag.find("table")
    if t is None:
        return False, "brak tabeli"
    wiersz = t.find("tr")
    teksty = [normalizuj_tekst(c.get_text(" ", strip=True)) for c in wiersz.find_all(["th", "td"])]
    ocz = [normalizuj_tekst(x) for x in ("NUMER", "NAZWA PODZESPOŁU", "OPIS", "CENA")]
    if teksty != ocz:
        return False, f"pierwszy wiersz tabeli: {teksty}, oczekiwano {ocz}"
    if not wiersz.find("th") and not (wiersz.get("id") or t.find("thead")):
        return False, "pierwszy wiersz nie jest oznaczony jako nagłówek (th / thead / id)"
    return True, ""


kryterium("R.2.8", "Pierwszy wiersz tabeli jest nagłówkiem: NUMER, NAZWA PODZESPOŁU, OPIS, CENA", _naglowek_tabeli())

kryterium(
    "R.2.9",
    "Pierwszy blok stopki: obraz scalak.jpg z alt 'promocje na procesory'",
    html_znacznik(b_s1, "img", {"src": "scalak.jpg", "alt": "promocje na procesory"}),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")


def _menu():
    dzialajace = sum(
        1
        for ok in (
            wszystkie(html_link(b_menu, href="procesory.html", tekst="Procesory", wzgledna=True), plik_istnieje("procesory.html"))[0],
            wszystkie(html_link(b_menu, href="ram.html", tekst="RAM", wzgledna=True), plik_istnieje("ram.html"))[0],
            wszystkie(html_link(b_menu, href="grafika.html", tekst="Grafika", wzgledna=True), plik_istnieje("grafika.html"))[0],
        )
        if ok
    )
    if dzialajace < 2:
        return False, f"działają {dzialajace} z 3 odnośników (Procesory, RAM, Grafika), wymagane 2"
    return True, ""


kryterium(
    "R.3.2",
    "Menu z odnośnikami: Główna -> index.php oraz przynajmniej dwa działające (Procesory, RAM, Grafika)",
    wszystkie(html_link(b_menu, href="index.php", tekst="Główna", wzgledna=True), _menu()),
)

EDATA = ("www.edata.pl", "edata.pl")
kryterium("R.3.3", "Drugi blok stopki: odnośnik 'edata' do http://www.edata.pl/", html_link_zewnetrzny(b_s2, EDATA, "edata"))
kryterium("R.3.4", "Odnośnik edata otwiera się w nowej karcie (target=_blank)", html_link_zewnetrzny(b_s2, EDATA, "edata", nowa_karta=True))

kryterium(
    "R.3.5",
    "Połączenie z arkuszem styl8.css, formatowanie jedynie z CSS",
    html_arkusz_css(strona, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki Georgia (*, body, html)",
    css(CSS, ("*", "body", "html"), "font-family", "Georgia"),
)

kryterium(
    "R.4.2",
    "Tło: górne i dolne bloki #63AC74, blok główny #E3F6E7",
    wszystkie(
        *[css_dla(CSS, b, "background-color", "#63AC74") for b in (*GORNE, *STOPKI)],
        css_dla(CSS, b_glowny, "background-color", "#E3F6E7"),
    ),
)

kryterium("R.4.3", "Kolor czcionki orange: górne bloki", wszystkie(*[css_dla(CSS, b, "color", "orange") for b in GORNE]))

kryterium(
    "R.4.4",
    "Wysokość: górne bloki 140px, główny 500px, dolne 150px",
    wszystkie(
        *[css_dla(CSS, b, "height", "140px") for b in GORNE],
        css_dla(CSS, b_glowny, "height", "500px"),
        *[css_dla(CSS, b, "height", "150px") for b in STOPKI],
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: górne bloki 50%, dolne 25%",
    wszystkie(
        *[css_dla(CSS, b, "width", "50%", akceptuj_flex_grid=True) for b in GORNE],
        *[css_dla(CSS, b, "width", "25%", akceptuj_flex_grid=True) for b in STOPKI],
    ),
)

kryterium(
    "R.4.6",
    "Górne bloki: wyrównanie tekstu do prawej, rozmiar czcionki 160%",
    wszystkie(
        *[css_dla(CSS, b, "text-align", "right") for b in GORNE],
        *[css_dla(CSS, b, "font-size", "160%") for b in GORNE],
    ),
)

kryterium("R.4.7", "Padding 20px dla bloku głównego", css_dla(CSS, b_glowny, "padding", "20px"))

kryterium(
    "R.4.8",
    "Odnośnik: kolor czcionki orange, margines zewnętrzny 15px",
    ktorykolwiek(
        wszystkie(css(CSS, "a", "color", "orange"), css(CSS, "a", "margin", "15px")),
        wszystkie(css_dla(CSS, b_menu, "color", "orange", selektor_html="a"), css_dla(CSS, b_menu, "margin", "15px", selektor_html="a")),
    ),
)


def _styl_tabeli():
    cechy = {
        "width 100%": css_dla(CSS, b_glowny, "width", "100%", selektor_html="table")[0],
        "border 2px": ktorykolwiek(css_dla(CSS, b_glowny, "border", "2px", selektor_html="table"), css_dla(CSS, b_glowny, "border-width", "2px", selektor_html="table"))[0],
        "border solid": ktorykolwiek(css_dla(CSS, b_glowny, "border", "solid", selektor_html="table"), css_dla(CSS, b_glowny, "border-style", "solid", selektor_html="table"))[0],
        "border green": ktorykolwiek(css_dla(CSS, b_glowny, "border", "green", selektor_html="table"), css_dla(CSS, b_glowny, "border-color", "green", selektor_html="table"))[0],
        "th tło #63AC74": css_dla(CSS, b_glowny, "background-color", "#63AC74", selektor_html="tr:first-child")[0] or css_dla(CSS, b_glowny, "background-color", "#63AC74", selektor_html="th")[0],
        "th biały": css_dla(CSS, b_glowny, "color", "white", selektor_html="tr:first-child")[0] or css_dla(CSS, b_glowny, "color", "white", selektor_html="th")[0],
    }
    ile = sum(cechy.values())
    if ile < 5:
        return False, f"spełniono {ile} z 6 cech stylu tabeli (wymagane 5): brak {', '.join(k for k, v in cechy.items() if not v)}"
    return True, ""


kryterium(
    "R.4.9",
    "Tabela: szerokość 100%, obramowanie 2px ciągłe zielone, pierwszy wiersz: tło #63AC74, biały kolor czcionki (min. 5 cech)",
    _styl_tabeli(),
)


def _wyrownanie_ceny():
    """Czy do prawej są wyrównane komórki z ceną i żadne inne (nagłówek, pozostałe kolumny, cały wiersz lub tabela)?"""
    if b_glowny.tag is None or b_glowny.tag.find("table") is None:
        return False, "brak tabeli w bloku głównym"
    tabela = b_glowny.tag.find("table")
    naglowek, *dane = [tr.find_all(["td", "th"], recursive=False) for tr in tabela.find_all("tr")]
    ceny = [w[3] for w in dane if len(w) == 4]
    if not ceny:
        return False, "w tabeli brak wierszy z danymi o 4 kolumnach"

    def do_prawej(tag):
        return css_dla(CSS, ElementRef(strona, tag), "text-align", ["right", "end"])[0]

    if not all(do_prawej(k) for k in ceny):
        return False, "dane w kolumnie CENA nie są wyrównane do prawej"
    if any(do_prawej(k) for k in naglowek):
        return False, "wyrównanie do prawej dotyczy także nagłówka tabeli"
    pozostale = [k for w in dane for k in w[:3]] + [tabela, *tabela.find_all(["thead", "tbody", "tr"])]
    return not any(do_prawej(k) for k in pozostale), "wyrównanie do prawej dotyczy także innych kolumn"


kryterium(
    "R.4.10",
    "Dane w czwartej kolumnie (cena) wyrównane do prawej – tylko dane, bez nagłówka i innych kolumn",
    _wyrownanie_ceny(),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium("R.5.1", "Skrypt PHP działa bez błędów PHP i zawiera instrukcje języka PHP", wszystkie(plik_istnieje(S), php_ok(strona), kod_php(S, r";")))

kryterium("R.5.2", "Połączenie z serwerem bazy danych i wybór bazy sklep", php_polaczenie(S, "sklep"))

kryterium(
    "R.5.3",
    "Ostatnią operacją na bazie jest jej zamknięcie",
    wszystkie(
        php_zamkniecie(S),
        # po ostatnim zamknięciu połączenia nie ma już zapytań ani odczytu wyników
        kod_php(S, r"(mysqli_close\s*\(|->\s*close\s*\(|=\s*null\s*;)(?!.*(mysqli_(query|fetch\w*)|->\s*(query|fetch\w*|execute))\s*\()"),
    ),
)

kryterium("R.5.4", "Wyświetlanie rekordów zaimplementowano w oparciu o pętlę", kod_php(S, r"\b(while|for|foreach)\b\s*\("))

# Strona na danych z dodatkowymi podzespołami, więc wyniki muszą pochodzić z zapytania 1
wykonaj_sql(NOWE)
TANIE = sql_wiersze(ZAPYTANIE_1)
DROGIE = sql_wiersze("SELECT opis FROM podzespoly WHERE cena >= 1000")
b_nowe = blok(pobierz_php(S), zawiera_selektor="table")
wykonaj_sql("DELETE FROM podzespoly WHERE id >= 20")

kryterium(
    "R.5.5",
    "Skrypt wyświetla rekordy zwrócone zapytaniem 1 (9 podzespołów tańszych niż 1000 zł)",
    wszystkie(
        (bool(TANIE), "brak danych w tabeli podzespoly"),
        html_tekst(b_nowe, None, [opis for _, _, opis, _ in TANIE]),
        *[nie_(html_tekst(b_nowe, None, opis), f"wyświetlono podzespół za co najmniej 1000 zł: {opis}") for (opis,) in DROGIE],
    ),
)

kryterium(
    "R.5.6",
    "Rekordy w tabeli: każdy w osobnym wierszu (9 wierszy danych) w kolumnach NUMER, NAZWA PODZESPOŁU, OPIS, CENA",
    wszystkie(
        html_tabela(b_glowny, "table", wierszy=10, kolumn=4, wymagaj_td=True),
        html_wiersze_tabeli(
            b_nowe,
            [(str(nr), nazwa, opis, re.compile(rf"^{cena:g}([.,]0+)?(\s*zł)?$")) for nr, nazwa, opis, cena in TANIE],
            kolejnosc=False,
        ),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
