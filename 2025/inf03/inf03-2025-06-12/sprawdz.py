import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2025-06-12", baza="medica", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy medica udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa, cena, opis wszystkich abonamentów (3 rekordy: Standard, Premium, Dziecko)",
    wszystkie(
        zapytanie(1, wierszy=3, kolumn=3, warunek_wierszy=lambda w: ({r[0] for r in w} == {"Standard", "Premium", "Dziecko"}, f"nazwy: {[r[0] for r in w]}")),
        zapytanie_jak_wzor(
            1, "SELECT nazwa, cena, opis FROM abonamenty", przed="INSERT INTO abonamenty (nazwa, cena, opis) VALUES ('Senior', 900, 'Test')"
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: średnia cena abonamentów zaokrąglona do 2 miejsc (alias Srednio_abonament) - 266,67",
    wszystkie(
        zapytanie(2, wierszy=1, kolumn=1, nazwy_kolumn=["Srednio_abonament"], wartosc=266.67),
        zapytanie_jak_wzor(2, "SELECT ROUND(AVG(cena), 2) FROM abonamenty", przed="UPDATE abonamenty SET cena = 777 WHERE id = 1"),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa abonamentu i cecha dla id = 1 (6 rekordów: Standard, cechy: Lekarz POZ, Endokrynolog, Kardiolog, Ginekolog, Urolog, Podstawowe badania laboratoryjne)",
    wszystkie(
        zapytanie(
            3,
            wierszy=6,
            kolumn=2,
            warunek_wierszy=lambda w: (
                {r[0] for r in w} == {"Standard"} and {r[1] for r in w} == {"Lekarz POZ", "Endokrynolog", "Kardiolog", "Ginekolog", "Urolog", "Podstawowe badania laboratoryjne"},
                f"wiersze: {w}",
            ),
        ),
        zapytanie_jak_wzor(
            3,
            "SELECT nazwa, cecha FROM abonamenty JOIN szczegolyabonamentu ON abonamenty.id = Abonamenty_id "
            "JOIN cechy ON cechy.id = Cechy_id WHERE abonamenty.id = 1",
            przed="UPDATE abonamenty SET nazwa = 'Zwykły' WHERE id = 1; UPDATE szczegolyabonamentu SET Abonamenty_id = 1 WHERE id = 8",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: nazwa i opis abonamentów ze słowami 'zdrowie' lub 'opieką' (2 rekordy: Standard, Dziecko)",
    wszystkie(
        zapytanie(4, wierszy=2, kolumn=2, warunek_wierszy=lambda w: ({r[0] for r in w} == {"Standard", "Dziecko"}, f"nazwy: {[r[0] for r in w]}")),
        zapytanie_jak_wzor(
            4,
            "SELECT nazwa, opis FROM abonamenty WHERE opis LIKE '%zdrowie%' OR opis LIKE '%opieką%'",
            przed="INSERT INTO abonamenty (nazwa, cena, opis) VALUES ('A', 1, 'Dbamy o zdrowie'), ('B', 1, 'zdrowie i sport'), "
            "('C', 1, 'Otaczamy opieką'), ('D', 1, 'opieką otaczamy dzieci'), ('E', 1, 'Zdrowy sen'), ('F', 1, 'Opieka medyczna')",
        ),
    ),
)

# Strona medica.php
S = "medica.php"
s_get = pobierz_php(S)
b_header = blok(s_get, selektor="header")
b_article = blok(s_get, selektor="article")
b_main = blok(s_get, selektor="main")
b_sek = [blok(s_get, selektor="main section", indeks=i) for i in range(3)]
b_footer = blok(s_get, selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Plik obraz2.png: dokładnie 32x32 px", obraz("obraz2.png", 32, 32))
kryterium("R.2.2", "medica.php: <!DOCTYPE HTML>, lang='pl', kodowanie znaków w head", wszystkie(plik_istnieje(S), html5(s_get)))
kryterium("R.2.3", "Tytuł strony 'Przychodnia Medica'", html_tytul(s_get, "Przychodnia Medica"))
kryterium(
    "R.2.4",
    "Semantyczny podział: header, article, main -> 3 x section, footer",
    wszystkie(html_semantyczne(s_get, ["header", "article", "main", "section", "footer"]), html_element(b_main, "section", dokladnie=3)),
)
kryterium(
    "R.2.5",
    "h1 'Abonamenty w przychodni Medica' w nagłówku; h2 'Standardowy' / 'Premium' / 'Dziecko' w sekcji; paragraf w stopce",
    wszystkie(
        html_tekst(b_header, "h1", "Abonamenty w przychodni Medica"),
        ktorykolwiek(*(html_tekst(b, "h2", t) for b in b_sek for t in ("Standardowy", "Premium", "Dziecko"))),
        html_element(b_footer, "p"),
    ),
)
kryterium("R.2.6", "W przynajmniej jednej sekcji jedna lista punktowana (ul, li)", ktorykolwiek(*(wszystkie(html_element(b, "ul", dokladnie=1), html_element(b, "ul li")) for b in b_sek)))
kryterium("R.2.7", "W stopce obraz obraz2.png z alt='przychodnia'", html_atrybut(b_footer, "img[src='obraz2.png']", "alt", "przychodnia"))
kryterium("R.2.8", "Favicon: obraz2.png", html_favicon(s_get, "obraz2.png"))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_get, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium("R.3.3", "Odnośnik 'Dowiedz się więcej' otwiera opis.html", wszystkie(plik_istnieje("opis.html"), html_link(s_get, href="opis.html", tekst="Dowiedz się więcej")))

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Georgia", css("styl.css", "*", "font-family", "Georgia"))
kryterium(
    "R.4.2",
    "Tło: nagłówek i stopka #1B5E20; trzy sekcje #00E676; artykuł - obraz obraz1.jpg",
    wszystkie(
        css_dla("styl.css", b_header, "background-color", "#1B5E20"),
        css_dla("styl.css", b_footer, "background-color", "#1B5E20"),
        *(css_dla("styl.css", b, "background-color", "#00E676") for b in b_sek),
        ktorykolwiek(
            css_dla("styl.css", b_article, "background-image", ['url("obraz1.jpg")', "url(obraz1.jpg)", "url('obraz1.jpg')"]),
            css_dla("styl.css", b_article, "background", ['url("obraz1.jpg")', "url(obraz1.jpg)", "url('obraz1.jpg')"]),
        ),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki: biały - nagłówek i stopka; DimGray - artykuł; #1B5E20 - trzy sekcje; artykuł: font-size 150%",
    wszystkie(
        css_dla("styl.css", b_header, "color", "white"),
        css_dla("styl.css", b_footer, "color", "white"),
        css_dla("styl.css", b_article, "color", "DimGray"),
        *(css_dla("styl.css", b, "color", "#1B5E20") for b in b_sek),
        css_dla("styl.css", b_article, "font-size", "150%"),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość: artykuł 350px, trzy sekcje 560px; szerokość trzech sekcji 28%",
    wszystkie(
        css_dla("styl.css", b_article, "height", "350px"),
        *(css_dla("styl.css", b, "height", "560px") for b in b_sek),
        *(css_dla("styl.css", b, "width", "28%", akceptuj_flex_grid=True) for b in b_sek),
    ),
)
kryterium(
    "R.4.5",
    "Nagłówki h2 i h3: kolor #1B5E20, text-align center, letter-spacing 3px, padding-top 20px",
    wszystkie(
        *(
            css("styl.css", sel, w, v)
            for sel in ("h2", "h3")
            for w, v in (("color", "#1B5E20"), ("text-align", "center"), ("letter-spacing", "3px"), ("padding-top", "20px"))
        )
    ),
)
kryterium(
    "R.4.6",
    "Trzy sekcje: border-radius 10px, box-shadow 8px 8px 6px DimGray",
    wszystkie(*(css_dla("styl.css", b, "border-radius", "10px") for b in b_sek), *(css_dla("styl.css", b, "box-shadow", "8px 8px 6px DimGray") for b in b_sek)),
)
kryterium(
    "R.4.7",
    "Padding 5px: nagłówek i stopka; margin 2%: trzy sekcje",
    wszystkie(css_dla("styl.css", b_header, "padding", "5px"), css_dla("styl.css", b_footer, "padding", "5px"), *(css_dla("styl.css", b, "margin", "2%") for b in b_sek)),
)
kryterium("R.4.8", "text-align center: nagłówek i stopka; artykuł: paski przewijania (scroll lub auto)", wszystkie(css_dla("styl.css", b_header, "text-align", "center"), css_dla("styl.css", b_footer, "text-align", "center"), ktorykolwiek(css_dla("styl.css", b_article, "overflow", ["scroll", "auto"]), css_dla("styl.css", b_article, "overflow-y", ["scroll", "auto"]))))
kryterium(
    "R.4.9",
    "Lista punktowana: punktor - obraz obraz3.png (list-style-image)",
    ktorykolwiek(
        css("styl.css", "ul", "list-style-image", ['url("obraz3.png")', "url(obraz3.png)", "url('obraz3.png')"]),
        css("styl.css", "ul", "list-style", ['url("obraz3.png")', "url(obraz3.png)", "url('obraz3.png')"]),
        css("styl.css", "li", "list-style-image", ['url("obraz3.png")', "url(obraz3.png)", "url('obraz3.png')"]),
    ),
)
kryterium(
    "R.4.10",
    "Sekcja po najechaniu: tło #10EF84; paragraf po najechaniu: kolor czarny",
    wszystkie(css("styl.css", "section:hover", "background-color", "#10EF84"), css("styl.css", "p:hover", "color", "black")),
)

# R.5 Skrypty PHP
def _cechy_sekcji(nr_abonamentu, blok_sekcji):
    return sql_sprawdz(
        f"SELECT cecha FROM abonamenty JOIN szczegolyabonamentu ON abonamenty.id = Abonamenty_id JOIN cechy ON cechy.id = Cechy_id WHERE abonamenty.id = {nr_abonamentu}",
        warunek_wierszy=lambda w: (
            blok_sekcji.tag is not None and sorted(li.get_text(strip=True) for li in blok_sekcji.tag.select("ul li")) == sorted(str(r[0]).strip() for r in w) and len(w) > 0,
            f"lista w sekcji nie zawiera cech abonamentu {nr_abonamentu}",
        ),
    )


kryterium("R.5.1", "Połączenie z serwerem bazy danych i wybór bazy medica", php_polaczenie(S, "medica"))
kryterium("R.5.2", "Ostatnią operacją na bazie jest zamknięcie połączenia", php_zamkniecie(S))
kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 1 lub skrypt 2 wysyła zapytanie 3 (dla id 1, 2 lub 3)",
    wszystkie(
        php_ok(s_get),
        ktorykolwiek(
            kod_php(S, r"SELECT\s+`?nazwa`?\s*,\s*`?cena`?\s*,\s*`?opis`?\s+FROM\s+`?abonamenty`?"),
            kod_php(S, r"SELECT\s+`?nazwa`?\s*,\s*`?cecha`?\s+FROM\s+`?abonamenty`?\s+JOIN\s+`?szczegolyabonamentu`?.*WHERE\s+.*id\s*=\s*[123]"),
        ),
    ),
)
def _pakiety_ok(w):
    return wszystkie(
        (len(w) == 3, "oczekiwano 3 abonamentów"),
        *(html_tekst(b_article, None, f"Pakiet {nazwa} - cena {cena} zł") for nazwa, cena in w),
    )


kryterium(
    "R.5.4",
    "Skrypt 1 dla wszystkich wierszy wyświetla tekst 'Pakiet <nazwa> - cena <cena> zł'",
    sql_sprawdz("SELECT nazwa, cena FROM abonamenty", warunek_wierszy=_pakiety_ok),
)
kryterium(
    "R.5.5",
    "Skrypt 1 dla wszystkich zwróconych wierszy wyświetla opis pobrany z bazy danych",
    sql_sprawdz("SELECT opis FROM abonamenty", warunek_wierszy=lambda w: (b_article.tag is not None and all(normalizuj_tekst(r[0]) in normalizuj_tekst(b_article.tag.get_text(" ", strip=True)) for r in w), "w bloku artykułu brak opisów abonamentów")),
)
kryterium("R.5.6", "Skrypt 2: pierwsza sekcja - wiersze zwrócone zapytaniem dla abonamentu o id 1", _cechy_sekcji(1, b_sek[0]))
kryterium("R.5.7", "Skrypt 2: druga sekcja - wiersze zwrócone zapytaniem dla abonamentu o id 2", _cechy_sekcji(2, b_sek[1]))
kryterium("R.5.8", "Skrypt 2: trzecia sekcja - wiersze zwrócone zapytaniem dla abonamentu o id 3", _cechy_sekcji(3, b_sek[2]))


def _tylko_cechy():
    """Czy treścią każdego elementu listy w sekcjach jest sama cecha (bez nazwy abonamentu)?"""
    cechy = {normalizuj_tekst(c) for (c,) in sql_wiersze("SELECT cecha FROM cechy")}
    elementy = [li.get_text(" ", strip=True) for b in b_sek if b.tag is not None for li in b.tag.select("ul li")]
    inne = [e for e in elementy if normalizuj_tekst(e) not in cechy]
    return bool(elementy) and not inne, f"element listy to nie sama cecha: {inne[0]!r}" if inne else "w sekcjach brak elementów listy"


kryterium("R.5.9", "Skrypt 2 wyświetla wiersze w elemencie listy (tylko cecha)", _tylko_cechy())
kryterium("R.5.10", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
