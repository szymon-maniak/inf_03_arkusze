import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("ee09-2022-06-01", baza="forumpsy", import_sql="baza.sql")


def _ile(sql):
    """Zwraca liczbę z zapytania kontrolnego (SELECT COUNT(*) ...) lub None."""
    try:
        with sprawdzarka._stan.conn.cursor() as cur:
            cur.execute(sql)
            return cur.fetchone()[0]
    except Exception:
        return None


# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza.sql do bazy forumpsy udokumentowany plikiem import.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: INSERT do odpowiedzi (Pytania_id=1, konta_id=5, odpowiedź 'Przyda Ci się także wysoki stół, na którym postawisz pieska.')",
    wszystkie(
        zapytanie(1, sql_zawiera=[r"INSERT\s+INTO\s+`?odpowiedzi`?"]),
        sql_sprawdz(
            "SELECT Pytania_id, konta_id, odpowiedz FROM odpowiedzi "
            "WHERE odpowiedz = 'Przyda Ci się także wysoki stół, na którym postawisz pieska.'",
            wierszy=1,
            zawiera_wiersz=(1, 5, "Przyda Ci się także wysoki stół, na którym postawisz pieska."),
        ),
    ),
)

_rok = __import__("datetime").date.today().year


def _lata(w):
    oczekiwane = {"Jacek": _rok - 2019, "Tomek": _rok - 2016, "Monika": _rok - 2020}
    akt = {str(r[0]): int(r[1]) for r in w}
    if akt != oczekiwane:
        return False, f"wynik {akt}, oczekiwano {oczekiwane}"
    return True, ""


