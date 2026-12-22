import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2023-06-01", baza="sklep", import_sql="sklep.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel ze sklep.sql do bazy sklep udokumentowany plikiem baza.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: pole nazwa z tabeli towary dla towarów objętych promocją",
    wszystkie(
        zapytanie(
            1,
            wierszy=4,
            kolumn=1,
            nazwy_kolumn=["nazwa"],
            wszystkie_wiersze=[
                ("Gumka do mazania",),
                ("Cienkopis",),
                ("Pisaki 60 szt.",),
                ("Markery 4 szt.",),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            1,
            "SELECT nazwa FROM towary WHERE promocja = 1",
            przed="UPDATE towary SET promocja = 0 WHERE id = 8; UPDATE towary SET promocja = 1 WHERE id IN (1, 3)",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: pole cena z tabeli towary dla towaru 'Markery 4 szt.' (22.4)",
    wszystkie(
        zapytanie(
            2,
            wierszy=1,
            kolumn=1,
            nazwy_kolumn=["cena"],
            warunek_wierszy=lambda w: abs(float(w[0][0]) - 22.4) < 0.01,
        ),
        # inna cena markerów i drugi towar o tej nazwie
        zapytanie_jak_wzor(
            2,
            "SELECT cena FROM towary WHERE nazwa = 'Markery 4 szt.'",
            przed="UPDATE towary SET cena = 23.5 WHERE id = 10; INSERT INTO towary VALUES (11, 'Markery 4 szt.', 30, 0, 3)",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: id, nazwa dostawcy i liczba_towarow (alias)",
    wszystkie(
        zapytanie(
            3,
            wierszy=3,
            kolumn=3,
            nazwy_kolumn=["id", "nazwa", "liczba_towarow"],
            wszystkie_wiersze=[
                (1, "Papiernictwo", 4),
                (2, "Art. szkolne", 4),
                (3, "Wszystko dla ucznia", 2),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            3,
            "SELECT dostawcy.id, dostawcy.nazwa, COUNT(*) FROM dostawcy JOIN towary ON idDostawcy = dostawcy.id GROUP BY dostawcy.id, dostawcy.nazwa",
            przed="INSERT INTO dostawcy VALUES (4, 'Biuro', 'ul. Polna 1'); UPDATE towary SET idDostawcy = 4 WHERE id IN (1, 2, 6)",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie kolumny tekstowej 'informacje' do tabeli dostawcy",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SHOW COLUMNS FROM dostawcy",
            wierszy=4,
            warunek_wierszy=lambda w: any(
                r[0].lower() == "informacje"
                and any(t in str(r[1]).lower() for t in ("text", "char"))
                for r in w
            ),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("index.php")
s_post_gumka = wyslij_formularz("index.php", "Gumka do mazania")
s_post_markery = wyslij_formularz("index.php", "Markery 4 szt.")

b_baner = blok(s, zawiera_selektor="h1")
b_lewy = blok(s, zawiera_tekst="Taniej o 30%")
b_srodkowy = blok(s, zawiera_tekst="Sprawdź cenę")
b_prawy = blok(s, zawiera_tekst="Kontakt")
b_stopka = blok(s, selektor="footer")

# Po zmianie danych w bazie: gumka kosztuje 1000 zł, cienkopis nie jest w promocji, a zeszyt jest
wykonaj_sql(
    "UPDATE towary SET cena = 1000 WHERE id = 7; UPDATE towary SET promocja = 0 WHERE id = 8; UPDATE towary SET promocja = 1 WHERE id = 1"
)
b_lewy2 = blok(pobierz_php("index.php"), zawiera_tekst="Taniej o 30%")
s_post_gumka2 = wyslij_formularz("index.php", "Gumka do mazania")
wykonaj_sql(
    "UPDATE towary SET cena = 3.2 WHERE id = 7; UPDATE towary SET promocja = 1 WHERE id = 8; UPDATE towary SET promocja = 0 WHERE id = 1"
)
PROMOCJA = ["Gumka do mazania", "Cienkopis", "Pisaki 60 szt.", "Markery 4 szt."]
PROMOCJA2 = ["Zeszyt 60 kartek", "Gumka do mazania", "Pisaki 60 szt.", "Markery 4 szt."]

b_wynik_gumka = blok(s_post_gumka, zawiera_tekst="cena regularna")
b_wynik_markery = blok(s_post_markery, zawiera_tekst="cena regularna")


def _liczby_pod_formularzem(strona):
    """Liczby wypisane na stronie w panelu środkowym za formularzem."""
    b = blok(strona, zawiera_tekst="Sprawdź cenę")
    form = b.tag.select_one("form") if b.tag is not None else None
    if form is None:
        return []
    # NavigableString: zwykły tekst, bez komentarzy HTML
    dalej = [t for t in form.find_all_next(string=True) if type(t) is NavigableString and b.tag in t.parents and form not in t.parents]
    return [float(x.replace(",", ".")) for x in re.findall(r"\d+(?:[.,]\d+)?", " ".join(dalej))]


def _cena_promocyjna(strona, cena):
    """Czy skrypt wypisał cenę niższą o 30% (dokładną albo zaokrągloną, najwyżej do pełnych złotych)?"""
    liczby = _liczby_pod_formularzem(strona)
    return any(abs(x - 0.7 * cena) <= 0.5 for x in liczby), f"dla ceny {cena} oczekiwano {0.7 * cena:g}, wypisane liczby: {liczby}"


def _wiersze_tekstu(b):
    """Kolejne wiersze tekstu bloku tak, jak wyświetla je przeglądarka (podział na <br> i znacznikach blokowych)."""
    if b.tag is None:
        return []
    kopia = sprawdzarka.BeautifulSoup(str(b.tag), "html.parser")
    for el in kopia.find_all(["br", "p", "div", "section", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6"]):
        el.insert_before("\0")
        el.insert_after("\0")
    return [normalizuj_tekst(wiersz) for wiersz in kopia.get_text().split("\0") if wiersz.strip()]


def _format_wyniku(strona, b, cena):
    """Czy w bloku pod formularzem są dwa osobne wiersze: cena regularna z bazy i cena w promocji?"""
    wiersze = _wiersze_tekstu(b)
    wzorce = [r"cena regularna: ?(\d+(?:[.,]\d+)?)( ?zl)?", r"cena w promocji 30 ?%: ?(\d+(?:[.,]\d+)?)( ?zl)?"]
    if len(wiersze) != 2 or not all(re.fullmatch(wz, w) for wz, w in zip(wzorce, wiersze)):
        return False, f"wiersze pod formularzem to {wiersze}, oczekiwano 'cena regularna: <cena>' i 'cena w promocji 30%: <cena>'"
    regularna = float(re.fullmatch(wzorce[0], wiersze[0]).group(1).replace(",", "."))
    return wszystkie(
        (abs(regularna - cena) < 0.005, f"cena regularna to {regularna}, a w bazie {cena}"),
        html_tekst_po(strona, "form", "cena regularna"),
        (b.tag.find("form") is None, "wynik skryptu 2 nie jest w osobnym bloku"),
    )

kryterium(
    "R.2.1",
    "Obraz promocja.png: szerokość 180 px, wysokość 162 px (±5 px), tło przezroczyste, PNG",
    wszystkie(
        obraz("promocja.png", szerokosc=180, wysokosc=162, tolerancja_wys=5, przezroczyste=True, format="PNG"),
        obraz_z_oryginalu("promocja.png"),
    ),
)

kryterium(
    "R.2.2",
    "Plik index.php, HTML5, język polski, kodowanie polskich znaków",
    wszystkie(plik_istnieje("index.php"), html5(s)),
)

kryterium("R.2.3", "Tytuł strony: Sklep dla uczniów", html_tytul(s, "Sklep dla uczniów"))

kryterium(
    "R.2.4",
    "Podział strony na bloki: baner, lewy, środkowy, prawy, stopka",
    wszystkie(
        html_element(b_baner, "h1"),
        html_element(b_lewy, "h2"),
        html_element(b_srodkowy, "h2"),
        html_element(b_prawy, "h2"),
        html_element(b_stopka, "h4"),
        (len({id(b.tag) for b in (b_baner, b_lewy, b_srodkowy, b_prawy, b_stopka)}) == 5, "treść nie jest podzielona na pięć osobnych bloków"),
    ),
)

kryterium(
    "R.2.5",
    "Nagłówki h1 w banerze, h2 w panelach, h4 w stopce oraz paragraf z e-mailem w panelu prawym",
    wszystkie(
        html_tekst(b_baner, "h1", "Dzisiejsze promocje naszego sklepu"),
        ktorykolwiek(
            html_tekst(b_lewy, "h2", "Taniej o 30%"),
            html_tekst(b_srodkowy, "h2", "Sprawdź cenę"),
            html_tekst(b_prawy, "h2", "Kontakt"),
        ),
        html_podpis(b_stopka, "h4", "Autor strony:"),
        html_tekst(b_prawy, "p", "bok@sklep.pl"),
    ),
)

kryterium(
    "R.2.6",
    "W bloku lewym jedna lista numerowana <ol>, <li>",
    wszystkie(
        html_element(b_lewy, "ol", dokladnie=1),
        html_element(b_lewy, "ol li", min_ile=1),
    ),
)

kryterium(
    "R.2.7",
    "W bloku środkowym lista rozwijana <select>/<option> z 4 nazwami towarów",
    html_wartosci(b_srodkowy, "select option", PROMOCJA, kolejnosc=False, tylko_te=False),
)

kryterium(
    "R.2.8",
    "W bloku środkowym przycisk SPRAWDŹ",
    html_przycisk_submit(b_srodkowy, tekst="SPRAWDŹ"),
)

kryterium(
    "R.2.9",
    "W bloku prawym obraz promocja.png z tekstem alternatywnym 'promocja'",
    wszystkie(
        html_atrybut(b_prawy, "img", "src", "promocja.png"),
        html_atrybut(b_prawy, "img[src='promocja.png']", "alt", "promocja"),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Formularz przesyła dane metodą POST do tego samego pliku",
    html_formularz(b_srodkowy, metoda="post", ten_sam_plik=True),
)

kryterium(
    "R.3.3",
    "Przycisk w formularzu realizuje wysyłanie danych (submit)",
    html_przycisk_submit(b_srodkowy),
)

kryterium(
    "R.3.4",
    "Napis bok@sklep.pl jest odsyłaczem pocztowym mailto:bok@sklep.pl",
    html_link(b_prawy, tekst="bok@sklep.pl", href="mailto:bok@sklep.pl"),
)

kryterium(
    "R.3.5",
    "Zewnętrzny arkusz styl.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślne formatowanie (*): font-family Garamond i text-align center",
    wszystkie(
        css("styl.css", "*", "font-family", "Garamond"),
        css("styl.css", "*", "text-align", "center"),
    ),
)

kryterium(
    "R.4.2",
    "Tło: #8C7B75 (baner, stopka), #BCAAA4 (lewy, prawy), #EFDCD5 (środkowy)",
    wszystkie(
        css_dla("styl.css", b_baner, "background-color", "#8C7B75"),
        css_dla("styl.css", b_stopka, "background-color", "#8C7B75"),
        css_dla("styl.css", b_lewy, "background-color", "#BCAAA4"),
        css_dla("styl.css", b_prawy, "background-color", "#BCAAA4"),
        css_dla("styl.css", b_srodkowy, "background-color", "#EFDCD5"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera i stopki",
    wszystkie(
        css_dla("styl.css", b_baner, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość: 70px (baner, stopka), 400px (trzy panele)",
    wszystkie(
        css_dla("styl.css", b_baner, "height", "70px"),
        css_dla("styl.css", b_stopka, "height", "70px"),
        css_dla("styl.css", b_lewy, "height", "400px"),
        css_dla("styl.css", b_srodkowy, "height", "400px"),
        css_dla("styl.css", b_prawy, "height", "400px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: 35% (lewy, prawy), 30% (środkowy)",
    wszystkie(
        css_dla("styl.css", b_lewy, "width", "35%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "width", "35%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_srodkowy, "width", "30%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Rozmiar czcionki 150% dla banera i stopki",
    wszystkie(
        css_dla("styl.css", b_baner, "font-size", "150%"),
        css_dla("styl.css", b_stopka, "font-size", "150%"),
    ),
)

kryterium(
    "R.4.7",
    "Selektor ol: lower-alpha/lower-latin oraz selektor li: text-align left",
    wszystkie(
        ktorykolwiek(
            css("styl.css", "ol", "list-style-type", ["lower-alpha", "lower-latin"]),
            css("styl.css", "ol", "list-style", ["lower-alpha", "lower-latin"]),
        ),
        css("styl.css", "li", "text-align", "left"),
    ),
)

kryterium(
    "R.4.8",
    "Obramowanie: img (1px dashed #8C7B75) oraz blok wyniku skryptu 2 (1px solid #8C7B75)",
    wszystkie(
        css("styl.css", "img", "border", "1px dashed #8C7B75"),
        css_dla("styl.css", b_wynik_gumka, "border", "1px solid #8C7B75"),
    ),
)

kryterium(
    "R.4.9",
    "Padding 5px dla img oraz jedynie margin-top 100px dla bloku z wynikiem skryptu 2",
    wszystkie(
        css("styl.css", "img", "padding", "5px"),
        css_jedynie("styl.css", b_wynik_gumka, "margin", {"top": "100px"}, inne=("0", "auto")),
    ),
)

kryterium(
    "R.4.10",
    "Zaokrąglenie obramowania obrazu: border-radius 10%",
    css("styl.css", "img", "border-radius", "10%"),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Połączenie z bazą sklep na localhost (root, bez hasła) i brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_ok(s_post_gumka),
        php_ok(s_post_markery),
        php_polaczenie("index.php", "sklep", wymagaj_localhost_root=True),
    ),
)

kryterium(
    "R.5.2",
    "Ostatnią operacją na bazie jest zamknięcie połączenia",
    wszystkie(
        php_zamkniecie("index.php"),
        # po ostatnim zamknięciu połączenia nie ma już zapytań ani odczytu wyników
        kod_php("index.php", r"(mysqli_close\s*\(|->\s*close\s*\(|=\s*null\s*;)(?!.*(mysqli_(query|fetch\w*)|->\s*(query|fetch\w*|execute))\s*\()"),
    ),
)

kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 1",
    kod_php(
        "index.php",
        r"SELECT\s+`?nazwa`?\s+FROM\s+`?towary`?\s+WHERE\s+`?promocja`?\s*(?:=|LIKE)\s*(?:'1'|(?:1|TRUE)\b)(?!\s*(?:AND|OR|LIMIT)\b)",
    ),
)

kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla nazwy 4 towarów objętych promocją",
    wszystkie(
        html_tekst(b_lewy, None, PROMOCJA),
        # po zmianie towarów objętych promocją w bazie
        html_tekst(b_lewy2, None, PROMOCJA2),
        nie_(html_tekst(b_lewy2, None, "Cienkopis"), "skrypt 1 wyświetla towar, który w bazie nie jest objęty promocją"),
    ),
)

kryterium(
    "R.5.5",
    "Wyświetlane nazwy towarów są elementami listy numerowanej (<ol><li>)",
    wszystkie(
        html_wartosci(b_lewy, "ol > li", PROMOCJA, kolejnosc=False),
        html_wartosci(b_lewy2, "ol > li", PROMOCJA2, kolejnosc=False),
    ),
)

kryterium(
    "R.5.6",
    "Skrypt 2 wysyła zmodyfikowane zapytanie 2 zgodne z wyborem z listy rozwijanej",
    # w miejscu nazwy towaru jest zmienna (lub parametr), a nie nazwa wpisana na stałe
    kod_php("index.php", r"SELECT\s+`?cena`?\s+FROM\s+`?towary`?\s+WHERE\s+`?nazwa`?\s*(?:=|LIKE)[\s'\"%{.\\]*(?:\$|\?|:\w|\w+\s*\()"),
)

kryterium(
    "R.5.7",
    "Skrypt 2 oblicza cenę promocyjną obniżoną o 30%",
    wszystkie(
        _cena_promocyjna(s_post_gumka, 3.2),
        _cena_promocyjna(s_post_markery, 22.4),
        # po zmianie ceny gumki w bazie
        _cena_promocyjna(s_post_gumka2, 1000),
    ),
)

kryterium(
    "R.5.8",
    "Skrypt 2 wyświetla w bloku pod formularzem dwa wiersze: 'cena regularna: ...' i 'cena w promocji 30%: ...'",
    wszystkie(
        _format_wyniku(s_post_gumka, b_wynik_gumka, 3.2),
        _format_wyniku(s_post_markery, b_wynik_markery, 22.4),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
