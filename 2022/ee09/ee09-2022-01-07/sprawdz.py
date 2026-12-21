import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("ee09-2022-01-07", baza="podroze", import_sql="podroze.sql")

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z podroze.sql do bazy podroze udokumentowany plikiem egzamin.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: kierunek i czas z tabeli przyloty dla pustego status_lotu (5 rekordów)",
    zapytanie(
        1,
        wierszy=5,
        kolumn=2,
        nazwy_kolumn=["kierunek", "czas"],
        warunek_wierszy=lambda w: {str(r[0]) for r in w} == {"Wieden", "Berlin", "Hamburg", "Monachium", "Zurych"},
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: kierunek i dzien z tabeli odloty dla samolotu typu 'Boening 787' (5 rekordów)",
    zapytanie(
        2,
        wierszy=5,
        kolumn=2,
        nazwy_kolumn=["kierunek", "dzien"],
        warunek_wierszy=lambda w: {str(r[0]) for r in w} == {"Neapol", "ALICANTE", "Londyn LT", "Malta", "Wieden"},
        sql_zawiera=r"boening\s+787",
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: nr_rejsu i kierunek z tabeli przyloty dla nr_rejsu zawierającego 'LX' (3 rekordy)",
    zapytanie(
        3,
        wierszy=3,
        kolumn=2,
        nazwy_kolumn=["nr_rejsu", "kierunek"],
        warunek_wierszy=lambda w: {str(r[0]) for r in w} == {"LX3447", "LX5473", "LX5728"},
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: aktualizacja linii SWISS na SWISS2 w tabeli samoloty",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SELECT linie FROM samoloty WHERE id = 3",
            wartosc="SWISS2",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = "galeria.html"

b_baner = blok(s, zawiera_tekst="Galeria miejsc ciekawych")
b_glowny = blok(s, zawiera_selektor="img[alt='galeria']")
b_lewy = blok(s, zawiera_tekst="Przeglądaj zdjęcia")
b_prawy = blok(s, zawiera_tekst="Obrazy w naszej galerii")
b_stopka = blok(s, zawiera_tekst="Autor:")

kryterium(
    "R.2.1",
    "Plik serengeti.jpg przeskalowany z zachowaniem proporcji: 350×233 px (±5 px), JPEG",
    obraz("serengeti.jpg", szerokosc=350, wysokosc=233, tolerancja=5, format="JPEG"),
)

kryterium("R.2.2", "Witrynę zapisano w pliku galeria.html", plik_istnieje("galeria.html"))

kryterium("R.2.3", "Standard kodowania polskich znaków w galeria.html", html5(s, wymagaj_lang=False))

kryterium("R.2.4", "Tytuł strony: Galeria", html_tytul(s, "Galeria"))

kryterium(
    "R.2.5",
    "Podział strony na bloki: baner, główny, lewy, prawy i stopka",
    wszystkie(
        html_element(b_baner, "h2"),
        html_element(b_glowny, "img"),
        html_element(b_lewy, "h3"),
        html_element(b_prawy, "table"),
        html_tekst(b_stopka, None, "Autor:"),
    ),
)

kryterium(
    "R.2.6",
    "Nagłówki h2 w banerze, h3 w lewym i prawym oraz paragraf",
    wszystkie(
        html_tekst(b_baner, "h2", "Galeria miejsc ciekawych"),
        html_tekst(b_lewy, "h3", "Przeglądaj zdjęcia"),
        html_tekst(b_prawy, "h3", "Obrazy w naszej galerii"),
        html_element(s, "p", min_ile=1),
    ),
)

kryterium(
    "R.2.7",
    "W bloku głównym lanzarotte.jpg (alt='galeria'), w prawym icon-off.png",
    wszystkie(
        html_atrybut(b_glowny, "img", "src", "lanzarotte.jpg"),
        html_atrybut(b_glowny, "img[src='lanzarotte.jpg']", "alt", "galeria"),
        html_atrybut(b_prawy, "img", "src", "icon-off.png"),
    ),
)

kryterium(
    "R.2.8",
    "W bloku lewym 5 zdjęć (lanzarotte, pekin, serengeti, wenecja, tajlandia) z alt równym nazwie pliku",
    wszystkie(
        html_element(b_lewy, "img", dokladnie=5),
        html_atrybut(b_lewy, "img[src='lanzarotte.jpg']", "alt", ["lanzarotte", "lanzarotte.jpg"]),
        html_atrybut(b_lewy, "img[src='pekin.jpg']", "alt", ["pekin", "pekin.jpg"]),
        html_atrybut(b_lewy, "img[src='serengeti.jpg']", "alt", ["serengeti", "serengeti.jpg"]),
        html_atrybut(b_lewy, "img[src='wenecja.jpg']", "alt", ["wenecja", "wenecja.jpg"]),
        html_atrybut(b_lewy, "img[src='tajlandia.jpg']", "alt", ["tajlandia", "tajlandia.jpg"]),
    ),
)

kryterium(
    "R.2.9",
    "W bloku prawym tabela 2×3 (<table>, <tr>, <td>)",
    html_tabela(b_prawy, wierszy=2, kolumn=3, wymagaj_td=True),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'Odkryj więcej zdjęć' prowadzący do https://pixabay.com",
    wszystkie(
        html_tekst(b_prawy, "a[href^='https://pixabay.com']", "Odkryj więcej zdjęć"),
        html_element(b_prawy, "a[href^='https://pixabay.com']"),
    ),
)

kryterium(
    "R.3.3",
    "Odnośnik otwiera się w osobnej karcie przeglądarki (target='_blank')",
    html_atrybut(b_prawy, "a[href*='pixabay.com']", "target", "_blank"),
)

kryterium(
    "R.3.4",
    "Zewnętrzny arkusz styl7.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl7.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

_NIEBIESKIE = [
    "blue",
    "darkblue",
    "mediumblue",
    "navy",
    "royalblue",
    "dodgerblue",
    "steelblue",
    "deepskyblue",
    "cornflowerblue",
    "cadetblue",
    "skyblue",
    "lightblue",
    "midnightblue",
    "slateblue",
    "rgb(0, 0, 255)",
    "rgb(70, 130, 180)",
    "#0000ff",
    "#00f",
    "#4682b4",
]
_OBRAM_DASHED_NIEB = [f"1px dashed {k}" for k in _NIEBIESKIE]

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Helvetica",
    css("styl7.css", ["*", "body", "html"], "font-family", "Helvetica"),
)

kryterium(
    "R.4.2",
    "Tło: rgb(70, 130, 180) (baner, stopka, lewy, prawy) oraz rgb(176, 196, 222) (główny)",
    wszystkie(
        css_dla("styl7.css", b_baner, "background-color", "rgb(70, 130, 180)"),
        css_dla("styl7.css", b_stopka, "background-color", "rgb(70, 130, 180)"),
        css_dla("styl7.css", b_lewy, "background-color", "rgb(70, 130, 180)"),
        css_dla("styl7.css", b_prawy, "background-color", "rgb(70, 130, 180)"),
        css_dla("styl7.css", b_glowny, "background-color", "rgb(176, 196, 222)"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera, lewego, prawego i stopki",
    wszystkie(
        css_dla("styl7.css", b_baner, "color", "white"),
        css_dla("styl7.css", b_lewy, "color", "white"),
        css_dla("styl7.css", b_prawy, "color", "white"),
        css_dla("styl7.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość: 30px (baner, stopka) oraz 300px (lewy, prawy)",
    wszystkie(
        css_dla("styl7.css", b_baner, "height", "30px"),
        css_dla("styl7.css", b_stopka, "height", "30px"),
        css_dla("styl7.css", b_lewy, "height", "300px"),
        css_dla("styl7.css", b_prawy, "height", "300px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: lewy 80%, prawy 20%",
    wszystkie(
        css_dla("styl7.css", b_lewy, "width", "80%", akceptuj_flex_grid=True),
        css_dla("styl7.css", b_prawy, "width", "20%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla banera, stopki i bloku głównego",
    wszystkie(
        css_dla("styl7.css", b_baner, "text-align", "center"),
        css_dla("styl7.css", b_stopka, "text-align", "center"),
        css_dla("styl7.css", b_glowny, "text-align", "center"),
    ),
)

kryterium("R.4.7", "Padding 50px dla bloku głównego", css_dla("styl7.css", b_glowny, "padding", "50px"))

kryterium(
    "R.4.8",
    "Zdjęcie w bloku głównym: padding 3px, border 1px dashed niebieskie, border-radius 10px",
    wszystkie(
        css_dla("styl7.css", b_glowny, "padding", "3px", selektor_html="img"),
        css_dla("styl7.css", b_glowny, "border", _OBRAM_DASHED_NIEB, selektor_html="img"),
        css_dla("styl7.css", b_glowny, "border-radius", "10px", selektor_html="img"),
    ),
)

def _brak_duplikatu_id_img():
    strona, korzen, blad = sprawdzarka._korzen_dom(b_lewy)
    if blad:
        return False, blad
    ids = [img.get("id") for img in korzen.select("img") if img.get("id")]
    if len(ids) != len(set(ids)):
        return False, f"zduplikowane id na zdjęciach w bloku lewym: {ids}"
    return True, ""

kryterium(
    "R.4.9",
    "Wszystkie zdjęcia w bloku lewym (bez duplikowania id): wysokość 40%",
    wszystkie(
        css_dla("styl7.css", b_lewy, "height", "40%", selektor_html="img"),
        _brak_duplikatu_id_img(),
    ),
)

kryterium(
    "R.4.10",
    "Miniatury :hover: obramowanie 1px solid white",
    css_dla("styl7.css", b_lewy, "border", "1px solid white", selektor_html="img", pseudoklasa=":hover"),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt JavaScript
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Skrypt JavaScript istnieje i zawiera instrukcje JS",
    wszystkie(html_skrypt(s), js_istnieje(s)),
)

kryterium(
    "R.5.2",
    "Dla zdarzenia kliknięcia obrazu przypisano funkcję JavaScript",
    html_zdarzenie(s, "img", "onclick"),
)

recznie("R.5.3", "Po kliknięciu na przynajmniej jednej miniaturze odpowiadający obraz wyświetla się w bloku głównym")
recznie("R.5.4", "Kliknięcie jest obsłużone dla każdej z pięciu miniatur")

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
