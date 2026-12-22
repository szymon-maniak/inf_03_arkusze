import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("ee09-2023-01-04", baza="firma", import_sql="baza.sql", bez_komentarzy=True)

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
    "Zapytanie 1: id, imie, nazwisko, adres, miasto z tabeli pracownicy dla id=1",
    wszystkie(
        zapytanie(
            1,
            wierszy=1,
            kolumn=5,
            nazwy_kolumn=["id", "imie", "nazwisko", "adres", "miasto"],
            zawiera_wiersz=(1, "Jan", "Nowak", "ul. Grottgera 5", "Bytom"),
        ),
        zapytanie_jak_wzor(
            1,
            "SELECT id, imie, nazwisko, adres, miasto FROM pracownicy WHERE id = 1",
            przed="UPDATE pracownicy SET imie = 'Ewelina', nazwisko = 'Lis' WHERE id = 1",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: imie i nazwisko pracowników, którzy nie podpisali RODO (3 rekordy)",
    wszystkie(
        zapytanie(
            2,
            wierszy=3,
            kolumn=2,
            nazwy_kolumn=["imie", "nazwisko"],
            wszystkie_wiersze=[
                ("Katarzyna", "Kowalska"),
                ("Krzysztof", "Rostecki"),
                ("Robert", "Marcinkowski"),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT imie, nazwisko FROM pracownicy WHERE czyRODO = 0",
            przed="UPDATE pracownicy SET czyRODO = 1 WHERE id = 3; UPDATE pracownicy SET czyRODO = 0 WHERE id = 2",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: id i nazwisko pracowników bez aktualnych badań urodzonych w latach 1970–1979 (8, Maj)",
    wszystkie(
        zapytanie(
            3,
            wierszy=1,
            kolumn=2,
            nazwy_kolumn=["id", "nazwisko"],
            zawiera_wiersz=(8, "Maj"),
        ),
        # daty na granicach przedziału oraz osoby z aktualnymi i nieaktualnymi badaniami
        zapytanie_jak_wzor(
            3,
            "SELECT id, nazwisko FROM pracownicy WHERE czyBadania = 0 AND dataUr BETWEEN '1970-01-01' AND '1979-12-31'",
            przed="UPDATE pracownicy SET czyBadania = 0; UPDATE pracownicy SET dataUr = '1969-12-31' WHERE id = 1; UPDATE pracownicy SET dataUr = '1970-01-01' WHERE id = 2; "
            "UPDATE pracownicy SET dataUr = '1979-12-31' WHERE id = 5; UPDATE pracownicy SET dataUr = '1980-01-01' WHERE id = 7; UPDATE pracownicy SET czyBadania = 1 WHERE id = 8",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie kolumny tekstowej 'umiejetnosci' do tabeli pracownicy",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SHOW COLUMNS FROM pracownicy",
            warunek_wierszy=lambda w: (
                any(r[0].lower() == "umiejetnosci" and any(t in str(r[1]).lower() for t in ("text", "char")) for r in w),
                "brak kolumny umiejetnosci typu tekstowego",
            ),
        ),
        # pozostałe kolumny i dane bez zmian
        sql_sprawdz("SELECT id, stanowiska_id, imie, nazwisko, adres, miasto, czyRODO, czyBadania, dataUr FROM pracownicy", wierszy=9),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("index.php")
s_post_3 = wyslij_formularz("index.php", "3")

# Druga strona po zmianie danych w bazie: skrypty mają wypisywać dane z bazy, a nie wpisane w kodzie HTML
wykonaj_sql("UPDATE pracownicy SET imie = 'Ewelina', nazwisko = 'Lis', adres = 'ul. Polna 7', miasto = 'Opole' WHERE id = 1")
wykonaj_sql("UPDATE pracownicy SET czyRODO = 0 WHERE id = 2")
s2 = pobierz_php("index.php")
wykonaj_sql("UPDATE pracownicy SET imie = 'Jan', nazwisko = 'Nowak', adres = 'ul. Grottgera 5', miasto = 'Bytom' WHERE id = 1")
wykonaj_sql("UPDATE pracownicy SET czyRODO = 1 WHERE id = 2")
BEZ_RODO = ["Katarzyna Kowalska", "Krzysztof Rostecki", "Robert Marcinkowski"]
BEZ_RODO2 = ["Anna Nowak", *BEZ_RODO]

SEL_PRZYCISK = "button, input[type='submit'], input[type='button']"
SEL_POLE = "input[type='number']"

b_baner = blok(s, zawiera_selektor="h1")
b_wizytowka = blok(s, zawiera_selektor="img[alt='pracownik']")
b_stopka_lewy = blok(s, zawiera_selektor="img[src='obraz.jpg']")
b_stopka_srodkowy = blok(s, zawiera_tekst="Autorem wizytownika jest")
b_stopka_prawy = blok(s, zawiera_selektor="ol")

b_wizytowka_3 = blok(s_post_3, zawiera_selektor="img[alt='pracownik']")
b_wizytowka2 = blok(s2, zawiera_selektor="img[alt='pracownik']")
b_stopka_prawy2 = blok(s2, zawiera_selektor="ol")


def _selektor_znacznika(b, selektor_html, wlasciwosc, wartosc):
    """Czy styl elementu ustawiono selektorem znacznika (np. input, input[type=number], button), a nie klasą lub id?"""
    reguly, _, blad = sprawdzarka._parsuj_css("styl4.css")
    if blad:
        return False, blad
    tag = b.tag.select_one(selektor_html) if b.tag is not None else None
    if tag is None:
        return False, f"w banerze brak elementu {selektor_html}"
    wzor = rf"(^|[ >+~]){tag.name}(\[[^\]]*\])*$"
    return any(
        re.search(wzor, sel, re.I) and sprawdzarka._selektor_pasuje_do_tagu(b.strona.soup, tag, sel) and sprawdzarka._sprawdz_dekl(dekl, wlasciwosc, wartosc)
        for sel, dekl in reguly.items()
    ), f"{wlasciwosc}: {wartosc} nie ustawiono selektorem znacznika {tag.name}"


kryterium(
    "R.2.1",
    "Plik obraz.jpg przeskalowany z zachowaniem proporcji: wysokość 200 px, szerokość 300 px (±5 px), JPEG",
    wszystkie(
        obraz("obraz.jpg", szerokosc=300, wysokosc=200, tolerancja_szer=5, format="JPEG"),
        obraz_z_oryginalu("obraz.jpg"),
    ),
)

kryterium("R.2.2", "Witrynę zapisano w pliku index.php", plik_istnieje("index.php"))

kryterium("R.2.3", "HTML5, kodowanie polskich znaków, język polski", html5(s))

kryterium("R.2.4", "Tytuł strony: Wizytówki", html_tytul(s, "Wizytówki"))

kryterium(
    "R.2.5",
    "Podział strony na bloki: baner, wizytówki, trzy bloki stopki ze znacznikami sekcji",
    wszystkie(
        html_element(b_baner, "h1"),
        html_element(b_wizytowka, "h2"),
        html_element(b_stopka_lewy, "img"),
        html_element(b_stopka_srodkowy, "p"),
        html_element(b_stopka_prawy, "ol"),
        (len({id(b.tag) for b in (b_baner, b_wizytowka, b_stopka_lewy, b_stopka_srodkowy, b_stopka_prawy)}) == 5, "treść nie jest podzielona na pięć osobnych bloków"),
    ),
)

kryterium(
    "R.2.6",
    "Nagłówek h1 'Wizytówki pracowników' w banerze oraz nagłówki h2 i h4 w wizytówce",
    wszystkie(
        html_tekst(b_baner, "h1", "Wizytówki pracowników"),
        html_tekst(b_wizytowka, "h2", re.compile(r"\w")),
        html_tekst(b_wizytowka, "h4", re.compile(r"\w")),
    ),
)

kryterium(
    "R.2.7",
    "W stopce lista numerowana <ol>, <li>",
    wszystkie(
        html_element(b_stopka_prawy, "ol"),
        html_element(b_stopka_prawy, "ol li", min_ile=1),
    ),
)

kryterium(
    "R.2.8",
    "Obraz obraz.jpg (alt='pracownicy firmy') w stopce lub obraz (alt='pracownik') w wizytówce",
    ktorykolwiek(
        wszystkie(
            html_atrybut(b_stopka_lewy, "img", "src", "obraz.jpg"),
            html_atrybut(b_stopka_lewy, "img[src='obraz.jpg']", "alt", "pracownicy firmy"),
        ),
        html_atrybut(b_wizytowka, "img", "alt", "pracownik"),
    ),
)

kryterium(
    "R.2.9",
    "W banerze formularz z polem edycyjnym i przyciskiem",
    wszystkie(
        html_element(b_baner, "form"),
        html_element(b_baner, "form input:not([type='submit']):not([type='button']):not([type='reset'])"),
        html_element(b_baner, SEL_PRZYCISK),
    ),
)

kryterium(
    "R.2.10",
    "W stopce paragraf 'Autorem wizytownika jest:'",
    html_tekst(b_stopka_srodkowy, "p", "Autorem wizytownika jest:"),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik do http://agencjareklamowa543.pl/ (lub https) w nowej karcie przeglądarki",
    html_link_zewnetrzny(s, "agencjareklamowa543.pl", nowa_karta=True),
)

kryterium(
    "R.3.3",
    "Formularz wysyła dane metodą POST do tego samego pliku",
    html_formularz(b_baner, metoda="post", ten_sam_plik=True),
)

kryterium(
    "R.3.4",
    "Pole edycyjne typu number: min='1', max='9', value='1'",
    html_znacznik(b_baner, "form input", {"type": "number", "min": "1", "max": "9", "value": "1"}),
)

kryterium("R.3.5", "Przycisk wysyła dane z formularza (submit)", html_przycisk_submit(b_baner))

kryterium(
    "R.3.6",
    "Zewnętrzny arkusz styl4.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl4.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Selektor strony (body/html/*): Arial, tło AntiqueWhite; selektor h1: font-weight 300",
    wszystkie(
        css("styl4.css", ["body", "html", "*"], "font-family", "Arial"),
        css("styl4.css", ["body", "html", "*"], "background-color", "AntiqueWhite"),
        css("styl4.css", "h1", "font-weight", "300"),
    ),
)

kryterium(
    "R.4.2",
    "Kolor tła #7B5E57 dla banera i trzech bloków stopki",
    wszystkie(
        css_dla("styl4.css", b_baner, "background-color", "#7B5E57"),
        css_dla("styl4.css", b_stopka_lewy, "background-color", "#7B5E57"),
        css_dla("styl4.css", b_stopka_srodkowy, "background-color", "#7B5E57"),
        css_dla("styl4.css", b_stopka_prawy, "background-color", "#7B5E57"),
    ),
)

kryterium(
    "R.4.3",
    "Kolor czcionki: biały (baner, 3 bloki stopki) oraz #5D4037 (wizytówka)",
    wszystkie(
        css_dla("styl4.css", b_baner, "color", "white"),
        css_dla("styl4.css", b_stopka_lewy, "color", "white"),
        css_dla("styl4.css", b_stopka_srodkowy, "color", "white"),
        css_dla("styl4.css", b_stopka_prawy, "color", "white"),
        css_dla("styl4.css", b_wizytowka, "color", "#5D4037"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość 200px dla trzech bloków stopki",
    wszystkie(
        css_dla("styl4.css", b_stopka_lewy, "height", "200px"),
        css_dla("styl4.css", b_stopka_srodkowy, "height", "200px"),
        css_dla("styl4.css", b_stopka_prawy, "height", "200px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: stopka lewy/prawy 33%, środkowy 34%, wizytówka max-width 300px",
    wszystkie(
        css_dla("styl4.css", b_stopka_lewy, "width", "33%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_stopka_prawy, "width", "33%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_stopka_srodkowy, "width", "34%", akceptuj_flex_grid=True),
        css_dla("styl4.css", b_wizytowka, "max-width", "300px"),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla banera i bloku wizytówki",
    wszystkie(
        css_dla("styl4.css", b_baner, "text-align", "center"),
        css_dla("styl4.css", b_wizytowka, "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Marginesy: wizytówka (margin 70px auto, padding-bottom 60px), pole i przycisk (margin 5px, padding 10px)",
    wszystkie(
        ktorykolwiek(
            css_dla("styl4.css", b_wizytowka, "margin", ["70px auto", "70px auto 70px auto"]),
            wszystkie(
                css_dla("styl4.css", b_wizytowka, "margin-top", "70px"),
                css_dla("styl4.css", b_wizytowka, "margin-bottom", "70px"),
                css_dla("styl4.css", b_wizytowka, "margin-left", "auto"),
                css_dla("styl4.css", b_wizytowka, "margin-right", "auto"),
            ),
        ),
        css_dla("styl4.css", b_wizytowka, "padding-bottom", "60px"),
        *(
            warunek
            for selektor in (SEL_POLE, SEL_PRZYCISK) for wlasciwosc, wartosc in (("margin", "5px"), ("padding", "10px"))
            for warunek in (
                css_dla("styl4.css", b_baner, wlasciwosc, wartosc, selektor_html=selektor, wszystkie=True),
                _selektor_znacznika(b_baner, selektor, wlasciwosc, wartosc),
            )
        ),
    ),
)

_CIENIE = [
    f"{zero} {zero} 20px{spread} {kol}"
    for zero in ("0", "0px")
    for spread in ("", " 0", " 0px")
    for kol in ("grey", "gray", "dimgray", "dimgrey", "darkgray", "darkgrey", "lightgray", "lightgrey", "silver", "#808080", "#696969", "#a9a9a9", "#d3d3d3", "#ccc", "#cccccc", "#888", "#888888", "#777", "#777777")
]

kryterium(
    "R.4.8",
    "Cień dla bloku wizytówki: 0 0 20px <szary>",
    css_dla("styl4.css", b_wizytowka, "box-shadow", _CIENIE),
)

kryterium(
    "R.4.9",
    "Wyłącznie dla obrazu w wizytówce: width 100%, padding-bottom 20px",
    wszystkie(
        css_tylko_dla("styl4.css", b_wizytowka, "width", "100%", selektor_html="img"),
        css_tylko_dla("styl4.css", b_wizytowka, "padding-bottom", "20px", selektor_html="img"),
    ),
)

kryterium(
    "R.4.10",
    "Pole i przycisk: border 1px solid white, tło #7B5E57, kolor white; przycisk :hover: tło white, kolor #7B5E57",
    wszystkie(
        css_dla("styl4.css", b_baner, "border", "1px solid white", selektor_html=SEL_POLE),
        css_dla("styl4.css", b_baner, "border", "1px solid white", selektor_html=SEL_PRZYCISK),
        css_dla("styl4.css", b_baner, "background-color", "#7B5E57", selektor_html=SEL_POLE),
        css_dla("styl4.css", b_baner, "background-color", "#7B5E57", selektor_html=SEL_PRZYCISK),
        css_dla("styl4.css", b_baner, "color", "white", selektor_html=SEL_POLE),
        css_dla("styl4.css", b_baner, "color", "white", selektor_html=SEL_PRZYCISK),
        css_tylko_dla("styl4.css", b_baner, "background-color", "white", selektor_html=SEL_PRZYCISK, poza=SEL_POLE, pseudoklasa=":hover"),
        css_tylko_dla("styl4.css", b_baner, "color", "#7B5E57", selektor_html=SEL_PRZYCISK, poza=SEL_POLE, pseudoklasa=":hover"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Połączenie z bazą firma i brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_ok(s_post_3),
        php_ok(s2),
        php_polaczenie("index.php", "firma", wymagaj_localhost_root=True),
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
    "Skrypt 2 wysyła zapytanie 2 lub skrypt 1 wysyła zmodyfikowane zapytanie 1 (domyślnie id=1, po POST id z formularza)",
    ktorykolwiek(
        kod_php("index.php", r"SELECT\s+`?imie`?\s*,\s*`?nazwisko`?\s+FROM\s+`?pracownicy`?\s+WHERE\s+`?czyRODO`?"),
        wszystkie(
            kod_php("index.php", r"SELECT\s+`?id`?\s*,\s*`?imie`?\s*,\s*`?nazwisko`?\s*,\s*`?adres`?\s*,\s*`?miasto`?\s+FROM\s+`?pracownicy`?"),
            html_tekst(b_wizytowka, None, "Jan Nowak"),
            html_tekst(b_wizytowka_3, None, "Katarzyna Kowalska"),
        ),
    ),
)

kryterium(
    "R.5.4",
    "Skrypt 1 wypisuje w wizytówce imię, nazwisko, adres i miasto (domyślnie id=1, po POST wybrane id)",
    wszystkie(
        html_tekst(b_wizytowka, None, ["Jan", "Nowak", "ul. Grottgera 5", "Bytom"]),
        html_tekst(b_wizytowka_3, None, ["Katarzyna", "Kowalska", "ul. Klonowa 1", "Bytom"]),
        # po zmianie danych pracownika nr 1 w bazie
        html_tekst(b_wizytowka2, None, ["Ewelina", "Lis", "ul. Polna 7", "Opole"]),
    ),
)

kryterium(
    "R.5.5",
    "Skrypt 1 ustala nazwę pliku <id>.jpg z id pracownika i wyświetla odpowiedni obraz",
    wszystkie(
        kod_php("index.php", r"\.jpg"),
        html_atrybut(b_wizytowka, "img", "src", "1.jpg"),
        html_atrybut(b_wizytowka_3, "img", "src", "3.jpg"),
    ),
)

kryterium(
    "R.5.6",
    "W skrypcie 2 zastosowano pętlę na wszystkich wierszach wybranych zapytaniem",
    wszystkie(
        kod_php("index.php", r"\b(?:while|foreach|for)\s*\("),
        html_tekst(b_stopka_prawy, None, BEZ_RODO),
        # po zmianie w bazie zapytanie zwraca o jeden wiersz więcej
        html_tekst(b_stopka_prawy2, None, BEZ_RODO2),
    ),
)

kryterium(
    "R.5.7",
    "Skrypt 2 wypisuje imiona i nazwiska jako osobne elementy listy <ol><li>",
    wszystkie(
        html_wartosci(b_stopka_prawy, "ol > li", BEZ_RODO, kolejnosc=False),
        html_wartosci(b_stopka_prawy2, "ol > li", BEZ_RODO2, kolejnosc=False),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
