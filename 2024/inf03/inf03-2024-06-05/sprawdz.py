import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-06-05", baza="kupauto", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy kupauto udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: 9 nazw marek samochodów z tabeli marki",
    wszystkie(
        zapytanie(
            1,
            wierszy=9,
            kolumn=1,
            wszystkie_wiersze=[
                ("Audi",), ("BMW",), ("Volkswagen",), ("Opel",), ("Ford",),
                ("Mercedes",), ("Toyota",), ("Fiat",), ("Jeep",),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(1, "SELECT nazwa FROM marki", przed="INSERT INTO marki (nazwa) VALUES ('Skoda')"),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: model, rocznik, przebieg, paliwo, cena, zdjecie dla id=10 (Toyota Yaris)",
    wszystkie(
        zapytanie(
            2,
            wierszy=1,
            kolumn=6,
            nazwy_kolumn=["model", "rocznik", "przebieg", "paliwo", "cena", "zdjecie"],
            wszystkie_wiersze=[("Yaris", 2022, 0, "Benzyna", 94000, "ToyotaYaris.jpg")],
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT model, rocznik, przebieg, paliwo, cena, zdjecie FROM samochody WHERE id = 10",
            przed="UPDATE samochody SET model = 'Aygo', rocznik = 2021, przebieg = 15, paliwo = 'Diesel', cena = 50000 WHERE id = 10; "
            "UPDATE samochody SET rocznik = 2022, przebieg = 0, cena = 94000 WHERE id = 14",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: 4 wyróżnione samochody (nazwa, model, rocznik, cena, zdjecie)",
    wszystkie(
        zapytanie(
            3,
            wierszy=4,
            kolumn=5,
            nazwy_kolumn=["nazwa", "model", "rocznik", "cena", "zdjecie"],
            wszystkie_wiersze=[
                ("Audi", "A8 TDI QUattro", 2004, 18900, "AudiA8.jpg"),
                ("Audi", "A8", 2016, 18900, "AudiA8.jpg"),
                ("Opel", "Astra", 2010, 11500, "OpelAstra.jpg"),
                ("Opel", "Corsa", 2015, 20000, "OpelCorsa.jpg"),
            ],
            kolejnosc=False,
        ),
        # po zmianie danych nadal są dokładnie 4 wyróżnione samochody (LIMIT 4 nic nie zmienia)
        zapytanie_jak_wzor(
            3,
            "SELECT nazwa, model, rocznik, cena, zdjecie FROM samochody JOIN marki ON marki_id = marki.id WHERE wyrozniony = 1",
            przed="UPDATE samochody SET wyrozniony = 1 - wyrozniony WHERE id IN (2, 6, 10, 12)",
            kolejnosc=False,
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: model, cena, zdjecie dla samochodów marki Audi (4 wiersze)",
    wszystkie(
        zapytanie(
            4,
            wierszy=4,
            kolumn=3,
            nazwy_kolumn=["model", "cena", "zdjecie"],
            wszystkie_wiersze=[
                ("A3", 85500, "AudiA3.jpg"),
                ("A8 TDI QUattro", 18900, "AudiA8.jpg"),
                ("A3", 40500, "AudiA3.jpg"),
                ("A8", 18900, "AudiA8.jpg"),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            4,
            "SELECT model, cena, zdjecie FROM samochody JOIN marki ON marki_id = marki.id WHERE nazwa = 'Audi'",
            przed="UPDATE marki SET nazwa = 'Audi 2' WHERE id = 1; UPDATE marki SET nazwa = 'Audi' WHERE id = 7",
        ),
    ),
)

# Zmiana danych: inna oferta dnia, inne 4 wyróżnione samochody i inna nazwa marki
INNE_DANE = (
    "UPDATE samochody SET rocznik = 2021, przebieg = 15, cena = 93000 WHERE id = 10; "
    "UPDATE samochody SET wyrozniony = 1 - wyrozniony WHERE id IN (2, 6, 10, 12); UPDATE marki SET nazwa = 'Skoda' WHERE id = 9"
)
DAWNE_DANE = (
    "UPDATE samochody SET rocznik = 2022, przebieg = 0, cena = 94000 WHERE id = 10; "
    "UPDATE samochody SET wyrozniony = 1 - wyrozniony WHERE id IN (2, 6, 10, 12); UPDATE marki SET nazwa = 'Jeep' WHERE id = 9"
)
WYROZNIONE_SQL = "SELECT nazwa, model, rocznik, cena, zdjecie FROM samochody JOIN marki ON marki_id = marki.id WHERE wyrozniony = 1 AND samochody.id < 10"


def _wybierz_marke(marka):
    """Wybiera markę z listy rozwijalnej (wysyłana jest wartość opcji z tą nazwą) i zatwierdza formularz."""
    for opcja in strona_get.soup.select("form select option"):
        if normalizuj_tekst(opcja.get_text()) == normalizuj_tekst(marka):
            return wyslij_formularz("KupAuto.php", opcja.get("value", opcja.get_text(strip=True)))
    return wyslij_formularz("KupAuto.php", marka)


# Pobranie strony (GET i POST dla kilku marek)
strona_get = pobierz_php("KupAuto.php")
strony_marek = {marka: _wybierz_marke(marka) for marka in ("Opel", "Toyota", "Audi")}
strona_opel = strony_marek["Opel"]
WYROZNIONE = sql_wiersze(WYROZNIONE_SQL)
wykonaj_sql(INNE_DANE)
strona_get2 = pobierz_php("KupAuto.php")
WYROZNIONE2 = sql_wiersze(WYROZNIONE_SQL)
wykonaj_sql(DAWNE_DANE)

MARKI = ["Audi", "BMW", "Volkswagen", "Opel", "Ford", "Mercedes", "Toyota", "Fiat"]

# Bloki strony
b_baner = blok(strona_get, selektor="header")
b_stopka = blok(strona_get, selektor="footer")
b_gl1 = blok(strona_get, zawiera_tekst="Oferta Dnia")
b_karta_wyr = blok(strona_get, zawiera_tekst="A8 TDI QUattro")
b_gl2 = blok(strona_get, selektor="main, section, article, div", zawiera_tekst="Oferty Wyróżnione")
b_gl3 = blok(strona_get, selektor="main, section, article, div", zawiera_tekst="Wybierz markę")
b_gl3_opel = blok(strona_opel, selektor="main, section, article, div", zawiera_tekst="Wybierz markę")
b_karta_opel = blok(strona_opel, zawiera_tekst="Opel Vectra")

# Jeśli b_gl2/b_gl3 złapało zewnętrzny kontener, zejdź do właściwej sekcji z h2
SEL_GLOWNE = "main, section, article, div"
if b_gl2.tag is not None and b_gl3.tag is not None and b_gl2.tag is b_gl3.tag:
    SEL_GLOWNE = "section, article, div"
    b_gl2 = blok(strona_get, selektor=SEL_GLOWNE, zawiera_tekst="Oferty Wyróżnione")
    b_gl3 = blok(strona_get, selektor=SEL_GLOWNE, zawiera_tekst="Wybierz markę")
    b_gl3_opel = blok(strona_opel, selektor=SEL_GLOWNE, zawiera_tekst="Wybierz markę")
b_gl1_2 = blok(strona_get2, zawiera_tekst="Oferta Dnia")
b_gl2_2 = blok(strona_get2, selektor=SEL_GLOWNE, zawiera_tekst="Oferty Wyróżnione")
b_gl3_2 = blok(strona_get2, selektor=SEL_GLOWNE, zawiera_tekst="Wybierz markę")
SEMANTYCZNE = ["main", "section", "article", "aside", "nav"]


def _blok_semantyczny(b):
    """Czy blok jest semantycznym znacznikiem HTML5 albo blokiem div zagnieżdżonym w takim znaczniku?"""
    ok = b.tag is not None and (b.tag.name in SEMANTYCZNE or b.tag.find_parent(SEMANTYCZNE) is not None)
    return ok, f"blok nie jest semantycznym znacznikiem sekcji: {b.opis}"


def _osobne_bloki(b, ile):
    """Czy w bloku głównym jest `ile` ofert (obrazów), a każda ma własny blok?"""
    obrazy = b.tag.select("img") if b.tag is not None else []
    if len(obrazy) != ile:
        return False, f"w bloku głównym jest {len(obrazy)} zdjęć, oczekiwano {ile}"
    ok = all(img.find_parent(["div", "section", "article", "figure", "aside"]).select("img") == [img] for img in obrazy)
    return ok, "oferty nie są umieszczone w osobnych blokach"


def _oferty(b, samochody, rocznik=False):
    """Czy blok zawiera dokładnie oferty podanych samochodów (nazwa, model, rocznik, cena, zdjecie)?"""
    if b.tag is None:
        return False, f"brak bloku głównego: {b.opis}"
    oferty = []
    for el in b.tag.find_all(["img", "h4", "p"]):
        if el.name == "img":
            oferty.append((sprawdzarka._wartosc_atrybutu(el, "src"), normalizuj_tekst(el.get("alt")), [], []))
        elif oferty:
            oferty[-1][2 if el.name == "h4" else 3].append(normalizuj_tekst(el.get_text(" ", strip=True)))
    if len(oferty) != len(samochody):
        return False, f"w bloku głównym jest {len(oferty)} ofert, oczekiwano {len(samochody)}"

    def pasuje(oferta, samochod):
        src, alt, naglowki, akapity = oferta
        nazwa, model, rok, cena, zdjecie = samochod
        return (
            src == zdjecie and alt == normalizuj_tekst(model) and normalizuj_tekst(f"{nazwa} {model}") in naglowki
            and any(re.search(rf"cena:?\s*{cena}(?!\d)", h) for h in naglowki)
            and (not rocznik or any(re.search(rf"(?<!\d){rok}(?!\d)", p) for p in akapity))
        )

    for samochod in samochody:
        i = next((i for i, oferta in enumerate(oferty) if pasuje(oferta, samochod)), None)
        if i is None:
            return False, "brak poprawnej oferty: " + ", ".join(str(x) for x in samochod)
        oferty.pop(i)
    return True, ""


def _samochody_marki(marka):
    return sql_wiersze(f"SELECT nazwa, model, rocznik, cena, zdjecie FROM samochody JOIN marki ON marki_id = marki.id WHERE nazwa = '{marka}'")


def _oferta_dnia(b, rocznik, przebieg, cena):
    """Czy pierwszy blok główny zawiera dane samochodu o id 10?"""
    return wszystkie(
        html_znacznik(b, "img", {"src": "ToyotaYaris.jpg", "alt": "oferta dnia"}),
        html_tekst(b, "h4", re.compile(r"Toyota\s+Yaris$", re.I)),
        html_tekst(b, "h4", re.compile(rf"Cena:?\s*{cena}(?!\d)", re.I)),
        html_tekst(b, "p", re.compile(rf"(?<!\d){rocznik}(?!\d)\D+(?<!\d){przebieg}(?!\d)\D+Benzyna", re.I)),
    )

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "ToyotaYaris.jpg przeskalowano do szerokości 500 px i wysokości 332 px (± 5 px)",
    wszystkie(
        obraz("ToyotaYaris.jpg", szerokosc=500, format="JPG"),
        obraz("ToyotaYaris.jpg", wysokosc=332, tolerancja=5),
    ),
)
kryterium(
    "R.2.2",
    "KupAuto.php: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(plik_istnieje("KupAuto.php"), html5(strona_get)),
)
kryterium("R.2.3", "Tytuł strony 'Komis aut'", html_tytul(strona_get, "Komis aut"))
kryterium(
    "R.2.4",
    "Podział strony na bloki (baner, trzy główne, stopka) ze znacznikami semantycznymi HTML5",
    wszystkie(
        html_semantyczne(strona_get, ["header", "footer"]),
        *(_blok_semantyczny(b) for b in (b_gl1, b_gl2, b_gl3)),
        html_element(b_gl1, "img"),
        html_element(b_gl2, "h2"),
        html_element(b_gl3, "form"),
    ),
)
kryterium(
    "R.2.5",
    "Nagłówki h1/h2 oraz w stopce dwa paragrafy (z numerem zdającego i odnośnikiem)",
    wszystkie(
        html_tekst(b_baner, "h1", "KupAuto! Internetowy Komis Samochodowy"),
        html_tekst(b_gl2, "h2", "Oferty Wyróżnione"),
        html_tekst(b_gl3, "h2", "Wybierz markę"),
        html_element(b_stopka, "p", min_ile=2),
        html_podpis(b_stopka, "p", "Stronę wykonał:"),
        html_element(b_stopka, "p a", min_ile=1),
    ),
)
kryterium(
    "R.2.6",
    "Fraza 'KupAuto!' zapisana w znaczniku <em>",
    html_tekst(b_baner, "em", "KupAuto!"),
)
kryterium(
    "R.2.7",
    "W 1. i 2. bloku głównym nazwa/model i cena w h4 oraz pozostałe dane w p",
    wszystkie(
        html_element(b_gl1, "h4", min_ile=2),
        html_tekst(b_gl1, "h4", re.compile(r"Cena:?\s*\d", re.I)),
        html_tekst(b_gl1, "p", re.compile(r"Rocznik:?\s*\d{4}", re.I)),
        html_element(b_gl2, "h4", min_ile=2),
        html_tekst(b_gl2, "h4", re.compile(r"Cena:?\s*\d", re.I)),
        html_tekst(b_gl2, "p", re.compile(r"Rocznik:?\s*\d{4}", re.I)),
    ),
)
kryterium(
    "R.2.8",
    "W 1. i 2. bloku głównym co najmniej jedno zdjęcie z tekstem alternatywnym",
    wszystkie(
        html_znacznik(b_gl1, "img", {"src": None, "alt": None}),
        html_znacznik(b_gl2, "img", {"src": None, "alt": None}),
    ),
)
kryterium(
    "R.2.9",
    "W 3. bloku głównym formularz z listą rozwijalną <select> i przyciskiem 'Wyszukaj'",
    wszystkie(
        html_element(b_gl3, "form select", min_ile=1),
        html_przycisk_submit(b_gl3, tekst="Wyszukaj"),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "W 2. lub 3. bloku głównym oferty umieszczone w osobnych blokach obok siebie",
    wszystkie(
        _osobne_bloki(b_gl2, 4),
        ktorykolwiek(
            css_dla("styl.css", b_karta_wyr, "float", ("left", "right")),
            css_dla("styl.css", b_karta_wyr, "display", "inline-block"),
            css_dla("styl.css", b_gl2, "display", ("flex", "grid")),
            css_dla("styl.css", rodzic(b_karta_wyr), "display", ("flex", "grid")),
        ),
    ),
)
kryterium(
    "R.3.3",
    "W 1. bloku głównym obraz wyświetla się po lewej stronie tekstu (float: left lub flex)",
    ktorykolwiek(
        css_dla("styl.css", b_gl1, "float", "left", selektor_html="img"),
        css_dla("styl.css", b_gl1, "display", ("flex", "grid")),
    ),
)
kryterium(
    "R.3.4",
    "Odnośnik 'Znajdź nas także' prowadzi do 'http://firmy.pl/komis'",
    html_link_zewnetrzny(strona_get, "http://firmy.pl/komis", tekst="Znajdź nas także"),
)
kryterium(
    "R.3.5",
    "Formularz wysyła dane metodą POST do skryptu",
    html_formularz(strona_get, metoda="post", ten_sam_plik=True),
)
kryterium(
    "R.3.6",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(strona_get, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Roboto, Serif (w tej kolejności)", css("styl.css", "*", "font-family", "Roboto, Serif"))
kryterium(
    "R.4.2",
    "Tło Crimson (baner, stopka) i MistyRose (1. blok główny)",
    wszystkie(
        css_dla("styl.css", b_baner, "background-color", "Crimson"),
        css_dla("styl.css", b_stopka, "background-color", "Crimson"),
        css_dla("styl.css", b_gl1, "background-color", "MistyRose"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki biały (baner, stopka, odnośnik) oraz Crimson dla selektora h4",
    wszystkie(
        css_dla("styl.css", b_baner, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white", selektor_html="a"),
        css("styl.css", "h4", "color", "Crimson"),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość 1. bloku głównego 300px oraz 100% jedynie dla obrazu z 1. bloku głównego",
    wszystkie(
        css_dla("styl.css", b_gl1, "height", "300px"),
        css_dla("styl.css", b_gl1, "height", "100%", selektor_html="img"),
        *(
            nie_(css_dla("styl.css", b, "height", "100%", selektor_html="img"), "height: 100% dotyczy też obrazów poza 1. blokiem głównym")
            for b in (b_gl2, b_gl3_opel)
        ),
    ),
)
kryterium(
    "R.4.5",
    "Baner: letter-spacing 5px, word-spacing 30px; h4: font-size 180%",
    wszystkie(
        css_dla("styl.css", b_baner, "letter-spacing", "5px"),
        css_dla("styl.css", b_baner, "word-spacing", "30px"),
        css("styl.css", "h4", "font-size", "180%"),
    ),
)
kryterium(
    "R.4.6",
    "text-align center dla banera i nagłówka h4",
    wszystkie(
        css_dla("styl.css", b_baner, "text-align", "center"),
        css("styl.css", "h4", "text-align", "center"),
    ),
)
kryterium(
    "R.4.7",
    "padding 10px (baner, 1. blok główny) oraz margin 10px 50px (1. blok główny)",
    wszystkie(
        css_dla("styl.css", b_baner, "padding", "10px"),
        css_dla("styl.css", b_gl1, "padding", "10px"),
        css_dla("styl.css", b_gl1, "margin-top", "10px"),
        css_dla("styl.css", b_gl1, "margin-bottom", "10px"),
        css_dla("styl.css", b_gl1, "margin-left", "50px"),
        css_dla("styl.css", b_gl1, "margin-right", "50px"),
    ),
)
kryterium(
    "R.4.8",
    "Bloki z ofertami (klasa, bez #id): tło Snow, 450px, 21%, margin 1%, center, border 1px solid Crimson",
    wszystkie(
        *(
            css_dla("styl.css", karta, wlasciwosc, wartosc, zakaz_id=True)
            for karta in (b_karta_wyr, b_karta_opel)
            for wlasciwosc, wartosc in (
                ("background-color", "Snow"),
                ("height", "450px"),
                ("width", "21%"),
                ("margin", "1%"),
                ("text-align", "center"),
                ("border", "1px solid Crimson"),
            )
        ),
    ),
)
kryterium(
    "R.4.9",
    "Obramowanie 1. bloku głównego: 1px solid Crimson",
    css_dla("styl.css", b_gl1, "border", "1px solid Crimson"),
)
kryterium("R.4.10", "Selektor img: max-width 100%", css("styl.css", "img", "max-width", "100%"))

# R.5 Skrypt połączenia z bazą
kryterium(
    "R.5.1",
    "Skrypt PHP bez błędów wykonania, połączenie z bazą kupauto",
    wszystkie(php_ok(strona_get), php_ok(strona_opel), php_polaczenie("KupAuto.php", "kupauto")),
)
kryterium("R.5.2", "Zamknięcie połączenia z bazą", php_zamkniecie("KupAuto.php"))
kryterium(
    "R.5.3",
    "Skrypt 1 (zap. 2) lub skrypt 2 (zap. 3) lub skrypt 3 (zap. 1)",
    ktorykolwiek(
        kod_php("KupAuto.php", r"FROM\s+`?samochody`?.+id\s*(?:=|LIKE)\s*['\"]?10"),
        kod_php("KupAuto.php", r"wyrozniony\s*(?:=|LIKE)\s*['\"]?1.+LIMIT\s+4"),
        kod_php("KupAuto.php", r"SELECT\s+`?nazwa`?\s+FROM\s+`?marki`?"),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt 4 wysyła zmodyfikowane zapytanie 4 ze sprawdzaniem wybranej marki",
    wszystkie(
        kod_php("KupAuto.php", r"\$_POST"),
        ktorykolwiek(
            kod_php("KupAuto.php", r"FROM\s+`?samochody`?.+`?marki`?"),
            kod_php("KupAuto.php", r"FROM\s+`?marki`?.+`?samochody`?"),
        ),
        # po wybraniu różnych marek są wyświetlane zdjęcia samochodów tylko tej marki
        *(
            html_wartosci(
                blok(strona, selektor=SEL_GLOWNE, zawiera_tekst="Wybierz markę"),
                "img", [zdjecie for *_, zdjecie in _samochody_marki(marka)], atrybut="src", kolejnosc=False,
            )
            for marka, strona in strony_marek.items()
        ),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 1 wyświetla w 1. bloku głównym: ToyotaYaris.jpg, Yaris, 2022, 0, Benzyna, 94000",
    # drugi raz po zmianie danych w bazie
    wszystkie(_oferta_dnia(b_gl1, 2022, 0, 94000), _oferta_dnia(b_gl1_2, 2021, 15, 93000)),
)
kryterium(
    "R.5.6",
    "Skrypt 2 wyświetla w 2. bloku głównym 4 wyróżnione oferty (zdjęcie, marka, model, rocznik, cena)",
    # drugi raz po zmianie wyróżnionych samochodów w bazie
    wszystkie(_oferty(b_gl2, WYROZNIONE, rocznik=True), _oferty(b_gl2_2, WYROZNIONE2, rocznik=True)),
)
kryterium(
    "R.5.7",
    "Skrypt 3 wypełnia <select> 9 nazwami marek jako <option>",
    wszystkie(
        # dopuszczalna jest dodatkowa, pusta opcja na początku listy
        html_element(b_gl3, "select option", min_ile=9, max_ile=10),
        html_wartosci(b_gl3, "select option", [*MARKI, "Jeep"], tylko_te=False, kolejnosc=False),
        # po zmianie nazwy marki w bazie
        html_wartosci(b_gl3_2, "select option", [*MARKI, "Skoda"], tylko_te=False, kolejnosc=False),
    ),
)
kryterium(
    "R.5.8",
    "Skrypt 4 wykonuje się tylko po wybraniu opcji (brak ofert w 3. bloku przy GET)",
    wszystkie(
        html_element(b_gl3, "img", dokladnie=0),
        html_element(b_gl3_opel, "img", min_ile=1),
    ),
)
kryterium(
    "R.5.9",
    "Skrypt 4 wyświetla w 3. bloku głównym oferty wybranej marki: Opel (5 samochodów), Toyota (8), Audi (4)",
    wszystkie(*(
        _oferty(blok(strona, selektor=SEL_GLOWNE, zawiera_tekst="Wybierz markę"), _samochody_marki(marka))
        for marka, strona in strony_marek.items()
    )),
)
recznie("R.5.10", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
