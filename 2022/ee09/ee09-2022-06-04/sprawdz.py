import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import pymysql
import sprawdzarka
from sprawdzarka import *

start("ee09-2022-06-04", baza="firma", import_sql="baza.sql", uzytkownicy=["zaopatrzenie"])

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza.sql do bazy firma udokumentowany plikiem import.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa, ilość i producent materiałów w liczbie > 9 (3 rekordy)",
    zapytanie(
        1,
        wierszy=3,
        kolumn=3,
        nazwy_kolumn=["nazwa", "ilosc", "nazwaProd"],
        zawiera_wiersz=[
            ("Skrętka U/UTP drut", 20, "Netrack"),
            ("Wtyk 8P8C", 10, "Netrack"),
            ("Moduł Keystone", 30, "UGreen"),
        ],
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa materiału, nazwa producenta i nazwa jednostki (7 rekordów)",
    zapytanie(
        2,
        wierszy=7,
        kolumn=3,
        nazwy_kolumn=["nazwa", "nazwaProd", "nazwaJedn"],
        zawiera_wiersz=[
            ("Skrętka U/UTP drut", "Netrack", "metry"),
            ("Skrętka U/UTP linka", "UGreen", "metry"),
            ("Gniazdo pojedyncze", "Ospel", "sztuki"),
            ("Zaciskarka", "UGreen", "sztuki"),
        ],
    ),
)


def _logowanie(haslo):
    """Sprawdza czy można zalogować się jako zaopatrzenie@localhost z podanym hasłem."""
    try:
        c = pymysql.connect(
            host=sprawdzarka.DB_HOST, port=sprawdzarka.DB_PORT, user="zaopatrzenie", password=haslo
        )
        c.close()
        return True
    except Exception:
        return False


def _uzytkownik_z_haslem():
    ok, powod = sql_uzytkownik("zaopatrzenie", "localhost")
    if not ok:
        return False, powod
    if not _logowanie("Z@op@trzenie"):
        return False, "nie można zalogować się jako zaopatrzenie z hasłem Z@op@trzenie"
    if _logowanie("zle_haslo_123"):
        return False, "użytkownik zaopatrzenie loguje się z dowolnym (błędnym) hasłem"
    return True, ""


kryterium(
    "R.1.5",
    "Zapytanie 3: użytkownik zaopatrzenie@localhost z hasłem Z@op@trzenie",
    wszystkie(
        zapytanie(3, sql_zawiera=[r"CREATE\s+USER"]),
        _uzytkownik_z_haslem(),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: prawa SELECT, UPDATE, INSERT, DELETE dla zaopatrzenie na wszystkich tabelach bazy firma",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"GRANT\s+"]),
        sql_uprawnienia("zaopatrzenie", ["SELECT", "UPDATE", "INSERT", "DELETE"], host="localhost", tylko_te=True),
    ),
)

recznie("R.1.7", "Zrzut grants.png z wynikiem SHOW GRANTS dla użytkownika zaopatrzenie (SELECT, UPDATE, INSERT, DELETE na firma.*)")

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = "zamowienia.html"

b_baner = blok(s, zawiera_selektor="h1")
b_lewy = blok(s, zawiera_selektor="img")
b_prawy = blok(s, zawiera_selektor="table")
b_stopka = blok(s, zawiera_tekst="Stronę przygotował")

SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"

kryterium(
    "R.2.1",
    "Obraz: skalowany z zachowaniem proporcji do szerokości 300 px, wysokość 376 px (±2), przezroczyste tło, format z przezroczystością",
    ktorykolwiek(
        wszystkie(
            obraz("obraz.png", szerokosc=300, tolerancja=0, przezroczyste=True, format="PNG"),
            obraz("obraz.png", wysokosc=376, tolerancja=2),
        ),
        wszystkie(
            obraz("obraz.gif", szerokosc=300, tolerancja=0, przezroczyste=True, format="GIF"),
            obraz("obraz.gif", wysokosc=376, tolerancja=2),
        ),
        wszystkie(
            obraz("obraz.webp", szerokosc=300, tolerancja=0, przezroczyste=True, format="WEBP"),
            obraz("obraz.webp", wysokosc=376, tolerancja=2),
        ),
    ),
)

