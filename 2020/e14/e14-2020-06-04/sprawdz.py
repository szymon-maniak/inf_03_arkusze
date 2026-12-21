"""Sprawdzarka e14-2020-06-04.

Tabelę zamowienia w bazie sklep tworzą kwerendy zdającego (kwerendy.txt) – baza startuje pusta.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("e14-2020-06-04", baza="sklep", import_sql=False, uzytkownicy=["klient"])

STRONY = ("galeria.html", "zamowienie.php")
G = "galeria.html"
Z = "zamowienie.php"
CSS = "styl.css"


def _kt(f, strony=STRONY):
    """Kryterium spełnione na przynajmniej jednej ze stron."""
    return ktorykolwiek(*[f(s) for s in strony])


# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

_eksport = eksport_sql("zamowienia.sql", tabele=["zamowienia"])
if _eksport[0]:
    recznie("R.1.1", "Eksport tabeli zamowienia do pliku zamowienia.sql; czas generowania w nagłówku zgodny z datą i godziną egzaminu")
else:
    kryterium("R.1.1", "Eksport tabeli zamowienia do pliku zamowienia.sql", _eksport)

kryterium("R.1.2", "Plik kwerendy.txt z zapytaniami SQL (5 zapytań)", kwerendy_istnieja(5))

kryterium(
    "R.1.3",
    "Zapytanie 1: tabela zamowienia z polami id (całkowity, NOT NULL), imie, nazwisko, adres_email (tekstowe), liczba_choinek, liczba_mikolajow, liczba_reniferow (całkowite), info (logiczne)",
    wszystkie(
        zapytanie(1, sql_zawiera=r"CREATE\s+TABLE\s+`?zamowienia`?"),
        sql_tabela_istnieje(
            "zamowienia",
            kolumny={
                "id": "int",
                "imie": "tekst",
                "nazwisko": "tekst",
                "adres_email": "tekst",
                "liczba_choinek": "int",
                "liczba_mikolajow": "int",
                "liczba_reniferow": "int",
                "info": "tinyint",
            },
        ),
        sql_sprawdz(
            "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'zamowienia' "
            "AND COLUMN_NAME = 'id' AND IS_NULLABLE = 'NO'",
            wierszy=1,
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: ustawienie pola id jako klucza głównego",
    wszystkie(zapytanie(2), sql_tabela_istnieje("zamowienia", klucz_glowny="id")),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: utworzenie użytkownika klient z hasłem klient123",
    wszystkie(zapytanie(3, sql_zawiera=[r"CREATE\s+USER", r"klient", r"klient123"]), sql_uzytkownik("klient")),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: uprawnienia użytkownika klient jedynie do wpisywania rekordów (INSERT) do tabel bazy sklep",
    ktorykolwiek(
        sql_uprawnienia("klient", ["INSERT"], baza="sklep", host="localhost", tylko_te=True),
        sql_uprawnienia("klient", ["INSERT"], baza="sklep", host="%", tylko_te=True),
    ),
)

kryterium(
    "R.1.7",
    "Zapytanie 5: dodanie rekordu Jan Kowalski, jKowalski@poczta.pl",
    wszystkie(
        zapytanie(5, sql_zawiera=[r"INSERT\s+INTO\s+`?zamowienia`?", r"Jan", r"Kowalski", r"jKowalski@poczta\.pl"]),
        sql_sprawdz("SELECT imie, nazwisko, adres_email FROM zamowienia WHERE imie = 'Jan'", wierszy=1, zawiera_wiersz=("Jan", "Kowalski", "jKowalski@poczta.pl")),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

s_gal = pobierz_php(G)
s_zam = pobierz_php(Z)
s_post = wyslij_formularz(Z, {"imie": "Anna", "nazwisko": "Nowak", "email": "anna@test.pl"})
_STR = {G: s_gal, Z: s_zam}


def _bloki(s):
    c = _STR[s]
    return {
        "baner": blok(c, zawiera_selektor="h1"),
        "lewy": blok(c, zawiera_selektor="a[href='galeria.html']"),
        "srodkowy": blok(c, zawiera_tekst="Wybierz ozdobę w kółku") if s == G else blok(c, zawiera_selektor="form"),
        "prawy": blok(c, zawiera_selektor="img[src='animacja.gif']"),
        "stopka": blok(c, zawiera_tekst="Autor strony"),
    }


B = {s: _bloki(s) for s in STRONY}
BG = B[G]
BZ = B[Z]


def _rozne(b):
    tagi = [b[k].tag for k in ("baner", "lewy", "srodkowy", "prawy", "stopka")]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 5 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Przynajmniej jeden obraz z choinka, mikolaj, renifer o rozmiarze 300 x 300px (±2px)",
    ktorykolwiek(*[obraz(f"{n}.jpg", szerokosc=300, wysokosc=300, tolerancja=2) for n in ("choinka", "mikolaj", "renifer")]),
)
kryterium("R.2.2", "Animacja animacja.gif składa się z trzech obrazów", obraz("animacja.gif", format="GIF", klatki=3))
kryterium("R.2.3", "Obrazy w animacji zmieniają się co 2 sekundy (zrzut interwal.jpg oceniany ręcznie)", obraz("animacja.gif", czas_klatki=2000))

kryterium(
    "R.2.4",
    "Pliki galeria.html i zamowienie.php; kodowanie polskich znaków przynajmniej na jednej stronie",
    wszystkie(pliki_istnieja(*STRONY), _kt(lambda s: html5(_STR[s], wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False))),
)
kryterium("R.2.5", "Przynajmniej jedna strona z tytułem 'Sklep'", _kt(lambda s: html_tytul(_STR[s], "Sklep")))

_wyn = [_rozne(B[s]) for s in STRONY]
_opis_26 = "Podział na bloki: baner, panel lewy, środkowy i prawy, stopka (znaczniki sekcji)"
if any(w[0] for w in _wyn):
    recznie("R.2.6", _opis_26)
else:
    kryterium("R.2.6", _opis_26, (False, _wyn[0][1]))

kryterium(
    "R.2.7",
    "Na jednej stronie: baner h1 'Ozdoby - sklep', blok lewy h2 'OZDOBY', stopka h3 'Autor strony' + PESEL, w bloku środkowym paragraf",
    _kt(
        lambda s: wszystkie(
            html_tekst(B[s]["baner"], "h1", "Ozdoby"),
            html_tekst(B[s]["baner"], "h1", "sklep"),
            html_tekst(B[s]["lewy"], "h2", "OZDOBY"),
            html_tekst(B[s]["stopka"], "h3", "Autor strony"),
            html_element(B[s]["srodkowy"], "p", min_ile=1),
        )
    ),
)

kryterium(
    "R.2.8",
    "galeria.html, blok środkowy: obrazy choinka, mikolaj, renifer z alt 'ozdoby choinkowe'",
    wszystkie(
        *[html_atrybut(BG["srodkowy"], f"img[src='{n}.jpg']", "alt", "ozdoby choinkowe") for n in ("choinka", "mikolaj", "renifer")],
    ),
)

kryterium("R.2.9", "Blok prawy: animacja.gif", _kt(lambda s: html_atrybut(B[s]["prawy"], "img", "src", "animacja.gif")))


def _przycisk():
    if BZ["srodkowy"].tag is None:
        return False, "nie znaleziono bloku środkowego"
    for el in BZ["srodkowy"].tag.select("form button, form input[type='submit'], form input[type='button']"):
        et = el.get("value", "") if el.name == "input" else el.get_text(" ", strip=True)
        if normalizuj_tekst(et) == normalizuj_tekst("WYŚLIJ"):
            return True, ""
    return False, "brak przycisku 'WYŚLIJ'"


kryterium(
    "R.2.10",
    "zamowienie.php, blok środkowy: formularz z trzema polami edycyjnymi i przyciskiem WYŚLIJ",
    wszystkie(
        html_element(BZ["srodkowy"], "form input:not([type='submit']):not([type='button']):not([type='reset'])", dokladnie=3),
        _przycisk(),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 1 w arkuszu")

kryterium(
    "R.3.2",
    "Dane z formularza przesyłane metodą POST, przycisk wysyłający dane (submit)",
    wszystkie(html_formularz(BZ["srodkowy"], metoda="post"), html_element(BZ["srodkowy"], "input[type='submit'], button[type='submit'], button:not([type])", min_ile=1)),
)

kryterium("R.3.3", "Pole edycyjne adresu e-mail jest typu email", html_element(BZ["srodkowy"], "form input[type='email']", min_ile=1))

kryterium(
    "R.3.4",
    "Odnośnik 'Galeria' prowadzi do galeria.html (ścieżka względna)",
    _kt(lambda s: html_link(B[s]["lewy"], href="galeria.html", tekst="Galeria", wzgledna=True)),
)
kryterium(
    "R.3.5",
    "Odnośnik 'Zamówienie' prowadzi do zamowienie.php (ścieżka względna)",
    _kt(lambda s: html_link(B[s]["lewy"], href="zamowienie.php", tekst="Zamówienie", wzgledna=True)),
)

kryterium(
    "R.3.6",
    "Przynajmniej jedna strona z połączeniem z arkuszem styl.css, formatowanie jedynie z CSS",
    _kt(lambda s: html_arkusz_css(_STR[s], CSS, tylko_zewnetrzny=True, sprawdz_selektory=True)),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

_ZIELONE = ("green", "darkgreen", "lime", "limegreen", "forestgreen", "seagreen", "mediumseagreen", "lightgreen", "darkolivegreen", "olive", "olivedrab", "springgreen", "lawngreen", "chartreuse", "yellowgreen", "darkseagreen", "palegreen")

kryterium(
    "R.4.1",
    "Formatowanie domyślne (*, html, body): czcionka Garamond, biały kolor, wyśrodkowanie",
    wszystkie(
        css(CSS, ("*", "html", "body"), "font-family", "Garamond"),
        css(CSS, ("*", "html", "body"), "color", "white"),
        css(CSS, ("*", "html", "body"), "text-align", "center"),
    ),
)

kryterium(
    "R.4.2",
    "Tło: panel środkowy Chocolate, pozostałe bloki ForestGreen",
    wszystkie(
        css_dla(CSS, BG["srodkowy"], "background-color", "chocolate"),
        *[css_dla(CSS, BG[k], "background-color", "forestgreen") for k in ("baner", "lewy", "prawy", "stopka")],
    ),
)

kryterium(
    "R.4.3",
    "Wysokość trzech paneli 490px",
    wszystkie(*[css_dla(CSS, BG[k], "height", "490px") for k in ("lewy", "srodkowy", "prawy")]),
)

kryterium(
    "R.4.4",
    "Szerokość: panel lewy i prawy 25%, środkowy 50%",
    wszystkie(
        css_dla(CSS, BG["lewy"], "width", "25%", akceptuj_flex_grid=True),
        css_dla(CSS, BG["prawy"], "width", "25%", akceptuj_flex_grid=True),
        css_dla(CSS, BG["srodkowy"], "width", "50%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.5",
    "Rozmiar czcionki: panel lewy i prawy 30px, środkowy 25px",
    wszystkie(
        css_dla(CSS, BG["lewy"], "font-size", "30px"),
        css_dla(CSS, BG["prawy"], "font-size", "30px"),
        css_dla(CSS, BG["srodkowy"], "font-size", "25px"),
    ),
)

kryterium(
    "R.4.6",
    "Padding 10px (wszystkie strony): baner i stopka",
    wszystkie(css_dla(CSS, BG["baner"], "padding", "10px"), css_dla(CSS, BG["stopka"], "padding", "10px")),
)

kryterium(
    "R.4.7",
    "Wyłącznie obrazy z panelu środkowego: wysokość i szerokość 150px",
    wszystkie(
        css_dla(CSS, BG["srodkowy"], "width", "150px", selektor_html="img"),
        css_dla(CSS, BG["srodkowy"], "height", "150px", selektor_html="img"),
        nie_(css_dla(CSS, BG["prawy"], "width", "150px", selektor_html="img"), "rozmiar 150px dotyczy także obrazu w panelu prawym"),
    ),
)

kryterium(
    "R.4.8",
    "Zaokrąglenie rogów obrazu (border-radius) 100% lub >= 50%",
    css_dla(CSS, BG["srodkowy"], "border-radius", [f"{i}%" for i in range(50, 101)], selektor_html="img"),
)

kryterium(
    "R.4.9",
    "Zielony kolor czcionki dla elementów formularza (pole edycyjne, przycisk)",
    ktorykolwiek(
        css_dla(CSS, BZ["srodkowy"], "color", _ZIELONE, selektor_html="input"),
        css_dla(CSS, BZ["srodkowy"], "color", _ZIELONE, selektor_html="form"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypty
# ---------------------------------------------------------------------------

kryterium("R.5.1", "Skrypt 1 (galeria.html) napisano w JavaScript", wszystkie(html_skrypt(G), js_istnieje(G)))

kryterium("R.5.2", "Skrypt 2 (zamowienie.php) napisano w PHP – działa bez błędów PHP", wszystkie(plik_istnieje(Z), php_ok(s_zam), php_ok(s_post), kod_php(Z, r";")))

kryterium(
    "R.5.3",
    "Skrypt 1: funkcja wywoływana po wskazaniu kursorem każdego obrazu z panelu środkowego (onmouseover)",
    wszystkie(
        js_funkcja(G),
        *[html_zdarzenie(BG["srodkowy"], f"img[src='{n}.jpg']", "onmouseover") for n in ("choinka", "mikolaj", "renifer")],
    ),
)

kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla pod obrazami w paragrafie: 'Wybrałeś choinkę. Cena 10 zł', 'Wybrałeś Mikołaja. Cena 12 zł', 'Wybrałeś renifera. Cena 8 zł'",
    wszystkie(
        js_zawiera(G, r"Wybra[łl]e[śs] choink[ęe]\.? Cena 10 z[łl]", regex=True, bez_wielkosci=True),
        js_zawiera(G, r"Wybra[łl]e[śs] miko[łl]aja\.? Cena 12 z[łl]", regex=True, bez_wielkosci=True),
        js_zawiera(G, r"Wybra[łl]e[śs] renifera\.? Cena 8 z[łl]", regex=True, bez_wielkosci=True),
        js_zawiera(G, r"(innerHTML|textContent|innerText)", regex=True),
        html_kolejnosc(G, ["img", "p"]),
    ),
)

kryterium("R.5.5", "Skrypt 2: połączenie z serwerem (localhost, root, bez hasła, baza sklep)", php_polaczenie(Z, "sklep", wymagaj_localhost_root=True))

kryterium("R.5.6", "Skrypt 2: zamknięcie połączenia z serwerem bazy danych", php_zamkniecie(Z))

kryterium(
    "R.5.7",
    "Skrypt 2: zapytanie 5 z wartościami pól pobranymi z formularza – rekord dodany do bazy",
    wszystkie(
        kod_php(Z, r"\$_POST\s*\["),
        kod_php(Z, r"INSERT\s+INTO\s+`?zamowienia`?"),
        sql_sprawdz(
            "SELECT imie, nazwisko, adres_email FROM zamowienia WHERE imie = 'Anna'",
            wierszy=1,
            zawiera_wiersz=("Anna", "Nowak", "anna@test.pl"),
        ),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
