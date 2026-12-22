import copy
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("ee09-2022-06-01", baza="forumpsy", import_sql="baza.sql", bez_komentarzy=True)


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


# Zapytanie 2 ma liczyć lata poprawnie dla innych danych, a także wtedy, gdy zmieni się bieżący rok
# (zmieniona data sesji nie działa na SYSDATE(), więc wzór używa tej samej funkcji co zapytanie)
_teraz = "SYSDATE()" if "SYSDATE" in sprawdzarka._stan.surowe_zapytania.get(2, "").upper() else "CURDATE()"
LATA = f"SELECT nick, YEAR({_teraz}) - rejestracja AS latNaForum FROM konta WHERE nick IN ('Jacek', 'Tomek', 'Monika')"
zapytanie_2_inne_dane = zapytanie_jak_wzor(
    2, LATA, przed="UPDATE konta SET rejestracja = 2010 WHERE id = 1; UPDATE konta SET nick = 'Tomek' WHERE id = 2; UPDATE konta SET nick = 'Ewa' WHERE id = 9"
)
wykonaj_sql(f"SET TIMESTAMP = UNIX_TIMESTAMP('{_rok + 3}-06-01')")
zapytanie_2_inny_rok = zapytanie_jak_wzor(2, LATA)
wykonaj_sql("SET TIMESTAMP = DEFAULT")

