import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2023-01-05", baza="kalendarz", import_sql="baza5.sql", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza5.sql do bazy kalendarz udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: dataZadania i wpis dla zadań z sierpnia (31 wierszy)",
    wszystkie(
        zapytanie(
            1,
            wierszy=31,
            kolumn=2,
            nazwy_kolumn=["dataZadania", "wpis"],
            warunek_wierszy=lambda w: all(str(r[0]).startswith("2020-08-") for r in w),
        ),
        # ostatnie zadanie przeniesione na sierpień, a zadanie z 9 sierpnia na lipiec
        zapytanie_jak_wzor(
            1,
            "SELECT dataZadania, wpis FROM zadania WHERE miesiac = 'sierpien'",
            przed="UPDATE zadania SET dataZadania = '2020-08-31', miesiac = 'sierpien' WHERE id = 63; "
            "UPDATE zadania SET dataZadania = '2020-07-31', miesiac = 'lipiec' WHERE id = 40",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: miesiac i rok dla zadania z dnia 2020-08-07",
    wszystkie(
        zapytanie(
            2,
            wierszy=1,
            kolumn=2,
            nazwy_kolumn=["miesiac", "rok"],
            zawiera_wiersz=("sierpien", 2020),
        ),
        # drugie zadanie z tego samego dnia
        zapytanie_jak_wzor(
            2,
            "SELECT miesiac, rok FROM zadania WHERE dataZadania = '2020-08-07'",
            przed="UPDATE zadania SET dataZadania = '2020-08-07' WHERE id = 41",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: miesiac i liczba wpisów zaczynających się od 'Weterynarz'",
    wszystkie(
        zapytanie(
            3,
            wierszy=2,
            kolumn=2,
            wszystkie_wiersze=[("lipiec", 2), ("sierpien", 2)],
            kolejnosc=False,
        ),
        # sam „Weterynarz” w listopadzie, „Weterynarz” w środku wpisu (nie do zliczenia) i inne słowo na „Wet”
        zapytanie_jak_wzor(
            3,
            "SELECT miesiac, COUNT(*) FROM zadania WHERE wpis LIKE 'Weterynarz%' GROUP BY miesiac",
            przed="UPDATE zadania SET wpis = 'Weterynarz' WHERE id = 63; UPDATE zadania SET wpis = 'Dika: Weterynarz' WHERE id = 36; "
            "UPDATE zadania SET wpis = 'Wetlina' WHERE id = 3",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: aktualizacja wpis dla daty 2020-08-09 na 'Wycieczka: Zalew Mietkowski'",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SELECT wpis FROM zadania WHERE dataZadania = '2020-08-09'",
            wartosc="Wycieczka: Zalew Mietkowski",
        ),
        sql_sprawdz(
            "SELECT COUNT(*) FROM zadania WHERE wpis = 'Wycieczka: Zalew Mietkowski' AND dataZadania <> '2020-08-09'",
            wartosc=0,
        ),
        # zmieniony ma być wpis z tą datą, niezależnie od id
        zapytanie_jak_wzor(
            4,
            "UPDATE zadania SET wpis = 'Wycieczka: Zalew Mietkowski' WHERE dataZadania = '2020-08-09'",
            przed="UPDATE zadania SET dataZadania = '2020-09-09' WHERE id = 40; UPDATE zadania SET dataZadania = '2020-08-09' WHERE id = 41",
            kontrola="SELECT id, dataZadania, REPLACE(LOWER(wpis), ' ', '') AS wpis, miesiac, rok FROM zadania",
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("organizer.php")

SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"

b_baner1 = blok(s, zawiera_selektor="h1")
b_baner2 = blok(s, zawiera_selektor="form")
b_baner3 = blok(s, zawiera_selektor="img[src*='logo2.png']")
b_kalendarz = blok(s, zawiera_tekst="2020-08-01")
b_glowny = rodzic(b_kalendarz)
b_stopka = blok(s, selektor="footer")
SIERPIEN = "SELECT CAST(dataZadania AS CHAR), COALESCE(wpis, '') FROM zadania WHERE miesiac = 'sierpien'"
zadania = sql_wiersze(SIERPIEN)

# Ta sama strona po dodaniu do bazy jeszcze jednego sierpniowego zadania
wykonaj_sql("INSERT INTO zadania VALUES (64, '2020-08-31', 'Powrót do domu', 'sierpien', 2020)")
b_glowny2 = rodzic(blok(pobierz_php("organizer.php"), zawiera_tekst="2020-08-01"))
zadania2 = sql_wiersze(SIERPIEN)
wykonaj_sql("DELETE FROM zadania WHERE id = 64")

# Wysłanie formularza: wszystkie zadania przed i po
WSZYSTKIE_ZADANIA = "SELECT id, CAST(dataZadania AS CHAR), wpis, miesiac, rok FROM zadania ORDER BY id"
przed_wyslaniem = sql_wiersze(WSZYSTKIE_ZADANIA)
s_post = wyslij_formularz("organizer.php", "zakupy")
po_wyslaniu = sql_wiersze(WSZYSTKIE_ZADANIA)


def _daty_i_wpisy(b, oczekiwane):
    """Czy w każdym bloku kalendarza jest data w h5 i wpis z tego samego wiersza bazy w paragrafie?"""
    if b.tag is None:
        return False, "nie znaleziono bloków kalendarza"
    pary = []
    for h5 in b.tag.select("h5"):
        akapit = h5.find_parent(["section", "div", "article"]).find("p")
        pary.append((normalizuj_tekst(h5.get_text(" ")), normalizuj_tekst(akapit.get_text(" ")) if akapit is not None else None))
    oczekiwane = [tuple(normalizuj_tekst(pole) for pole in wiersz) for wiersz in oczekiwane]
    braki = [para for para in oczekiwane if para not in pary]
    if braki:
        return False, f"brak bloku z datą i wpisem {braki[0]}"
    return len(pary) == len(oczekiwane), f"bloków z datą jest {len(pary)}, a zadań z sierpnia {len(oczekiwane)}"


def _pole_z_post():
    """Czy skrypt odczytuje z $_POST pole o nazwie takiej jak w formularzu?"""
    pole = b_baner2.tag.select_one("form input[name]:not([type='submit']), form textarea[name]") if b_baner2.tag is not None else None
    if pole is None:
        return False, "pole edycyjne w formularzu nie ma atrybutu name"
    return kod_php("organizer.php", rf"\$_POST\s*\[\s*['\"]?{re.escape(pole['name'])}['\"]?\s*\]", bez_wielkosci=False)


def _zmieniony_tylko_wpis():
    """Czy formularz zmienił wpis z 2020-08-09, a pozostałe rekordy zostały bez zmian?"""
    oczekiwane = [(i, data, "zakupy" if data == "2020-08-09" else wpis, *reszta) for i, data, wpis, *reszta in przed_wyslaniem]
    zmienione = [o[1] for o, w in zip(oczekiwane, po_wyslaniu) if o != w]
    return len(oczekiwane) == len(po_wyslaniu) and not zmienione, f"zmieniono też inne rekordy, np. z datą {', '.join(zmienione[:3])}"

kryterium(
    "R.2.1",
    "Plik logo2.png przeskalowany do 120×120 px (±2 px)",
    wszystkie(obraz("logo2.png", szerokosc=120, wysokosc=120, tolerancja=2, format="PNG"), obraz_z_oryginalu("logo2.png")),
)

kryterium(
    "R.2.2",
    "Plik organizer.php, HTML5, kodowanie polskich znaków, język polski",
    wszystkie(plik_istnieje("organizer.php"), html5(s)),
)

kryterium("R.2.3", "Tytuł strony: Sierpniowy kalendarz", html_tytul(s, "Sierpniowy kalendarz"))

kryterium(
    "R.2.4",
    "Podział na 3 bloki banera, blok główny i stopkę ze znacznikami sekcji",
    wszystkie(
        html_element(b_baner1, "h1"),
        html_element(b_baner2, "form"),
        html_element(b_baner3, "img"),
        html_element(b_glowny, "h5", min_ile=1),
        html_element(b_stopka, "p"),
        (len({id(b.tag) for b in (b_baner1, b_baner2, b_baner3, b_glowny, b_stopka)}) == 5, "treść nie jest podzielona na pięć osobnych bloków"),
    ),
)

kryterium(
    "R.2.5",
    "W banerze pierwszym h1 'Organizer: SIERPIEŃ', w stopce paragraf",
    wszystkie(
        html_tekst(b_baner1, "h1", "Organizer: SIERPIEŃ"),
        html_tekst(b_stopka, "p", re.compile(r"\w")),
    ),
)

kryterium("R.2.6", "W drugim bloku banera formularz <form>", html_element(b_baner2, "form"))

kryterium(
    "R.2.7",
    "Na stronie pole do wprowadzania danych oraz przycisk 'OK'",
    wszystkie(
        html_element(b_baner2, "form input[type='text'], form input:not([type])"),
        html_przycisk_submit(b_baner2, tekst="OK"),
    ),
)

kryterium(
    "R.2.8",
    "W trzecim bloku banera obraz logo2.png z alt='sierpień'",
    wszystkie(
        html_atrybut(b_baner3, "img", "src", "logo2.png"),
        html_atrybut(b_baner3, "img[src='logo2.png']", "alt", "sierpień"),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium("R.3.2", "Przycisk ma funkcję wysyłania danych (submit)", html_przycisk_submit(b_baner2))

kryterium(
    "R.3.3",
    "Dla formularza zdefiniowano metodę POST",
    html_formularz(b_baner2, metoda="post"),
)

kryterium(
    "R.3.4",
    "Zewnętrzny arkusz styl5.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl5.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślne formatowanie (*): krój czcionki Tahoma",
    css("styl5.css", "*", "font-family", "Tahoma"),
)

kryterium(
    "R.4.2",
    "Kolor tła #7DA453 dla trzech bloków banera i stopki",
    wszystkie(
        css_dla("styl5.css", b_baner1, "background-color", "#7DA453"),
        css_dla("styl5.css", b_baner2, "background-color", "#7DA453"),
        css_dla("styl5.css", b_baner3, "background-color", "#7DA453"),
        css_dla("styl5.css", b_stopka, "background-color", "#7DA453"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla trzech bloków banera i stopki",
    wszystkie(
        css_dla("styl5.css", b_baner1, "color", "white"),
        css_dla("styl5.css", b_baner2, "color", "white"),
        css_dla("styl5.css", b_baner3, "color", "white"),
        css_dla("styl5.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Szerokość bloków banera: 40% pierwszy i drugi, 20% trzeci",
    wszystkie(
        css_dla("styl5.css", b_baner1, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_baner2, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl5.css", b_baner3, "width", "20%", akceptuj_flex_grid=True),
    ),
)

kryterium(
    "R.4.5",
    "Wysokość 120px dla trzech bloków banera",
    wszystkie(
        css_dla("styl5.css", b_baner1, "height", "120px"),
        css_dla("styl5.css", b_baner2, "height", "120px"),
        css_dla("styl5.css", b_baner3, "height", "120px"),
    ),
)

kryterium(
    "R.4.6",
    "Padding 5px dla stopki oraz padding-top 50px dla selektora elementu form",
    wszystkie(
        css_dla("styl5.css", b_stopka, "padding", "5px"),
        css("styl5.css", "form", "padding-top", "50px"),
        css_jedynie("styl5.css", b_baner2, "padding", {"top": "50px"}, selektor_html="form"),
    ),
)

kryterium(
    "R.4.7",
    "Wyrównanie tekstu do środka dla selektora elementu h5",
    css("styl5.css", "h5", "text-align", "center"),
)

kryterium(
    "R.4.8",
    "Blok kalendarza (bez id): tło #AED581, 200×100px, margin 7px, border 1px solid #7DA453",
    wszystkie(
        css_dla("styl5.css", b_kalendarz, "background-color", "#AED581", zakaz_id=True),
        css_dla("styl5.css", b_kalendarz, "width", "200px", zakaz_id=True),
        css_dla("styl5.css", b_kalendarz, "height", "100px", zakaz_id=True),
        css_dla("styl5.css", b_kalendarz, "margin", "7px", zakaz_id=True),
        css_dla("styl5.css", b_kalendarz, "border", "1px solid #7DA453", zakaz_id=True),
    ),
)

kryterium(
    "R.4.9",
    "Blok kalendarza :hover: background-color #7DA453, color white",
    wszystkie(
        css_dla("styl5.css", b_kalendarz, "background-color", "#7DA453", pseudoklasa=":hover"),
        css_dla("styl5.css", b_kalendarz, "color", "white", pseudoklasa=":hover"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Działające połączenie z bazą kalendarz i brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_ok(s_post),
        php_polaczenie("organizer.php", "kalendarz"),
    ),
)

kryterium(
    "R.5.2",
    "Ostatnią operacją na bazie jest zamknięcie połączenia",
    wszystkie(
        php_zamkniecie("organizer.php"),
        # po ostatnim zamknięciu połączenia nie ma już zapytań ani odczytu wyników
        kod_php("organizer.php", r"(mysqli_close\s*\(|->\s*close\s*\(|=\s*null\s*;)(?!.*(mysqli_(query|fetch\w*)|->\s*(query|fetch\w*|execute))\s*\()"),
    ),
)

kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 1 lub skrypt formularza wysyła zmodyfikowane zapytanie 4",
    ktorykolwiek(
        kod_php(
            "organizer.php",
            r"SELECT\s+`?dataZadania`?\s*,\s*`?wpis`?\s+FROM\s+`?zadania`?\s+WHERE\s+"
            r"(?:`?miesiac`?\s*(?:=|LIKE)\s*['\"]sierpie|`?dataZadania`?\s+(?:LIKE\s*['\"][_%\d-]*-08-|BETWEEN)|MONTH\s*\()",
        ),
        kod_php(
            "organizer.php",
            r"UPDATE\s+`?zadania`?\s+SET\s+`?wpis`?\s*=[\s'\"{.\\]*(?:\$|\?|:\w|\w+\s*\().*WHERE\s+`?dataZadania`?\s*(?:=|LIKE)\s*['\"]2020-08-09['\"]",
        ),
    ),
)

kryterium(
    "R.5.4",
    "Skrypt 1 generuje bloki kalendarza w bloku głównym (znaczniki sekcji): 31, a po dodaniu zadania do bazy 32",
    wszystkie(
        html_element(b_glowny, "section, div, article", dokladnie=31),
        html_element(b_glowny2, "section, div, article", dokladnie=32),
    ),
)

kryterium(
    "R.5.5",
    "Skrypt 1 wyświetla datę zadania w h5 oraz pole wpis w paragrafie",
    wszystkie(
        html_element(b_glowny, "h5", dokladnie=31),
        html_element(b_glowny, "p", dokladnie=31),
        _daty_i_wpisy(b_glowny, zadania),
        _daty_i_wpisy(b_glowny2, zadania2),
    ),
)

kryterium(
    "R.5.6",
    "Skrypt obsługujący formularz odczytuje pole edycyjne z tablicy $_POST",
    _pole_z_post(),
)

kryterium(
    "R.5.7",
    "Po wysłaniu formularza w bazie zaktualizowany jest (jedynie) rekord z datą 2020-08-09",
    wszystkie(
        sql_sprawdz("SELECT wpis FROM zadania WHERE dataZadania = '2020-08-09'", wartosc="zakupy"),
        _zmieniony_tylko_wpis(),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
