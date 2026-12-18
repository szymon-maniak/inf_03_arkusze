import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2025-06-06", baza="biblioteka")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabeli do bazy biblioteka udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: id i tytuły książek z gatunku liryka (5 rekordów: id 1, 5, 6, 19, 20)",
    zapytanie(1, wierszy=5, kolumn=2, warunek_wierszy=lambda w: (sorted(int(r[0]) for r in w) == [1, 5, 6, 19, 20], f"id: {[r[0] for r in w]}")),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: tytuł, id_cz, data_odd - 15 rekordów rosnąco po dacie oddania (pierwsze id_cz: 1, 2, 1, 4, 4)",
    zapytanie(
        2,
        wierszy=15,
        kolumn=3,
        sql_zawiera=[r"ORDER\s+BY\s+`?data_odd`?", r"LIMIT\s+15"],
        warunek_wierszy=lambda w: ([int(r[1]) for r in w[:5]] == [1, 2, 1, 4, 4], f"pierwsze id_cz: {[r[1] for r in w[:5]]}"),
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
    wszystkie(zapytanie(4, sql_zawiera=r"UPDATE\s+`?ksiazka`?"), sql_sprawdz("SELECT rezerwacja FROM ksiazka WHERE id = 1", wartosc=1)),
)
kryterium("R.1.7", "Zapytanie 5: tytuł książki dla id = 4 (Antygona)", zapytanie(5, wierszy=1, kolumn=1, wartosc="Antygona"))

# Strona biblioteka.php
S = "biblioteka.php"
s_get = pobierz_php(S)
b_header = blok(s_get, selektor="header")
b_sekcje = [blok(s_get, selektor="section", indeks=i) for i in range(4)]
b_footer = blok(s_get, selektor="footer")


def _wyslij_rezerwacje(indeks, id_ksiazki):
    form = b_sekcje[indeks].tag.select_one("form") if b_sekcje[indeks].tag is not None else None
    select = form.select_one("select") if form is not None else None
    if select is None or not select.get("name"):
        return wyslij_formularz(S, indeks_form=indeks)
    return wyslij_formularz(S, wartosci={select["name"]: id_ksiazki}, indeks_form=indeks)


