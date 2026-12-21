import re
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-01-04", baza="matura", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy matura udokumentowany w pliku import.jpg (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))


def _sprawdz_q1(wiersze):
    nazwiska = [normalizuj_tekst(w[2]) for w in wiersze]
    if nazwiska != sorted(nazwiska):
        return False, "wyniki nie są posortowane rosnąco według nazwiska"
    return True, ""


kryterium(
    "R.1.3",
    "Zapytanie 1: 13 maturzystów ze szkoły 'T3' (id, imie, nazwisko) posortowanych po nazwisku",
    zapytanie(1, wierszy=13, kolumn=3, warunek_wierszy=_sprawdz_q1),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: unikalne nazwy przedmiotów (biologia, matematyka, fizyka, geografia)",
    zapytanie(
        2,
        wierszy=4,
        kolumn=1,
        wszystkie_wiersze=[("biologia",), ("matematyka",), ("fizyka",), ("geografia",)],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: minimalny i maksymalny rok arkusza (2000, 2006)",
    zapytanie(3, wierszy=1, kolumn=2, wszystkie_wiersze=[(2000, 2006)]),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: id maturzysty i najwyższa średnia (19, 99.0), alias 'Wynik'",
    zapytanie(
        4,
        wierszy=1,
        kolumn=2,
        nazwy_kolumn={1: "Wynik"},
        warunek_wierszy=lambda w: (
            int(w[0][0]) == 19 and abs(float(w[0][1]) - 99.0) < 0.01,
            f"otrzymano {w[0]}, oczekiwano (19, 99.0)",
        ),
    ),
)
kryterium(
    "R.1.7",
    "Zapytanie 5: rok, sesja, przedmiot, punkty dla maturzysta_id = 31 (3 rekordy)",
    zapytanie(
        5,
        wierszy=3,
        kolumn=4,
        wszystkie_wiersze=[
            (2000, "lato", "biologia", 25),
            (2000, "lato", "matematyka", 25),
            (2001, "lato", "biologia", 29),
        ],
        kolejnosc=False,
    ),
)

strona = pobierz_php("index.php")


def _parametry_ucznia(id_ucznia):
    """Parametry GET z odnośnika do ucznia na index.php (ich nazwy nie są narzucone)."""
    for a in strona.soup.select("a[href*='wynik.php?']"):
        parametry = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(a["href"]).query))
        if str(id_ucznia) in parametry.values():
            return parametry
    return {"id": id_ucznia, "imie": "Jan", "nazwisko": "Kowalski"}


strona_wynik = pobierz_php("wynik.php", get=_parametry_ucznia(31))
strona_wynik2 = pobierz_php("wynik.php", get=_parametry_ucznia(29))

b_header = blok(strona, selektor="header")
b_aside = blok(strona, selektor="aside")
b_sekcja1 = blok(strona, selektor="section", indeks=0)
b_sekcja2 = blok(strona, selektor="section", indeks=1)
b_footer = blok(strona, selektor="footer")

