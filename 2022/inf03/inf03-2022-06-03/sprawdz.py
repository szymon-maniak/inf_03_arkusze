import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2022-06-03", baza="wedkarstwo", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy wedkarstwo udokumentowany w pliku import.png")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: dodanie do zawody_wedkarskie rekordu (klucz automatycznie, 2, 4, 2021-09-28, Andrzej Nowak)",
    wszystkie(
        zapytanie(1, sql_zawiera=r"INSERT\s+INTO\s+`?zawody_wedkarskie`?"),
        sql_sprawdz("SELECT Karty_wedkarskie_id, Lowisko_id, data_zawodow, sedzia FROM zawody_wedkarskie WHERE sedzia = 'Andrzej Nowak'", wierszy=1, zawiera_wiersz=(2, 4, "2021-09-28", "Andrzej Nowak")),
        # następny wolny klucz główny to 77: nie może być wpisany na stałe w zapytaniu
        zapytanie_jak_wzor(
            1,
            "INSERT INTO zawody_wedkarskie (Karty_wedkarskie_id, Lowisko_id, data_zawodow, sedzia) VALUES (2, 4, '2021-09-28', 'Andrzej Nowak')",
            przed="ALTER TABLE zawody_wedkarskie AUTO_INCREMENT = 77",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: id i data_zawodow dla sędziego Krzysztofa Dobrowolskiego (1 rekord: 4, 2018-06-21)",
    wszystkie(
        zapytanie(2, wierszy=1, kolumn=2, pierwszy_wiersz=(4, "2018-06-21")),
        zapytanie_jak_wzor(
            2,
            "SELECT id, data_zawodow FROM zawody_wedkarskie WHERE sedzia = 'Krzysztof Dobrowolski'",
            przed="UPDATE zawody_wedkarskie SET sedzia = 'Krzysztof Dobrowolski' WHERE id = 2; UPDATE zawody_wedkarskie SET sedzia = 'Jan Kowalewski' WHERE id = 4",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: imie, nazwisko i punkty zwycięzcy zawodów o id 4 (1 rekord: Andrzej Nowak, 3)",
    wszystkie(
        zapytanie(3, wierszy=1, kolumn=3, pierwszy_wiersz=("Andrzej", "Nowak", 3)),
        # inny zwycięzca zawodów nr 4: identyfikator wędkarza nie może być wpisany na stałe
        zapytanie_jak_wzor(
            3,
            "SELECT imie, nazwisko, punkty FROM karty_wedkarskie JOIN zawody_wedkarskie ON karty_wedkarskie.id = zawody_wedkarskie.Karty_wedkarskie_id WHERE zawody_wedkarskie.id = 4",
            przed="UPDATE zawody_wedkarskie SET Karty_wedkarskie_id = 1 WHERE id = 4",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: zwiększenie o 2 punktów w karty_wedkarskie dla rekordu o id 1",
    wszystkie(
        zapytanie(4, sql_zawiera=r"UPDATE\s+`?karty_wedkarskie`?"),
        sql_sprawdz("SELECT id, punkty FROM karty_wedkarskie ORDER BY id", wszystkie_wiersze=[(1, 25), (2, 3)]),
        zapytanie_jak_wzor(4, "UPDATE karty_wedkarskie SET punkty = punkty + 2 WHERE id = 1", przed="UPDATE karty_wedkarskie SET punkty = 10 WHERE id = 1"),
    ),
)

# Strony i bloki
Z, P = "zawody.html", "zgloszenie.php"
b_lewy = blok(Z, zawiera_selektor="h1")
b_prawy = blok(Z, zawiera_selektor="img")
b_glowny = blok(Z, zawiera_selektor="ul")
b_stopka1 = blok(Z, zawiera_selektor="a[href='kwerendy.txt']")
b_stopka2 = blok(Z, zawiera_selektor="p")
_link = next((a for a in blok(Z, selektor="body").strona.soup.select("a") if (a.get("href") or "") == "kwerendy.txt"), None)
b_link = ElementRef(b_lewy.strona, _link, "odnośnik Pobierz")
KONTROLKI = "form input, form button"

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "zawody.jpg: odbity poziomo, wysokość 250 px, szerokość 251 px (±2 px)", wszystkie(obraz("zawody.jpg", szerokosc=251, wysokosc=250, tolerancja_szer=2), obraz_z_oryginalu("zawody.jpg", przeksztalcenie="odbicie_poziome")))
kryterium("R.2.2", "zawody.html: <!DOCTYPE HTML>, jawne kodowanie, język polski", wszystkie(plik_istnieje(Z), html5(Z)))
kryterium("R.2.3", "Tytuł strony 'Zawody wędkarskie'", html_tytul(Z, "Zawody wędkarskie"))
kryterium("R.2.4", "Układ: blok lewy, prawy, główny i dwa bloki stopki (znaczniki sekcji)", wszystkie(*((b.tag is not None, "brak jednego z bloków (lewy, prawy, główny, stopka 1, stopka 2)") for b in (b_lewy, b_prawy, b_glowny, b_stopka1, b_stopka2)), (len({id(b.tag) for b in (b_lewy, b_prawy, b_glowny, b_stopka1, b_stopka2)}) == 5, "bloki nie są osobne")))
kryterium(
    "R.2.5",
    "h1 'Zawody polskich wędkarzy' w bloku lewym; w głównym dwa h3: 'Łowiska' i 'Dodaj zawody wędkarskie'; w drugiej stopce akapit 'Stronę przygotował:' z numerem",
    wszystkie(html_tekst(b_lewy, "h1", "Zawody polskich wędkarzy"), html_element(b_glowny, "h3", dokladnie=2), html_tekst(b_glowny, "h3", ["Łowiska", "Dodaj zawody wędkarskie"]), html_podpis(b_stopka2, "p", "Stronę przygotował:")),
)
kryterium("R.2.6", "W bloku głównym lista punktowa z czterema elementami (ul, li)", wszystkie(html_element(b_glowny, "ul", dokladnie=1), html_wartosci(b_glowny, "ul li", ["Zalew Węgrowski", "Zbiornik Bukówka", "Jeziorko Bartbetowskie", "Warta-Obrzycko"], dokladnie=False)))
kryterium("R.2.7", "W bloku prawym obraz zawody.jpg z alt='wędkowanie'", html_atrybut(b_prawy, "img[src='zawody.jpg']", "alt", "wędkowanie"))
kryterium(
    "R.2.8",
    "W bloku głównym formularz z trzema polami edycyjnymi i dwoma przyciskami",
    wszystkie(html_element(b_glowny, "form input:not([type=reset]):not([type=submit]):not([type=button])", dokladnie=3), html_element(b_glowny, "form input[type=reset], form input[type=submit], form input[type=button], form button", dokladnie=2)),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium("R.3.2", "Odnośnik 'Pobierz' otwiera lub pobiera plik kwerendy.txt", wszystkie(html_link(Z, href="kwerendy.txt", tekst="Pobierz"), plik_istnieje("kwerendy.txt")))
kryterium("R.3.3", "Jedno pole edycyjne typu numerycznego, drugie typu date", wszystkie(html_element(Z, "form input[type=number]", dokladnie=1), html_element(Z, "form input[type=date]", dokladnie=1)))
kryterium("R.3.4", "Jeden przycisk czyści dane formularza (reset), drugi wysyła dane (submit)", wszystkie(html_element(Z, "form input[type=reset], form button[type=reset]"), html_przycisk_submit(Z)))
kryterium("R.3.5", "Formularz wysyła dane metodą POST do skryptu zgloszenie.php", wszystkie(html_formularz(Z, metoda="post"), html_atrybut(Z, "form", "action", "zgloszenie.php")))
kryterium("R.3.6", "Działające połączenie z styl3.css, formatowanie jedynie z tego arkusza", html_arkusz_css(Z, "styl3.css", tylko_zewnetrzny=True, sprawdz_selektory=True))

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Verdana (pierwsza)", css("styl3.css", "*", "font-family", "Verdana"))
kryterium(
    "R.4.2",
    "Tło SeaGreen: bloki lewy, prawy i obie stopki; MintCream: blok główny i selektor a",
    wszystkie(*(css_dla("styl3.css", b, "background-color", "SeaGreen") for b in (b_lewy, b_prawy, b_stopka1, b_stopka2)), css_dla("styl3.css", b_glowny, "background-color", "MintCream"), css("styl3.css", "a", "background-color", "MintCream")),
)
kryterium("R.4.3", "Biały kolor czcionki: bloki lewy, prawy i obie stopki; SeaGreen: odnośnik", wszystkie(*(css_dla("styl3.css", b, "color", "white") for b in (b_lewy, b_prawy, b_stopka1, b_stopka2)), css("styl3.css", "a", "color", "SeaGreen")))
kryterium("R.4.4", "Szerokość: lewy 75%, prawy 25%, obie stopki 50%", wszystkie(css_dla("styl3.css", b_lewy, "width", "75%", akceptuj_flex_grid=True), css_dla("styl3.css", b_prawy, "width", "25%", akceptuj_flex_grid=True), css_dla("styl3.css", b_stopka1, "width", "50%", akceptuj_flex_grid=True), css_dla("styl3.css", b_stopka2, "width", "50%", akceptuj_flex_grid=True)))
kryterium("R.4.5", "Wysokość: lewy i prawy 260px, obie stopki 70px", wszystkie(css_dla("styl3.css", b_lewy, "height", "260px"), css_dla("styl3.css", b_prawy, "height", "260px"), css_dla("styl3.css", b_stopka1, "height", "70px"), css_dla("styl3.css", b_stopka2, "height", "70px")))
kryterium("R.4.6", "Interlinia (line-height): blok lewy i prawy 150px; odnośnik 70px", wszystkie(css_dla("styl3.css", b_lewy, "line-height", "150px"), css_dla("styl3.css", b_prawy, "line-height", "150px"), css("styl3.css", "a", "line-height", "70px")))
kryterium("R.4.7", "Padding: blok główny 80px, odnośnik 15px; margin-bottom 20px dla wszystkich kontrolek", wszystkie(css_dla("styl3.css", b_glowny, "padding", "80px"), css("styl3.css", "a", "padding", "15px"), css_dla("styl3.css", Z, "margin-bottom", "20px", selektor_html=KONTROLKI, wszystkie=True)))
kryterium("R.4.8", "text-align: prawy right, obie stopki center; font-size 160%: lewy i prawy", wszystkie(css_dla("styl3.css", b_prawy, "text-align", "right"), css_dla("styl3.css", b_stopka1, "text-align", "center"), css_dla("styl3.css", b_stopka2, "text-align", "center"), css_dla("styl3.css", b_lewy, "font-size", "160%"), css_dla("styl3.css", b_prawy, "font-size", "160%")))
kryterium("R.4.9", "Selektor img: box-shadow 15px 15px 10px DimGray", css("styl3.css", "img", "box-shadow", "15px 15px 10px DimGray"))
kryterium("R.4.10", "Odnośnik: bez podkreślenia", css("styl3.css", "a", "text-decoration", ["none", "underline none"]))

# R.5 Skrypt PHP
ZAWODY = "SELECT id, Karty_wedkarskie_id, Lowisko_id, data_zawodow, sedzia FROM zawody_wedkarskie ORDER BY id"
zawody_przed = sql_wiersze(ZAWODY)
s_post = wyslij_formularz(Z, ["2", "2030-01-02", "Testowy Sedzia"])
zawody_po = sql_wiersze(ZAWODY)
nowe_zawody = [wiersz for wiersz in zawody_po if wiersz not in zawody_przed]


def _tablica_formularza():
    """Czy skrypt odczytuje wszystkie pola formularza z tablicy odpowiadającej metodzie formularza?"""
    form = b_glowny.tag.select_one("form") if b_glowny.tag is not None else None
    pola = form.select("input:not([type=reset]):not([type=submit]):not([type=button])") if form is not None else []
    if not pola or not all(pole.get("name") for pole in pola):
        return False, "pola formularza nie mają atrybutu name"
    tablica = "POST" if (form.get("method") or "get").strip().lower() == "post" else "GET"
    return wszystkie(*(kod_php(P, rf"\$_(?:{tablica}|REQUEST)\s*\[\s*['\"]?{re.escape(pole['name'])}['\"]?\s*\]", bez_wielkosci=False) for pole in pola))


kryterium("R.5.1", "Połączenie z serwerem bazy danych i wybór bazy wedkarstwo", php_polaczenie(P, "wedkarstwo", wymagaj_localhost_root=True))
kryterium(
    "R.5.2",
    "Ostatnią operacją na bazie jest zamknięcie połączenia",
    wszystkie(
        php_zamkniecie(P),
        # po ostatnim zamknięciu połączenia nie ma już zapytań
        kod_php(P, r"(mysqli_close\s*\(|->\s*close\s*\(|=\s*null\s*;)(?!.*(mysqli_(query|fetch\w*)|->\s*(query|fetch\w*|execute))\s*\()"),
    ),
)
kryterium(
    "R.5.3",
    "Skrypt wysyła zmodyfikowane zapytanie 1 z danymi z formularza (Karty_wedkarskie_id = 0)",
    wszystkie(
        php_ok(s_post),
        kod_php(P, r"INSERT\s+INTO\s+`?zawody_wedkarskie`?.*\$"),
        ([str(wiersz[1]) for wiersz in nowe_zawody] == ["0"], f"Karty_wedkarskie_id w dodanych rekordach: {[wiersz[1] for wiersz in nowe_zawody]}, oczekiwano 0"),
    ),
)
kryterium("R.5.4", "Skrypt pobiera dane z tablicy odpowiadającej metodzie formularza ($_POST, $_GET, $_REQUEST)", _tablica_formularza())
kryterium(
    "R.5.5",
    "Skrypt dodaje rekord w tabeli zawody_wedkarskie (łowisko 2, data 2030-01-02, sędzia 'Testowy Sedzia')",
    (
        [tuple(map(str, wiersz[2:])) for wiersz in nowe_zawody] == [("2", "2030-01-02", "Testowy Sedzia")] and all(wiersz in zawody_po for wiersz in zawody_przed),
        f"nowe rekordy w tabeli zawody_wedkarskie: {[tuple(map(str, wiersz)) for wiersz in nowe_zawody]}",
    ),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