kryterium(
    "R.1.4",
    "Zapytanie 2: nick i latNaForum (bieżący rok - rejestracja) dla Jacek, Tomek, Monika (3 rekordy)",
    wszystkie(
        zapytanie(
            2,
            wierszy=3,
            kolumn=2,
            nazwy_kolumn=["nick", "latNaForum"],
            warunek_wierszy=_lata,
        ),
        zapytanie_2_inne_dane,
        zapytanie_2_inny_rok,
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: nick, postow, pytanie dla pytania o id 1 (Jacek, 50, 'Mam pytanie w jaki sposób dbać ...')",
    wszystkie(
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
        # pytanie nr 1 zadał ktoś inny: bez relacji wynik się nie zgodzi
        zapytanie_jak_wzor(
            3,
            "SELECT nick, postow, pytanie FROM konta JOIN pytania ON konta.id = konta_id WHERE pytania.id = 1",
            przed="UPDATE pytania SET konta_id = 6 WHERE id = 1",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: id, odpowiedz i nick dla pytania o id 1 (tylko rekordy o id 1, 2, 3 i dodany zapytaniem 1)",
    wszystkie(
        zapytanie(
            4,
            min_wierszy=3,
            kolumn=3,
            nazwy_kolumn=["id", "odpowiedz", "nick"],
            warunek_wierszy=lambda w: (
                {1, 2, 3} <= {int(r[0]) for r in w} and not {4, 5, 6, 7} & {int(r[0]) for r in w},
                f"oczekiwano rekordów o id 1, 2, 3 (i dodanego zapytaniem 1), jest {sorted(int(r[0]) for r in w)}",
            ),
        ),
        # inny autor odpowiedzi nr 1 i inne odpowiedzi na pytanie nr 1
        zapytanie_jak_wzor(
            4,
            "SELECT odpowiedzi.id, odpowiedz, nick FROM odpowiedzi JOIN konta ON konta_id = konta.id WHERE Pytania_id = 1",
            przed="UPDATE odpowiedzi SET konta_id = 10 WHERE id = 1; UPDATE odpowiedzi SET Pytania_id = 2 WHERE id = 2; UPDATE odpowiedzi SET Pytania_id = 1 WHERE id = 5",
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
ODPOWIEDZI = "SELECT odpowiedz, nick FROM odpowiedzi JOIN konta ON konta_id = konta.id WHERE Pytania_id {} 1 ORDER BY odpowiedzi.id"
odpowiedzi_1 = sql_wiersze(ODPOWIEDZI.format("="))
odpowiedzi_inne = sql_wiersze(ODPOWIEDZI.format("<>"))

# Strona po zmianie autora pytania w bazie: skrypt 1 ma wypisywać dane z bazy
wykonaj_sql("UPDATE pytania SET konta_id = 3 WHERE id = 1")
s2 = pobierz_php("index.php")
wykonaj_sql("UPDATE pytania SET konta_id = 1 WHERE id = 1")

b_baner = blok(s, zawiera_selektor="h1")
b_lewy = blok(s, zawiera_selektor="video")
b_prawy = blok(s, zawiera_selektor="textarea")
b_stopka = blok(s, zawiera_tekst="Autor:")
b_lewy2 = blok(s2, zawiera_selektor="video")
b_prawy_post = blok(s_post, zawiera_selektor="textarea")

# stopka bez odnośnika, który stoi zaraz za numerem zdającego
b_stopka_tekst = ElementRef(b_stopka.strona, copy.copy(b_stopka.tag), b_stopka.opis)
for odnosnik in b_stopka_tekst.tag.select("a") if b_stopka_tekst.tag is not None else []:
    odnosnik.decompose()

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
    "Podział na bloki (znaczniki sekcji): baner, lewy, prawy, stopka z numerem zdającego",
    wszystkie(
        html_element(s, "header, section, div, article, aside, main, nav", min_ile=2),
        html_element(b_baner, "h1"),
        html_element(b_lewy, "video"),
        html_element(b_prawy, "textarea"),
        html_podpis(b_stopka_tekst, None, "Autor:"),
        html_element(s, "footer"),
        (len({id(b.tag) for b in (b_baner, b_lewy, b_prawy, b_stopka)}) == 4, "treść nie jest podzielona na cztery osobne bloki"),
    ),
)

kryterium(
    "R.2.6",
    "Baner: h1 'Forum miłośników psów'; blok prawy: h2 'Odpowiedzi na pytanie' i co najmniej jeden paragraf",
    wszystkie(
        html_tekst(b_baner, "h1", "Forum miłośników psów"),
        html_tekst(b_prawy, "h2", "Odpowiedzi na pytanie"),
        html_tekst(s_post, "p", re.compile(r"\w")),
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
    html_znacznik(b_lewy, "img", {"src": re.compile(r"^Avatar\.(png|gif|webp)$"), "alt": "Użytkownik forum"}),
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
    "Odnośnik do http://mojestrony.pl/ (lub https) otwierany w nowej karcie (target='_blank')",
    html_link_zewnetrzny(b_stopka, "mojestrony.pl", nowa_karta=True),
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
    html_wartosci(b_prawy_post, "ol li em", [nick for _, nick in odpowiedzi_1], kolejnosc=False),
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
        php_ok(s2),
        php_polaczenie("index.php", "forumpsy", wymagaj_localhost_root=True),
    ),
)

kryterium(
    "R.5.2",
    "Ostatnią operacją na bazie jest jej zamknięcie",
    wszystkie(
        php_zamkniecie("index.php"),
        # po ostatnim zamknięciu połączenia nie ma już zapytań ani odczytu wyników
        kod_php("index.php", r"(mysqli_close\s*\(|->\s*close\s*\(|=\s*null\s*;)(?!.*(mysqli_(query|fetch\w*)|->\s*(query|fetch\w*|execute))\s*\()"),
    ),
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
    "Skrypt 1: h4 'Użytkownik: Jacek', paragraf '50 postów na forum', paragraf z pytaniem (dane z bazy)",
    wszystkie(
        html_tekst(b_lewy, "h4", "Użytkownik: Jacek", dokladnie=True),
        html_tekst(b_lewy, "p", "50 postów na forum", dokladnie=True),
        html_tekst(b_lewy, "p", "Mam pytanie w jaki sposób dbać o sierść sznaucera"),
        # po zmianie autora pytania w bazie
        html_tekst(b_lewy2, "h4", "Użytkownik: Jan", dokladnie=True),
        html_tekst(b_lewy2, "p", "90 postów na forum", dokladnie=True),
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
    "Skrypt 3 wyświetla pola odpowiedz i nick każdego zwróconego wiersza (tylko odpowiedzi na pytanie 1)",
    wszystkie(
        (len(odpowiedzi_1) >= 4, "w bazie brak odpowiedzi dodanej formularzem"),
        *(html_tekst(b_prawy_post, None, [odpowiedz, nick]) for odpowiedz, nick in odpowiedzi_1),
        *(nie_(html_tekst(b_prawy_post, None, odpowiedz), f"wyświetlono odpowiedź na inne pytanie: {odpowiedz[:30]}...") for odpowiedz, _ in odpowiedzi_inne),
    ),
)

kryterium(
    "R.5.8",
    "Skrypt 3 wyświetla dane w elementach listy (po jednym <li> na odpowiedź do pytania 1)",
    wszystkie(
        (len(odpowiedzi_1) >= 4, "w bazie brak odpowiedzi dodanej formularzem"),
        html_element(b_prawy_post, "ol > li", dokladnie=len(odpowiedzi_1)),
        # odpowiedź i nick jej autora w tym samym elemencie listy
        *(
            html_tekst(b_prawy_post, "ol > li", re.compile("|".join(f"{re.escape(a.strip())}.*{re.escape(b.strip())}" for a, b in ((odpowiedz, nick), (nick, odpowiedz)))))
            for odpowiedz, nick in odpowiedzi_1
        ),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