b_karta1 = blok(b_sekcja2.strona, zawiera_tekst="Przedmioty")
b_karta2 = blok(b_sekcja2.strona, zawiera_tekst="Lata")
b_karta3 = blok(b_sekcja2.strona, zawiera_tekst="Najlepszy wynik")
b_karta4 = blok(b_sekcja2.strona, zawiera_tekst="Najgorszy wynik")

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Witryna zapisana w plikach index.php i wynik.php", pliki_istnieja("index.php", "wynik.php"))
kryterium(
    "R.2.2",
    "Deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    ktorykolwiek(
        html5(strona, wymagaj_charset=False, wymagaj_head_body=False),
        html5(strona_wynik, wymagaj_charset=False, wymagaj_head_body=False),
    ),
)
kryterium(
    "R.2.3",
    "W head kodowanie polskich znaków i tytuł 'Matura'",
    ktorykolwiek(
        wszystkie(
            html5(strona, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
            html_tytul(strona, "Matura"),
        ),
        wszystkie(
            html5(strona_wynik, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
            html_tytul(strona_wynik, "Matura"),
        ),
    ),
)
kryterium(
    "R.2.4",
    "Podział strony: header, aside, 2x section, footer",
    wszystkie(
        html_semantyczne(strona, ["header", "aside", "section", "footer"]),
        html_element(strona, "section", min_ile=2),
    ),
)
kryterium(
    "R.2.5",
    "h1 'System informacji dla maturzystów', h4 w sekcji 2 i <p> z numerem zdającego w stopce",
    wszystkie(
        html_tekst(b_header, "h1", "System informacji dla maturzystów"),
        html_tekst(b_sekcja2, "h4", ["Przedmioty", "Lata", "Najlepszy wynik", "Najgorszy wynik"]),
        html_podpis(b_footer, "p", "Stronę wykonał:"),
    ),
)

# Położenie grafik zmierzone w przeglądarce, w oknie o szerokości 1920 px (tam bez <br> lub CSS mieszczą się obok siebie)
strona_uklad = uruchom_js(
    strona,
    [
        ("js", "document.documentElement.style.width = '1920px'"),
        ("js", "document.querySelectorAll('aside img').forEach(i => { const r = i.getBoundingClientRect();"
               " i.dataset.gora = Math.round(r.top); i.dataset.dol = Math.round(r.bottom); })"),
    ],
)


def _grafiki_jedna_pod_druga():
    if strona_uklad.blad:
        return False, strona_uklad.blad
    grafiki = [strona_uklad.soup.select_one(f"aside img[src$='{p}.jpg']") for p in ("ma", "tu", "ra")]
    if any(g is None for g in grafiki):
        return False, "w bloku bocznym brakuje jednej z grafik"
    ok = all(int(a["data-dol"]) <= int(b["data-gora"]) for a, b in zip(grafiki, grafiki[1:]))
    return ok, "grafiki w bloku bocznym nie są ułożone jedna pod drugą"


kryterium(
    "R.2.6",
    "W bloku bocznym 3 grafiki ma.jpg, tu.jpg, ra.jpg z alt='Matura', jedna pod drugą",
    wszystkie(
        html_atrybut(b_aside, "img[src='ma.jpg']", "alt", "Matura", tolerancyjnie=True),
        html_atrybut(b_aside, "img[src='tu.jpg']", "alt", "Matura", tolerancyjnie=True),
        html_atrybut(b_aside, "img[src='ra.jpg']", "alt", "Matura", tolerancyjnie=True),
        _grafiki_jedna_pod_druga(),
    ),
)


def _sprawdz_klasy_sekcji2():
    karty = [b_karta1, b_karta2, b_karta3, b_karta4]
    if any(k.tag is None for k in karty):
        return False, "w drugiej sekcji brakuje jednego z 4 bloków z zawartością"
    klasy = [set(k.tag.get("class") or []) for k in karty]
    wspolne = set.intersection(*klasy)
    if not wspolne:
        return False, "4 bloki w drugiej sekcji nie mają przypisanej wspólnej klasy"
    return True, ""


kryterium(
    "R.2.7",
    "W drugim bloku sekcji 4 bloki z tą samą klasą",
    _sprawdz_klasy_sekcji2(),
)
kryterium(
    "R.2.8",
    "Na stronie głównej <h3> 'Wybierz ucznia z listy:'",
    html_tekst(strona, "h3", "Wybierz ucznia z listy:"),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    ktorykolwiek(
        html_arkusz_css(strona, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(strona_wynik, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)


def _sprawdz_linki_uczniow(sprawdz_parametry=False):
    if b_sekcja1.tag is None:
        return False, "brak pierwszej sekcji"
    linki = [a for a in b_sekcja1.tag.find_all("a") if (a.get("href") or "").startswith("wynik.php")]
    if not linki:
        return False, "brak odnośników prowadzących do wynik.php"
    for a in linki:
        tekst = a.get_text(" ", strip=True)
        href = a.get("href") or ""
        if not sprawdz_parametry:
            if re.search(r"\d+", tekst) and len(tekst.split()) >= 2:
                return True, ""
        else:
            parsed = urllib.parse.urlparse(href)
            qs = urllib.parse.parse_qs(parsed.query)
            if len(qs) >= 3:
                wartosci = [normalizuj_tekst(v[0]) for v in qs.values() if v]
                t_norm = normalizuj_tekst(tekst)
                if all(w in t_norm for w in wartosci[:3]):
                    return True, ""
    if sprawdz_parametry:
        return False, "odnośniki do wynik.php nie przekazują 3 parametrów (id, imię, nazwisko) zgodnych z treścią"
    return False, "odnośnik do wynik.php nie zawiera id, imienia i nazwiska"


kryterium("R.3.3", "Odnośnik z id, imieniem i nazwiskiem prowadzący do wynik.php", _sprawdz_linki_uczniow(False))
kryterium("R.3.4", "Parametry GET (id, imię, nazwisko) w adresie odnośnika zgodne z jego treścią", _sprawdz_linki_uczniow(True))
kryterium(
    "R.3.5",
    "Bloki w sekcji drugiej ułożone obok siebie w poziomie (float / flex / inline-block / grid)",
    ktorykolwiek(
        css_dla("styl.css", b_karta1, "float", ("left", "right")),
        css_dla("styl.css", b_karta1, "display", "inline-block"),
        css_dla("styl.css", b_sekcja2, "display", ("flex", "grid")),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "body: font-family cursive, sans-serif; background-color #4682B4",
    wszystkie(
        css("styl.css", "body", "font-family", "cursive, sans-serif"),
        css("styl.css", "body", "background-color", "#4682B4"),
    ),
)
kryterium(
    "R.4.2",
    "Tło #0F0F64 dla header i footer",
    wszystkie(
        css_dla("styl.css", b_header, "background-color", "#0F0F64"),
        css_dla("styl.css", b_footer, "background-color", "#0F0F64"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki biały dla header, footer i selektora a",
    wszystkie(
        css_dla("styl.css", b_header, "color", "white"),
        css_dla("styl.css", b_footer, "color", "white"),
        css("styl.css", "a", "color", "white"),
    ),
)
kryterium(
    "R.4.4",
    "aside: 20% x 500px; obie sekcje: 80% x 250px; selektor img: width 150px",
    wszystkie(
        css_dla("styl.css", b_aside, "height", "500px"),
        css_dla("styl.css", b_sekcja1, "height", "250px"),
        css_dla("styl.css", b_sekcja2, "height", "250px"),
        css_dla("styl.css", b_aside, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_sekcja1, "width", "80%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_sekcja2, "width", "80%", akceptuj_flex_grid=True),
        css("styl.css", "img", "width", "150px"),
    ),
)
kryterium(
    "R.4.5",
    "text-align center dla header, footer i selektora h4",
    wszystkie(
        css_dla("styl.css", b_header, "text-align", "center"),
        css_dla("styl.css", b_footer, "text-align", "center"),
        css("styl.css", "h4", "text-align", "center"),
    ),
)
kryterium(
    "R.4.6",
    "padding: header i footer 3px, selektor img 2px",
    wszystkie(
        css_dla("styl.css", b_header, "padding", "3px"),
        css_dla("styl.css", b_footer, "padding", "3px"),
        css("styl.css", "img", "padding", "2px"),
    ),
)
kryterium(
    "R.4.7",
    "overflow: auto dla obu bloków sekcji",
    wszystkie(
        css_dla("styl.css", b_sekcja1, "overflow", "auto"),
        css_dla("styl.css", b_sekcja2, "overflow", "auto"),
    ),
)
kryterium("R.4.8", "a: text-decoration none", css("styl.css", "a", "text-decoration", "none"))


def _sprawdz_r49():
    cechy = [
        css_dla("styl.css", b_karta1, "background-color", "#2B6BA0", zakaz_id=True),
        css_dla("styl.css", b_karta1, "color", "white", zakaz_id=True),
        css_dla("styl.css", b_karta1, "width", "150px", zakaz_id=True),
        css_dla("styl.css", b_karta1, "height", "150px", zakaz_id=True),
        css_dla("styl.css", b_karta1, "margin", "10px", zakaz_id=True),
        css_dla("styl.css", b_karta1, "padding", "5px", zakaz_id=True),
        css_dla("styl.css", b_karta1, "border-radius", "10px", zakaz_id=True),
        css_dla("styl.css", b_karta1, "box-shadow", "3px 3px 5px black", zakaz_id=True),
    ]
    spelnione = sum(1 for ok, _ in cechy if ok)
    if spelnione >= 5:
        return True, ""
    return False, f"spełniono tylko {spelnione}/8 cech klasy bloków w sekcji 2 (wymagane min. 5)"


kryterium(
    "R.4.9",
    "Klasa bloków w sekcji 2 (min. 5 z 8 cech: #2B6BA0, white, 150x150, margin 10px, padding 5px, radius 10px, shadow)",
    _sprawdz_r49(),
)
kryterium("R.4.10", "a:hover: background-color #12538A", css("styl.css", "a:hover", "background-color", "#12538A"))

# R.5 Skrypt połączenia z bazą
kryterium(
    "R.5.1",
    "Połączenie z bazą matura, zamknięcie połączenia oraz brak błędów PHP",
    wszystkie(
        php_ok(strona),
        php_ok(strona_wynik),
        php_polaczenie("index.php", "matura", wymagaj_zamkniecia=True),
        php_polaczenie("wynik.php", "matura", wymagaj_zamkniecia=True),
    ),
)
kryterium(
    "R.5.2",
    "Wysłane przynajmniej jedno zapytanie do bazy",
    kod_php("index.php", r"mysqli_query|->\s*query\s*\("),
)
kryterium(
    "R.5.3",
    "Skrypt 1 wyświetla w 1. bloku przedmioty (biologia, matematyka, fizyka, geografia)",
    html_tekst(b_karta1, None, ["biologia", "matematyka", "fizyka", "geografia"]),
)
kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla w 2. bloku '2000 - 2006'",
    html_tekst(b_karta2, None, "2000 - 2006"),
)
kryterium(
    "R.5.5",
    "Skrypt 1 wyświetla w 3. bloku najlepszy wynik z symbolem % (99%)",
    html_tekst(b_karta3, None, re.compile(r"(?<![\d.,])99([.,]0+)? ?%")),
)
kryterium(
    "R.5.6",
    "Skrypt 1 wyświetla w 4. bloku najgorszy wynik z symbolem % (9.2857%)",
    html_tekst(b_karta4, None, re.compile(r"(?<![\d.,])9([.,](3|29|28[56]\d*))? ?%")),
)
kryterium(
    "R.5.7",
    "Skrypt 2 generuje 13 odnośników (tyle ile wierszy z zapytania 1)",
    html_element(b_sekcja1, "a[href^='wynik.php']", dokladnie=13),
)
kryterium("R.5.8", "Skrypt 3 w wynik.php używa $_GET", kod_php("wynik.php", r"\$_GET"))


def _wyniki_ucznia(podstrona, id_ucznia):
    """Sprawdza, czy podstrona pokazuje wszystkie wyniki ucznia z bazy i żadnych innych."""
    sekcja = blok(podstrona, selektor="section", indeks=0)
    if sekcja.tag is None:
        return False, "wynik.php: brak pierwszego bloku sekcji"
    tekst = normalizuj_tekst(sekcja.tag.get_text(" ", strip=True))
    rekordy = sql_wiersze(
        "SELECT rok, sesja, przedmiot, punkty FROM arkusz JOIN wynik ON arkusz.symbol = wynik.symbol "
        f"WHERE maturzysta_id = {id_ucznia}"
    )
    for rok, sesja, przedmiot, punkty in rekordy:
        if not re.search(rf"\b{rok}\W+{sesja}\W+{normalizuj_tekst(przedmiot)}\D{{0,20}}\b{punkty}\b", tekst):
            return False, f"wynik.php: dla ucznia o id {id_ucznia} brak wyniku {rok} {sesja} {przedmiot}: {punkty}"
    imie_nazwisko = [w for w in _parametry_ucznia(id_ucznia).values() if w != str(id_ucznia)]
    return wszystkie(
        html_tekst(sekcja, "h2", imie_nazwisko),
        html_wartosci(sekcja, "h3", [f"{rok} {sesja}" for rok, sesja, _, _ in rekordy], kolejnosc=False),
        html_wartosci(sekcja, "p", [f"{przedmiot}: {punkty}" for _, _, przedmiot, punkty in rekordy], kolejnosc=False),
    )


kryterium(
    "R.5.9",
    "Skrypt 3 wyświetla imię i nazwisko (h2) oraz wszystkie wyniki maturzysty: '<rok> <sesja>' (h3), '<przedmiot>: <punkty>' (p)",
    wszystkie(_wyniki_ucznia(strona_wynik, 31), _wyniki_ucznia(strona_wynik2, 29)),
)
recznie("R.5.10", "Zastosowana zmienna oraz nazwy wszystkich zmiennych znaczące (PL lub EN)")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