def _pierwsza_ksiazka(gatunek):
    with sprawdzarka._stan.conn.cursor() as cur:
        cur.execute("SELECT id, tytul FROM ksiazka WHERE gatunek = %s ORDER BY id LIMIT 1", (gatunek,))
        return cur.fetchone()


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
        html_element(b_footer, "p"),
    ),
)
kryterium("R.2.6", "W bloku nagłówkowym przynajmniej jedna grafika obraz.png", html_element(b_header, "img[src='obraz.png']"))
kryterium("R.2.7", "W przynajmniej jednym bloku formularz", html_element(s_get, "section form"))
kryterium("R.2.8", "Lista rozwijana (select, option) i przycisk 'Rezerwuj'", wszystkie(html_element(s_get, "section form select option"), html_tekst(s_get, "section form button", "Rezerwuj") if s_get.soup.select("section form button") else html_przycisk_submit(s_get, tekst="Rezerwuj")))
kryterium("R.2.9", "W czwartym bloku sekcji jedna lista punktowana z elementami", wszystkie(html_element(b_sekcje[3], "ul", dokladnie=1), html_element(b_sekcje[3], "ul li")))
kryterium("R.2.10", "Treść stopki w znaczniku <strong>", html_element(b_footer, "strong"))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu dla szerokości powyżej 800 px")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_get, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium("R.3.3", "Przynajmniej jeden formularz wysyła dane metodą POST do tego samego pliku", html_formularz(s_get, metoda="post", ten_sam_plik=True, plik_strony=S))
kryterium("R.3.4", "Przynajmniej jeden przycisk wysyła dane z formularza (submit)", html_przycisk_submit(s_get))
kryterium(
    "R.3.5",
    "Sekcje obok siebie powyżej 800 px (szerokość 22%, float/flex); poniżej 800 px jedna pod drugą (@media max-width: 800px, width 100%)",
    wszystkie(
        css_dla("styl.css", b_sekcje[0], "width", "22%", akceptuj_flex_grid=True),
        ktorykolwiek(css_dla("styl.css", b_sekcje[0], "float", "left"), css_dla("styl.css", b_sekcje[0], "display", ["inline-block", "inline-flex"])),
        css_media("styl.css", r"max-width\s*:\s*800px", "section", "width", "100%"),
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
    wszystkie(
        plik_zawiera("styl.css", r"@media[^{]*max-width\s*:\s*800px", regex=True),
        css_media("styl.css", r"max-width\s*:\s*800px", "section", "width", "100%"),
        css_dla("styl.css", b_sekcje[0], "width", "22%", akceptuj_flex_grid=True),
    ),
)
kryterium(
    "R.4.10",
    "Przycisk po najechaniu: tło #505050, kolor czcionki biały",
    wszystkie(
        ktorykolwiek(css("styl.css", "button:hover", "background-color", "#505050"), css("styl.css", "input[type=\"submit\"]:hover", "background-color", "#505050")),
        ktorykolwiek(css("styl.css", "button:hover", "color", "white"), css("styl.css", "input[type=\"submit\"]:hover", "color", "white")),
    ),
)

# R.5 Skrypty PHP
_lir = _pierwsza_ksiazka("liryka")
_epi = _pierwsza_ksiazka("epika")
_dra = _pierwsza_ksiazka("dramat")
s_lir = _wyslij_rezerwacje(0, _lir[0])
s_epi = _wyslij_rezerwacje(1, _epi[0])
s_dra = _wyslij_rezerwacje(2, _dra[0])
_ksiazki_gatunku = {}
with sprawdzarka._stan.conn.cursor() as _kur:
    for _g in ("liryka", "epika", "dramat"):
        _kur.execute("SELECT id, tytul FROM ksiazka WHERE gatunek = %s", (_g,))
        _ksiazki_gatunku[_g] = {(str(i), t.strip()) for i, t in _kur.fetchall()}


def _opcje(blok_sekcji):
    return {(o.get("value"), o.get_text(strip=True)) for o in blok_sekcji.tag.select("select option")} if blok_sekcji.tag is not None else set()


def _komunikaty(strona, nr_sekcji):
    sek = blok(strona, selektor="section", indeks=nr_sekcji)
    return [p.get_text(" ", strip=True) for p in sek.tag.select("p")] if sek.tag is not None else []


kryterium("R.5.1", "Połączenie z serwerem bazy danych i wybór bazy biblioteka", php_polaczenie(S, "biblioteka"))
kryterium("R.5.2", "Ostatnią operacją na bazie jest jej zamknięcie", php_zamkniecie(S))
kryterium(
    "R.5.3",
    "Skrypt 1 wyświetla grafikę 20 razy za pomocą pętli",
    wszystkie(html_element(b_header, "img", dokladnie=20), kod_php(S, r"\b(for|while|foreach)\b")),
)
kryterium("R.5.4", "Przynajmniej jeden skrypt zawiera instrukcję wysyłającą zapytanie do bazy", wszystkie(php_ok(s_get), kod_php(S, r"mysqli_query|->query\(|->prepare\(")))
kryterium(
    "R.5.5",
    "Skrypt 2: w sekcjach tytuły książek odpowiedniego rodzaju (liryka, epika, dramat); value opcji = id",
    wszystkie(
        (_opcje(b_sekcje[0]) == _ksiazki_gatunku["liryka"], f"sekcja Liryka: opcje {sorted(_opcje(b_sekcje[0]))}"),
        (_opcje(b_sekcje[1]) == _ksiazki_gatunku["epika"], f"sekcja Epika: opcje {sorted(_opcje(b_sekcje[1]))}"),
        (_opcje(b_sekcje[2]) == _ksiazki_gatunku["dramat"], f"sekcja Dramat: opcje {sorted(_opcje(b_sekcje[2]))}"),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt 3 wyświetla 'Książka <tytuł> została zarezerwowana' dla wybranej książki",
    wszystkie(
        php_ok(s_lir),
        html_tekst(blok(s_lir, selektor="section", indeks=0), "p", f"Książka {_lir[1].strip()} została zarezerwowana"),
    ),
)
kryterium(
    "R.5.7",
    "Skrypt 3 wpisuje do pola rezerwacja wybranej książki wartość 1",
    sql_sprawdz(f"SELECT rezerwacja FROM ksiazka WHERE id IN ({_lir[0]}, {_epi[0]}, {_dra[0]})", wierszy=3, warunek_wierszy=lambda w: (all(int(r[0]) == 1 for r in w), "nie wszystkie wybrane książki mają rezerwację 1")),
)
kryterium(
    "R.5.8",
    "Skrypty 2 i 3 działają we wszystkich trzech sekcjach; tekst o rezerwacji pojawia się tylko w sekcji, w której dokonano wyboru",
    wszystkie(
        html_tekst(blok(s_epi, selektor="section", indeks=1), "p", f"Książka {_epi[1].strip()} została zarezerwowana"),
        html_tekst(blok(s_dra, selektor="section", indeks=2), "p", f"Książka {_dra[1].strip()} została zarezerwowana"),
        (
            not any("zarezerwowana" in t for nr in (1, 2) for t in _komunikaty(s_lir, nr))
            and not any("zarezerwowana" in t for nr in (0, 2) for t in _komunikaty(s_epi, nr))
            and not any("zarezerwowana" in t for nr in (0, 1) for t in _komunikaty(s_dra, nr)),
            "tekst o rezerwacji pojawia się także w innych sekcjach niż ta, w której dokonano wyboru",
        ),
    ),
)
kryterium(
    "R.5.9",
    "Skrypt 4: w sekcji czwartej elementy listy z tytułem, id czytelnika i datą (15 rekordów)",
    wszystkie(
        html_element(b_sekcje[3], "ul li", dokladnie=15),
        sql_sprawdz(
            "SELECT tytul, id_cz, data_odd FROM ksiazka JOIN wypozyczenia ON ksiazka.id = wypozyczenia.id_ks ORDER BY data_odd ASC LIMIT 15",
            warunek_wierszy=lambda w: (
                b_sekcje[3].tag is not None
                and all(
                    all(str(c) in li.get_text(" ", strip=True) for c in r)
                    for r, li in zip(w, b_sekcje[3].tag.select("ul li"))
                ),
                "elementy listy nie zawierają tytułu, id czytelnika i daty zgodnie z zapytaniem",
            ),
        ),
    ),
)
kryterium("R.5.10", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
