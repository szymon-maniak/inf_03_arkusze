import re
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2023-06-04", baza="biblioteka", import_sql="biblioteka.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z biblioteka.sql do bazy biblioteka udokumentowany plikiem import.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: imie i nazwisko wszystkich autorów posortowane rosnąco po nazwisku (10 rekordów)",
    wszystkie(
        zapytanie(
            1,
            wierszy=10,
            kolumn=2,
            nazwy_kolumn=["imie", "nazwisko"],
            wszystkie_wiersze=[
                ("Jan", "Brzechwa"),
                ("Joanna", "Chmielewska"),
                ("Aleksander", "Fredro"),
                ("Witold", "Gombrowicz"),
                ("Jan", "Kasprowicz"),
                ("Janusz", "Korczak"),
                ("Leon", "Kruczkowski"),
                ("Henryk", "Sienkiewicz"),
                ("Julian", "Tuwim"),
                ("Magdalena", "Witkiewicz"),
            ],
            kolejnosc=True,
        ),
        zapytanie_jak_wzor(
            1,
            "SELECT imie, nazwisko FROM autorzy ORDER BY nazwisko",
            przed="INSERT INTO autorzy VALUES (11, 'Adam', 'Asnyk'); UPDATE autorzy SET nazwisko = 'Witkacy' WHERE id = 2",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: dodanie czytelnika Ewa Kowalska z kodem 145321 (AUTO_INCREMENT)",
    wszystkie(
        zapytanie(2),
        sql_sprawdz(
            "SELECT imie, nazwisko, kod FROM czytelnicy WHERE imie='Ewa' AND nazwisko='Kowalska'",
            wszystkie_wiersze=[("Ewa", "Kowalska", "145321")],
        ),
        # następny wolny klucz główny to 77: nie może być wpisany na stałe w zapytaniu
        zapytanie_jak_wzor(
            2,
            "INSERT INTO czytelnicy (imie, nazwisko, kod) VALUES ('Ewa', 'Kowalska', '145321')",
            przed="ALTER TABLE czytelnicy AUTO_INCREMENT = 77",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: tytuły książek z kategorii dramat (4 rekordy)",
    wszystkie(
        zapytanie(
            3,
            wierszy=4,
            kolumn=1,
            nazwy_kolumn=["tytul"],
            wszystkie_wiersze=[
                ("Zemsta",),
                ("Pan Jowialski",),
                ("Niemcy",),
                ("Odwiedziny",),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            3,
            "SELECT tytul FROM ksiazki WHERE id_kategoria = 2",
            przed="UPDATE ksiazki SET id_kategoria = 1 WHERE id = 25; UPDATE ksiazki SET id_kategoria = 2 WHERE id = 7",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: tytuły książek wypożyczonych przez czytelnika o id=2",
    wszystkie(
        zapytanie(
            4,
            wierszy=2,
            kolumn=1,
            nazwy_kolumn=["tytul"],
            wszystkie_wiersze=[
                ("Zemsta",),
                ("Brzechwa dzieciom",),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            4,
            "SELECT tytul FROM ksiazki JOIN wypozyczenia ON ksiazki.id = wypozyczenia.id_ksiazka WHERE wypozyczenia.id_czytelnik = 2",
            przed="UPDATE wypozyczenia SET id_czytelnik = 1 WHERE id = 5; INSERT INTO wypozyczenia VALUES (11, 2, 37, '2018-02-01', NULL)",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("biblioteka.php")

# Po dodaniu autora do bazy: lista ma pochodzić z bazy, a nie z kodu HTML
wykonaj_sql("INSERT INTO autorzy VALUES (11, 'Adam', 'Asnyk')")
b_lewy2 = blok(pobierz_php("biblioteka.php"), zawiera_tekst="Polecamy dzieła autorów")
wykonaj_sql("DELETE FROM autorzy WHERE id = 11")

# Wysłanie formularza: czytelnicy przed i po
CZYTELNICY = "SELECT id, imie, nazwisko, kod FROM czytelnicy ORDER BY id"
czytelnicy_przed = sql_wiersze(CZYTELNICY)
s_post = wyslij_formularz("biblioteka.php", ["Anna", "Nowakowska", "654321"])
czytelnicy_po = sql_wiersze(CZYTELNICY)

AUTORZY = [
    "Jan Brzechwa", "Joanna Chmielewska", "Aleksander Fredro", "Witold Gombrowicz", "Jan Kasprowicz",
    "Janusz Korczak", "Leon Kruczkowski", "Henryk Sienkiewicz", "Julian Tuwim", "Magdalena Witkiewicz",
]
AUTORZY2 = ["Adam Asnyk", *AUTORZY]

b_baner = blok(s, zawiera_selektor="h1")
b_lewy = blok(s, zawiera_tekst="Polecamy dzieła autorów")
b_srodkowy = blok(s, zawiera_tekst="Czytelnicza")
b_prawy_gorny = blok(s, zawiera_tekst="Dodaj czytelnika")
b_prawy_dolny = blok(s_post, zawiera_tekst="Anna Nowakowska")
b_stopka = blok(s, selektor="footer")


def _pola_formularza():
    """Pola edycyjne formularza (bez przycisków) w kolejności z arkusza: imię, nazwisko, symbol."""
    return b_prawy_gorny.tag.select("form input:not([type='submit']):not([type='button']):not([type='reset'])") if b_prawy_gorny.tag is not None else []


def _pole_symbolu():
    """Czy pole symbolu (trzecie) jest jedynym polem typu number?"""
    typy = [(pole.get("type") or "text").lower() for pole in _pola_formularza()]
    return len(typy) == 3 and typy[2] == "number" and typy.count("number") == 1, f"typy pól imię, nazwisko, symbol to: {', '.join(typy)}"


def _tablica_formularza():
    """Czy skrypt odczytuje pola formularza z tablicy odpowiadającej metodzie formularza?"""
    form = b_prawy_gorny.tag.select_one("form") if b_prawy_gorny.tag is not None else None
    nazwy = "|".join(re.escape(pole["name"]) for pole in _pola_formularza() if pole.get("name"))
    if form is None or not nazwy:
        return False, "pola formularza nie mają atrybutu name"
    tablica = "POST" if (form.get("method") or "get").strip().lower() == "post" else "GET"
    return kod_php("biblioteka.php", rf"\$_(?:{tablica}|REQUEST)\s*\[\s*['\"]?(?:{nazwy})['\"]?\s*\]", bez_wielkosci=False)


def _twarda_spacja():
    """Czy w wyświetlanym adresie jest znak &nbsp; bez zwykłych spacji obok?"""
    tekst = b_srodkowy.tag.get_text() if b_srodkowy.tag is not None else ""
    return re.search(r"Ksi[aą][zż]kowice\xa0Wielkie", tekst, re.I) is not None, "w adresie w panelu środkowym nie ma znaku &nbsp;"


def _nowy_czytelnik(*dane):
    """Czy formularz dodał jeden rekord z tymi danymi, a pozostałych rekordów nie zmienił?"""
    nowe = [wiersz[1:] for wiersz in czytelnicy_po if wiersz not in czytelnicy_przed and any(wiersz[1:])]
    zmienione = [wiersz for wiersz in czytelnicy_przed if wiersz not in czytelnicy_po]
    if zmienione:
        return False, f"formularz zmienił istniejące rekordy: {zmienione[:2]}"
    return nowe == [dane], f"nowe rekordy w tabeli czytelnicy: {nowe}, oczekiwano {dane}"


def _osobne_bloki():
    """Czy sześć bloków strony (po wysłaniu formularza) to różne znaczniki?"""
    bloki = [
        blok(s_post, zawiera_selektor="h1"), blok(s_post, zawiera_tekst="Polecamy dzieła autorów"), blok(s_post, zawiera_tekst="Czytelnicza"),
        blok(s_post, zawiera_tekst="Dodaj czytelnika"), b_prawy_dolny, blok(s_post, selektor="footer"),
    ]
    return len({id(b.tag) for b in bloki}) == 6, "treść nie jest podzielona na sześć osobnych bloków"


def _dwa_stosy():
    """Czy lewa i prawa połowa grafiki to ten sam, niezniekształcony stos książek z oryginału?"""
    ok, powod = obraz("biblioteka.png", szerokosc=300, wysokosc=235, format="PNG")
    if not ok:
        return False, powod
    im, wzor = (
        sprawdzarka._szary_na_bialym(Image.open(plik))
        for plik in (sprawdzarka._sciezka_rozwiazania("biblioteka.png"), sprawdzarka._stan.folder_materialow / "biblioteka.png")
    )
    tlo = Image.new("L", (340, 235), 255)
    tlo.paste(im, (20, 0))
    for strona, lewo in (("lewej", 20), ("prawej", 170)):
        # stos może być przesunięty w poziomie o kilkanaście pikseli
        roznica = min(sprawdzarka._roznica_obrazow(wzor, tlo.crop((lewo + dx, 0, lewo + dx + 150, 235))) for dx in range(-20, 21))
        if roznica > 15:
            return False, f"biblioteka.png: po {strona} stronie nie ma stosu książek takiego jak w oryginale (różnica {roznica:.0f})"
    return True, ""


def _autorzy_w_kolejnosci(b, autorzy):
    """Czy w panelu lewym są wszyscy autorzy w kolejności z zapytania 1?"""
    tekst = normalizuj_tekst(b.tag.get_text(" ", strip=True)) if b.tag is not None else ""
    pozycje = [tekst.find(normalizuj_tekst(autor)) for autor in autorzy]
    if -1 in pozycje:
        return False, f"w panelu lewym brak autora {autorzy[pozycje.index(-1)]}"
    return pozycje == sorted(pozycje), "autorzy nie są posortowani według nazwisk"

kryterium("R.2.1", "Grafika biblioteka.png: dokładnie 300×235 px, PNG, dwa stosy książek jak na obrazie 3b", _dwa_stosy())

kryterium(
    "R.2.2",
    "Plik biblioteka.php, HTML5, język polski, kodowanie polskich znaków",
    wszystkie(plik_istnieje("biblioteka.php"), html5(s)),
)

kryterium("R.2.3", "Tytuł strony: Biblioteka publiczna", html_tytul(s, "Biblioteka publiczna"))

kryterium(
    "R.2.4",
    "Podział strony na bloki: baner, lewy, środkowy, prawy górny, prawy dolny i stopka",
    wszystkie(
        html_element(b_baner, "h1"),
        html_element(b_lewy, "h3"),
        html_element(b_srodkowy, "h3"),
        html_element(b_prawy_gorny, "h3"),
        html_tekst(b_prawy_dolny, None, "Anna Nowakowska"),
        html_element(b_stopka, "p"),
        _osobne_bloki(),
    ),
)

kryterium(
    "R.2.5",
    "Nagłówek h1 w banerze, h3 w panelach oraz przynajmniej jeden paragraf",
    wszystkie(
        html_tekst(b_baner, "h1", "Biblioteka w Książkowicach Wielkich"),
        ktorykolwiek(
            html_tekst(b_lewy, "h3", "Polecamy dzieła autorów:"),
            html_tekst(b_srodkowy, "h3", "ul. Czytelnicza 25"),
            html_tekst(b_prawy_gorny, "h3", "Dodaj czytelnika"),
        ),
        html_tekst(s, "p", re.compile(r"\w")),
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
    "W bloku prawym górnym formularz z 3 polami edycyjnymi i przyciskiem DODAJ",
    wszystkie(
        html_element(b_prawy_gorny, "form"),
        html_element(
            b_prawy_gorny,
            "form input:not([type='submit']):not([type='button']):not([type='reset'])",
            dokladnie=3,
        ),
        html_przycisk_submit(b_prawy_gorny, tekst="DODAJ"),
    ),
)

kryterium(
    "R.2.8",
    "W bloku środkowym obraz biblioteka.png z tekstem alternatywnym 'książki'",
    wszystkie(
        html_atrybut(b_srodkowy, "img", "src", "biblioteka.png"),
        html_atrybut(b_srodkowy, "img[src='biblioteka.png']", "alt", "książki"),
    ),
)

kryterium(
    "R.2.9",
    "Znak specjalny &nbsp; bez zwykłych spacji: Książkowice&nbsp;Wielkie",
    wszystkie(plik_zawiera("biblioteka.php", r"Ksi[aą][zż]kowice&nbsp;Wielkie", regex=True), _twarda_spacja()),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Formularz przesyła dane metodą POST do tego samego pliku",
    html_formularz(b_prawy_gorny, metoda="post", ten_sam_plik=True),
)

kryterium(
    "R.3.3",
    "Przycisk w formularzu realizuje wysyłanie danych (submit)",
    html_przycisk_submit(b_prawy_gorny),
)

kryterium("R.3.4", "Pole edycyjne do wpisania symbolu jest typu numerycznego (number)", _pole_symbolu())

kryterium(
    "R.3.5",
    "Napis 'Napisz do nas' jest odsyłaczem pocztowym mailto:sekretariat@biblioteka.pl",
    html_link(b_srodkowy, tekst="Napisz do nas", href="mailto:sekretariat@biblioteka.pl"),
)

kryterium(
    "R.3.6",
    "Zewnętrzny arkusz style.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "style.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślne formatowanie (*): krój czcionki Verdana",
    css("style.css", "*", "font-family", "Verdana"),
)

kryterium(
    "R.4.2",
    "Tło: #004D40 (baner, stopka), #80CBC4 (lewy), #E0F2F1 (środkowy, prawy górny), #B2DFDB (prawy dolny)",
    wszystkie(
        css_dla("style.css", b_baner, "background-color", "#004D40"),
        css_dla("style.css", b_stopka, "background-color", "#004D40"),
        css_dla("style.css", b_lewy, "background-color", "#80CBC4"),
        css_dla("style.css", b_srodkowy, "background-color", "#E0F2F1"),
        css_dla("style.css", b_prawy_gorny, "background-color", "#E0F2F1"),
        css_dla("style.css", b_prawy_dolny, "background-color", "#B2DFDB"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera, stopki i panelu lewego",
    wszystkie(
        css_dla("style.css", b_baner, "color", "white"),
        css_dla("style.css", b_stopka, "color", "white"),
        css_dla("style.css", b_lewy, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość: 500px (lewy, środkowy), 250px (prawy górny, dolny), 150px dla selektora img",
    wszystkie(
        css_dla("style.css", b_lewy, "height", "500px"),
        css_dla("style.css", b_srodkowy, "height", "500px"),
        css_dla("style.css", b_prawy_gorny, "height", "250px"),
        css_dla("style.css", b_prawy_dolny, "height", "250px"),
        css("style.css", "img", "height", "150px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: 30% (lewy, środkowy) oraz 40% (oba panele prawe)",
    wszystkie(
        css_dla("style.css", b_lewy, "width", "30%", akceptuj_flex_grid=True),
        css_dla("style.css", b_srodkowy, "width", "30%", akceptuj_flex_grid=True),
        ktorykolwiek(
            wszystkie(
                css_dla("style.css", b_prawy_gorny, "width", "40%", akceptuj_flex_grid=True),
                css_dla("style.css", b_prawy_dolny, "width", "40%", akceptuj_flex_grid=True),
            ),
            css_dla("style.css", rodzic(b_prawy_gorny), "width", "40%", akceptuj_flex_grid=True),
        ),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka: baner, stopka, środkowy, selektor elementu h3",
    wszystkie(
        css_dla("style.css", b_baner, "text-align", "center"),
        css_dla("style.css", b_stopka, "text-align", "center"),
        css_dla("style.css", b_srodkowy, "text-align", "center"),
        css("style.css", "h3", "text-align", "center"),
    ),
)

kryterium(
    "R.4.7",
    "Padding: 10px (baner, stopka), 5px (img) oraz margin 10px (selektor elementu input)",
    wszystkie(
        css_dla("style.css", b_baner, "padding", "10px"),
        css_dla("style.css", b_stopka, "padding", "10px"),
        css("style.css", "img", "padding", "5px"),
        css("style.css", "input", "margin", "10px"),
    ),
)

kryterium(
    "R.4.8",
    "Obramowanie obrazu: 1px dotted #004D40",
    css("style.css", "img", "border", "1px dotted #004D40"),
)

kryterium(
    "R.4.9",
    "Zaokrąglenie rogów obrazu: border-radius 5px",
    css("style.css", "img", "border-radius", "5px"),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Połączenie z bazą biblioteka na localhost (root, bez hasła) i brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_ok(s_post),
        php_polaczenie("biblioteka.php", "biblioteka", wymagaj_localhost_root=True),
    ),
)

kryterium(
    "R.5.2",
    "Ostatnią operacją na bazie jest zamknięcie połączenia",
    wszystkie(
        php_zamkniecie("biblioteka.php"),
        # po ostatnim zamknięciu połączenia nie ma już zapytań ani odczytu wyników
        kod_php("biblioteka.php", r"(mysqli_close\s*\(|->\s*close\s*\(|=\s*null\s*;)(?!.*(mysqli_(query|fetch\w*)|->\s*(query|fetch\w*|execute))\s*\()"),
    ),
)

kryterium(
    "R.5.3",
    "Skrypt 1 wyświetla imiona i nazwiska autorów zwrócone zapytaniem 1",
    # drugi raz po dodaniu autora do bazy
    wszystkie(_autorzy_w_kolejnosci(b_lewy, AUTORZY), _autorzy_w_kolejnosci(b_lewy2, AUTORZY2)),
)

kryterium(
    "R.5.4",
    "Skrypt 1 generuje 10 elementów listy z wykorzystaniem pętli",
    wszystkie(
        html_wartosci(b_lewy, "ol > li", AUTORZY, kolejnosc=False),
        html_wartosci(b_lewy2, "ol > li", AUTORZY2, kolejnosc=False),
        kod_php("biblioteka.php", r"\b(?:while|foreach|for)\s*\("),
    ),
)

kryterium(
    "R.5.5",
    "Skrypt 2 wyświetla 'Czytelnik <imie> <nazwisko> został(a) dodany do bazy danych'",
    html_tekst(b_prawy_dolny, None, "Czytelnik Anna Nowakowska został(a) dodany do bazy danych"),
)

kryterium(
    "R.5.6",
    "Skrypt 2 pobiera dane z tablicy odpowiadającej metodzie formularza ($_POST / $_GET / $_REQUEST)",
    _tablica_formularza(),
)

kryterium("R.5.7", "Skrypt 2 dodaje do tabeli czytelnicy nowy rekord z danymi z formularza", _nowy_czytelnik("Anna", "Nowakowska", "654321"))

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
