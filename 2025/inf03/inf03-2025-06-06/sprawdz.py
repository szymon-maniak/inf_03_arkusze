import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2025-06-06", baza="biblioteka", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabeli do bazy biblioteka udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: id i tytuły książek z gatunku liryka (5 rekordów: id 1, 5, 6, 19, 20)",
    wszystkie(
        zapytanie(1, wierszy=5, kolumn=2, warunek_wierszy=lambda w: (sorted(int(r[0]) for r in w) == [1, 5, 6, 19, 20], f"id: {[r[0] for r in w]}")),
        zapytanie_jak_wzor(
            1, "SELECT id, tytul FROM ksiazka WHERE gatunek = 'liryka'", przed="UPDATE ksiazka SET gatunek = 'liryka' WHERE id = 2"
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: tytuł, id_cz, data_odd - 15 rekordów rosnąco po dacie oddania (pierwsze id_cz: 1, 2, 1, 4, 4)",
    wszystkie(
        zapytanie(
            2,
            wierszy=15,
            kolumn=3,
            warunek_wierszy=lambda w: ([int(r[1]) for r in w[:5]] == [1, 2, 1, 4, 4], f"pierwsze id_cz: {[r[1] for r in w[:5]]}"),
        ),
        # daty bez powtórzeń, żeby kolejność była jednoznaczna
        zapytanie_jak_wzor(
            2,
            "SELECT tytul, id_cz, data_odd FROM ksiazka JOIN wypozyczenia ON ksiazka.id = id_ks ORDER BY data_odd LIMIT 15",
            przed="UPDATE wypozyczenia SET data_odd = DATE_ADD('2018-01-01', INTERVAL (id_wyp * 37) % 1009 DAY)",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nowa kolumna rezerwacja typu TINYINT z wartością domyślną 0 w tabeli ksiazka",
    wszystkie(
        zapytanie(3, sql_zawiera=r"ALTER\s+TABLE\s+`?ksiazka`?"),
        sql_sprawdz(
            "SELECT DATA_TYPE, COLUMN_DEFAULT FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'ksiazka' AND COLUMN_NAME = 'rezerwacja'",
            warunek_wierszy=lambda w: (len(w) == 1 and w[0][0].lower() == "tinyint" and str(w[0][1]).strip("'") == "0", f"kolumna rezerwacja: {w[0] if w else None}"),
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: pole rezerwacja ustawione na 1 dla id = 1",
    wszystkie(
        zapytanie(4),
        sql_sprawdz("SELECT rezerwacja FROM ksiazka WHERE id = 1", wartosc=1),
        zapytanie_jak_wzor(4, "UPDATE ksiazka SET rezerwacja = 1 WHERE id = 1", po=[3], kontrola="SELECT id, tytul, rezerwacja FROM ksiazka"),
    ),
)
kryterium(
    "R.1.7",
    "Zapytanie 5: tytuł książki dla id = 4 (Antygona)",
    wszystkie(
        zapytanie(5, wierszy=1, kolumn=1, wartosc="Antygona"),
        zapytanie_jak_wzor(5, "SELECT tytul FROM ksiazka WHERE id = 4", przed="UPDATE ksiazka SET tytul = 'Dziady' WHERE id = 4"),
    ),
)

# Strona biblioteka.php
S = "biblioteka.php"
s_get = pobierz_php(S)
b_header = blok(s_get, selektor="header")
b_sekcje = [blok(s_get, selektor="section", indeks=i) for i in range(4)]
b_footer = blok(s_get, selektor="footer")


# W skrypcie potrzebna jest kolumna z zapytania 3 - bez niej nie dałoby się sprawdzić działania strony
if not sql_wiersze("SHOW COLUMNS FROM ksiazka LIKE 'rezerwacja'"):
    wykonaj_sql("ALTER TABLE ksiazka ADD COLUMN rezerwacja TINYINT(1) DEFAULT 0")

GATUNKI = ("liryka", "epika", "dramat")
KSIAZKI = {g: [(str(i), tytul.strip()) for i, tytul in sql_wiersze(f"SELECT id, tytul FROM ksiazka WHERE gatunek = '{g}'")] for g in GATUNKI}


# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Grafika obraz.png: przezroczyste tło, wysokość 200 px, szerokość 188 px (±5 px)", obraz("obraz.png", 188, 200, tolerancja=5, przezroczyste=True))
kryterium("R.2.2", "biblioteka.php: <!DOCTYPE HTML>, lang='pl', kodowanie znaków w head", wszystkie(plik_istnieje(S), html5(s_get)))
kryterium("R.2.3", "Tytuł strony 'Biblioteka miejska'", html_tytul(s_get, "Biblioteka miejska"))
kryterium(
    "R.2.4",
    "Semantyczny podział: header, 4 x section, footer",
    wszystkie(html_semantyczne(s_get, ["header", "section", "footer"]), html_element(s_get, "section", dokladnie=4)),
)
kryterium(
    "R.2.5",
    "h2 w sekcjach: 'Liryka', 'Epika', 'Dramat', 'Zaległe książki'; paragraf z numerem zdającego w stopce",
    wszystkie(
        html_tekst(b_sekcje[0], "h2", "Liryka"),
        html_tekst(b_sekcje[1], "h2", "Epika"),
        html_tekst(b_sekcje[2], "h2", "Dramat"),
        html_tekst(b_sekcje[3], "h2", "Zaległe książki"),
        html_podpis(b_footer, "p", "Autor:"),
    ),
)
kryterium("R.2.6", "W bloku nagłówkowym przynajmniej jedna grafika obraz.png", html_element(b_header, "img[src='obraz.png']"))
kryterium("R.2.7", "W przynajmniej jednym bloku formularz", html_element(s_get, "section form"))
kryterium("R.2.8", "Lista rozwijana (select, option) i przycisk 'Rezerwuj'", wszystkie(html_element(s_get, "section form select option"), html_tekst(s_get, "section form button", "Rezerwuj") if s_get.soup.select("section form button") else html_przycisk_submit(s_get, tekst="Rezerwuj")))
kryterium("R.2.9", "W czwartym bloku sekcji jedna lista punktowana z elementami", wszystkie(html_element(b_sekcje[3], "ul", dokladnie=1), html_element(b_sekcje[3], "ul li")))
kryterium("R.2.10", "Treść stopki w znaczniku <strong>", ktorykolwiek(html_podpis(b_footer, "strong", "Autor:"), html_podpis(b_footer, None, "Autor:", "strong")))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu dla szerokości powyżej 800 px")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_get, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium("R.3.3", "Przynajmniej jeden formularz wysyła dane metodą POST do tego samego pliku", html_formularz(s_get, metoda="post", ten_sam_plik=True, plik_strony=S))
kryterium("R.3.4", "Przynajmniej jeden przycisk wysyła dane z formularza (submit)", html_przycisk_submit(s_get))
_MEDIA = {
    "do 800 px": r"max-width\s*:\s*800px|width\s*<=\s*800px",
    "powyżej 800 px": r"min-width\s*:\s*80[01]px|width\s*>\s*800px",
}


def _styl_ekranu(ekran, cel, wlasciwosc, wartosc, **opcje):
    """css_dla() dla ekranu "do 800 px" albo "powyżej 800 px" (reguły podstawowe i reguły z pasującego @media)."""
    media = {k: w for k, w in _MEDIA.items() if plik_zawiera("styl.css", rf"@media[^{{]*({w})", regex=True)[0]}
    if not media:
        return False, "w styl.css brak reguły @media dla szerokości 800px"
    return css_dla("styl.css", cel, wlasciwosc, wartosc, media=media.get(ekran), **opcje)


def _szerokosc_sekcji(ekran, szerokosc):
    """Czy na danym ekranie KAŻDA z czterech sekcji ma podaną szerokość?"""
    return wszystkie(*(_styl_ekranu(ekran, b, "width", szerokosc, akceptuj_flex_grid=True) for b in b_sekcje))


_rodzic_sekcji = "main" if s_get.soup.select_one("main > section") else "body"
kryterium(
    "R.3.5",
    "Wszystkie sekcje obok siebie powyżej 800 px (szerokość 22%, float/flex/inline-block); poniżej 800 px jedna pod drugą (szerokość 100%)",
    wszystkie(
        _szerokosc_sekcji("powyżej 800 px", "22%"),
        ktorykolwiek(
            wszystkie(*(_styl_ekranu("powyżej 800 px", b, "float", ["left", "right"]) for b in b_sekcje)),
            wszystkie(*(_styl_ekranu("powyżej 800 px", b, "display", ["inline-block", "inline-flex"]) for b in b_sekcje)),
            _styl_ekranu("powyżej 800 px", s_get, "display", ["flex", "grid"], selektor_html=_rodzic_sekcji),
        ),
        _szerokosc_sekcji("do 800 px", "100%"),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Cambria", css("styl.css", "*", "font-family", "Cambria"))
kryterium("R.4.2", "Wszystkie bloki sekcji: tło Plum", wszystkie(*(css_dla("styl.css", b, "background-color", "Plum") for b in b_sekcje)))
kryterium("R.4.3", "body: tło MistyRose", css("styl.css", "body", "background-color", "MistyRose"))
kryterium(
    "R.4.4",
    "Wysokość: nagłówek i stopka 200px; wszystkie sekcje 400px",
    wszystkie(css_dla("styl.css", b_header, "height", "200px"), css_dla("styl.css", b_footer, "height", "200px"), *(css_dla("styl.css", b, "height", "400px") for b in b_sekcje)),
)
kryterium(
    "R.4.5",
    "text-align center: nagłówek, stopka i selektor h2",
    wszystkie(css_dla("styl.css", b_header, "text-align", "center"), css_dla("styl.css", b_footer, "text-align", "center"), css("styl.css", "h2", "text-align", "center")),
)
kryterium("R.4.6", "Margin 5px: wszystkie sekcje", wszystkie(*(css_dla("styl.css", b, "margin", "5px") for b in b_sekcje)))
kryterium(
    "R.4.7",
    "overflow hidden: nagłówek, stopka i wszystkie sekcje",
    wszystkie(css_dla("styl.css", b_header, "overflow", "hidden"), css_dla("styl.css", b_footer, "overflow", "hidden"), *(css_dla("styl.css", b, "overflow", "hidden") for b in b_sekcje)),
)
kryterium("R.4.8", "Wszystkie sekcje: box-shadow 4px 4px 10px DimGray", wszystkie(*(css_dla("styl.css", b, "box-shadow", "4px 4px 10px DimGray") for b in b_sekcje)))
kryterium(
    "R.4.9",
    "@media: do 800px szerokość sekcji 100%, powyżej 800px szerokość 22%",
    wszystkie(_szerokosc_sekcji("do 800 px", "100%"), _szerokosc_sekcji("powyżej 800 px", "22%")),
)
kryterium(
    "R.4.10",
    "Dowolny przycisk po najechaniu: tło #505050, kolor czcionki biały",
    wszystkie(
        css_dla("styl.css", s_get, "background-color", "#505050", selektor_html="button, input[type=submit]", pseudoklasa="hover", wszystkie=True),
        css_dla("styl.css", s_get, "color", "white", selektor_html="button, input[type=submit]", pseudoklasa="hover", wszystkie=True),
    ),
)

# R.5 Skrypty PHP
def _zarezerwuj(nr_sekcji, ksiazka):
    """Wysyła formularz z sekcji z wybraną książką; zwraca (strona, id książek z rezerwacją ustawioną na 1)."""
    wykonaj_sql("UPDATE ksiazka SET rezerwacja = 0")
    strona = wyslij_formularz(S, [ksiazka[0]], indeks_form=nr_sekcji)
    return strona, [str(r[0]) for r in sql_wiersze("SELECT id FROM ksiazka WHERE rezerwacja = 1")]


# Wybierana jest ostatnia książka z każdej listy (nie id = 1 ani 4 z zapytań wzorcowych)
WYBRANE = [KSIAZKI[g][-1] for g in GATUNKI]
REZERWACJE = [_zarezerwuj(nr, ksiazka) for nr, ksiazka in enumerate(WYBRANE)]


def _lista_ksiazek(nr):
    """Czy lista rozwijana sekcji zawiera wszystkie książki jej gatunku, z id w atrybucie value?"""
    opcje = [(o.get("value"), o.get_text(strip=True)) for o in b_sekcje[nr].tag.select("select option")] if b_sekcje[nr].tag is not None else []
    return sorted(opcje) == sorted(KSIAZKI[GATUNKI[nr]]), f"sekcja {nr + 1} ({GATUNKI[nr]}): opcje {opcje}"


def _komunikat(nr):
    """Czy po wyborze w sekcji `nr` jest w niej komunikat z tytułem wybranej książki?"""
    strona = REZERWACJE[nr][0]
    b = blok(strona, selektor="section", indeks=nr)
    return wszystkie(php_ok(strona), html_tekst(b, "p", f"Książka {WYBRANE[nr][1]} została zarezerwowana", dokladnie=True))


def _tylko_w_sekcji(nr):
    """Czy po wyborze w sekcji `nr` komunikatu nie ma w pozostałych sekcjach?"""
    inne = [i + 1 for i, sekcja in enumerate(REZERWACJE[nr][0].soup.select("section")) if i != nr and "zarezerwowana" in sekcja.get_text()]
    return not inne, f"po wyborze w sekcji {nr + 1} tekst o rezerwacji jest też w sekcji {', '.join(map(str, inne))}"


def _rekord(nr):
    """Czy wybór w sekcji `nr` ustawił rezerwację tylko wybranej książce?"""
    ustawione = REZERWACJE[nr][1]
    return ustawione == [WYBRANE[nr][0]], f"po wyborze książki o id {WYBRANE[nr][0]} rezerwację 1 mają książki o id: {', '.join(ustawione) or 'żadna'}"


def _zalegle_ksiazki():
    """Czy elementy listy to tytuł, id czytelnika i data zwrócone zapytaniem 2 (kolejność przy tej samej dacie dowolna)?"""
    wiersze = sql_wiersze("SELECT tytul, id_cz, data_odd FROM ksiazka JOIN wypozyczenia ON ksiazka.id = id_ks ORDER BY data_odd")
    elementy = [normalizuj_tekst(li.get_text(" ")) for li in b_sekcje[3].tag.select("ul li")] if b_sekcje[3].tag is not None else []
    if len(elementy) != 15:
        return False, f"lista w sekcji czwartej ma {len(elementy)} elementów, oczekiwano 15"
    for element, (_, _, data) in zip(elementy, wiersze):
        if not any(
            re.fullmatch(rf"{re.escape(normalizuj_tekst(tytul))}\D*\b{id_cz}\b\D*{data}\W*", element)
            for tytul, id_cz, d in wiersze if d == data
        ):
            return False, f"element listy {element!r} nie zawiera tytułu, id czytelnika i daty {data} zgodnie z zapytaniem"
    return True, ""


kryterium("R.5.1", "Połączenie z serwerem bazy danych i wybór bazy biblioteka", php_polaczenie(S, "biblioteka"))
kryterium("R.5.2", "Ostatnią operacją na bazie jest jej zamknięcie", php_zamkniecie(S))
kryterium(
    "R.5.3",
    "Skrypt 1 wyświetla grafikę obraz.png 20 razy za pomocą pętli",
    wszystkie(
        html_wartosci(b_header, "img", ["obraz.png"] * 20, atrybut="src"),
        kod_php(S, r"\b(for|while|foreach)\b"),
        (s_get.surowy_kod.count("obraz.png") < 20, "grafika jest wpisana w kodzie 20 razy zamiast wyświetlona w pętli"),
    ),
)
kryterium("R.5.4", "Przynajmniej jeden skrypt zawiera instrukcję wysyłającą zapytanie do bazy", wszystkie(php_ok(s_get), kod_php(S, r"mysqli_query|->query\(|->prepare\(")))
kryterium(
    "R.5.5",
    "Skrypt 2: w przynajmniej jednej sekcji tytuły książek odpowiedniego rodzaju (liryka, epika, dramat); value opcji = id",
    ktorykolwiek(*(_lista_ksiazek(nr) for nr in range(3))),
)
kryterium(
    "R.5.6",
    "Skrypt 3 wyświetla 'Książka <tytuł> została zarezerwowana' dla wybranej książki",
    ktorykolwiek(*(_komunikat(nr) for nr in range(3))),
)
kryterium(
    "R.5.7",
    "Skrypt 3 wpisuje do pola rezerwacja wybranej książki (i tylko jej) wartość 1",
    ktorykolwiek(*(_rekord(nr) for nr in range(3))),
)
kryterium(
    "R.5.8",
    "Skrypty 2 i 3 działają we wszystkich trzech sekcjach; tekst o rezerwacji pojawia się tylko w sekcji, w której dokonano wyboru",
    wszystkie(*(warunek(nr) for nr in range(3) for warunek in (_lista_ksiazek, _komunikat, _tylko_w_sekcji, _rekord))),
)
kryterium(
    "R.5.9",
    "Skrypt 4: w sekcji czwartej elementy listy z tytułem, id czytelnika i datą (15 rekordów rosnąco po dacie)",
    _zalegle_ksiazki(),
)
kryterium("R.5.10", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
