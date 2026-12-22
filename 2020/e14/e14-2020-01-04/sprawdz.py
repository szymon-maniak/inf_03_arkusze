"""Sprawdzarka e14-2020-01-04."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2020-01-04", baza="baza", import_sql="baza2.sql", bez_komentarzy=True)

S = "gromady.php"
CSS = "style12.css"

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

# Dodatkowe zwierzęta (id, gromada, odżywianie, gatunek, występowanie, zagrożony, obraz): w danych z arkusza
# ryby, ptaki i ssaki mają kolejne id, więc warunek na id dawałby ten sam wynik co warunek na gromadę
NOWE = """INSERT INTO zwierzeta VALUES
    (20, 5, 4, 'Lis testowy', 'Azja', 0, 'lis.jpg'), (21, 4, 2, 'Kos testowy', 'Afryka', 1, 'kos.jpg'),
    (22, 1, 3, 'Karp testowy', 'Ameryka', 0, 'karp.jpg'), (23, 3, 1, 'Gad testowy', 'Australia', 1, 'gad.jpg')"""

recznie("R.1.1", "Import tabel do bazy baza udokumentowany zrzutem import.png (cały ekran z paskiem zadań)")

kryterium("R.1.2", "Plik kwerendy.txt z zapytaniami SQL (4 zapytania)", kwerendy_istnieja(4))

kryterium(
    "R.1.3",
    "Zapytanie 1: gatunek i obraz ptaków (3 rekordy: wrona, puszczyk, sroka)",
    wszystkie(
        zapytanie(
            1,
            wierszy=3,
            kolumn=2,
            nazwy_kolumn=["gatunek", "obraz"],
            zawiera_wiersz=[("Wrona siwa", "wrona.jpg"), ("Puszczyk zwyczajny", "puszczyk.jpg"), ("Sroka zwyczajna", "sroka.jpg")],
        ),
        zapytanie_jak_wzor(1, "SELECT gatunek, obraz FROM zwierzeta WHERE Gromady_id = 4", przed=NOWE),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: id, Gromady_id, gatunek, wystepowanie dla ptaków i ssaków (7 rekordów)",
    wszystkie(
        zapytanie(
            2,
            wierszy=7,
            kolumn=4,
            nazwy_kolumn=["id", "Gromady_id", "gatunek", "wystepowanie"],
            warunek_wierszy=lambda w: {int(r[1]) for r in w} == {4, 5},
        ),
        zapytanie_jak_wzor(2, "SELECT id, Gromady_id, gatunek, wystepowanie FROM zwierzeta WHERE Gromady_id IN (4, 5)", przed=NOWE),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: gatunek oraz id i rodzaj odżywiania (relacja) – 9 rekordów",
    wszystkie(
        zapytanie(3, wierszy=9, kolumn=3, zawiera_wiersz=[("Sum pospolity", 1, "drapieznik")]),
        zapytanie_jak_wzor(
            3,
            "SELECT gatunek, odzywianie.id, rodzaj FROM zwierzeta JOIN odzywianie ON odzywianie.id = zwierzeta.Odzywianie_id",
            przed=NOWE,
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: usunięcie kolumny informacja z tabeli odzywianie",
    wszystkie(
        zapytanie(4, sql_zawiera=r"(ALTER\s+TABLE\s+`?odzywianie`?\s+)?DROP\s+(COLUMN\s+)?`?informacja`?"),
        sql_sprawdz(
            "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'odzywianie' AND COLUMN_NAME = 'informacja'",
            wierszy=0,
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

strona = pobierz_php(S)

b_menu = blok(strona, zawiera_selektor="a[href='gromada-ryby.html']")
b_logo = blok(strona, zawiera_selektor="h2")
b_lewy = blok(strona, zawiera_selektor="hr")
b_prawy = blok(strona, zawiera_selektor="ol")
b_stopka = blok(strona, zawiera_tekst="Stronę o kręgowcach")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 5 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


_istn = [plik_istnieje(n)[0] for n in ("gromada-ptaki.html", "gromada-ryby.html", "gromada-ssaki.html")]
kryterium(
    "R.2.1",
    "Istnieją co najmniej 2 z 3 plików: gromada-ptaki.html, gromada-ryby.html, gromada-ssaki.html",
    (sum(_istn) >= 2, f"istnieje {sum(_istn)} z 3 plików"),
)

kryterium(
    "R.2.2",
    "Witryna w pliku gromady.php z kodowaniem polskich znaków",
    wszystkie(plik_istnieje(S), html5(strona, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False)),
)

kryterium("R.2.3", "Tytuł strony: 'Gromady kręgowców'", html_tytul(strona, "Gromady kręgowców"))

_ok_b, _pow_b = _rozne_bloki(b_menu, b_logo, b_lewy, b_prawy, b_stopka)
_opis_24 = "Podział na bloki: u góry menu i logo, poniżej dwa bloki główne (lewy i prawy), stopka (znaczniki sekcji)"
if _ok_b:
    recznie("R.2.4", _opis_24)
else:
    kryterium("R.2.4", _opis_24, (False, _pow_b))

kryterium(
    "R.2.5",
    "Blok logo: h2 'GROMADY KRĘGOWCÓW'; blok główny prawy: h1 'PTAKI'",
    wszystkie(html_tekst(b_logo, "h2", "GROMADY KRĘGOWCÓW"), html_tekst(b_prawy, "h1", "PTAKI")),
)

kryterium(
    "R.2.6",
    "Blok główny prawy: obraz sroka.jpg z alt 'Sroka zwyczajna, gromada ptaki'",
    html_znacznik(b_prawy, "img", {"src": "sroka.jpg", "alt": "Sroka zwyczajna, gromada ptaki"}),
)

kryterium("R.2.7", "Blok główny prawy: lista numerowana (ol, li)", html_element(b_prawy, "ol li", min_ile=1))

kryterium("R.2.8", "Stopka: 'Stronę o kręgowcach przygotował:' + numer PESEL", html_podpis(b_stopka, None, "Stronę o kręgowcach przygotował:"))

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")


def _menu():
    dzialajace = sum(
        1
        for ok in (
            wszystkie(html_link(b_menu, href="gromada-ryby.html", tekst="gromada ryb", wzgledna=True), plik_istnieje("gromada-ryby.html"))[0],
            wszystkie(html_link(b_menu, href="gromada-ptaki.html", tekst="gromada ptaków", wzgledna=True), plik_istnieje("gromada-ptaki.html"))[0],
            wszystkie(html_link(b_menu, href="gromada-ssaki.html", tekst="gromada ssaków", wzgledna=True), plik_istnieje("gromada-ssaki.html"))[0],
        )
        if ok
    )
    if dzialajace < 2:
        return False, f"działają {dzialajace} z 3 odnośników menu, wymagane 2"
    return True, ""


kryterium("R.3.2", "Menu: trzy odnośniki (gromada ryb, ptaków, ssaków) – przynajmniej dwa działające", _menu())


def _odnosniki_obrazy():
    if b_prawy.tag is None:
        return False, "nie znaleziono bloku głównego prawego"
    mapa = {"wrona siwa": "wrona.jpg", "puszczyk zwyczajny": "puszczyk.jpg", "sroka zwyczajna": "sroka.jpg"}
    ok_ile = 0
    for a in b_prawy.tag.select("ol li a"):
        nazwa = normalizuj_tekst(a.get_text(" ", strip=True))
        href = str(a.get("href", "")).split("/")[-1]
        if mapa.get(nazwa) == href and plik_istnieje(href)[0]:
            ok_ile += 1
    if ok_ile < 1:
        return False, "żaden odnośnik z listy nie prowadzi do odpowiedniego obrazu (np. 'Wrona siwa' -> wrona.jpg)"
    return True, ""


kryterium("R.3.3", "Przynajmniej jeden odnośnik z listy prowadzi do obrazu skojarzonego z nazwą (np. Wrona siwa -> wrona.jpg)", _odnosniki_obrazy())

kryterium(
    "R.3.4",
    "Połączenie z arkuszem style12.css, formatowanie jedynie z CSS",
    html_arkusz_css(strona, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium("R.4.1", "Krój czcionki Verdana dla całej strony", css(CSS, ("*", "body", "html"), "font-family", "Verdana"))

kryterium(
    "R.4.2",
    "Tło: menu i blok główny prawy SandyBrown; logo i blok główny lewy Sienna; stopka #4D1900",
    wszystkie(
        css_dla(CSS, b_menu, "background-color", "sandybrown"),
        css_dla(CSS, b_prawy, "background-color", "sandybrown"),
        css_dla(CSS, b_logo, "background-color", "sienna"),
        css_dla(CSS, b_lewy, "background-color", "sienna"),
        css_dla(CSS, b_stopka, "background-color", "#4D1900"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki: logo, blok główny lewy, stopka",
    wszystkie(*[css_dla(CSS, b, "color", "white") for b in (b_logo, b_lewy, b_stopka)]),
)

kryterium(
    "R.4.4",
    "Wysokość: górne bloki 120px, główne 700px",
    wszystkie(
        css_dla(CSS, b_menu, "height", "120px"),
        css_dla(CSS, b_logo, "height", "120px"),
        css_dla(CSS, b_lewy, "height", "700px"),
        css_dla(CSS, b_prawy, "height", "700px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: menu i blok główny lewy 60%, logo i blok główny prawy 40%",
    wszystkie(
        css_dla(CSS, b_menu, "width", "60%", akceptuj_flex_grid=True),
        css_dla(CSS, b_lewy, "width", "60%", akceptuj_flex_grid=True),
        css_dla(CSS, b_logo, "width", "40%", akceptuj_flex_grid=True),
        css_dla(CSS, b_prawy, "width", "40%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu: logo do środka, stopka do prawej",
    wszystkie(css_dla(CSS, b_logo, "text-align", "center"), css_dla(CSS, b_stopka, "text-align", "right")),
)

kryterium(
    "R.4.7",
    "Wyłącznie odnośniki menu: zielone tło, żółty kolor czcionki, padding 20px 50px 20px 50px",
    wszystkie(
        css_tylko_dla(CSS, b_menu, "background-color", "green", "a"),
        css_tylko_dla(CSS, b_menu, "color", "yellow", "a"),
        css_tylko_dla(CSS, b_menu, "padding-top", "20px", "a"),
        css_tylko_dla(CSS, b_menu, "padding-right", "50px", "a"),
        css_tylko_dla(CSS, b_menu, "padding-bottom", "20px", "a"),
        css_tylko_dla(CSS, b_menu, "padding-left", "50px", "a"),
    ),
)

kryterium(
    "R.4.8",
    "Odnośniki w bloku menu wyrównane w pionie względem bloku (np. line-height, flex)",
    ktorykolwiek(
        css_dla(CSS, b_menu, "line-height", "120px", selektor_html="a"),
        css_dla(CSS, b_menu, "line-height", "120px"),
        wszystkie(css_dla(CSS, b_menu, "display", "flex"), css_dla(CSS, b_menu, "align-items", "center")),
        wszystkie(css_dla(CSS, b_menu, "display", "table-cell"), css_dla(CSS, b_menu, "vertical-align", "middle")),
        css_dla(CSS, b_menu, "padding-top", ("40px", "30px", "50px", "35px", "45px")),
    ),
)

kryterium(
    "R.4.9",
    "Po najechaniu na odnośnik menu: tło żółte, czcionka zielona (:hover)",
    wszystkie(
        css_dla(CSS, b_menu, "background-color", "yellow", selektor_html="a", pseudoklasa="hover"),
        css_dla(CSS, b_menu, "color", "green", selektor_html="a", pseudoklasa="hover"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium("R.5.1", "Skrypt PHP działa bez błędów PHP i zawiera instrukcje języka PHP", wszystkie(plik_istnieje(S), php_ok(strona), kod_php(S, r";")))

kryterium("R.5.2", "Połączenie z serwerem bazy danych i wybór bazy baza", php_polaczenie(S, "baza"))

kryterium(
    "R.5.3",
    "Ostatnią operacją na bazie jest jej zamknięcie",
    wszystkie(
        php_zamkniecie(S),
        # po ostatnim zamknięciu połączenia nie ma już zapytań ani odczytu wyników
        kod_php(S, r"(mysqli_close\s*\(|->\s*close\s*\(|=\s*null\s*;)(?!.*(mysqli_(query|fetch\w*)|->\s*(query|fetch\w*|execute))\s*\()"),
    ),
)

kryterium(
    "R.5.4",
    "Skrypt 1: wysyła do bazy zapytanie 2 (id, Gromady_id, gatunek, wystepowanie dla ptaków i ssaków)",
    kod_php(S, r"SELECT\s+.*gromady_id.*FROM\s+`?zwierzeta`?\s+WHERE\s+.*gromady_id"),
)

# Strona na danych z dodatkowymi zwierzętami, więc wyniki muszą pochodzić z bazy
wykonaj_sql(NOWE)
ZWIERZETA = sql_wiersze("SELECT id, Gromady_id, gatunek, wystepowanie, obraz FROM zwierzeta")
s_nowe = pobierz_php(S)
wykonaj_sql("DELETE FROM zwierzeta WHERE id >= 20")


def _akapity_zwierzat():
    """Czy każdy ptak i ssak ma dwa kolejne akapity z właściwą nazwą gromady, a innych zwierząt nie ma?"""
    b = blok(s_nowe, zawiera_selektor="hr")
    if b.tag is None:
        return False, "nie znaleziono bloku głównego lewego"
    if not ZWIERZETA:
        return False, "brak danych w tabeli zwierzeta"
    akapity = [normalizuj_tekst(p.get_text(" ", strip=True)) for p in b.tag.find_all("p")]
    pary = set(zip(akapity, akapity[1:]))
    for nr, gromada, gatunek, wystepowanie, _ in ZWIERZETA:
        if gromada not in (4, 5):
            if html_tekst(b, None, gatunek)[0]:
                return False, f"wypisano zwierzę spoza gromad ptaków i ssaków: {gatunek}"
            continue
        opis = (f"{nr}. {gatunek}", f"Występowanie: {wystepowanie}, gromada {'ptaki' if gromada == 4 else 'ssaki'}")
        if tuple(normalizuj_tekst(t) for t in opis) not in pary:
            return False, f"brak dwóch kolejnych akapitów '{opis[0]}' i '{opis[1]}'"
    return True, ""


def _lista_ptakow():
    """Czy lista zawiera wszystkie ptaki z bazy (i tylko je), a nazwy są odnośnikami do ich obrazów?"""
    b = blok(s_nowe, zawiera_selektor="ol")
    ptaki = [(gatunek, obraz_p) for _, gromada, gatunek, _, obraz_p in ZWIERZETA if gromada == 4]
    ok, powod = html_wartosci(b, "ol li", [gatunek for gatunek, _ in ptaki], kolejnosc=False)
    if not ok:
        return False, powod
    odnosniki = {normalizuj_tekst(a.get_text(" ", strip=True)): str(a.get("href", "")).split("/")[-1] for a in b.tag.select("ol a")}
    for gatunek, obraz_p in ptaki:
        href = odnosniki.get(normalizuj_tekst(gatunek))
        if href != obraz_p:
            return False, f"odnośnik '{gatunek}' prowadzi do {href!r}, oczekiwano {obraz_p!r}"
    return bool(ptaki), "brak danych w tabeli zwierzeta"


kryterium(
    "R.5.5",
    "Skrypt 1: w dwóch akapitach '<id>. <gatunek>' i 'Występowanie: <wystepowanie>, gromada <ptaki/ssaki>' (dane z bazy)",
    wszystkie(
        html_element(b_lewy, "p", dokladnie=14),
        _akapity_zwierzat(),
    ),
)

kryterium("R.5.6", "Wyświetlone rekordy rozdzielone linią horyzontalną (hr)", html_kolejnosc(b_lewy, ["p", "p", "hr"] * 6 + ["p", "p"]))

kryterium(
    "R.5.7",
    "Skrypt 2: wysyła do bazy zapytanie 1 (gatunek i obraz ptaków)",
    kod_php(S, r"SELECT\s+.*obraz.*FROM\s+`?zwierzeta`?\s+WHERE\s+.*gromady_id"),
)

kryterium(
    "R.5.8",
    "Skrypt 2: w elementach listy numerowanej nazwy gatunków (Wrona siwa, Puszczyk zwyczajny, Sroka zwyczajna) i nazwy plików z bazy",
    wszystkie(
        html_wartosci(b_prawy, "ol li", ["Wrona siwa", "Puszczyk zwyczajny", "Sroka zwyczajna"], kolejnosc=False),
        _lista_ptakow(),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
