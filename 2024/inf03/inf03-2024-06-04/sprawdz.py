import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-06-04", baza="galeria")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy galeria udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: tytul i plik dla polubienia >= 100 ('Slava Ukraini!', 'kiev.jpg')",
    zapytanie(
        1,
        wierszy=1,
        kolumn=2,
        nazwy_kolumn=["tytul", "plik"],
        wszystkie_wiersze=[("Slava Ukraini!", "kiev.jpg")],
    ),
)


def _posortowane_nazwiska(wiersze):
    nazwiska = [normalizuj_tekst(w[4]) for w in wiersze]
    if nazwiska != sorted(nazwiska):
        return False, "wyniki nie są posortowane rosnąco według nazwiska"
    return True, ""


kryterium(
    "R.1.4",
    "Zapytanie 2: plik, tytul, polubienia, imie, nazwisko posortowane rosnąco wg nazwiska (12 wierszy)",
    zapytanie(
        2,
        wierszy=12,
        kolumn=5,
        nazwy_kolumn=["plik", "tytul", "polubienia", "imie", "nazwisko"],
        warunek_wierszy=_posortowane_nazwiska,
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: imie i liczba zdjęć (Ewa 1, Ewelina 2, Jadwiga 4, Jan 2, Jolanta 3)",
    zapytanie(
        3,
        wierszy=5,
        kolumn=2,
        wszystkie_wiersze=[
            ("Ewa", 1),
            ("Ewelina", 2),
            ("Jadwiga", 4),
            ("Jan", 2),
            ("Jolanta", 3),
        ],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie kolumny rozmiarPliku typu całkowitego do tabeli zdjecia",
    wszystkie(
        zapytanie(4),
        sql_tabela_istnieje("zdjecia", kolumny={"rozmiarPliku": "int"}),
    ),
)

# Bloki strony
strona = pobierz_php("galeria.php")
b_baner = blok(strona, selektor="header")
b_stopka = blok(strona, selektor="footer")
b_lewy = blok(strona, zawiera_tekst="Tematy zdjęć")
b_prawy = blok(strona, zawiera_tekst="Najbardziej lubiane")
b_karta0 = blok(strona, zawiera_tekst="Pobierz")
b_srodkowy = rodzic(b_karta0, "blok środkowy") if b_karta0.tag is not None else blok(strona, zawiera_selektor="a[download]")


def _karty_w_srodkowym():
    if b_srodkowy.tag is None:
        return []
    return [
        el for el in b_srodkowy.tag.find_all(["div", "section", "article", "figure"], recursive=False)
        if el.find("img")
    ]


karty = _karty_w_srodkowym()

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "woodpecker.jpg przeskalowano do dokładnych wymiarów 520x346 px",
    obraz("woodpecker.jpg", 520, 346, format="JPG"),
)
kryterium(
    "R.2.2",
    "galeria.php: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(plik_istnieje("galeria.php"), html5(strona)),
)
kryterium("R.2.3", "Tytuł strony 'Galeria'", html_tytul(strona, "Galeria"))
kryterium(
    "R.2.4",
    "Podział strony na bloki (baner, lewy, środkowy, prawy, stopka) ze znacznikami semantycznymi HTML5",
    wszystkie(
        html_semantyczne(strona, ["header", "footer"]),
        ktorykolwiek(
            html_semantyczne(strona, ["main"]),
            html_semantyczne(strona, ["section"]),
            html_semantyczne(strona, ["aside"]),
            html_semantyczne(strona, ["article"]),
        ),
        html_element(b_lewy, "ol"),
        html_element(b_srodkowy, "img"),
        html_element(b_prawy, "strong"),
    ),
)
kryterium(
    "R.2.5",
    "Nagłówki h1 ('Zdjęcia'), h2 ('Tematy zdjęć', 'Najbardziej lubiane'), h5 w stopce",
    wszystkie(
        html_tekst(b_baner, "h1", "Zdjęcia"),
        html_tekst(b_lewy, "h2", "Tematy zdjęć"),
        html_tekst(b_prawy, "h2", "Najbardziej lubiane"),
        html_tekst(b_stopka, "h5", "Stronę wykonał:"),
    ),
)
kryterium(
    "R.2.6",
    "W bloku lewym jedna lista numerowana <ol> z pięcioma elementami <li>",
    wszystkie(
        html_element(b_lewy, "ol", dokladnie=1),
        html_element(b_lewy, "ol > li", dokladnie=5),
    ),
)
kryterium(
    "R.2.7",
    "W bloku środkowym przynajmniej jeden obraz z tekstem alternatywnym 'zdjęcie'",
    html_atrybut(b_srodkowy, "img", "alt", "zdjęcie", tolerancyjnie=True),
)
kryterium(
    "R.2.8",
    "W bloku prawym obraz z tekstem alternatywnym",
    wszystkie(
        html_element(b_prawy, "img", min_ile=1),
        html_atrybut(b_prawy, "img", "alt"),
    ),
)
kryterium(
    "R.2.9",
    "W bloku prawym 'Zobacz wszystkie nasze zdjęcia' w znaczniku <strong>",
    html_tekst(b_prawy, "strong", "Zobacz wszystkie nasze zdjęcia"),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "Co najmniej jeden odnośnik 'Pobierz' z atrybutem download wskazujący na plik graficzny",
    wszystkie(
        html_tekst(strona, "a[download]", "Pobierz"),
        html_atrybut(strona, "a[download]", "href", ".jpg", zawiera=True),
    ),
)
kryterium(
    "R.3.3",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(strona, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Helvetica", css("styl.css", "*", "font-family", "Helvetica"))
kryterium(
    "R.4.2",
    "Tło Sienna i kolor white (baner, stopka), tło NavajoWhite (lewy, prawy), tło Sienna dla a",
    wszystkie(
        css_dla("styl.css", b_baner, "background-color", "Sienna"),
        css_dla("styl.css", b_stopka, "background-color", "Sienna"),
        css_dla("styl.css", b_baner, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white"),
        css_dla("styl.css", b_lewy, "background-color", "NavajoWhite"),
        css_dla("styl.css", b_prawy, "background-color", "NavajoWhite"),
        css_dla("styl.css", b_karta0, "background-color", "Sienna", selektor_html="a"),
    ),
)
kryterium(
    "R.4.3",
    "Wysokość: lewy, środkowy i prawy 700px",
    wszystkie(
        css_dla("styl.css", b_lewy, "height", "700px"),
        css_dla("styl.css", b_srodkowy, "height", "700px"),
        css_dla("styl.css", b_prawy, "height", "700px"),
    ),
)
kryterium(
    "R.4.4",
    "Szerokość: lewy i prawy 15%, środkowy 70%, selektor img 100%",
    wszystkie(
        css_dla("styl.css", b_lewy, "width", "15%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "width", "15%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_srodkowy, "width", "70%", akceptuj_flex_grid=True),
        css("styl.css", "img", "width", "100%"),
    ),
)
kryterium(
    "R.4.5",
    "text-align center dla banera i stopki, overflow scroll dla bloku środkowego",
    wszystkie(
        css_dla("styl.css", b_baner, "text-align", "center"),
        css_dla("styl.css", b_stopka, "text-align", "center"),
        css_dla("styl.css", b_srodkowy, "overflow", "scroll"),
    ),
)
kryterium(
    "R.4.6",
    "padding 10px dla banera i stopki, 15px dla odnośnika",
    wszystkie(
        css_dla("styl.css", b_baner, "padding", "10px"),
        css_dla("styl.css", b_stopka, "padding", "10px"),
        css_dla("styl.css", b_karta0, "padding", "15px", selektor_html="a"),
    ),
)
kryterium(
    "R.4.7",
    "Blok ze skryptu 1 (bez #id): obok siebie (float/inline-block/flex), width 46%, margin 2%",
    wszystkie(
        ktorykolwiek(
            css_dla("styl.css", b_karta0, "float", ("left", "right"), zakaz_id=True),
            css_dla("styl.css", b_karta0, "display", "inline-block", zakaz_id=True),
            css_dla("styl.css", b_srodkowy, "display", ("flex", "grid")),
        ),
        css_dla("styl.css", b_karta0, "width", "46%", zakaz_id=True),
        css_dla("styl.css", b_karta0, "margin", "2%", zakaz_id=True),
    ),
)


def _sprawdz_r48():
    sprawdzenia = [
        ("relative bloku", css_dla("styl.css", b_karta0, "position", "relative")),
        (
            "absolute h3/p/a",
            wszystkie(
                css_dla("styl.css", b_karta0, "position", "absolute", selektor_html="h3"),
                css_dla("styl.css", b_karta0, "position", "absolute", selektor_html="p"),
                css_dla("styl.css", b_karta0, "position", "absolute", selektor_html="a"),
            ),
        ),
        ("h3 top 5%", css_dla("styl.css", b_karta0, "top", "5%", selektor_html="h3")),
        ("p top 30%", css_dla("styl.css", b_karta0, "top", "30%", selektor_html="p")),
        ("a top 70%", css_dla("styl.css", b_karta0, "top", "70%", selektor_html="a")),
        ("a left 70%", css_dla("styl.css", b_karta0, "left", "70%", selektor_html="a")),
    ]
    zaliczone = sum(1 for _, w in sprawdzenia if w[0])
    if zaliczone >= 4:
        return True, ""
    braki = [nazwa for nazwa, w in sprawdzenia if not w[0]]
    return False, f"spełniono {zaliczone}/6 (wymagane min. 4); braki: {', '.join(braki)}"


kryterium(
    "R.4.8",
    "Pozycjonowanie: relative (blok), absolute (h3/p/a), top 5%/30%/70%, left 70% (min. 4 z 6)",
    _sprawdz_r48(),
)
kryterium(
    "R.4.9",
    "Pełna przezroczystość (opacity: 0) dla h3, p i a",
    wszystkie(
        css_dla("styl.css", b_karta0, "opacity", "0", selektor_html="h3"),
        css_dla("styl.css", b_karta0, "opacity", "0", selektor_html="p"),
        css_dla("styl.css", b_karta0, "opacity", "0", selektor_html="a"),
    ),
)


def _css_hover_w_bloku(plik_css, blok_ref, selektor_dziecka, wlasciwosc, wartosc):
    """Sprawdza regułę :hover działającą na dziecko po najechaniu na blok (np. '.karta:hover img')."""
    if blok_ref.tag is None:
        return False, "brak bloku ze skryptu 1"
    reguly, _, blad = sprawdzarka._parsuj_css(plik_css)
    if blad:
        return False, blad
    soup = blok_ref.strona.soup
    dzieci = blok_ref.tag.select(selektor_dziecka)
    if not dzieci:
        return False, f"brak elementu {selektor_dziecka} w bloku"

    for dziecko in dzieci:
        dekl_hover = {}
        for sel, dekl in reguly.items():
            if ":hover" not in sel.lower():
                continue
            sel_bez = re.sub(r":hover\b", "", sel, flags=re.I)
            try:
                if dziecko in soup.select(sel_bez):
                    dekl_hover.update(dekl)
            except Exception:
                continue
        if sprawdzarka._sprawdz_dekl(dekl_hover, wlasciwosc, wartosc):
            return True, ""
    return False, f"w {plik_css} brak :hover dla {selektor_dziecka} z {wlasciwosc}: {wartosc}"


def _img_transition_05s_ease():
    if b_karta0.tag is None:
        return False, "brak bloku ze skryptu 1"
    reguly, _, blad = sprawdzarka._parsuj_css("styl.css")
    if blad:
        return False, blad
    soup = b_karta0.strona.soup
    imgs = b_karta0.tag.select("img")
    if not imgs:
        return False, "brak img w bloku"
    img = imgs[0]
    for sel, dekl in reguly.items():
        tr = dekl.get("transition", "")
        if not tr:
            continue
        sel_bez = re.sub(r":hover\b", "", sel, flags=re.I)
        try:
            if img in soup.select(sel_bez):
                if re.search(r"(?:0?\.5s|500ms)", tr, re.I) and re.search(r"\bease\b", tr, re.I):
                    return True, ""
        except Exception:
            continue
    return False, "w styl.css brak transition: 0.5s ease dla zdjęcia"


kryterium(
    "R.4.10",
    "Hover na bloku ze skryptu 1: img opacity 0.3 + transition 0.5s ease, h3/p/a opacity 1",
    wszystkie(
        _css_hover_w_bloku("styl.css", b_karta0, "img", "opacity", ("0.3", ".3")),
        _css_hover_w_bloku("styl.css", b_karta0, "h3", "opacity", ("1", "1.0")),
        _css_hover_w_bloku("styl.css", b_karta0, "p", "opacity", ("1", "1.0")),
        _css_hover_w_bloku("styl.css", b_karta0, "a", "opacity", ("1", "1.0")),
        _img_transition_05s_ease(),
    ),
)

# R.5 Skrypt połączenia z bazą
kryterium(
    "R.5.1",
    "Skrypt PHP bez błędów wykonania, połączenie z bazą galeria",
    wszystkie(php_ok(strona), php_polaczenie("galeria.php", "galeria")),
)
kryterium("R.5.2", "Zamknięcie połączenia z bazą", php_zamkniecie("galeria.php"))
kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 2 lub skrypt 2 zapytanie 1",
    ktorykolwiek(
        kod_php("galeria.php", r"FROM\s+zdjecia.+autorzy"),
        kod_php("galeria.php", r"polubienia\s*>=\s*100"),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt 1 tworzy osobny element blokowy dla każdego z 12 wierszy z bazy",
    (len(karty) == 12, f"znaleziono {len(karty)} bloków w sekcji środkowej, oczekiwano 12"),
)
kryterium(
    "R.5.5",
    "W każdym bloku wyświetlono zdjęcie z pola <plik> z bazy",
    wszystkie(
        (len(karty) == 12, f"znaleziono {len(karty)} bloków, oczekiwano 12"),
        html_atrybut(b_srodkowy, "img", "src", "car.jpg"),
        html_atrybut(b_srodkowy, "img", "src", "kiev.jpg"),
        html_atrybut(b_srodkowy, "img", "src", "motyl.jpg"),
        html_atrybut(b_srodkowy, "img", "src", "woodpecker.jpg"),
    ),
)


def _sprawdz_zawartosc_kart():
    if len(karty) != 12:
        return False, f"oczekiwano 12 bloków, znaleziono {len(karty)}"
    for k in karty:
        img = k.find("img")
        h3 = k.find("h3")
        p = k.find("p")
        a = k.find("a")
        if not (img and h3 and p and a):
            return False, "nie wszystkie bloki zawierają img, h3, p i a"
        src = (img.get("src") or "").strip().lstrip("./")
        href = (a.get("href") or "").strip().lstrip("./")
        if not src or src != href:
            return False, f"href odnośnika ({href!r}) nie zgadza się ze źródłem obrazu ({src!r})"
        if not h3.get_text(strip=True) or not p.get_text(strip=True):
            return False, "pusty tytuł lub autor w jednym z bloków"
    return True, ""


kryterium(
    "R.5.6",
    "W każdym bloku wyświetlono tytuł, imię i nazwisko oraz odnośnik do pliku graficznego",
    wszystkie(
        _sprawdz_zawartosc_kart(),
        html_tekst(b_srodkowy, "h3", ["Motyl", "Slava Ukraini!", "Rajd Monte Carlo"]),
        html_tekst(b_srodkowy, "p", ["Jadwiga Kowalska", "Jolanta Biała"]),
    ),
)


def _sprawdz_polubienia_40():
    if len(karty) != 12:
        return False, f"oczekiwano 12 bloków, znaleziono {len(karty)}"
    z_napisem = []
    bez_napisu = []
    for k in karty:
        img = k.find("img")
        src = (img.get("src") or "").strip().lstrip("./") if img else ""
        txt = normalizuj_tekst(k.get_text(" ", strip=True))
        if "wiele osob polubilo ten obraz" in txt:
            z_napisem.append(src)
        else:
            bez_napisu.append(src)
    ocz_tak = {"kiev.jpg", "motyl.jpg", "prague.jpg", "woodpecker.jpg", "wroclaw.jpg"}
    if set(z_napisem) != ocz_tak:
        return False, f"napis 'Wiele osób polubiło ten obraz' wystąpił przy {sorted(z_napisem)}, oczekiwano {sorted(ocz_tak)}"
    return True, ""


kryterium(
    "R.5.7",
    "Dla polubień > 40 wyświetlono 'Wiele osób polubiło ten obraz' (5 zdjęć), dla pozostałych 7 brak",
    _sprawdz_polubienia_40(),
)
kryterium(
    "R.5.8",
    "Skrypt 2 wyświetla obraz z zapytania 1 (kiev.jpg) z alt pobranym z pola tytul ('Slava Ukraini!')",
    wszystkie(
        html_atrybut(b_prawy, "img", "src", "kiev.jpg"),
        html_atrybut(b_prawy, "img[src='kiev.jpg']", "alt", "Slava Ukraini!", tolerancyjnie=True),
    ),
)
recznie("R.5.9", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
