import re
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2023-01-01", baza="malarz", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy malarz udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: cena i pojemność czerwonej farby (30, 3)",
    wszystkie(
        zapytanie(1, wierszy=1, kolumn=2, wszystkie_wiersze=[(30, 3)]),
        # inna cena czerwonej farby i druga czerwona puszka
        zapytanie_jak_wzor(
            1,
            "SELECT cena, pojemnosc FROM farby WHERE kolor = 'czerwony'",
            przed="UPDATE farby SET cena = 33 WHERE id_farby = 2; INSERT INTO farby VALUES (8, 'czerwony', 45, 5)",
        ),
    ),
)


def _sprawdz_ceny_jednostkowe(wiersze):
    ocz = {
        "bialy": 4.0,
        "czerwony": 10.0,
        "niebieski": 35.0 / 3.0,
        "zolty": 5.5,
        "zielony": 7.5,
        "czarny": 25.0,
        "fioletowy": 64.0 / 3.0,
    }
    try:
        mapa = {normalizuj_tekst(r[0]): float(r[1]) for r in wiersze}
    except (TypeError, ValueError):
        return False, f"druga kolumna nie jest ceną jednostkową: {wiersze[0]}"
    if set(mapa.keys()) != set(ocz.keys()):
        return False, f"oczekiwano kolorów {sorted(ocz.keys())}, otrzymano {sorted(mapa.keys())}"
    for k, v in ocz.items():
        # zasady dopuszczają zaokrąglenie do jednego miejsca (11,6 i 21,3), ale nie do całości (żółty 5,5)
        if abs(mapa[k] - v) > 0.1:
            return False, f"dla koloru {k} otrzymano {mapa[k]}, oczekiwano ok. {v:.2f}"
    return True, ""


