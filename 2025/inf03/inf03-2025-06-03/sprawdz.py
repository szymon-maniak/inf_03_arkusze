import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from PIL import Image, ImageChops
from sprawdzarka import *

start("inf03-2025-06-03", baza="biblioteka", bez_komentarzy=True)


def _motywy_ksiazek(nazwa):
    """Czy grafika JPEG ma na górze i na dole wklejony motyw, którego nie ma w oryginale z materiałów?"""
    ok, powod = obraz(f"{nazwa}.jpg", format="JPG")
    if not ok:
        return False, powod
    im = Image.open(sprawdzarka._sciezka_rozwiazania(f"{nazwa}.jpg")).convert("L")
    wzor = Image.open(sprawdzarka._stan.folder_materialow / f"{nazwa}.png").convert("L").resize(im.size)
    w, h = im.size
    for opis, pas in (("na górze", (0, 0, w, round(h * 0.23))), ("na dole", (0, round(h * 0.62), w, h))):
        zmienione = ImageChops.difference(im.crop(pas), wzor.crop(pas)).histogram()[40:]
        if sum(zmienione) < 0.03 * (pas[2] - pas[0]) * (pas[3] - pas[1]):
            return False, f"{nazwa}.jpg: {opis} nie ma motywu książek"
    return True, ""


# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabeli do bazy biblioteka udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: nazwisko, imię, klasa, data wypożyczenia po 2020-03-02 (5 rekordów: pierwsze Woźniak, ostatnie Kawtan)",
    wszystkie(
        zapytanie(
            1,
            wierszy=5,
            kolumn=4,
            warunek_wierszy=lambda w: (w[0][0] == "Woźniak" and w[-1][0] == "Kawtan", f"pierwsze nazwisko {w[0][0]}, ostatnie {w[-1][0]}"),
        ),
        zapytanie_jak_wzor(
            1,
            "SELECT nazwisko, imie, klasa, data_wypozyczenia FROM uczniowie WHERE data_wypozyczenia > '2020-03-02'",
            przed="UPDATE uczniowie SET data_wypozyczenia = '2021-01-01' WHERE id IN (1, 5)",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwisko, imię, data wypożyczenia, autor, kod (7 rekordów dla kodów 2711, 271C, 2719, 277D, 2735, 2739, 2727)",
    wszystkie(
        zapytanie(
            2,
            wierszy=7,
            kolumn=5,
            warunek_wierszy=lambda w: (
                sorted(str(r[4]).upper() for r in w) == sorted(["2711", "271C", "2719", "277D", "2735", "2739", "2727"]),
                f"kody: {[r[4] for r in w]}",
            ),
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT nazwisko, imie, data_wypozyczenia, autor, kod FROM uczniowie JOIN ksiazki ON uczniowie.id_ksiazki = ksiazki.id",
            przed="UPDATE uczniowie SET id_ksiazki = 3 WHERE id = 1",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: usunięcie rekordów tabeli ksiazki z autorem '0' (621 rekordów)",
    wszystkie(
        zapytanie(3, sql_zawiera=r"DELETE\s+FROM\s+`?ksiazki`?"),
        (sprawdzarka._stan.wyniki_zapytan.get(3, {}).get("zmieniono") == 621, "zapytanie 3 nie usunęło 621 rekordów"),
        sql_sprawdz("SELECT COUNT(*) FROM ksiazki WHERE autor = '0'", wartosc=0),
        zapytanie_jak_wzor(
            3,
            "DELETE FROM ksiazki WHERE autor = '0'",
            przed="UPDATE ksiazki SET autor = '0' WHERE id = 1; UPDATE ksiazki SET autor = '01' WHERE id = 3",
            kontrola="SELECT COUNT(*), SUM(id) FROM ksiazki",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: losowo 5 rekordów (autor, tytul, kod)",
    wszystkie(
        zapytanie(4, wierszy=5, kolumn=3, sql_zawiera=r"ORDER\s+BY\s+RAND\s*\(\s*\)\s*LIMIT\s+(0\s*,\s*)?5\b"),
        # gdy w tabeli zostaje tylko 5 książek, losowanie z całej tabeli musi zwrócić je wszystkie
        zapytanie_jak_wzor(
            4,
            "SELECT autor, tytul, kod FROM ksiazki",
            przed="DELETE FROM uczniowie; DELETE FROM ksiazki WHERE id NOT IN (1, 13, 42, 500, 5000)",
            kolejnosc=False,
        ),
    ),
)

# Strona biblioteka.php
S = "biblioteka.php"
s_get = pobierz_php(S)
b_header = blok(s_get, selektor="header")
b_section = blok(s_get, selektor="section")
b_main = blok(s_get, selektor="main")
b_art = [blok(s_get, selektor="main article", indeks=i) for i in range(3)]
b_footer = blok(s_get, selektor="footer")

# R.2 Zawartość witryny internetowej
_motywy = ktorykolwiek(*(_motywy_ksiazek(f"ksiazka{i}") for i in (1, 2, 3)))
_opis_motywow = "Motywy książek z ksiazki.png na górze i na dole przynajmniej jednej grafiki JPEG (ksiazka1, ksiazka2, ksiazka3)"
if _motywy[0]:
    recznie("R.2.1", f"{_opis_motywow}: motywy są, sprawdzić, czy w całości mieszczą się w wymiarach książki")
else:
    kryterium("R.2.1", _opis_motywow, _motywy)
recznie("R.2.2", "Na przynajmniej jednej grafice autor i tytuł, czcionka szeryfowa, tytuły pogrubione")
kryterium("R.2.3", "biblioteka.php: <!DOCTYPE HTML>, lang='pl', kodowanie znaków w head", wszystkie(plik_istnieje(S), html5(s_get)))
kryterium("R.2.4", "Tytuł strony 'BIBLIOTEKA SZKOLNA'", html_tytul(s_get, "BIBLIOTEKA SZKOLNA"))
kryterium(
    "R.2.5",
    "Semantyczny podział: header, section, main -> 3 x article, footer",
    wszystkie(html_semantyczne(s_get, ["header", "section", "main", "article", "footer"]), html_element(b_main, "article", dokladnie=3)),
)
kryterium(
    "R.2.6",
    "h2 'STRONA BIBLIOTEKI SZKOLNEJ WIEDZAMIN' w nagłówku; h3 'Nasze dzisiejsze propozycje:' w sekcji; paragraf w przynajmniej jednym artykule",
    wszystkie(
        html_tekst(b_header, "h2", "STRONA BIBLIOTEKI SZKOLNEJ WIEDZAMIN"),
        html_tekst(b_section, "h3", "Nasze dzisiejsze propozycje:"),
        html_element(b_main, "article p"),
    ),
)
kryterium("R.2.7", "W artykule obraz ksiazka1/2/3 z alt='okładka książki'", html_znacznik(b_main, "article img", {"src": [f"ksiazka{i}.jpg" for i in (1, 2, 3)], "alt": "okładka książki"}))
kryterium("R.2.8", "W bloku stopki numer zdającego", ktorykolwiek(html_podpis(b_footer, None, "Stronę wykonał:"), html_tekst(b_footer, None, re.compile(r"\d{3,}"))))
kryterium("R.2.9", "W bloku sekcji tabela o 3 kolumnach", html_tabela(b_section, kolumn=3, wymagaj_td=True))
kryterium(
    "R.2.10",
    "Pierwszy wiersz tabeli zawiera komórki nagłówkowe (th)",
    (b_section.tag is not None and b_section.tag.find("tr") is not None and len(b_section.tag.find("tr").find_all("th")) == 3, "pierwszy wiersz tabeli nie zawiera 3 komórek <th>"),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu dla szerokości powyżej 800 px")
kryterium(
    "R.3.2",
    "Działające połączenie z styles.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_get, "styles.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
_MEDIA = {
    "od 800 px": r"min-width\s*:\s*800px|width\s*>=\s*800px",
    "poniżej 800 px": r"max-width\s*:\s*799(\.\d+)?px|width\s*<\s*800px",
}


def _styl_ekranu(ekran, cel, wlasciwosc, wartosc, **opcje):
    """css_dla() dla ekranu "od 800 px" albo "poniżej 800 px" (reguły podstawowe i reguły z pasującego @media)."""
    media = {k: w for k, w in _MEDIA.items() if plik_zawiera("styles.css", rf"@media[^{{]*({w})", regex=True)[0]}
    if not media:
        return False, "w styles.css brak reguły @media dla szerokości 800px"
    return css_dla("styles.css", cel, wlasciwosc, wartosc, media=media.get(ekran), **opcje)


def _szerokosc_artykulow(ekran, szerokosc):
    """Czy na danym ekranie KAŻDY z trzech bloków artykułu ma podaną szerokość?"""
    return wszystkie(*(_styl_ekranu(ekran, b, "width", szerokosc, akceptuj_flex_grid=True) for b in b_art))


kryterium(
    "R.3.3",
    "Jedynie poniżej 800 px bloki artykułów ustawione jeden pod drugim (szerokość 98%, bez wspólnego wiersza flex)",
    wszystkie(
        _szerokosc_artykulow("poniżej 800 px", "98%"),
        ktorykolwiek(
            nie_(_styl_ekranu("poniżej 800 px", b_main, "display", "flex"), "bloki artykułów są w jednym wierszu flex"),
            _styl_ekranu("poniżej 800 px", b_main, "flex-wrap", "wrap"),
            _styl_ekranu("poniżej 800 px", b_main, "flex-direction", "column"),
        ),
    ),
)
kryterium(
    "R.3.4",
    "Jedynie dla 800 px i powyżej bloki artykułów obok siebie (szerokość 30%, flex/float/inline-block)",
    wszystkie(
        _szerokosc_artykulow("od 800 px", "30%"),
        ktorykolwiek(
            _styl_ekranu("od 800 px", b_main, "display", ["flex", "grid"]),
            wszystkie(*(_styl_ekranu("od 800 px", b, "float", ["left", "right"]) for b in b_art)),
            wszystkie(*(_styl_ekranu("od 800 px", b, "display", ["inline-block", "inline-flex"]) for b in b_art)),
        ),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "*: font-family Roboto, Arial, sans-serif; text-align center",
    wszystkie(css("styles.css", "*", "font-family", "Roboto, Arial, sans-serif"), css("styles.css", "*", "text-align", "center")),
)
kryterium("R.4.2", "body: tło LightCyan", css("styles.css", "body", "background-color", "LightCyan"))
kryterium(
    "R.4.3",
    "Tło: nagłówek i stopka SteelBlue; artykuły: DodgerBlue, LimeGreen, DarkOrchid",
    wszystkie(
        css_dla("styles.css", b_header, "background-color", "SteelBlue"),
        css_dla("styles.css", b_footer, "background-color", "SteelBlue"),
        css_dla("styles.css", b_art[0], "background-color", "DodgerBlue"),
        css_dla("styles.css", b_art[1], "background-color", "LimeGreen"),
        css_dla("styles.css", b_art[2], "background-color", "DarkOrchid"),
    ),
)
kryterium("R.4.4", "Biały kolor czcionki: nagłówek i stopka", wszystkie(css_dla("styles.css", b_header, "color", "white"), css_dla("styles.css", b_footer, "color", "white")))
kryterium(
    "R.4.5",
    "Reguły @media dla trzech bloków artykułu: od 800px szerokość 30%, w przeciwnym przypadku 98%",
    wszystkie(_szerokosc_artykulow("od 800 px", "30%"), _szerokosc_artykulow("poniżej 800 px", "98%")),
)
kryterium("R.4.6", "Szerokość 70%: selektor img i selektor table", wszystkie(css("styles.css", "img", "width", "70%"), css("styles.css", "table", "width", "70%")))
kryterium(
    "R.4.7",
    "Padding: nagłówek i stopka 10px, selektor p 20px, padding-top 40px dla artykułów",
    wszystkie(
        css_dla("styles.css", b_header, "padding", "10px"),
        css_dla("styles.css", b_footer, "padding", "10px"),
        css("styles.css", "p", "padding", "20px"),
        *(css_dla("styles.css", b, "padding-top", "40px") for b in b_art),
    ),
)
kryterium(
    "R.4.8",
    "Margin 1% dla trzech artykułów, auto dla tabeli",
    wszystkie(*(css_dla("styles.css", b, "margin", "1%") for b in b_art), css("styles.css", "table", "margin", ["auto", "0 auto"])),
)
kryterium("R.4.9", "Tabela: obramowanie 1px solid SteelBlue", css("styles.css", "table", "border", "1px solid SteelBlue"))
kryterium(
    "R.4.10",
    "Wiersz tabeli po najechaniu: tło SteelBlue, kolor czcionki biały",
    wszystkie(css("styles.css", "tr:hover", "background-color", "SteelBlue"), css("styles.css", "tr:hover", "color", "white")),
)

# R.5 Skrypty PHP
kryterium("R.5.1", "Skrypt PHP działa bez błędów i zawiera instrukcję zgodną z treścią zadania", wszystkie(php_ok(s_get), kod_php(S, r"mysqli_query|->query\(|->prepare\(")))
kryterium("R.5.2", "Połączenie z serwerem i wybór bazy biblioteka", php_polaczenie(S, "biblioteka"))
kryterium("R.5.3", "Ostatnią operacją na bazie jest jej zamknięcie", php_zamkniecie(S))
kryterium("R.5.4", "Skrypt zawiera zapytanie 4 (losowe 5 rekordów autor, tytul, kod)", kod_php(S, r"SELECT\s+`?autor`?\s*,\s*`?tytul`?\s*,\s*`?kod`?\s+FROM\s+`?ksiazki`?\s+ORDER\s+BY\s+RAND\s*\(\s*\)\s+LIMIT\s+5"))
kryterium(
    "R.5.5",
    "Skrypt wyświetla w wierszach tabeli dane zwrócone zapytaniem (5 wierszy po 3 komórki: autor, tytuł, kod)",
    wszystkie(
        html_element(b_section, "table tr", dokladnie=6),
        sql_sprawdz(
            "SELECT autor, tytul, kod FROM ksiazki",
            warunek_wierszy=lambda w: (
                b_section.tag is not None
                and all(
                    len(tr.find_all("td")) == 3 and (tuple(t.get_text(strip=True) for t in tr.find_all("td")) in {tuple(str(c).strip() for c in r) for r in w})
                    for tr in b_section.tag.select("table tr")[1:]
                ),
                "wiersze tabeli nie odpowiadają rekordom tabeli ksiazki (autor, tytul, kod)",
            ),
        ),
    ),
)
kryterium("R.5.6", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
