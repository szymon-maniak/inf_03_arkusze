import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-01-04", baza="terminarz", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy terminarz udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: niepowtarzające się wpisy z pierwszych 7 dni lipca, niepuste (2 dane: Projekt z programowania, Weterynarz - Brutus)",
    wszystkie(
        zapytanie(1, wierszy=2, kolumn=1, warunek_wierszy=lambda w: ({r[0] for r in w} == {"Projekt z programowania", "Weterynarz - Brutus"}, f"wpisy: {[r[0] for r in w]}")),
        zapytanie_jak_wzor(
            1,
            "SELECT DISTINCT wpis FROM zadania WHERE dataZadania BETWEEN '2020-07-01' AND '2020-07-07' AND wpis <> ''",
            przed="UPDATE zadania SET wpis = 'Basen' WHERE dataZadania IN ('2020-07-03', '2020-07-05'); "
            "UPDATE zadania SET wpis = 'Kino' WHERE dataZadania IN ('2020-07-08', '2020-08-02')",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: dataZadania i wpis dla zadań z lipca (31 rekordów)",
    wszystkie(
        zapytanie(2, wierszy=31, kolumn=2, nazwy_kolumn=["dataZadania", "wpis"], warunek_wierszy=lambda w: (all(str(r[0]).startswith("2020-07-") for r in w), "rekordy nie są jedynie z lipca")),
        zapytanie_jak_wzor(
            2,
            "SELECT dataZadania, wpis FROM zadania WHERE miesiac = 'lipiec'",
            przed="INSERT INTO zadania (dataZadania, wpis, miesiac, rok) VALUES ('2020-06-30', 'Egzamin', 'czerwiec', 2020), ('2020-07-15', 'Egzamin', 'lipiec', 2020)",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: miesiac i wpis dla wpisów na literę 'S' (lipiec Szczepienie, sierpien Sopot, sierpien Sopot)",
    wszystkie(
        zapytanie(3, wierszy=3, kolumn=2, wszystkie_wiersze=[("lipiec", "Szczepienie"), ("sierpien", "Sopot"), ("sierpien", "Sopot")], kolejnosc=False),
        zapytanie_jak_wzor(
            3,
            "SELECT miesiac, wpis FROM zadania WHERE wpis LIKE 'S%'",
            przed="INSERT INTO zadania (dataZadania, wpis, miesiac, rok) VALUES ('2020-09-01', 'Spotkanie', 'wrzesien', 2020), ('2020-09-02', 'Kino w Sopocie', 'wrzesien', 2020)",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: aktualizacja wpisu dla 2020-07-18 na 'Wycieczka nad morze'",
    wszystkie(
        zapytanie(4, sql_zawiera=r"UPDATE\s+`?zadania`?"),
        sql_sprawdz("SELECT wpis FROM zadania WHERE dataZadania = '2020-07-18'", wierszy=1, wartosc="Wycieczka nad morze"),
        zapytanie_jak_wzor(
            4,
            "UPDATE zadania SET wpis = 'Wycieczka nad morze' WHERE dataZadania = '2020-07-18'",
            przed="UPDATE zadania SET dataZadania = '2020-07-18' WHERE id = 40; UPDATE zadania SET wpis = 'Kino' WHERE id = 18",
        ),
    ),
)

# Strona kalendarz.php
S = "kalendarz.php"
s_get = pobierz_php(S)
b_header = blok(s_get, selektor="header")
b_baner1 = blok(s_get, selektor="header > section, header > div", indeks=0)
b_baner2 = blok(s_get, selektor="header > section, header > div", indeks=1)
b_glowny = blok(s_get, selektor="body > section, body > main, body > div, body > article", zawiera_selektor="div > h6")
b_stopka = blok(s_get, selektor="footer")
_bloki_kal = b_glowny.tag.find_all("div", recursive=False) if b_glowny.tag is not None else []
b_kal = [ElementRef(s_get, b, "blok kalendarza") for b in _bloki_kal[:2] + _bloki_kal[-1:]] or [ElementRef(s_get, None, "blok kalendarza")]


def _nazwy_znaczace():
    """Odrzuca nazwy zmiennych i funkcji PHP typu $a, $x, $x1 (dozwolone: licznik pętli i wyjątek)."""
    nazwy = re.findall(r"\$(\w+)|\bfunction\s+(\w+)", sprawdzarka._wyciagnij_kod_php(S) or "")
    zle = sorted({n for para in nazwy for n in para if re.fullmatch(r"[A-Za-z_]\d*", n)} - set("ijke"))
    return not zle, f"nic nieznaczące nazwy: {', '.join(zle)}"


# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Plik logo1.png: wysokość 140 px, szerokość 175 px (±5 px)", obraz("logo1.png", 175, 140, tolerancja=5))
kryterium("R.2.2", "kalendarz.php: HTML5, lang='pl', kodowanie znaków", wszystkie(plik_istnieje(S), html5(s_get)))
kryterium("R.2.3", "Tytuł strony 'Zadania na lipiec'", html_tytul(s_get, "Zadania na lipiec"))
kryterium(
    "R.2.4",
    "Układ: 2 bloki banera, blok główny i stopka (znaczniki sekcji)",
    wszystkie((b_baner1.tag is not None and b_baner2.tag is not None and b_baner1.tag is not b_baner2.tag, "brak dwóch bloków banera"), (b_glowny.tag is not None, "brak bloku głównego"), html_semantyczne(s_get, ["footer"])),
)
kryterium("R.2.5", "W banerze drugim h1 'TERMINARZ'", html_tekst(b_baner2, "h1", "TERMINARZ"))
kryterium(
    "R.2.6",
    "W banerze drugim paragraf rozpoczynający się od 'najbliższe zadania:'; w stopce paragraf z numerem zdającego",
    wszystkie(
        (b_baner2.tag is not None and any(normalizuj_tekst(p.get_text(" ", strip=True)).startswith("najblizsze zadania:") for p in b_baner2.tag.select("p")), "paragraf w banerze drugim nie zaczyna się od 'najbliższe zadania:'"),
        html_podpis(b_stopka, "p", "Stronę wykonał:"),
    ),
)
kryterium("R.2.7", "W pierwszym bloku banera logo1.png z alt='lipiec'", html_atrybut(b_baner1, "img[src='logo1.png']", "alt", "lipiec"))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu (bez bloku głównego i bloków kalendarza)")
kryterium("R.3.2", "Odnośnik 'Terminarz na sierpień' otwiera sierpien.html", wszystkie(plik_istnieje("sierpien.html"), html_link(s_get, href="sierpien.html", tekst="Terminarz na sierpień")))
kryterium("R.3.3", "Działające połączenie z styl6.css, formatowanie jedynie z tego arkusza", html_arkusz_css(s_get, "styl6.css", tylko_zewnetrzny=True, sprawdz_selektory=True))

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Verdana", css("styl6.css", "*", "font-family", "Verdana"))
kryterium(
    "R.4.2",
    "Tło #6F79A8: oba bloki banera i stopka",
    wszystkie(css_dla("styl6.css", b_baner1, "background-color", "#6F79A8"), css_dla("styl6.css", b_baner2, "background-color", "#6F79A8"), css_dla("styl6.css", b_stopka, "background-color", "#6F79A8")),
)
kryterium(
    "R.4.3",
    "Biały kolor czcionki: oba bloki banera i stopka",
    wszystkie(css_dla("styl6.css", b_baner1, "color", "white"), css_dla("styl6.css", b_baner2, "color", "white"), css_dla("styl6.css", b_stopka, "color", "white")),
)
kryterium("R.4.4", "Szerokość bloków banera: pierwszy 30%, drugi 70%", wszystkie(css_dla("styl6.css", b_baner1, "width", "30%", akceptuj_flex_grid=True), css_dla("styl6.css", b_baner2, "width", "70%", akceptuj_flex_grid=True)))
kryterium("R.4.5", "Wysokość 140px: oba bloki banera", wszystkie(css_dla("styl6.css", b_baner1, "height", "140px"), css_dla("styl6.css", b_baner2, "height", "140px")))
kryterium("R.4.6", "Stopka: padding 5px", css_dla("styl6.css", b_stopka, "padding", "5px"))
kryterium("R.4.7", "Selektor h6: text-align center; stopka: text-align right", wszystkie(css("styl6.css", "h6", "text-align", "center"), css_dla("styl6.css", b_stopka, "text-align", "right")))
kryterium(
    "R.4.8",
    "Blok kalendarza: tło #9FA8DA, szerokość 160px, wysokość 85px, margin 5px, obramowanie 1px solid #6F79A8 (nie przez id bloku)",
    wszystkie(
        (bool(_bloki_kal), "brak wygenerowanych bloków kalendarza"),
        (bool(_bloki_kal) and not b_glowny.tag.select("div[id]"), "bloki kalendarza mają atrybut id (stylowanie przez id jest błędem)"),
        *(css_dla("styl6.css", b, "background-color", "#9FA8DA") for b in b_kal),
        *(css_dla("styl6.css", b, "width", "160px") for b in b_kal),
        *(css_dla("styl6.css", b, "height", "85px") for b in b_kal),
        *(css_dla("styl6.css", b, "margin", "5px") for b in b_kal),
        *(css_dla("styl6.css", b, "border", "1px solid #6F79A8") for b in b_kal),
    ),
)
kryterium("R.4.9", "Blok kalendarza: overflow hidden", wszystkie(*(css_dla("styl6.css", b, "overflow", "hidden") for b in b_kal)))
kryterium(
    "R.4.10",
    "Blok kalendarza po najechaniu: tło #6F79A8, kolor czcionki biały",
    wszystkie(
        *(css_dla("styl6.css", b, "background-color", "#6F79A8", pseudoklasa="hover") for b in b_kal),
        *(css_dla("styl6.css", b, "color", "white", pseudoklasa="hover") for b in b_kal),
    ),
)

# R.5 Skrypty PHP
kryterium("R.5.1", "Połączenie z serwerem bazy danych i wybór bazy terminarz", php_polaczenie(S, "terminarz"))
kryterium("R.5.2", "Ostatnią operacją na bazie jest zamknięcie połączenia", php_zamkniecie(S))
kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 1 lub skrypt 2 wysyła zapytanie 2",
    wszystkie(
        php_ok(s_get),
        ktorykolwiek(
            kod_php(S, r"SELECT\s+DISTINCT\s+`?wpis`?\s+FROM\s+`?zadania`?\s+WHERE"),
            kod_php(S, r"SELECT\s+`?dataZadania`?\s*,\s*`?wpis`?\s+FROM\s+`?zadania`?\s+WHERE\s+`?(miesiac|dataZadania)`?"),
        ),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla rozdzielone średnikiem i spacją wartości zwrócone zapytaniem",
    html_tekst(b_baner2, "p", "Projekt z programowania; Weterynarz - Brutus"),
)
kryterium(
    "R.5.5",
    "Skrypt 2 wyświetla w bloku głównym bloki (znaczniki sekcji) - liczba bloków odpowiada liczbie wierszy zwróconych zapytaniem (31)",
    html_element(b_glowny, "div", dokladnie=31),
)
kryterium(
    "R.5.6",
    "Skrypt 2 wyświetla datę zadania w nagłówku h6 oraz pole wpis w paragrafie",
    wszystkie(
        html_element(b_glowny, "div > h6", dokladnie=31),
        html_element(b_glowny, "div > p", dokladnie=31),
        sql_sprawdz(
            "SELECT dataZadania, wpis FROM zadania WHERE miesiac = 'lipiec' ORDER BY dataZadania",
            warunek_wierszy=lambda w: (
                sorted((d.find("h6").get_text(strip=True), d.find("p").get_text(strip=True)) for d in _bloki_kal) == sorted((str(r[0]), str(r[1]).strip()) for r in w),
                "bloki kalendarza nie zawierają dat w h6 i wpisów w paragrafach zgodnych z zapytaniem 2",
            ),
        ),
    ),
)
kryterium("R.5.7", "Znaczące nazewnictwo zmiennych w języku polskim lub angielskim (nazwy typu $a, $x są błędem)", wszystkie(php_zmienna(S), _nazwy_znaczace()))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