kryterium(
    "R.1.4",
    "Zapytanie 2: kolor i cena jednego litra farby dla wszystkich 7 farb",
    wszystkie(
        zapytanie(2, wierszy=7, kolumn=2, warunek_wierszy=_sprawdz_ceny_jednostkowe),
        # po zmianie danych ceny jednostkowe są liczbami całkowitymi, więc ich zaokrąglenie nie ma znaczenia
        zapytanie_jak_wzor(
            2,
            "SELECT kolor, cena / pojemnosc FROM farby",
            przed="UPDATE farby SET cena = pojemnosc * (id_farby + 3); INSERT INTO farby VALUES (8, 'szary', 48, 4)",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: kolor i liczba puszek dla pomieszczenia 3 (zielony 2, czerwony 2)",
    wszystkie(
        zapytanie(
            3,
            wierszy=2,
            kolumn=2,
            wszystkie_wiersze=[("zielony", 2), ("czerwony", 2)],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            3,
            "SELECT kolor, liczba_puszek FROM malowanie JOIN farby ON malowanie.id_farby = farby.id_farby WHERE id_pomieszczenia = 3",
            przed="UPDATE malowanie SET id_farby = 4, liczba_puszek = 6 WHERE id_pomieszczenia = 3 AND id_sciany = 2; "
            "INSERT INTO malowanie VALUES (3, 3, 7, 1)",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: utworzenie widoku pomieszczenie1 (jedynie id_sciany, id_farby, liczba_puszek dla id_pomieszczenia=1)",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SELECT id_sciany, id_farby, liczba_puszek FROM pomieszczenie1",
            wszystkie_wiersze=[(1, 1, 3), (2, 3, 2), (3, 1, 3), (4, 1, 2)],
            kolejnosc=False,
        ),
        # jedynie trzy pola (w dowolnej kolejności)
        sql_sprawdz(
            "SELECT LOWER(COLUMN_NAME) FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'pomieszczenie1'",
            wszystkie_wiersze=[("id_sciany",), ("id_farby",), ("liczba_puszek",)],
            kolejnosc=False,
        ),
        # widok, a nie tabela, także dla innych danych pomieszczenia 1
        zapytanie_jak_wzor(
            4,
            "CREATE VIEW pomieszczenie1 AS SELECT id_sciany, id_farby, liczba_puszek FROM malowanie WHERE id_pomieszczenia = 1",
            przed="UPDATE malowanie SET id_farby = 6, liczba_puszek = 5 WHERE id_pomieszczenia = 1 AND id_sciany = 2; INSERT INTO malowanie VALUES (1, 5, 4, 1)",
            kontrola=[
                "SELECT TABLE_NAME FROM INFORMATION_SCHEMA.VIEWS WHERE TABLE_SCHEMA = DATABASE()",
                "SELECT id_sciany, id_farby, liczba_puszek FROM pomieszczenie1",
            ],
        ),
    ),
)

# Bloki stron
b_baner = blok("mieszamy.html", selektor="header")
b_stopka = blok("mieszamy.html", selektor="footer")
b_lewy = blok("mieszamy.html", zawiera_tekst="Menu")
b_srodkowy_m = blok("mieszamy.html", zawiera_tekst="Barwy i ich pochodne")
b_prawy = blok("mieszamy.html", zawiera_selektor="img[src='obraz.png']")
b_srodkowy_c = blok("cena.html", zawiera_tekst="Zapotrzebowanie na farbę")
SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"
SEL_POLE = "input:not([type='button']):not([type='submit'])"


def _pikselizacja(nazwa):
    """Czy obraz składa się z jednokolorowych kwadratów (kolory zmieniają się tylko w niektórych kolumnach i wierszach)?"""
    im = Image.open(sprawdzarka._sciezka_rozwiazania(nazwa)).convert("RGB")
    for obrocony in (im, im.transpose(Image.Transpose.ROTATE_90)):
        w, h = obrocony.size
        px = obrocony.load()
        zmiany = sorted(
            (sum(abs(a - b) for y in range(0, h, 3) for a, b in zip(px[x, y], px[x + 1, y])) for x in range(w - 1)),
            reverse=True,
        )
        # po pikselizacji prawie wszystkie zmiany kolorów są na krawędziach kwadratów, a na zwykłym obrazie - wszędzie
        if sum(zmiany[:int(0.4 * w)]) < 0.7 * sum(zmiany) or not sum(zmiany):
            return False, f"{nazwa}: brak efektu pikselizacji"
    return True, ""


def _obraz_300():
    ok, powod = obraz("obraz.png", 300, 300, format="PNG")
    return wszystkie(obraz_z_oryginalu("obraz.png"), _pikselizacja("obraz.png")) if ok else (False, powod)


def _tabela_3x3():
    """Czy tabela ma 3 wiersze po 3 kolumny (z uwzględnieniem połączonych komórek)?"""
    if b_srodkowy_m.tag is None:
        return False, "nie znaleziono bloku środkowego"
    wiersze = [tr.find_all(["td", "th"], recursive=False) for tr in b_srodkowy_m.tag.select("table tr")]
    kolumny = [sum(int(k.get("colspan", 1)) if str(k.get("colspan", 1)).isdigit() else 1 for k in kom) for kom in wiersze]
    return kolumny == [3, 3, 3], f"liczba kolumn w kolejnych wierszach tabeli: {kolumny}, oczekiwano 3 wierszy po 3 kolumny"


def _metr_kwadratowy():
    """Czy dwójka w indeksie górnym stoi bezpośrednio po literze m?"""
    for sup in b_srodkowy_c.tag.select("sup") if b_srodkowy_c.tag is not None else []:
        przed = sup.find_previous(string=lambda t: t.strip())
        if sup.get_text(strip=True) == "2" and re.search(r"\bm\s*$", przed or "", re.I):
            return True, ""
    return False, "cena.html: brak oznaczenia m<sup>2</sup>"


# Działanie skryptu: kolejne powierzchnie wpisane w pole edycyjne i zatwierdzone przyciskiem
POWIERZCHNIE = (5, 6, 8, 200, 400)
s_js = uruchom_js("cena.html", [
    krok for pow_ in POWIERZCHNIE
    for krok in (("wpisz", SEL_POLE, pow_), ("klik", SEL_PRZYCISK), ("js", "console.log('@strona ' + [document.body.innerText, ...__spr.alerty].join(' '))"))
])


def _liczba_puszek(tekst):
    """Liczba puszek wyświetlona przez skrypt (None, gdy nic nie wyświetlił)."""
    liczby = re.findall(r"puszek\W*?(NaN|-?\d+(?:[.,]\d+)?)", tekst)
    return float(liczby[-1].replace(",", ".")) if liczby else None


PUSZKI = dict(zip(POWIERZCHNIE, (_liczba_puszek(k) for k in s_js.konsola if k.startswith("@strona "))))
SKRYPT_DZIALA = len(PUSZKI) == len(POWIERZCHNIE) and None not in PUSZKI.values()


def _dzialanie_lub_kod(warunek, opis, w_kodzie):
    """Wynik działania skryptu, a gdy skrypt się nie uruchamia - sprawdzenie kodu (zgodnie z uwagą w zasadach)."""
    if not SKRYPT_DZIALA:
        return w_kodzie
    return warunek(), f"{opis}; wyniki skryptu: " + ", ".join(f"{p} m² -> {n:g}" for p, n in PUSZKI.items())


def _zaokraglone_w_gore():
    # liczba puszek na 1 m² według skryptu (jej poprawność sprawdza R.5.3)
    na_metr = (PUSZKI[400] - PUSZKI[200]) / 200
    return na_metr > 0 and all(n % 1 == 0 and -1e-9 < n - p * na_metr < 1 - 1e-9 for p, n in PUSZKI.items())

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "obraz.png przeskalowano do dokładnych wymiarów 300x300 px, widoczny efekt pikselizacji",
    _obraz_300(),
)
kryterium(
    "R.2.2",
    "mieszamy.html i cena.html: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(
        plik_istnieje("mieszamy.html"),
        plik_istnieje("cena.html"),
        ktorykolwiek(html5("mieszamy.html"), html5("cena.html")),
    ),
)
kryterium(
    "R.2.3",
    "Tytuł strony 'malarz'",
    ktorykolwiek(html_tytul("mieszamy.html", "malarz"), html_tytul("cena.html", "malarz")),
)
kryterium(
    "R.2.4",
    "Podział strony na baner, lewy, środkowy, prawy i stopkę ze znacznikami sekcji",
    wszystkie(
        html_element(b_baner, "h1"),
        html_element(b_lewy, "ul"),
        html_element(b_srodkowy_m, "table"),
        html_element(b_prawy, "img"),
        html_element(b_stopka, "h3"),
        (len({id(b.tag) for b in (b_baner, b_lewy, b_srodkowy_m, b_prawy, b_stopka)}) == 5, "treść nie jest podzielona na pięć osobnych bloków"),
    ),
)
kryterium(
    "R.2.5",
    "Nagłówki h1 (baner), h2 (Menu oraz Barwy/Zapotrzebowanie), h3 ('MALARZ') i paragraf w stopce",
    wszystkie(
        html_tekst(b_baner, "h1", "Malowanie pokoi i biur"),
        html_tekst(b_lewy, "h2", "Menu"),
        ktorykolwiek(
            html_tekst(b_srodkowy_m, "h2", "Barwy i ich pochodne"),
            html_tekst(b_srodkowy_c, "h2", "Zapotrzebowanie na farbę"),
        ),
        html_tekst(b_stopka, "h3", "MALARZ"),
        html_tekst(b_stopka, "p", re.compile(r"\w")),
    ),
)
kryterium(
    "R.2.6",
    "W bloku lewym lista punktowana <ul> z dwoma elementami <li>",
    wszystkie(
        html_element(b_lewy, "ul", dokladnie=1),
        html_element(b_lewy, "ul > li", dokladnie=2),
    ),
)
kryterium(
    "R.2.7",
    "W bloku prawym obraz obraz.png z alt='Próbki farb'",
    wszystkie(
        html_atrybut(b_prawy, "img", "src", "obraz.png"),
        html_atrybut(b_prawy, "img[src='obraz.png']", "alt", "Próbki farb", tolerancyjnie=True),
    ),
)
kryterium(
    "R.2.8",
    "W bloku środkowym mieszamy.html tabela 3x3 (<table>, <tr>, <td>)",
    wszystkie(html_tabela(b_srodkowy_m, wierszy=3, wymagaj_td=True), _tabela_3x3()),
)
kryterium(
    "R.2.9",
    "Komórki nagłówkowe <th> w pierwszym wierszu, pierwsza z colspan='2'",
    wszystkie(
        html_element(b_srodkowy_m, "table th", dokladnie=2),
        html_element(b_srodkowy_m, "table tr:first-child > th:first-child[colspan='2'] + th:last-child"),
    ),
)
kryterium(
    "R.2.10",
    "W bloku środkowym cena.html pole edycyjne, przycisk oraz indeks górny <sup> dla m²",
    wszystkie(
        html_element(b_srodkowy_c, SEL_POLE, min_ile=1),
        html_element(b_srodkowy_c, SEL_PRZYCISK, min_ile=1),
        _metr_kwadratowy(),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "Odnośnik 'Mieszamy' -> mieszamy.html oraz 'Wyceniamy' -> cena.html (na obu podstronach)",
    wszystkie(
        *(
            html_link(strona, href=plik, tekst=tekst)
            for strona in ("mieszamy.html", "cena.html")
            for plik, tekst in (("mieszamy.html", "Mieszamy"), ("cena.html", "Wyceniamy"))
        ),
        pliki_istnieja("mieszamy.html", "cena.html"),
    ),
)
kryterium("R.3.3", "Pole edycyjne w cena.html jest typu numerycznego (number)", html_element(b_srodkowy_c, "input[type='number']", min_ile=1))
kryterium(
    "R.3.4",
    "Dla przycisku zdefiniowano obsługę zdarzenia kliknięcia (onclick / addEventListener)",
    html_zdarzenie(b_srodkowy_c, SEL_PRZYCISK, "onclick", istnieje_funkcja=True),
)
kryterium(
    "R.3.5",
    "Działające połączenie z styl_1.css, formatowanie jedynie z tego arkusza",
    ktorykolwiek(
        html_arkusz_css("mieszamy.html", "styl_1.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css("cena.html", "styl_1.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Cambria", css("styl_1.css", "*", "font-family", "Cambria"))
kryterium(
    "R.4.2",
    "Tło #829EB9 (baner, stopka), #B3C6D9 (lewy, prawy), #E0E9F1 (środkowy)",
    wszystkie(
        css_dla("styl_1.css", b_baner, "background-color", "#829EB9"),
        css_dla("styl_1.css", b_stopka, "background-color", "#829EB9"),
        css_dla("styl_1.css", b_lewy, "background-color", "#B3C6D9"),
        css_dla("styl_1.css", b_prawy, "background-color", "#B3C6D9"),
        css_dla("styl_1.css", b_srodkowy_m, "background-color", "#E0E9F1"),
    ),
)
kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera i stopki",
    wszystkie(
        css_dla("styl_1.css", b_baner, "color", "white"),
        css_dla("styl_1.css", b_stopka, "color", "white"),
    ),
)
kryterium(
    "R.4.4",
    "Szerokość: lewy i prawy 25%, środkowy 50%, selektor table 80%, selektor img 100%",
    wszystkie(
        css_dla("styl_1.css", b_lewy, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl_1.css", b_prawy, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl_1.css", b_srodkowy_m, "width", "50%", akceptuj_flex_grid=True),
        css("styl_1.css", "table", "width", "80%"),
        css("styl_1.css", "img", "width", "100%"),
    ),
)
kryterium(
    "R.4.5",
    "Wysokość 400px dla bloków lewego, środkowego i prawego",
    wszystkie(
        css_dla("styl_1.css", b_lewy, "height", "400px"),
        css_dla("styl_1.css", b_srodkowy_m, "height", "400px"),
        css_dla("styl_1.css", b_prawy, "height", "400px"),
    ),
)
kryterium(
    "R.4.6",
    "padding 10px (baner, stopka), padding-top 100px (lewy, środkowy, prawy), margin auto (table)",
    wszystkie(
        css_dla("styl_1.css", b_baner, "padding", "10px"),
        css_dla("styl_1.css", b_stopka, "padding", "10px"),
        css_jedynie("styl_1.css", b_lewy, "padding", {"top": "100px"}),
        css_jedynie("styl_1.css", b_srodkowy_m, "padding", {"top": "100px"}),
        css_jedynie("styl_1.css", b_prawy, "padding", {"top": "100px"}),
        css("styl_1.css", "table", "margin", "auto"),
    ),
)
kryterium(
    "R.4.7",
    "text-align center dla banera, stopki i bloku środkowego",
    wszystkie(
        css_dla("styl_1.css", b_baner, "text-align", "center"),
        css_dla("styl_1.css", b_stopka, "text-align", "center"),
        css_dla("styl_1.css", b_srodkowy_m, "text-align", "center"),
    ),
)
kryterium(
    "R.4.8",
    "Selektory table i td: border 1px solid DimGray oraz border-collapse collapse",
    wszystkie(
        css("styl_1.css", "table", "border", "1px solid DimGray"),
        css("styl_1.css", "td", "border", "1px solid DimGray"),
        css("styl_1.css", "table", "border-collapse", "collapse"),
    ),
)
kryterium(
    "R.4.9",
    "td:hover: background-color SteelBlue i color white (jedynie komórka pod kursorem)",
    wszystkie(
        css("styl_1.css", "td:hover", "background-color", "SteelBlue"),
        css("styl_1.css", "td:hover", "color", "white"),
        nie_(
            css("styl_1.css", ["tr:hover", "tr:hover td", "table:hover", "table:hover td"], "background-color", "SteelBlue"),
            "kolor zmienia się dla całego wiersza lub tabeli, a nie jedynie dla komórki pod kursorem",
        ),
    ),
)
kryterium("R.4.10", "Selektor img: border-radius 20px", css("styl_1.css", "img", "border-radius", "20px"))

# R.5 Skrypt
kryterium(
    "R.5.1",
    "Skrypt JavaScript w cena.html istnieje i zawiera instrukcje JS",
    wszystkie(html_skrypt("cena.html"), js_istnieje("cena.html")),
)
kryterium(
    "R.5.2",
    "Skrypt pobiera wartość powierzchni z pola edycyjnego (wynik zależy od wpisanej wartości)",
    _dzialanie_lub_kod(
        lambda: len({f"{n:g}" for n in PUSZKI.values()}) > 1,
        "wynik nie zależy od wpisanej powierzchni",
        js_zawiera("cena.html", r"\.value|valueAsNumber", regex=True),
    ),
)
kryterium(
    "R.5.3",
    "Dzielenie powierzchni przez 4 (8 m² - 2 puszki, 400 m² - 100 puszek)",
    _dzialanie_lub_kod(
        lambda: PUSZKI[8] == 2 and PUSZKI[400] == 100,
        "liczba puszek nie jest powierzchnią podzieloną przez 4",
        js_zawiera("cena.html", r"/\s*4\b(?!\.)", regex=True),
    ),
)
kryterium(
    "R.5.4",
    "Liczba puszek jest całkowita, zawsze zaokrąglona w górę (5, 6 i 8 m² - 2 puszki)",
    _dzialanie_lub_kod(
        _zaokraglone_w_gore,
        "liczba puszek nie jest zaokrąglona w górę",
        js_zawiera("cena.html", r"Math\.ceil", regex=True),
    ),
)
kryterium(
    "R.5.5",
    "Pod przyciskiem wyświetla się wynik obliczony skryptem: 'Liczba potrzebnych puszek: <wynik>'",
    wszystkie(
        html_tekst_po(s_js, SEL_PRZYCISK, re.compile(r"liczba potrzebnych puszek ?: ?\d", re.I)),
        not SKRYPT_DZIALA or (PUSZKI[8] != PUSZKI[400], "wyświetlona liczba nie zależy od wpisanej powierzchni"),
    ),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
