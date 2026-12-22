import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import pymysql
import sprawdzarka
from sprawdzarka import *

start("ee09-2022-06-04", baza="firma", import_sql="baza.sql", uzytkownicy=["zaopatrzenie"], bez_komentarzy=True)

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
    wszystkie(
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
        # ilości na granicy warunku: 9 (nie) i 10 (tak) oraz inny producent
        zapytanie_jak_wzor(
            1,
            "SELECT nazwa, ilosc, nazwaProd FROM materialy JOIN producenci ON Producenci_id = producenci.id WHERE ilosc > 9",
            przed="UPDATE materialy SET ilosc = 9 WHERE id = 1; UPDATE materialy SET ilosc = 10 WHERE id = 6; UPDATE materialy SET Producenci_id = 4 WHERE id = 4",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa materiału, nazwa producenta i nazwa jednostki (7 rekordów)",
    wszystkie(
        zapytanie(
            2,
            wierszy=7,
            kolumn=3,
            nazwy_kolumn=["nazwa", "nazwaProd", "nazwaJedn"],
            zawiera_wiersz=[
                ("Skrętka U/UTP drut", "Netrack", "metry"),
                ("Skrętka U/UTP linka", "UGreen", "metry"),
                ("Wtyk 8P8C", "Netrack", "sztuki"),
                ("Moduł Keystone", "UGreen", "sztuki"),
                ("Gniazdo pojedyncze", "Ospel", "sztuki"),
                ("Gniazdo podwójne", "Ospel", "sztuki"),
                ("Zaciskarka", "UGreen", "sztuki"),
            ],
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT nazwa, nazwaProd, nazwaJedn FROM materialy JOIN producenci ON Producenci_id = producenci.id JOIN jednostki ON Jednostki_id = jednostki.id",
            przed="UPDATE materialy SET Producenci_id = 4 WHERE id = 3; UPDATE materialy SET Jednostki_id = 1 WHERE id = 7",
        ),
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
        *(
            wszystkie(
                obraz(plik, szerokosc=300, wysokosc=376, tolerancja_wys=2, przezroczyste=True, format=format_pliku),
                obraz_z_oryginalu(plik, oryginal="obraz.jpg"),
            )
            for plik, format_pliku in (("obraz.png", "PNG"), ("obraz.gif", "GIF"), ("obraz.webp", "WEBP"))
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
    "Baner h1 'Sieci komputerowe'; lewy h2 'Aktualizacja i zamówienia materiałów' i paragraf 'Do wewnętrznego użytku firmy'; stopka: paragraf z numerem zdającego",
    wszystkie(
        html_tekst(b_baner, "h1", "Sieci komputerowe"),
        html_tekst(b_lewy, "h2", "Aktualizacja i zamówienia materiałów"),
        html_tekst(b_lewy, "p", "Do wewnętrznego użytku firmy"),
        html_podpis(b_stopka, "p", "Stronę przygotował:"),
    ),
)

kryterium(
    "R.2.7",
    "W bloku lewym obraz 'obraz' z tekstem alternatywnym 'sieć komputerowa'",
    html_znacznik(b_lewy, "img", {"src": re.compile(r"^obraz\.(png|gif|webp)$"), "alt": "sieć komputerowa"}),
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
    "Odnośnik otwierający http://sieci.pl/ (lub https) w nowej karcie (target='_blank')",
    html_link_zewnetrzny(b_stopka, "sieci.pl", nowa_karta=True),
)


# przyciski w czwartej i piątej kolumnie tabeli
SEL_AKTUALIZUJ, SEL_ZAMOW = (", ".join(f"table td:nth-child({kol}) {sel}" for sel in SEL_PRZYCISK.split(", ")) for kol in (4, 5))

kryterium(
    "R.3.3",
    "Dla przynajmniej jednego przycisku 'Aktualizuj' zdefiniowano obsługę kliknięcia",
    html_zdarzenie(b_prawy, SEL_AKTUALIZUJ, "onclick", istnieje_funkcja=True),
)

kryterium(
    "R.3.4",
    "Dla przynajmniej jednego przycisku 'Zamów' zdefiniowano obsługę kliknięcia",
    html_zdarzenie(b_prawy, SEL_ZAMOW, "onclick", istnieje_funkcja=True),
)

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
        css_dla("styl4.css", b_prawy, "background-color", "DarkGreen", selektor_html=SEL_PRZYCISK, wszystkie=True),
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
        css_dla("styl4.css", b_prawy, "color", "white", selektor_html=SEL_PRZYCISK, wszystkie=True),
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
        css_dla("styl4.css", b_prawy, "padding", "5px", selektor_html=SEL_PRZYCISK, wszystkie=True),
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
        css_dla("styl4.css", b_prawy, "background-color", "Honeydew", selektor_html=SEL_PRZYCISK, pseudoklasa=":hover", wszystkie=True),
        css_dla("styl4.css", b_prawy, "color", "DarkGreen", selektor_html=SEL_PRZYCISK, pseudoklasa=":hover", wszystkie=True),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt (JavaScript sprawdzany w kodzie strony i uruchamiany w przeglądarce)
# ---------------------------------------------------------------------------

ILOSC = "table td:nth-child(3)"
CZERWONE, ZOLTE = ["red", "crimson", "firebrick"], ["yellow", "gold"]
# blok prawy ma tło Honeydew, więc komórka bez własnego tła wygląda tak samo
HONEYDEW = ["Honeydew", "rgba(0, 0, 0, 0)"]


def _aktualizuj(*ilosci):
    """Strona po wpisaniu kolejnych ilości (numer wiersza, wartość) w oknie prompt."""
    return uruchom_js(s, [("klik", (SEL_AKTUALIZUJ, nr)) for nr, _ in ilosci], odpowiedzi=[ilosc for _, ilosc in ilosci])


def _tla_ilosci(strona, *kolory):
    """Czy kolejne komórki kolumny „Dostępna ilość” mają podane kolory tła?"""
    ok, powod = html_element(strona, ILOSC, dokladnie=len(kolory))
    if not ok:
        return False, powod
    return wszystkie(*(js_styl(ElementRef(strona, td, "komórka ilości"), None, "background-color", kolor) for td, kolor in zip(strona.soup.select(ILOSC), kolory)))


def _zmienne_od_zera():
    """Nazwy zmiennych zainicjowanych wartością 0 (oprócz liczników pętli for)."""
    kod, _ = sprawdzarka._wczytaj_js(s)
    return re.findall(r"(?:^|[;{}\n])[ \t]*(?:(?:let|var)\s+)?([\w$]+)\s*=\s*0\s*(?=[;\n]|$)", kod or "")


def _zwiekszana_o_1():
    """Czy zmienna zainicjowana wartością 0 jest w skrypcie zwiększana o 1?"""
    wzory = (rf"\b{re.escape(z)}\s*(?:\+\+|\+=\s*1\b|=\s*{re.escape(z)}\s*\+\s*1\b)|\+\+\s*{re.escape(z)}\b" for z in _zmienne_od_zera())
    return ktorykolwiek((False, "id zamówienia (zmienna zainicjowana wartością 0) nie jest zwiększane o 1"), *(js_zawiera(s, w, regex=True) for w in wzory))


s_poczatek = uruchom_js(s)
s_aktualizacja = _aktualizuj((0, "0"), (1, "1"), (2, "5"), (3, "6"))
s_druga_aktualizacja = _aktualizuj((0, "0"), (1, "12"), (2, "0"), (3, "4"), (0, "7"))
# zamówienia kolejno z wierszy: 3, 1, 4, 2
ZAMAWIANE = (2, 0, 3, 1)
s_zamowienia = uruchom_js(s, [("klik", (SEL_ZAMOW, nr)) for nr in ZAMAWIANE])
produkty = [td.get_text(" ", strip=True) for td in b_prawy.tag.select("table td:nth-child(1)")] if b_prawy.tag is not None else []

tla_ilosci = wszystkie(
    _tla_ilosci(s_poczatek, HONEYDEW, ZOLTE, HONEYDEW, HONEYDEW),
    _tla_ilosci(s_aktualizacja, CZERWONE, ZOLTE, ZOLTE, HONEYDEW),
    _tla_ilosci(s_druga_aktualizacja, HONEYDEW, HONEYDEW, CZERWONE, ZOLTE),
)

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
        html_zdarzenie(s, SEL_PRZYCISK, "onclick", istnieje_funkcja=True),
        (bool(_zmienne_od_zera()), "brak zmiennej zainicjowanej wartością 0"),
    ),
)

kryterium(
    "R.5.3",
    "Do sprawdzenia braków zastosowano instrukcję warunkową: wartość równa 0 lub z przedziału <1, 5>",
    ktorykolwiek(
        wszystkie(js_zawiera(s, r"\b(if|switch)\s*\(|\?[^:]+:", regex=True), tla_ilosci),
        # sam zapis warunku w kodzie
        wszystkie(
            js_zawiera(s, r"\bif\s*\(", regex=True),
            js_zawiera(s, r"(?:[=!]=+\s*[\"']?0[\"']?\b|\b0\s*[=!]=+|<\s*1\b|<=\s*0\b)", regex=True),
            js_zawiera(s, r"(?:>=?\s*1\b|>\s*0\b)", regex=True),
            js_zawiera(s, r"(?:<=\s*5\b|<\s*6\b)", regex=True),
        ),
    ),
)

kryterium(
    "R.5.4",
    "Przy załadowaniu strony i po aktualizacji: tło komórki ilości czerwone (0), żółte (1-5), Honeydew (pozostałe)",
    tla_ilosci,
)

kryterium(
    "R.5.5",
    "Do aktualizacji wyświetlono okno prompt i pobrano z niego wartość",
    js_zawiera(s, r"\bprompt\s*\(", regex=True),
)

kryterium(
    "R.5.6",
    "Po wciśnięciu przycisku aktualizacji i wprowadzeniu wartości jest ona widoczna w kolumnie 'Dostępna ilość' tego wiersza",
    wszystkie(html_wartosci(s_aktualizacja, ILOSC, ["0", "1", "5", "6"]), html_wartosci(s_druga_aktualizacja, ILOSC, ["7", "12", "0", "4"])),
)

kryterium(
    "R.5.7",
    "Realizacja zamówienia zwiększa id zamówienia o 1",
    _zwiekszana_o_1(),
)

kryterium(
    "R.5.8",
    "Komunikat 'Zamówienie nr: <id zamówienia> Produkt: <nazwa produktu>' z nazwą produktu z kolumny Produkt",
    wszystkie(
        (len(produkty) == 4, "w tabeli nie ma czterech produktów"),
        # kolejne zamówienia mają numery 1, 2, 3, 4
        *(js_komunikat(s_zamowienia, f"Zamówienie nr: {i} Produkt: {produkty[nr]}", dokladnie=True) for i, nr in enumerate(ZAMAWIANE, start=1) if len(produkty) == 4),
    ),
)

kryterium(
    "R.5.9",
    "Komunikat o złożeniu zamówienia wyświetlany jest w oknie alert",
    wszystkie(js_zawiera(s, r"\balert\s*\(", regex=True), js_komunikat(s_zamowienia, "Zamówienie nr")),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
