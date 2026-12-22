import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2020-01-03", baza="prognoza", import_sql="baza2.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza2.sql do bazy prognoza udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: wszystkie pola z pogoda dla miasta_id = 2, malejąco wg data_prognozy (8 rekordów, id 17..10)",
    wszystkie(
        zapytanie(
            1,
            wierszy=8,
            kolumn=7,
            wszystkie_wiersze=[
                (17, 2, "2019-05-18", 12, 15, 30, 996),
                (16, 2, "2019-05-17", 11, 15, 30, 995),
                (15, 2, "2019-05-16", 11, 17, 30, 995),
                (14, 2, "2019-05-15", 8, 19, 4, 1000),
                (13, 2, "2019-05-14", 8, 23, 4, 1000),
                (12, 2, "2019-05-13", 5, 20, 0, 1020),
                (11, 2, "2019-05-12", 5, 20, 0, 1020),
                (10, 2, "2019-05-11", 11, 23, 0, 1020),
            ],
            kolejnosc=True,
        ),
        # w danych z arkusza sortowanie po id daje tę samą kolejność co po dacie
        zapytanie_jak_wzor(
            1,
            "SELECT * FROM pogoda WHERE miasta_id = 2 ORDER BY data_prognozy DESC",
            przed="UPDATE pogoda SET data_prognozy = '2019-06-01' WHERE id = 12; UPDATE pogoda SET miasta_id = 2 WHERE id = 1",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: id i temperatura_dzien z tabeli pogoda dla cisnienie < 1000 (5 rekordów: id 8, 9, 15, 16, 17)",
    wszystkie(
        zapytanie(
            2,
            wierszy=5,
            kolumn=2,
            nazwy_kolumn=["id", "temperatura_dzien"],
            wszystkie_wiersze=[
                (8, 15),
                (9, 20),
                (15, 17),
                (16, 15),
                (17, 15),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT id, temperatura_dzien FROM pogoda WHERE cisnienie < 1000",
            przed="UPDATE pogoda SET cisnienie = 999 WHERE id = 2; UPDATE pogoda SET cisnienie = 1000 WHERE id = 8",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: data_prognozy, opady (pogoda) i nazwa (miasta) dla temperatura_dzien > 20 z użyciem relacji (5 rekordów)",
    wszystkie(
        zapytanie(
            3,
            wierszy=5,
            kolumn=3,
            nazwy_kolumn=["data_prognozy", "opady", "nazwa"],
            wszystkie_wiersze=[
                ("2019-05-31", 33, "Wroclaw"),
                ("2019-05-10", 0, "Wroclaw"),
                ("2019-05-11", 0, "Wroclaw"),
                ("2019-05-11", 0, "Poznan"),
                ("2019-05-14", 4, "Poznan"),
            ],
            kolejnosc=False,
            sql_zawiera=[r"pogoda", r"miasta", r"miasta_id"],
        ),
        zapytanie_jak_wzor(
            3,
            "SELECT data_prognozy, opady, nazwa FROM pogoda JOIN miasta ON miasta.id = pogoda.miasta_id WHERE temperatura_dzien > 20",
            przed="UPDATE pogoda SET temperatura_dzien = 21 WHERE id = 4; UPDATE pogoda SET miasta_id = 5 WHERE id = 10",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: usunięcie z tabeli pogoda rekordu o id = 8",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"DELETE\s+FROM\s+`?pogoda`?", r"id\s*=\s*8"]),
        sql_sprawdz("SELECT COUNT(*) FROM pogoda WHERE id = 8", wartosc=0),
        sql_sprawdz("SELECT COUNT(*) FROM pogoda", wartosc=16),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("meteo.php")

b_b1 = blok(s, zawiera_tekst="maj, 2019 r.")
b_b2 = blok(s, zawiera_tekst="Prognoza dla Poznania")
b_b3 = blok(s, zawiera_selektor="img[src='logo.png']")
b_lewy = blok(s, zawiera_tekst="Kwerendy")
b_prawy = blok(s, zawiera_selektor="img[src='obraz.jpg']")
b_glowny = blok(s, zawiera_selektor="table")
b_stopka = blok(s, zawiera_tekst="Stronę wykonał")
b_kontener = rodzic(b_b1, "kontener całej strony")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


def _naglowek_tabeli():
    if b_glowny.tag is None:
        return False, "brak bloku głównego z tabelą"
    tab = b_glowny.tag.find("table")
    if not tab:
        return False, "brak tabeli w bloku głównym"
    tr = tab.find("tr")
    if not tr:
        return False, "brak wiersza nagłówkowego tabeli"
    komorki = tr.find_all(["th", "td"], recursive=False)
    oczekiwane = ["Lp.", "DATA", "NOC - TEMPERATURA", "DZIEŃ - TEMPERATURA", "OPADY [mm/h]", "CIŚNIENIE [hPa]"]
    if len(komorki) != 6:
        return False, f"wiersz nagłówkowy ma {len(komorki)} komórek, oczekiwano 6"
    for k, ocz in zip(komorki, oczekiwane):
        if normalizuj_tekst(k.get_text(" ", strip=True)) != normalizuj_tekst(ocz):
            return False, f"nagłówek tabeli ma {k.get_text(' ', strip=True)!r}, oczekiwano {ocz!r}"
    ma_th = bool(tr.find("th"))
    ma_klase_id = bool(tr.get("id") or tr.get("class"))
    w_thead = tr.parent and tr.parent.name == "thead"
    if not (ma_th or ma_klase_id or w_thead):
        return False, "wiersz nagłówkowy nie używa <th>, <thead> ani <tr id/class>"
    return True, ""


def _czy_zolty(rgb):
    if rgb is None:
        return False
    r, g, b = rgb[0], rgb[1], rgb[2]
    return r >= 180 and g >= 160 and r - b >= 20 and g - b >= 20


def _czy_zielony(rgb):
    if rgb is None:
        return False
    r, g, b = rgb[0], rgb[1], rgb[2]
    return g >= 60 and g > r and g >= b


def _efektywne_dekl(plik_css, tag):
    from sprawdzarka import _parsuj_css, _selektor_pasuje_do_tagu, _specyficznosc_selektora
    reguly, _, blad = _parsuj_css(plik_css)
    if blad or tag is None:
        return {}, blad or "brak elementu"
    pasujace = []
    for sel, dekl in reguly.items():
        if _selektor_pasuje_do_tagu(s.soup, tag, sel):
            pasujace.append((_specyficznosc_selektora(sel), dekl))
    pasujace.sort(key=lambda x: x[0])
    wynik_d = {}
    for _, dekl in pasujace:
        wynik_d.update(dekl)
    return wynik_d, None


def _ma_kolor_z_funkcji(plik_css, el_ref, prop, fn_koloru, nazwa_barwy):
    from sprawdzarka import _parsuj_kolor
    tag = el_ref.tag if isinstance(el_ref, ElementRef) else el_ref
    dekl, blad = _efektywne_dekl(plik_css, tag)
    if blad:
        return False, blad
    val = dekl.get(prop)
    if not val:
        return False, f"brak {prop} ({nazwa_barwy})"
    if fn_koloru(_parsuj_kolor(val)):
        return True, ""
    return False, f"{prop}: {val!r} nie jest odcieniem koloru {nazwa_barwy}"


def _ma_border_2px_dotted_zielony(plik_css, selektor_lub_tag):
    from sprawdzarka import _parsuj_css, _parsuj_border, _parsuj_kolor, _norm_dlugosc
    if isinstance(selektor_lub_tag, str):
        reguly, _, blad = _parsuj_css(plik_css)
        if blad:
            return False, blad
        dekl = reguly.get(selektor_lub_tag)
        if not dekl:
            return False, f"brak selektora {selektor_lub_tag!r} w {plik_css}"
    else:
        dekl, blad = _efektywne_dekl(plik_css, selektor_lub_tag)
        if blad:
            return False, blad

    bval = dekl.get("border", "")
    g, st, k = _parsuj_border(bval)
    if g is None and "border-width" in dekl:
        g = _norm_dlugosc(dekl["border-width"])
    if st is None and "border-style" in dekl:
        st = dekl["border-style"].lower()
    if k is None and "border-color" in dekl:
        k = _parsuj_kolor(dekl["border-color"])
    if g != "2px" or st != "dotted" or not _czy_zielony(k):
        return False, f"oczekiwano obramowania 2px dotted zielony (jest: {bval!r})"
    return True, ""


def _styl_pierwszego_wiersza():
    if b_glowny.tag is None:
        return False, "brak bloku głównego"
    tr = b_glowny.tag.select_one("table tr")
    if tr is None:
        return False, "brak pierwszego wiersza tabeli"
    komorka = tr.find(["th", "td"])
    kandydaci = [c for c in (komorka, tr) if c is not None]

    ok_bg = any(_ma_kolor_z_funkcji("styl4.css", c, "background-color", _czy_zielony, "zielony")[0] for c in kandydaci)
    ok_col = any(_ma_kolor_z_funkcji("styl4.css", c, "color", _czy_zolty, "żółty")[0] for c in kandydaci)
    ok_bor = any(_ma_border_2px_dotted_zielony("styl4.css", c)[0] for c in kandydaci)

    braki = []
    if not ok_bg:
        braki.append("zielone tło")
    if not ok_col:
        braki.append("żółty kolor czcionki")
    if not ok_bor:
        braki.append("obramowanie 2px dotted zielone")
    if braki:
        return False, "dla pierwszego wiersza tabeli brak: " + ", ".join(braki)
    return True, ""


kryterium(
    "R.2.1",
    "Plik logo.png przeskalowany: wysokość 90 px, szerokość 98 px (±5 px), przezroczystość",
    wszystkie(
        obraz("logo.png", wysokosc=90, tolerancja=0, przezroczyste=True, format="PNG"),
        obraz("logo.png", szerokosc=98, tolerancja=5),
    ),
)

kryterium(
    "R.2.2",
    "Plik obraz.jpg przeskalowany: wysokość 250 px, szerokość 250 px (±5 px)",
    wszystkie(
        obraz("obraz.jpg", wysokosc=250, tolerancja=0),
        obraz("obraz.jpg", szerokosc=250, tolerancja=5),
    ),
)

kryterium(
    "R.2.3",
    "Plik meteo.php z właściwym standardem kodowania polskich znaków",
    wszystkie(plik_istnieje("meteo.php"), html5(s, wymagaj_lang=False)),
)

kryterium("R.2.4", "Tytuł strony: Prognoza pogody Poznań", html_tytul(s, "Prognoza pogody Poznań"))

kryterium(
    "R.2.5",
    "Podział strony na bloki (znaczniki sekcji): 3 bloki banera, lewy, prawy, główny, stopka",
    wszystkie(
        _rozne_bloki(b_b1, b_b2, b_b3, b_lewy, b_prawy, b_glowny, b_stopka),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=7),
    ),
)

kryterium(
    "R.2.6",
    "Paragraf 'maj, 2019 r.' (1. baner), h2 'Prognoza dla Poznania' (2. baner), paragraf w stopce",
    wszystkie(
        html_tekst(b_b1, "p", "maj, 2019 r."),
        html_tekst(b_b2, "h2", "Prognoza dla Poznania"),
        html_element(b_stopka, "p", min_ile=1),
    ),
)

kryterium(
    "R.2.7",
    "W bloku głównym tabela o 6 kolumnach (<table>, <tr>, <td>)",
    html_tabela(b_glowny, kolumn=6, wymagaj_td=True),
)

kryterium(
    "R.2.8",
    "Wiersz nagłówkowy tabeli z 6 wymaganymi kolumnami (<th>, <thead> lub <tr id/class>)",
    _naglowek_tabeli(),
)

kryterium(
    "R.2.9",
    "logo.png z alt 'prognoza' (3. baner) oraz obraz.jpg z alt 'Polska, Poznań' (prawy)",
    wszystkie(
        html_atrybut(b_b3, "img", "src", "logo.png"),
        html_atrybut(b_b3, "img[src='logo.png']", "alt", "prognoza"),
        html_atrybut(b_prawy, "img", "src", "obraz.jpg"),
        html_atrybut(b_prawy, "img[src='obraz.jpg']", "alt", "Polska, Poznań"),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Strona po uruchomieniu w przeglądarce ma układ bloków w pełni zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'Kwerendy' otwiera lub pobiera plik kwerendy.txt",
    html_link(b_lewy, href="kwerendy.txt", tekst="Kwerendy", wzgledna=True),
)

kryterium(
    "R.3.3",
    "Połączenie z zewnętrznym arkuszem styl4.css jako jedynym źródłem formatowania",
    html_arkusz_css(s, "styl4.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Garamond",
    ktorykolwiek(
        css("styl4.css", ["*", "body", "html"], "font-family", "Garamond"),
        css_dla("styl4.css", b_kontener, "font-family", "Garamond"),
    ),
)

kryterium(
    "R.4.2",
    "Tło rgb(95, 158, 160) dla banera i głównego oraz rgb(175, 238, 238) dla lewego, prawego i stopki",
    wszystkie(
        css_dla("styl4.css", b_b1, "background-color", "rgb(95, 158, 160)"),
        css_dla("styl4.css", b_b2, "background-color", "rgb(95, 158, 160)"),
        css_dla("styl4.css", b_b3, "background-color", "rgb(95, 158, 160)"),
        css_dla("styl4.css", b_glowny, "background-color", "rgb(95, 158, 160)"),
        css_dla("styl4.css", b_lewy, "background-color", "rgb(175, 238, 238)"),
        css_dla("styl4.css", b_prawy, "background-color", "rgb(175, 238, 238)"),
        css_dla("styl4.css", b_stopka, "background-color", "rgb(175, 238, 238)"),
    ),
)

kryterium(
    "R.4.3",
    "Żółty kolor czcionki (dowolny odcień) dla bloków banera",
    wszystkie(
        _ma_kolor_z_funkcji("styl4.css", b_b1, "color", _czy_zolty, "żółty"),
        _ma_kolor_z_funkcji("styl4.css", b_b2, "color", _czy_zolty, "żółty"),
        _ma_kolor_z_funkcji("styl4.css", b_b3, "color", _czy_zolty, "żółty"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość: bloki banera 90px, blok lewy i prawy 250px",
    wszystkie(
        css_dla("styl4.css", b_b1, "height", "90px"),
        css_dla("styl4.css", b_b2, "height", "90px"),
        css_dla("styl4.css", b_b3, "height", "90px"),
        css_dla("styl4.css", b_lewy, "height", "250px"),
        css_dla("styl4.css", b_prawy, "height", "250px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: 1. i 3. baner 20%, 2. baner 60%, lewy i prawy 50%",
    wszystkie(
        css_dla("styl4.css", b_b1, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_b3, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_b2, "width", "60%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_lewy, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_prawy, "width", "50%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do prawej dla 1. i 3. banera oraz do środka dla 2. banera",
    wszystkie(
        css_dla("styl4.css", b_b1, "text-align", "right"),
        css_dla("styl4.css", b_b3, "text-align", "right"),
        css_dla("styl4.css", b_b2, "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Marginesy wewnętrzne (padding): blok główny 30px, stopka 10px",
    wszystkie(
        css_dla("styl4.css", b_glowny, "padding", "30px"),
        css_dla("styl4.css", b_stopka, "padding", "10px"),
    ),
)

kryterium(
    "R.4.8",
    "Styl table: border-collapse: collapse, obramowanie 2px dotted zielony, width 100%",
    wszystkie(
        css("styl4.css", "table", "border-collapse", "collapse"),
        _ma_border_2px_dotted_zielony("styl4.css", "table"),
        css("styl4.css", "table", "width", "100%"),
    ),
)

kryterium(
    "R.4.9",
    "Styl td: obramowanie 2px dotted zielony",
    _ma_border_2px_dotted_zielony("styl4.css", "td"),
)

kryterium(
    "R.4.10",
    "Styl pierwszego wiersza tabeli: zielone tło, żółta czcionka, obramowanie 2px dotted zielone",
    _styl_pierwszego_wiersza(),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------


def _wiersze_danych_tabeli():
    if b_glowny.tag is None:
        return []
    tab = b_glowny.tag.find("table")
    if not tab:
        return []
    tr_list = tab.find_all("tr")
    return [
        [td.get_text(" ", strip=True) for td in tr.find_all("td", recursive=False)]
        for tr in tr_list[1:]
        if tr.find_all("td", recursive=False)
    ]


_wiersze = _wiersze_danych_tabeli()
_oczekiwane_wiersze = [
    ["1", "2019-05-18", "12", "15", "30", "996"],
    ["2", "2019-05-17", "11", "15", "30", "995"],
    ["3", "2019-05-16", "11", "17", "30", "995"],
    ["4", "2019-05-15", "8", "19", "4", "1000"],
    ["5", "2019-05-14", "8", "23", "4", "1000"],
    ["6", "2019-05-13", "5", "20", "0", "1020"],
    ["7", "2019-05-12", "5", "20", "0", "1020"],
    ["8", "2019-05-11", "11", "23", "0", "1020"],
]

kryterium(
    "R.5.1",
    "Skrypt napisano w języku PHP i działa bez błędów/ostrzeżeń",
    wszystkie(
        php_ok(s),
        kod_php("meteo.php", r"\S+"),
    ),
)

kryterium(
    "R.5.2",
    "Połączenie z serwerem bazy danych i wybór bazy prognoza",
    php_polaczenie("meteo.php", "prognoza"),
)

kryterium(
    "R.5.3",
    "Po wykonaniu operacji na bazie zastosowano funkcję zamknięcia bazy",
    php_zamkniecie("meteo.php"),
)

kryterium(
    "R.5.4",
    "Skrypt wysyła do bazy danych zapytanie 1",
    kod_php("meteo.php", r"SELECT.+FROM\s+`?pogoda`?.+miasta_id\s*=\s*2.+ORDER\s+BY\s+data_prognozy\s+DESC"),
)

kryterium(
    "R.5.5",
    "Wyświetlenie rekordów zaimplementowano w oparciu o pętlę",
    kod_php("meteo.php", r"\b(?:while|for|foreach)\s*\("),
)

kryterium(
    "R.5.6",
    "Skrypt w pierwszej kolumnie tabeli wstawia numery porządkowe począwszy od 1",
    (
        len(_wiersze) == 8 and [w[0] for w in _wiersze] == [str(i) for i in range(1, 9)],
        f"pierwsza kolumna to {[w[0] for w in _wiersze] if _wiersze else []}, oczekiwano ['1'..'8']",
    ),
)

kryterium(
    "R.5.7",
    "Każdy zwrócony wiersz w osobnym wierszu tabeli z danymi w odpowiednich kolumnach (8 wierszy)",
    (
        _wiersze == _oczekiwane_wiersze,
        f"wiersze tabeli nie zgadzają się z wynikami zapytania 1 (znaleziono {len(_wiersze)} wierszy)",
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
