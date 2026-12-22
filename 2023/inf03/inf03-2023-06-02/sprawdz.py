import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2023-06-02", baza="sklep", import_sql="sklep.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel ze sklep.sql do bazy sklep udokumentowany plikiem import.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

def _sprawdz_q1(w):
    oczekiwane = [
        ("Zeszyt 60 kartek", 4.5),
        ("Zeszyt 32 kartki", 1.2),
        ("Cyrkiel", 12.4),
        ("Linijka 30 cm", 7.2),
    ]
    if len(w) != 4:
        return False
    return all(
        str(r[0]) == o[0] and abs(float(r[1]) - o[1]) < 0.01
        for r, o in zip(w, oczekiwane)
    )

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa i cena pierwszych 4 towarów z tabeli towary",
    wszystkie(
        zapytanie(
            1,
            wierszy=4,
            kolumn=2,
            nazwy_kolumn=["nazwa", "cena"],
            warunek_wierszy=_sprawdz_q1,
        ),
        # bez jednego z pierwszych towarów i z inną ceną zeszytu
        zapytanie_jak_wzor(
            1,
            "SELECT nazwa, cena FROM towary LIMIT 4",
            przed="DELETE FROM towary WHERE id = 3; UPDATE towary SET cena = 5 WHERE id = 1",
            kolejnosc=True,
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: cena towaru Ekierka z tabeli towary (5.5)",
    wszystkie(
        zapytanie(
            2,
            wierszy=1,
            kolumn=1,
            nazwy_kolumn=["cena"],
            warunek_wierszy=lambda w: abs(float(w[0][0]) - 5.5) < 0.01,
        ),
        # inna cena ekierki i drugi towar o tej nazwie
        zapytanie_jak_wzor(
            2,
            "SELECT cena FROM towary WHERE nazwa = 'Ekierka'",
            przed="UPDATE towary SET cena = 6.5 WHERE id = 5; INSERT INTO towary VALUES (11, 'Ekierka', 30, 1, 1)",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: aktualizacja nazwa='Artykuly szkolne' w tabeli dostawcy (jedynie) dla id=2",
    wszystkie(
        zapytanie(3),
        sql_sprawdz(
            "SELECT id, nazwa FROM dostawcy ORDER BY id",
            wszystkie_wiersze=[(1, "Papiernictwo"), (2, "Artykuly szkolne"), (3, "Wszystko dla ucznia")],
        ),
        # rekord wskazany przez id, a nie przez dotychczasową nazwę
        zapytanie_jak_wzor(
            3,
            "UPDATE dostawcy SET nazwa = 'Artykuly szkolne' WHERE id = 2",
            przed="UPDATE dostawcy SET nazwa = 'Biuro' WHERE id = 2",
            kontrola="SELECT id, LOWER(nazwa) AS nazwa, adres FROM dostawcy",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: promocja i COUNT(*) AS podsumowanie grupowane po promocja",
    wszystkie(
        zapytanie(
            4,
            wierszy=2,
            kolumn=2,
            nazwy_kolumn=["promocja", "podsumowanie"],
            wszystkie_wiersze=[(0, 6), (1, 4)],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            4,
            "SELECT promocja, COUNT(*) FROM towary GROUP BY promocja",
            przed="UPDATE towary SET promocja = 1 WHERE id = 1; INSERT INTO towary VALUES (11, 'Ekierka', 5.5, 0, 3), (12, 'Blok', 3, 0, 1)",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("index.php")
s_post_1 = wyslij_formularz("index.php", ["Zeszyt 32 kartki", "2"])
s_post_2 = wyslij_formularz("index.php", ["Cyrkiel", "3"])

# Po zmianie danych w bazie: zeszyt 32 kartki kosztuje 1000 zł, a cyrkla nie ma
wykonaj_sql("UPDATE towary SET cena = 1000 WHERE id = 2; DELETE FROM towary WHERE id = 3")
b_lewy2 = blok(pobierz_php("index.php"), zawiera_tekst="Nasze ceny")
s_post_3 = wyslij_formularz("index.php", ["Zeszyt 32 kartki", "3"])
wykonaj_sql("UPDATE towary SET cena = 1.2 WHERE id = 2; INSERT INTO towary VALUES (3, 'Cyrkiel', 12.4, 0, 1)")
TOWARY = ["Zeszyt 60 kartek", "Zeszyt 32 kartki", "Cyrkiel", "Linijka 30 cm"]

b_baner = blok(s, zawiera_selektor="h1")
b_lewy = blok(s, zawiera_tekst="Nasze ceny")
b_srodkowy = blok(s, zawiera_tekst="Koszt zakupów")
b_prawy = blok(s, zawiera_tekst="Kontakt")
b_stopka = blok(s, selektor="footer")

b_srodkowy_post1 = blok(s_post_1, zawiera_tekst="Koszt zakupów")
b_srodkowy_post2 = blok(s_post_2, zawiera_tekst="Koszt zakupów")
b_srodkowy_post3 = blok(s_post_3, zawiera_tekst="Koszt zakupów")


def _wiersze_cennika(b, towary):
    """Czy tabela ma dokładnie te wiersze (nazwa, cena) w kolejności z zapytania 1?"""
    wiersze = [(nazwa, re.compile(rf"^{re.escape(cena).replace('[.]', '[.,]')}0*( ?zł)?$")) for nazwa, cena in towary]
    return html_wiersze_tabeli(b, wiersze, tylko_te=True)


def _wartosc_zakupow(b, kwota):
    """Czy w panelu środkowym za formularzem jest obliczona kwota (w dowolnym formacie)?"""
    form = b.tag.select_one("form") if b.tag is not None else None
    if form is None:
        return False, "brak formularza w panelu środkowym"
    # NavigableString: zwykły tekst, bez komentarzy HTML
    dalej = [t for t in form.find_all_next(string=True) if type(t) is NavigableString and b.tag in t.parents and form not in t.parents]
    liczby = [float(x.replace(",", ".")) for x in re.findall(r"\d+(?:[.,]\d+)?", " ".join(dalej))]
    return any(abs(x - kwota) < 0.005 for x in liczby), f"oczekiwano kwoty {kwota}, wypisane liczby: {liczby}"


def _tablica_formularza():
    """Czy skrypt odczytuje pole formularza z tablicy odpowiadającej metodzie formularza?"""
    form = b_srodkowy.tag.select_one("form") if b_srodkowy.tag is not None else None
    if form is None:
        return False, "brak formularza w panelu środkowym"
    tablica = "POST" if (form.get("method") or "get").strip().lower() == "post" else "GET"
    nazwy = "|".join(re.escape(pole["name"]) for pole in form.select("select[name], input[name]:not([type='submit'])"))
    if not nazwy:
        return False, "pola formularza nie mają atrybutu name"
    return kod_php("index.php", rf"\$_(?:{tablica}|REQUEST)\s*\[\s*['\"]?(?:{nazwy})['\"]?\s*\]", bez_wielkosci=False)

kryterium(
    "R.2.1",
    "Obraz zakupy.png: szerokość 180 px, wysokość 162 px (±5 px), tło przezroczyste, PNG",
    wszystkie(
        obraz("zakupy.png", szerokosc=180, wysokosc=162, tolerancja_wys=5, przezroczyste=True, format="PNG"),
        obraz_z_oryginalu("zakupy.png"),
    ),
)

kryterium(
    "R.2.2",
    "Plik index.php, HTML5, język polski, kodowanie polskich znaków",
    wszystkie(plik_istnieje("index.php"), html5(s)),
)

kryterium("R.2.3", "Tytuł strony: Hurtownia szkolna", html_tytul(s, "Hurtownia szkolna"))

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
    "Nagłówki h1 w banerze, h2 w panelach, h4 w stopce oraz paragraf w panelu prawym",
    wszystkie(
        html_tekst(b_baner, "h1", "Hurtownia z najlepszymi cenami"),
        ktorykolwiek(
            html_tekst(b_lewy, "h2", "Nasze ceny"),
            html_tekst(b_srodkowy, "h2", "Koszt zakupów"),
            html_tekst(b_prawy, "h2", "Kontakt"),
        ),
        html_podpis(b_stopka, "h4", "Witrynę wykonał:"),
        html_tekst(b_prawy, "p", re.compile(r"\w")),
    ),
)

kryterium(
    "R.2.6",
    "W bloku lewym tabela o 2 kolumnach (<table>, <tr>, <td>)",
    html_tabela(b_lewy, kolumn=2, wymagaj_td=True),
)

kryterium(
    "R.2.7",
    "W bloku środkowym lista rozwijana <select>/<option> z 4 nazwami produktów",
    wszystkie(
        html_element(b_srodkowy, "select", dokladnie=1),
        html_wartosci(b_srodkowy, "select option", TOWARY, kolejnosc=False, tylko_te=False),
    ),
)

kryterium(
    "R.2.8",
    "W bloku środkowym pole edycyjne oraz przycisk OBLICZ",
    wszystkie(
        html_element(b_srodkowy, "form input:not([type='submit']):not([type='button']):not([type='reset'])"),
        html_przycisk_submit(b_srodkowy, tekst="OBLICZ"),
    ),
)

kryterium(
    "R.2.9",
    "W bloku prawym obraz zakupy.png z tekstem alternatywnym 'hurtownia'",
    wszystkie(
        html_atrybut(b_prawy, "img", "src", "zakupy.png"),
        html_atrybut(b_prawy, "img[src='zakupy.png']", "alt", "hurtownia"),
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
    "Pole edycyjne jest typu numerycznego (number)",
    html_element(b_srodkowy, "form input[type='number']"),
)

kryterium(
    "R.3.5",
    "Napis hurt@poczta2.pl jest odsyłaczem pocztowym mailto:hurt@poczta2.pl",
    html_link(b_prawy, tekst="hurt@poczta2.pl", href="mailto:hurt@poczta2.pl"),
)

kryterium(
    "R.3.6",
    "Zewnętrzny arkusz styl.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślne formatowanie (*): font-family Georgia i text-align center",
    wszystkie(
        css("styl.css", "*", "font-family", "Georgia"),
        css("styl.css", "*", "text-align", "center"),
    ),
)

kryterium(
    "R.4.2",
    "Tło: #4BA3C7 (baner, stopka), #EFEFEF (lewy, prawy), #90CAF9 (środkowy)",
    wszystkie(
        css_dla("styl.css", b_baner, "background-color", "#4BA3C7"),
        css_dla("styl.css", b_stopka, "background-color", "#4BA3C7"),
        css_dla("styl.css", b_lewy, "background-color", "#EFEFEF"),
        css_dla("styl.css", b_prawy, "background-color", "#EFEFEF"),
        css_dla("styl.css", b_srodkowy, "background-color", "#90CAF9"),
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
    "Wysokość: 80px (baner, stopka), 400px (trzy panele)",
    wszystkie(
        css_dla("styl.css", b_baner, "height", "80px"),
        css_dla("styl.css", b_stopka, "height", "80px"),
        css_dla("styl.css", b_lewy, "height", "400px"),
        css_dla("styl.css", b_srodkowy, "height", "400px"),
        css_dla("styl.css", b_prawy, "height", "400px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: 25% (lewy, prawy), 50% (środkowy)",
    wszystkie(
        css_dla("styl.css", b_lewy, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_srodkowy, "width", "50%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Rozmiar czcionki 120% dla banera i stopki",
    wszystkie(
        css_dla("styl.css", b_baner, "font-size", "120%"),
        css_dla("styl.css", b_stopka, "font-size", "120%"),
    ),
)

kryterium(
    "R.4.7",
    "Selektor table: margin-left 10px, width 90%; selektor td: padding 5px",
    wszystkie(
        css("styl.css", "table", "margin-left", "10px"),
        css_jedynie("styl.css", b_lewy, "margin", {"left": "10px"}, selektor_html="table", inne=("0", "auto")),
        css("styl.css", "table", "width", "90%"),
        css("styl.css", "td", "padding", "5px"),
    ),
)

kryterium(
    "R.4.8",
    "Obramowanie tabeli i komórek tabeli: 1px solid #90CAF9",
    wszystkie(
        css("styl.css", "table", "border", "1px solid #90CAF9"),
        css("styl.css", "td", "border", "1px solid #90CAF9"),
    ),
)

kryterium(
    "R.4.9",
    "Wskazanie wiersza tabeli (tr:hover): zmiana koloru tekstu na #90CAF9",
    css("styl.css", "tr:hover", "color", "#90CAF9"),
)

kryterium(
    "R.4.10",
    "Selektor input: margin górny i dolny 15px",
    ktorykolwiek(
        wszystkie(
            css("styl.css", "input", "margin-top", "15px"),
            css("styl.css", "input", "margin-bottom", "15px"),
            css_jedynie(
                "styl.css", b_srodkowy, "margin", {"top": "15px", "bottom": "15px"},
                selektor_html="form input:not([type='submit'])", inne=("0", "auto"),
            ),
        ),
        css("styl.css", "input", "margin-block", "15px"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Połączenie z bazą sklep na localhost (root, bez hasła) i brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_ok(s_post_1),
        php_ok(s_post_2),
        php_ok(s_post_3),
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
        r"SELECT\s+`?nazwa`?\s*,\s*`?cena`?\s+FROM\s+`?towary`?\s+LIMIT\s+(?:0\s*,\s*)?4\b(?!\s*,)",
    ),
)

kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla 4 rekordy w tabeli, każdy w osobnym wierszu",
    wszystkie(
        html_tabela(b_lewy, wierszy=4, kolumn=2, wymagaj_td=True),
        _wiersze_cennika(b_lewy, zip(TOWARY, ("4.5", "1.2", "12.4", "7.2"))),
        # po zmianie ceny zeszytu i usunięciu cyrkla z bazy
        _wiersze_cennika(b_lewy2, [("Zeszyt 60 kartek", "4.5"), ("Zeszyt 32 kartki", "1000"), ("Linijka 30 cm", "7.2"), ("Ekierka", "5.5")]),
    ),
)

kryterium(
    "R.5.5",
    "Skrypt 2 pobiera dane z tablicy odpowiadającej metodzie formularza ($_POST / $_GET / $_REQUEST)",
    _tablica_formularza(),
)

kryterium(
    "R.5.6",
    "Skrypt 2 wysyła zmodyfikowane zapytanie 2 zgodne z wyborem z listy rozwijanej",
    # w miejscu nazwy towaru jest zmienna (lub parametr), a nie nazwa wpisana na stałe
    kod_php("index.php", r"SELECT\s+`?cena`?\s+FROM\s+`?towary`?\s+WHERE\s+`?nazwa`?\s*(?:=|LIKE)[\s'\"%{.\\]*(?:\$|\?|:\w|\w+\s*\()"),
)

kryterium(
    "R.5.7",
    "Skrypt 2 oblicza wartość zakupów (cena × liczba sztuk)",
    wszystkie(
        _wartosc_zakupow(b_srodkowy_post1, 2.4),
        _wartosc_zakupow(b_srodkowy_post2, 37.2),
        # po zmianie ceny zeszytu w bazie na 1000 zł
        _wartosc_zakupow(b_srodkowy_post3, 3000),
    ),
)

kryterium(
    "R.5.8",
    "Kwota wyświetlana pod formularzem w formacie 'wartość zakupów: <kwota>'",
    wszystkie(
        html_tekst_po(b_srodkowy_post1, "form", re.compile(r"warto[śs][ćc] zakup[óo]w: ?2[.,]40?(?!\d)", re.I)),
        html_tekst_po(b_srodkowy_post2, "form", re.compile(r"warto[śs][ćc] zakup[óo]w: ?37[.,]20?(?!\d)", re.I)),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