kryterium("R.2.2", "Witrynę zapisano w pliku zamowienia.html", plik_istnieje("zamowienia.html"))

kryterium("R.2.3", "Kodowanie polskich znaków, <!DOCTYPE html> i język polski (lang='pl')", html5(s))

kryterium("R.2.4", "Tytuł strony: Zamówienia hurtowe", html_tytul(s, "Zamówienia hurtowe"))


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.5",
    "Podział na bloki (znaczniki sekcji): baner, lewy, prawy, stopka",
    wszystkie(
        _rozne_bloki(b_baner, b_lewy, b_prawy, b_stopka),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=4),
    ),
)

kryterium(
    "R.2.6",
    "Baner h1 'Sieci komputerowe'; lewy h2 'Aktualizacja i zamówienia materiałów' i paragraf 'Do wewnętrznego użytku firmy'; stopka z paragrafem",
    wszystkie(
        html_tekst(b_baner, "h1", "Sieci komputerowe"),
        html_tekst(b_lewy, "h2", "Aktualizacja i zamówienia materiałów"),
        html_tekst(b_lewy, "p", "Do wewnętrznego użytku firmy"),
        html_element(b_stopka, "p", min_ile=1),
    ),
)

kryterium(
    "R.2.7",
    "W bloku lewym obraz 'obraz' z tekstem alternatywnym 'sieć komputerowa'",
    wszystkie(
        html_atrybut(b_lewy, "img", "src", "obraz.", zawiera=True),
        html_atrybut(b_lewy, "img", "alt", "sieć komputerowa"),
    ),
)

kryterium(
    "R.2.8",
    "W bloku prawym tabela 5 wierszy × 5 kolumn (<table>, <tr>, <td>)",
    html_tabela(b_prawy, wierszy=5, kolumn=5, wymagaj_td=True),
)


def _komorki_naglowka():
    if b_prawy.tag is None:
        return []
    tr = b_prawy.tag.select_one("tr")
    return [c.get_text(" ", strip=True) for c in tr.find_all("th")] if tr else []


_NAGLOWKI = ["Produkt", "Jednostka", "Dostępna ilość", "Aktualizacja", "Zamówienie"]
_nag = _komorki_naglowka()

kryterium(
    "R.2.9",
    "Pierwszy wiersz tabeli: komórki nagłówkowe <th>: Produkt, Jednostka, Dostępna ilość, Aktualizacja, Zamówienie",
    (
        [normalizuj_tekst(x) for x in _nag] == [normalizuj_tekst(x) for x in _NAGLOWKI],
        f"komórki <th> w pierwszym wierszu: {_nag}",
    ),
)


def _przyciski_w_kolumnie(kol, tekst):
    """Sprawdza czy w każdym wierszu danych (bez nagłówka) w kolumnie kol jest przycisk o treści tekst."""
    if b_prawy.tag is None:
        return False, "brak bloku prawego"
    wiersze = [tr for tr in b_prawy.tag.select("tr") if not tr.find("th")]
    if not wiersze:
        return False, "brak wierszy danych w tabeli"
    n = 0
    for tr in wiersze:
        kom = tr.find_all(["td", "th"], recursive=False)
        if len(kom) < kol:
            return False, "wiersz tabeli ma za mało komórek"
        przyciski = kom[kol - 1].select(SEL_PRZYCISK)
        etykiety = [normalizuj_tekst(p.get("value") if p.name == "input" else p.get_text(" ", strip=True)) for p in przyciski]
        if normalizuj_tekst(tekst) not in etykiety:
            return False, f"w kolumnie {kol} brakuje przycisku {tekst!r} (jest {etykiety})"
        n += 1
    return True, ""