kryterium(
    "R.1.4",
    "Zapytanie 2: nick i latNaForum (bieżący rok - rejestracja) dla Jacek, Tomek, Monika (3 rekordy)",
    zapytanie(
        2,
        wierszy=3,
        kolumn=2,
        nazwy_kolumn=["nick", "latNaForum"],
        warunek_wierszy=_lata,
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: nick, postow, pytanie dla pytania o id 1 (Jacek, 50, 'Mam pytanie w jaki sposób dbać ...')",
    zapytanie(
        3,
        wierszy=1,
        kolumn=3,
        nazwy_kolumn=["nick", "postow", "pytanie"],
        warunek_wierszy=lambda w: (
            (str(w[0][0]), int(w[0][1])) == ("Jacek", 50) and str(w[0][2]).startswith("Mam pytanie w jaki sposób dbać"),
            f"wiersz {w[0]}",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: id, odpowiedz i nick dla pytania o id 1 (rekordy o id 1, 2, 3)",
    zapytanie(
        4,
        min_wierszy=3,
        kolumn=3,
        nazwy_kolumn=["id", "odpowiedz", "nick"],
        warunek_wierszy=lambda w: (
            {1, 2, 3} <= {int(r[0]) for r in w},
            f"brak rekordów o id 1, 2, 3 (jest {sorted(int(r[0]) for r in w)})",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

TEKST_TEST = "Testowa odpowiedz sprawdzarki 9271"

s = pobierz_php("index.php")
ile_przed_pustego = _ile("SELECT COUNT(*) FROM odpowiedzi")
s_pusty = wyslij_formularz("index.php", [""])
ile_po_pustym = _ile("SELECT COUNT(*) FROM odpowiedzi")
s_post = wyslij_formularz("index.php", [TEKST_TEST])

b_baner = blok(s, zawiera_selektor="h1")
b_lewy = blok(s, zawiera_selektor="video")
b_prawy = blok(s, zawiera_selektor="textarea")
b_stopka = blok(s, zawiera_tekst="Autor:")
b_lewy_post = blok(s_post, zawiera_selektor="video")
b_prawy_post = blok(s_post, zawiera_selektor="textarea")

SEL_PRZYCISK = "input[type='submit'], button, input[type='button']"

kryterium(
    "R.2.1",
    "Avatar: 100×100 px, przezroczyste tło, format obsługujący przezroczystość (PNG/GIF/WebP)",
    ktorykolwiek(
        obraz("Avatar.png", szerokosc=100, wysokosc=100, przezroczyste=True, format="PNG"),
        obraz("Avatar.gif", szerokosc=100, wysokosc=100, przezroczyste=True, format="GIF"),
        obraz("Avatar.webp", szerokosc=100, wysokosc=100, przezroczyste=True, format="WEBP"),
    ),
)

kryterium("R.2.2", "Witrynę zapisano w pliku index.php", plik_istnieje("index.php"))

kryterium("R.2.3", "Kodowanie polskich znaków, <!DOCTYPE html> i język polski (lang='pl')", html5(s))

kryterium("R.2.4", "Tytuł strony: Forum o psach", html_tytul(s, "Forum o psach"))

kryterium(
    "R.2.5",
    "Podział na bloki (znaczniki sekcji): baner, lewy, prawy, stopka",
    wszystkie(
        html_element(s, "header, section, div, article, aside, main, nav", min_ile=2),
        html_element(b_baner, "h1"),
        html_element(b_lewy, "video"),
        html_element(b_prawy, "textarea"),
        html_tekst(b_stopka, None, "Autor:"),
        html_element(s, "footer"),
    ),
)

kryterium(
    "R.2.6",
    "Baner: h1 'Forum miłośników psów'; blok prawy: h2 'Odpowiedzi na pytanie' i co najmniej jeden paragraf",
    wszystkie(
        html_tekst(b_baner, "h1", "Forum miłośników psów"),
        html_tekst(b_prawy, "h2", "Odpowiedzi na pytanie"),
        html_element(s_post, "p", min_ile=1),
    ),
)

kryterium(
    "R.2.7",
    "W bloku prawym lista numerowana (<ol>, <li>)",
    wszystkie(
        html_element(b_prawy_post, "ol", min_ile=1),
        html_element(b_prawy_post, "ol li", min_ile=1),
    ),
)

kryterium(
    "R.2.8",
    "W bloku lewym obraz Avatar z tekstem alternatywnym 'Użytkownik forum'",
    wszystkie(
        html_atrybut(b_lewy, "img", "src", "Avatar.", zawiera=True),
        html_atrybut(b_lewy, "img", "alt", "Użytkownik forum"),
    ),
)

kryterium(
    "R.2.9",
    "W bloku prawym formularz z polem wielowierszowym (<textarea>) i przyciskiem",
    wszystkie(
        html_element(b_prawy, "form textarea", min_ile=1),
        html_przycisk_submit(b_prawy, tekst="Dodaj odpowiedź"),
    ),
)

kryterium(
    "R.2.10",
    "W bloku lewym film video.mp4 (video + source lub src, object, embed)",
    ktorykolwiek(
        html_atrybut(b_lewy, "video source", "src", "video.mp4"),
        html_atrybut(b_lewy, "video", "src", "video.mp4"),
        html_atrybut(b_lewy, "object", "data", "video.mp4"),
        html_atrybut(b_lewy, "embed", "src", "video.mp4"),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu (baner, obok siebie lewy i prawy, stopka)")

kryterium(
    "R.3.2",
    "Odnośnik do http://mojestrony.pl/ otwierany w nowej karcie (target='_blank')",
    wszystkie(
        html_atrybut(b_stopka, "a", "href", "mojestrony.pl", zawiera=True),
        html_atrybut(b_stopka, "a", "target", "_blank"),
    ),
)

kryterium(
    "R.3.3",
    "Formularz wysyła dane metodą POST do tego samego pliku",
    html_formularz(b_prawy, metoda="post", ten_sam_plik=True),
)

kryterium(
    "R.3.4",
    "Pole wielowierszowe 4 wiersze (rows) i 40 kolumn (cols) oraz przycisk wysyłający formularz",
    wszystkie(
        html_atrybut(b_prawy, "textarea", "rows", "4"),
        html_atrybut(b_prawy, "textarea", "cols", "40"),
        html_przycisk_submit(b_prawy),
    ),
)

kryterium("R.3.5", "Video odtwarza się w pętli (loop)", html_atrybut(b_lewy, "video", "loop"))

kryterium("R.3.6", "Na filmie widoczne są przyciski sterujące (controls)", html_atrybut(b_lewy, "video", "controls"))

kryterium(
    "R.3.7",
    "W bloku prawym nicki osób publikujących odpowiedzi wyróżnione znacznikiem <em>",
    html_tekst(b_prawy_post, "ol li em", ["Anna", "Gosia", "Tomek"]),
)

kryterium(
    "R.3.8",
    "Zewnętrzny arkusz styl.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

_GRAD_BANER = [
    "linear-gradient(#97b498, #c8e6c9)",
    "linear-gradient(to bottom, #97b498, #c8e6c9)",
    "linear-gradient(180deg, #97b498, #c8e6c9)",
]
_GRAD_STOPKA = [
    "linear-gradient(#c8e6c9, #97b498)",
    "linear-gradient(to bottom, #c8e6c9, #97b498)",
    "linear-gradient(180deg, #c8e6c9, #97b498)",
]

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla wszystkich selektorów (*): Garamond, serif",
    css("styl.css", "*", "font-family", "Garamond, serif"),
)

kryterium(
    "R.4.2",
    "Tło #c8e6c9 dla bloku lewego i #97b498 dla przycisku",
    wszystkie(
        css_dla("styl.css", b_lewy, "background-color", "#c8e6c9"),
        css_dla("styl.css", b_prawy, "background-color", "#97b498", selektor_html=SEL_PRZYCISK),
    ),
)

kryterium(
    "R.4.3",
    "Gradient liniowy pionowy: baner #97b498 → #c8e6c9, stopka #c8e6c9 → #97b498",
    wszystkie(
        ktorykolwiek(
            css_dla("styl.css", b_baner, "background", _GRAD_BANER),
            css_dla("styl.css", b_baner, "background-image", _GRAD_BANER),
        ),
        ktorykolwiek(
            css_dla("styl.css", b_stopka, "background", _GRAD_STOPKA),
            css_dla("styl.css", b_stopka, "background-image", _GRAD_STOPKA),
        ),
    ),
)

kryterium(
    "R.4.4",
    "Biały kolor czcionki: baner, stopka, przycisk; #005005: blok lewy i prawy",
    wszystkie(
        css_dla("styl.css", b_baner, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white"),
        css_dla("styl.css", b_prawy, "color", "white", selektor_html=SEL_PRZYCISK),
        css_dla("styl.css", b_lewy, "color", "#005005"),
        css_dla("styl.css", b_prawy, "color", "#005005"),
    ),
)

kryterium(
    "R.4.5",
    "Wysokość 600px dla bloków lewego i prawego",
    wszystkie(
        css_dla("styl.css", b_lewy, "height", "600px"),
        css_dla("styl.css", b_prawy, "height", "600px"),
    ),
)

kryterium(
    "R.4.6",
    "Szerokość 40% (lewy), 60% (prawy), 100% dla selektora video/object/embed",
    wszystkie(
        css_dla("styl.css", b_lewy, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "width", "60%", akceptuj_flex_grid=True),
        css("styl.css", ["video", "object", "embed"], "width", "100%"),
    ),
)

kryterium("R.4.7", "Wyrównanie tekstu do środka dla banera", css_dla("styl.css", b_baner, "text-align", "center"))

kryterium(
    "R.4.8",
    "Padding: baner 5px, stopka 12px, selektor form: 10px (góra, dół) i 50px (lewo, prawo)",
    wszystkie(
        css_dla("styl.css", b_baner, "padding", "5px"),
        css_dla("styl.css", b_stopka, "padding", "12px"),
        css("styl.css", "form", "padding-top", "10px"),
        css("styl.css", "form", "padding-bottom", "10px"),
        css("styl.css", "form", "padding-left", "50px"),
        css("styl.css", "form", "padding-right", "50px"),
    ),
)

kryterium(
    "R.4.9",
    "Zawsze widoczne paski przewijania dla bloku prawego (overflow: scroll)",
    ktorykolwiek(
        css_dla("styl.css", b_prawy, "overflow", "scroll"),
        wszystkie(
            css_dla("styl.css", b_prawy, "overflow-x", "scroll"),
            css_dla("styl.css", b_prawy, "overflow-y", "scroll"),
        ),
    ),
)

kryterium(
    "R.4.10",
    "Przycisk :hover: tło białe, kolor czcionki #97b498",
    wszystkie(
        css_dla("styl.css", b_prawy, "background-color", "white", selektor_html=SEL_PRZYCISK, pseudoklasa=":hover"),
        css_dla("styl.css", b_prawy, "color", "#97b498", selektor_html=SEL_PRZYCISK, pseudoklasa=":hover"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Połączenie z serwerem bazy danych i wybór bazy forumpsy; brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_ok(s_pusty),
        php_ok(s_post),
        php_polaczenie("index.php", "forumpsy"),
    ),
)

kryterium(
    "R.5.2",
    "Ostatnią operacją na bazie jest jej zamknięcie",
    php_zamkniecie("index.php"),
)

kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 3 (konta + pytania) lub skrypt 3 wysyła zapytanie 4 (odpowiedzi + konta)",
    ktorykolwiek(
        kod_php("index.php", r"SELECT.+FROM.+konta.+pytania|SELECT.+FROM.+pytania.+konta"),
        kod_php("index.php", r"SELECT.+FROM.+odpowiedzi.+konta|SELECT.+FROM.+konta.+odpowiedzi"),
    ),
)

kryterium(
    "R.5.4",
    "Skrypt 1: h4 'Użytkownik: Jacek', paragraf '50 postów na forum', paragraf z pytaniem",
    wszystkie(
        html_tekst(b_lewy, "h4", "Użytkownik: Jacek"),
        html_tekst(b_lewy, "p", "50 postów na forum"),
        html_tekst(b_lewy, "p", "Mam pytanie w jaki sposób dbać o sierść sznaucera"),
    ),
)

kryterium(
    "R.5.5",
    "Skrypt 2 wstawia do bazy odpowiedź z pola tekstowego (pytanie 1, konto 5)",
    sql_sprawdz(
        f"SELECT Pytania_id, konta_id, odpowiedz FROM odpowiedzi WHERE odpowiedz = '{TEKST_TEST}'",
        wierszy=1,
        zawiera_wiersz=(1, 5, TEKST_TEST),
    ),
)

kryterium(
    "R.5.6",
    "Dla pustego pola tekstowego skrypt 2 nie wysyła danych do bazy",
    (
        ile_przed_pustego is not None and ile_przed_pustego == ile_po_pustym,
        f"liczba odpowiedzi przed: {ile_przed_pustego}, po wysłaniu pustego pola: {ile_po_pustym}",
    ),
)

kryterium(
    "R.5.7",
    "Skrypt 3 wyświetla pola odpowiedz i nick każdego zwróconego wiersza",
    wszystkie(
        html_tekst(b_prawy_post, "ol", "Bardzo delikatnie czesz łapki i brodę i ogonek."),
        html_tekst(b_prawy_post, "ol", "Gosia"),
        html_tekst(b_prawy_post, "ol", "Nagradzaj spokój"),
        html_tekst(b_prawy_post, "ol", "Tomek"),
        html_tekst(b_prawy_post, "ol", TEKST_TEST),
        html_tekst(b_prawy_post, "ol", "Anna"),
    ),
)

kryterium(
    "R.5.8",
    "Skrypt 3 wyświetla dane w elementach listy (po jednym <li> na odpowiedź do pytania 1)",
    (
        len(b_prawy_post.tag.select("ol > li")) >= 4 if b_prawy_post.tag is not None else False,
        "za mało elementów <li> w liście",
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
