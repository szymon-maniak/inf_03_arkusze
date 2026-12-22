import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("ee09-2022-01-07", baza="podroze", import_sql="podroze.sql", bez_komentarzy=True)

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
    wszystkie(
        zapytanie(
            1,
            wierszy=5,
            kolumn=2,
            nazwy_kolumn=["kierunek", "czas"],
            warunek_wierszy=lambda w: ({str(r[0]) for r in w} == {"Wieden", "Berlin", "Hamburg", "Monachium", "Zurych"}, "oczekiwano miast: Wieden, Berlin, Hamburg, Monachium, Zurych"),
        ),
        # inne loty bez wpisu w polu status_lotu
        zapytanie_jak_wzor(
            1,
            "SELECT kierunek, czas FROM przyloty WHERE status_lotu = ''",
            przed="UPDATE przyloty SET status_lotu = '' WHERE id = 1; UPDATE przyloty SET status_lotu = 'planowy' WHERE id = 5",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: kierunek i dzien z tabeli odloty dla samolotu typu 'Boening 787' (5 rekordów)",
    wszystkie(
        zapytanie(
            2,
            wierszy=5,
            kolumn=2,
            nazwy_kolumn=["kierunek", "dzien"],
            warunek_wierszy=lambda w: ({str(r[0]) for r in w} == {"Neapol", "ALICANTE", "Londyn LT", "Malta", "Wieden"}, "oczekiwano kierunków: Neapol, ALICANTE, Londyn LT, Malta, Wieden"),
            sql_zawiera=r"boening\s+787",
        ),
        # inne samoloty są typu Boening 787: bez relacji wynik się nie zgodzi
        zapytanie_jak_wzor(
            2,
            "SELECT kierunek, dzien FROM odloty JOIN samoloty ON odloty.samoloty_id = samoloty.id WHERE samoloty.typ = 'Boening 787'",
            przed="UPDATE samoloty SET typ = 'Boening 737' WHERE id = 1; UPDATE samoloty SET typ = 'Boening 787' WHERE id = 2; UPDATE odloty SET dzien = '2019-08-01' WHERE id = 3",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: nr_rejsu i kierunek z tabeli przyloty dla nr_rejsu zawierającego 'LX' (3 rekordy)",
    wszystkie(
        zapytanie(
            3,
            wierszy=3,
            kolumn=2,
            nazwy_kolumn=["nr_rejsu", "kierunek"],
            warunek_wierszy=lambda w: ({str(r[0]) for r in w} == {"LX3447", "LX5473", "LX5728"}, "oczekiwano rejsów: LX3447, LX5473, LX5728"),
        ),
        # ciąg LX także w środku i na końcu numeru
        zapytanie_jak_wzor(
            3,
            "SELECT nr_rejsu, kierunek FROM przyloty WHERE nr_rejsu LIKE '%LX%'",
            przed="UPDATE przyloty SET nr_rejsu = 'WLX3454' WHERE id = 1; UPDATE przyloty SET nr_rejsu = '9829LX' WHERE id = 5; UPDATE przyloty SET nr_rejsu = 'L3447X' WHERE id = 2",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: aktualizacja linii SWISS na SWISS2 w tabeli samoloty",
    wszystkie(
        zapytanie(4),
        # zmieniona tylko linia SWISS
        sql_sprawdz("SELECT id, linie FROM samoloty ORDER BY id", wszystkie_wiersze=[(1, "RYANAIR"), (2, "WIZZAIR"), (3, "SWISS2"), (4, "LUFTHANSA")]),
        zapytanie_jak_wzor(
            4,
            "UPDATE samoloty SET linie = 'SWISS2' WHERE linie = 'SWISS'",
            przed="UPDATE samoloty SET linie = 'SWISS' WHERE id IN (1, 4); UPDATE samoloty SET linie = 'RYANAIR' WHERE id = 3",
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
    "Plik serengeti.jpg przeskalowany z zachowaniem proporcji: szerokość 350 px, wysokość 233 px (±5 px), JPEG",
    wszystkie(
        obraz("serengeti.jpg", szerokosc=350, wysokosc=233, tolerancja_wys=5, format="JPEG"),
        obraz_z_oryginalu("serengeti.jpg"),
    ),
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
        (len({id(b.tag) for b in (b_baner, b_glowny, b_lewy, b_prawy, b_stopka)}) == 5, "treść nie jest podzielona na pięć osobnych bloków"),
    ),
)

kryterium(
    "R.2.6",
    "Nagłówki h2 w banerze, h3 w lewym i prawym oraz paragraf w bloku prawym",
    wszystkie(
        html_tekst(b_baner, "h2", "Galeria miejsc ciekawych"),
        html_tekst(b_lewy, "h3", "Przeglądaj zdjęcia"),
        html_tekst(b_prawy, "h3", "Obrazy w naszej galerii"),
        html_tekst(b_prawy, "p", re.compile(r"\w")),
    ),
)

kryterium(
    "R.2.7",
    "W bloku głównym lanzarotte.jpg (alt='galeria'), w prawym icon-off.png",
    wszystkie(
        html_znacznik(b_glowny, "img", {"src": "lanzarotte.jpg", "alt": "galeria"}),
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
    "W bloku prawym tabela 2×3 (<table>, <tr>, <td>): Europa, Azja, Afryka oraz 2, 2, 1",
    wszystkie(
        html_tabela(b_prawy, wierszy=2, kolumn=3, wymagaj_td=True),
        html_wiersze_tabeli(b_prawy, [("Europa", "Azja", "Afryka"), ("2", "2", "1")]),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'Odkryj więcej zdjęć' prowadzący do https://pixabay.com",
    html_link_zewnetrzny(b_prawy, "https://pixabay.com", tekst="Odkryj więcej zdjęć"),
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
        css_dla("styl7.css", b_lewy, "height", "40%", selektor_html="img", wszystkie=True),
        _brak_duplikatu_id_img(),
    ),
)

kryterium(
    "R.4.10",
    "Wszystkie miniatury :hover: obramowanie 1px solid white",
    css_dla("styl7.css", b_lewy, "border", "1px solid white", selektor_html="img", pseudoklasa=":hover", wszystkie=True),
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
    html_zdarzenie(b_lewy, "img", "onclick", istnieje_funkcja=True),
)

MINIATURY = ["lanzarotte", "pekin", "serengeti", "wenecja", "tajlandia"]
_obrazy = b_lewy.tag.find_parent("body").select("img") if b_lewy.tag is not None else []
_numery = {nazwa: nr for nr, img in enumerate(_obrazy) for nazwa in MINIATURY if b_lewy.tag in img.parents and (img.get("src") or "").endswith(f"{nazwa}.jpg")}


def _w_glownym_po_kliknieciu(nazwa):
    """Czy po kliknięciu miniatury w bloku głównym (przed miniaturami) jest tylko odpowiadający jej obraz?"""
    if nazwa not in _numery:
        return False, f"w bloku lewym brak miniatury {nazwa}.jpg"
    # w bloku głównym na początku jest lanzarotte.jpg, więc przed tą miniaturą trzeba kliknąć inną
    kolejne = ["pekin", nazwa] if nazwa == "lanzarotte" and "pekin" in _numery else [nazwa]
    strona = uruchom_js(s, [("klik", ("body img", _numery[n])) for n in kolejne])
    ok, powod = html_element(strona, "body img")
    if not ok:
        return False, powod
    glowny = ElementRef(strona, strona.soup.body.select_one("img").parent, "blok główny")
    return html_wartosci(glowny, "img", [re.compile(rf"(^|/){nazwa}\.jpg$")], atrybut="src")


po_kliknieciu = [_w_glownym_po_kliknieciu(nazwa) for nazwa in MINIATURY]

kryterium(
    "R.5.3",
    "Po kliknięciu na przynajmniej jednej miniaturze odpowiadający jej obraz wyświetla się w bloku głównym",
    # lanzarotte.jpg jest w bloku głównym od początku, więc nie świadczy o działaniu skryptu
    ktorykolwiek(*po_kliknieciu[1:]),
)

kryterium("R.5.4", "Kliknięcie jest obsłużone dla każdej z pięciu miniatur", wszystkie(*po_kliknieciu))

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