kryterium(
    "R.2.10",
    "W kolumnie 4 przyciski 'Aktualizuj', w kolumnie 5 przyciski 'Zamów' - po jednym w każdym wierszu danych",
    wszystkie(_przyciski_w_kolumnie(4, "Aktualizuj"), _przyciski_w_kolumnie(5, "Zamów")),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu (baner, obok siebie lewy i prawy, stopka)")

kryterium(
    "R.3.2",
    "Odnośnik otwierający http://sieci.pl/ w nowej karcie (target='_blank')",
    wszystkie(
        html_atrybut(b_stopka, "a", "href", "sieci.pl", zawiera=True),
        html_atrybut(b_stopka, "a", "target", "_blank"),
    ),
)


def _zdarzenie_przycisku(kol):
    """Przynajmniej jeden przycisk w kolumnie kol ma obsługę kliknięcia (atrybut onclick lub nasłuch w skrypcie)."""
    if b_prawy.tag is None:
        return False, "brak bloku prawego"
    for tr in b_prawy.tag.select("tr"):
        kom = tr.find_all(["td"], recursive=False)
        if len(kom) < kol:
            continue
        for p in kom[kol - 1].select(SEL_PRZYCISK):
            if str(p.get("onclick") or "").strip():
                return True, ""
    # słuchacz zdarzenia lub właściwość onclick w skrypcie
    return html_zdarzenie(s, SEL_PRZYCISK, "onclick")


kryterium("R.3.3", "Dla przynajmniej jednego przycisku 'Aktualizuj' zdefiniowano obsługę kliknięcia", _zdarzenie_przycisku(4))

kryterium("R.3.4", "Dla przynajmniej jednego przycisku 'Zamów' zdefiniowano obsługę kliknięcia", _zdarzenie_przycisku(5))

kryterium(
    "R.3.5",
    "Zewnętrzny arkusz styl4.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl4.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślnie dla wszystkich selektorów (*): krój czcionki Verdana, wyrównanie tekstu do środka",
    wszystkie(
        css("styl4.css", "*", "font-family", "Verdana"),
        css("styl4.css", "*", "text-align", "center"),
    ),
)

kryterium(
    "R.4.2",
    "Tło DarkGreen dla banera i przycisku, PaleGreen dla bloku lewego i stopki, Honeydew dla bloku prawego",
    wszystkie(
        css_dla("styl4.css", b_baner, "background-color", "DarkGreen"),
        css_dla("styl4.css", b_prawy, "background-color", "DarkGreen", selektor_html=SEL_PRZYCISK),
        css_dla("styl4.css", b_lewy, "background-color", "PaleGreen"),
        css_dla("styl4.css", b_stopka, "background-color", "PaleGreen"),
        css_dla("styl4.css", b_prawy, "background-color", "Honeydew"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera i przycisku",
    wszystkie(
        css_dla("styl4.css", b_baner, "color", "white"),
        css_dla("styl4.css", b_prawy, "color", "white", selektor_html=SEL_PRZYCISK),
    ),
)

kryterium(
    "R.4.4",
    "Szerokość 30% dla bloku lewego i 70% dla prawego",
    wszystkie(
        css_dla("styl4.css", b_lewy, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_prawy, "width", "70%", akceptuj_flex_grid=True),
    ),
)

kryterium("R.4.5", "Szerokość 95% dla selektora table", css("styl4.css", "table", "width", "95%"))

kryterium("R.4.6", "Marginesy zewnętrzne auto dla tabeli", css("styl4.css", "table", "margin", "auto"))

kryterium(
    "R.4.7",
    "Padding: 5px baner i przycisk, 3px stopka, górny i dolny 20px oraz prawy i lewy 0 dla selektorów td i th",
    wszystkie(
        css_dla("styl4.css", b_baner, "padding", "5px"),
        css_dla("styl4.css", b_prawy, "padding", "5px", selektor_html=SEL_PRZYCISK),
        css_dla("styl4.css", b_stopka, "padding", "3px"),
        *(
            css("styl4.css", sel, wl, w)
            for sel in ("td", "th")
            for wl, w in (
                ("padding-top", "20px"),
                ("padding-bottom", "20px"),
                ("padding-left", "0"),
                ("padding-right", "0"),
            )
        ),
    ),
)

kryterium(
    "R.4.8",
    "Obramowanie połączone dla tabeli (border-collapse: collapse lub border-spacing: 0)",
    ktorykolwiek(
        css("styl4.css", "table", "border-collapse", "collapse"),
        css("styl4.css", "table", "border-spacing", "0"),
    ),
)

kryterium(
    "R.4.9",
    "Obramowanie 1px solid DarkGreen dla tabeli i komórek tabeli",
    wszystkie(
        css("styl4.css", "table", "border", "1px solid DarkGreen"),
        css("styl4.css", "td", "border", "1px solid DarkGreen"),
    ),
)

kryterium(
    "R.4.10",
    "Przycisk :hover: tło Honeydew, kolor czcionki DarkGreen",
    wszystkie(
        css_dla("styl4.css", b_prawy, "background-color", "Honeydew", selektor_html=SEL_PRZYCISK, pseudoklasa=":hover"),
        css_dla("styl4.css", b_prawy, "color", "DarkGreen", selektor_html=SEL_PRZYCISK, pseudoklasa=":hover"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt (JavaScript sprawdzany statycznie w kodzie strony)
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt zapisano w JavaScript i zawiera co najmniej jedną instrukcję",
    wszystkie(html_skrypt(s), js_istnieje(s)),
)

kryterium(
    "R.5.2",
    "Funkcja przypisana do kliknięcia przycisku oraz zmienna id zamówienia zainicjowana wartością 0",
    wszystkie(
        js_funkcja(s),
        html_zdarzenie(s, SEL_PRZYCISK, "onclick"),
        js_zawiera(s, r"\b(?:let|var|const)\s+\w+\s*=\s*0\s*;", regex=True),
    ),
)

kryterium(
    "R.5.3",
    "Do sprawdzenia braków zastosowano instrukcję warunkową: wartość równa 0 lub z przedziału <1, 5>",
    wszystkie(
        js_zawiera(s, r"\bif\s*\(", regex=True),
        js_zawiera(s, r"(?:[=!]=+\s*[\"']?0[\"']?\b|\b0\s*[=!]=+|<\s*1\b|<=\s*0\b)", regex=True),
        js_zawiera(s, r"(?:>=?\s*1\b|>\s*0\b)", regex=True),
        js_zawiera(s, r"(?:<=\s*5\b|<\s*6\b)", regex=True),
    ),
)

recznie("R.5.4", "Przy załadowaniu strony i po aktualizacji: tło komórki ilości czerwone (0), żółte (1-5), Honeydew (pozostałe) - sprawdzić wszystkie stany")

kryterium(
    "R.5.5",
    "Do aktualizacji wyświetlono okno prompt i pobrano z niego wartość",
    js_zawiera(s, r"\bprompt\s*\(", regex=True),
)

recznie("R.5.6", "Po wciśnięciu przycisku aktualizacji i wprowadzeniu wartości jest ona widoczna w kolumnie 'Dostępna ilość' tego wiersza")

kryterium(
    "R.5.7",
    "Realizacja zamówienia zwiększa id zamówienia o 1",
    js_zawiera(s, r"(\+\+|\+=\s*1\b|=\s*\w+\s*\+\s*1\b)", regex=True),
)

kryterium(
    "R.5.8",
    "Komunikat 'Zamówienie nr: <id zamówienia> Produkt: <nazwa produktu>' z nazwą produktu z kolumny Produkt",
    wszystkie(
        js_zawiera(s, r"Zamówienie\s+nr\s*:", regex=True, bez_wielkosci=True),
        js_zawiera(s, r"Produkt\s*:", regex=True, bez_wielkosci=True),
        js_zawiera(s, r"(innerHTML|innerText|textContent|cells|children)", regex=True),
    ),
)

kryterium(
    "R.5.9",
    "Komunikat o złożeniu zamówienia wyświetlany jest w oknie alert",
    js_zawiera(s, r"\balert\s*\(", regex=True),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
