import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-01-05", baza="zgloszenia", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy zgloszenia udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: 11 policjantów (id, imie, nazwisko)",
    zapytanie(
        1,
        wierszy=11,
        kolumn=3,
        warunek_wierszy=lambda w: (
            sorted(int(r[0]) for r in w) == [1, 2, 5, 6, 7, 8, 10, 11, 14, 16, 18],
            f"niezgodne id policjantów: {sorted(int(r[0]) for r in w)}",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: liczba pojazdów wg typu (K: 6, R: 24)",
    zapytanie(
        2,
        wierszy=2,
        kolumn=2,
        wszystkie_wiersze=[("K", 6), ("R", 24)],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: personel spoza rejestru (2 Nowak, 3 Nosowska, 4 Mizera)",
    zapytanie(
        3,
        wierszy=3,
        kolumn=2,
        wszystkie_wiersze=[(2, "Nowak"), (3, "Nosowska"), (4, "Mizera")],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: wstawienie do rejestr (aktualna data, id_personel=1, id_pojazd=14)",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SELECT id_personel, id_pojazd FROM rejestr WHERE id_personel = 1 AND id_pojazd = 14 AND data >= CURDATE() - INTERVAL 1 DAY",
            min_wierszy=1,
        ),
    ),
)

strona_get = pobierz_php("index.php")
strona_rat = wyslij_formularz("index.php", "ratownik", indeks_form=0)

b_header = blok(strona_get, selektor="header")
b_lewa = blok(strona_get, selektor="main > section", indeks=0)
b_prawa = blok(strona_get, selektor="main > section", indeks=1)
b_footer = blok(strona_get, selektor="footer")
b_lewa_rat = blok(strona_rat, selektor="main > section", indeks=0)

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "index.php: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    wszystkie(plik_istnieje("index.php"), html5(strona_get, wymagaj_charset=False, wymagaj_head_body=False)),
)
kryterium(
    "R.2.2",
    "W head kodowanie polskich znaków i tytuł 'ZGŁOSZENIA'",
    wszystkie(
        html5(strona_get, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
        html_tytul(strona_get, "ZGŁOSZENIA"),
    ),
)
kryterium(
    "R.2.3",
    "Podział strony: header, main -> 2x section, footer",
    wszystkie(
        html_semantyczne(strona_get, ["header", "main", "section", "footer"]),
        html_element(strona_get, "main section", min_ile=2),
    ),
)
kryterium(
    "R.2.4",
    "h1 'Zgłoszenia wydarzeń', h2 'Personel' i 'Nowe zgłoszenie', <p> z numerem zdającego w stopce",
    wszystkie(
        html_tekst(b_header, "h1", "Zgłoszenia wydarzeń"),
        html_tekst(b_lewa, "h2", "Personel"),
        html_tekst(b_prawa, "h2", "Nowe zgłoszenie"),
        html_podpis(b_footer, "p", "Stronę wykonał:"),
    ),
)
kryterium("R.2.5", "Na stronie umieszczony formularz <form>", html_element(strona_get, "form"))
kryterium(
    "R.2.6",
    "Kontrolki: 2 pola radio, 2 przyciski, pole edycyjne powiązane z etykietą",
    wszystkie(
        html_element(strona_get, "input[type='radio']", min_ile=2),
        html_element(strona_get, "button, input[type='submit'], input[type='button']", min_ile=2),
        html_element(strona_get, "input[type='number'], input[type='text']"),
        ktorykolwiek(html_atrybut(strona_get, "label", "for"), html_element(strona_get, "label input")),
    ),
)
kryterium(
    "R.2.7",
    "W sekcji prawej lista numerowana <ol> z elementami <li>",
    wszystkie(html_element(b_prawa, "ol", dokladnie=1), html_element(b_prawa, "ol li", min_ile=1)),
)
kryterium(
    "R.2.8",
    "W sekcji lewej tabela o 3 kolumnach (table, tr, td)",
    html_tabela(b_lewa, kolumn=3, wymagaj_td=True),
)
kryterium(
    "R.2.9",
    "Pierwszy wiersz tabeli zawiera <th>: 'Id', 'Imię', 'Nazwisko'",
    html_wartosci(b_lewa, "table tr:first-child th", ["Id", "Imię", "Nazwisko"]),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(strona_get, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "Przynajmniej jeden formularz wysyła dane metodą POST do tego samego pliku",
    html_formularz(strona_get, metoda="post", ten_sam_plik=True),
)
kryterium(
    "R.3.4",
    "Przynajmniej jeden przycisk wysyła dane formularza (submit)",
    html_przycisk_submit(strona_get),
)


def _sprawdz_radia():
    radia = strona_get.soup.select("input[type='radio']")
    if len(radia) < 2:
        return False, "mniej niż 2 pola radio"
    if not radia[0].has_attr("checked"):
        return False, "pierwsze pole radio nie ma atrybutu checked"
    nazwy = {r.get("name") for r in radia[:2]}
    if len(nazwy) != 1 or None in nazwy:
        return False, "pola radio nie mają wspólnego atrybutu name"
    return True, ""


kryterium(
    "R.3.5",
    "Pierwsze pole radio checked, wspólna grupa name, pole edycyjne typu number",
    wszystkie(_sprawdz_radia(), html_element(strona_get, "input[type='number']")),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Tahoma", css("styl.css", "*", "font-family", "Tahoma"))
kryterium(
    "R.4.2",
    "Tło: header/footer/przyciski Maroon, sekcja lewa LightSalmon, prawa DarkSalmon",
    wszystkie(
        css_dla("styl.css", b_header, "background-color", "Maroon"),
        css_dla("styl.css", b_footer, "background-color", "Maroon"),
        css_dla("styl.css", strona_get, "background-color", "Maroon", selektor_html="button, input[type='submit']", wszystkie=True),
        css_dla("styl.css", b_lewa, "background-color", "LightSalmon"),
        css_dla("styl.css", b_prawa, "background-color", "DarkSalmon"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki biały dla header, footer i obu przycisków",
    wszystkie(
        css_dla("styl.css", b_header, "color", "white"),
        css_dla("styl.css", b_footer, "color", "white"),
        css_dla("styl.css", strona_get, "color", "white", selektor_html="button, input[type='submit']", wszystkie=True),
    ),
)
kryterium(
    "R.4.4",
    "Sekcje: 50% x 500px; selektor table: width 85%",
    wszystkie(
        css_dla("styl.css", b_lewa, "height", "500px"),
        css_dla("styl.css", b_prawa, "height", "500px"),
        css_dla("styl.css", b_lewa, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawa, "width", "50%", akceptuj_flex_grid=True),
        css("styl.css", "table", "width", "85%"),
    ),
)
kryterium(
    "R.4.5",
    "text-align center dla selektorów h1, h2, h3",
    wszystkie(
        css("styl.css", "h1", "text-align", "center"),
        css("styl.css", "h2", "text-align", "center"),
        css("styl.css", "h3", "text-align", "center"),
    ),
)
kryterium(
    "R.4.6",
    "padding 10px (header/footer/przyciski), table margin auto, przyciski jedynie margin-left 20px",
    wszystkie(
        css_dla("styl.css", b_header, "padding", "10px"),
        css_dla("styl.css", b_footer, "padding", "10px"),
        css_dla("styl.css", strona_get, "padding", "10px", selektor_html="button, input[type='submit']", wszystkie=True),
        css("styl.css", "table", "margin", "auto"),
        css_jedynie("styl.css", strona_get, "margin", {"left": "20px"}, selektor_html="button, input[type='submit']", wszystkie=True),
    ),
)
kryterium(
    "R.4.7",
    "Lista <ol>: brak punktora (list-style / list-style-type: none)",
    ktorykolwiek(
        css_dla("styl.css", strona_get, "list-style", "none", selektor_html="ol"),
        css_dla("styl.css", strona_get, "list-style-type", "none", selektor_html="ol"),
    ),
)
kryterium(
    "R.4.8",
    "table i td: border 1px solid Maroon; table: border-collapse collapse",
    wszystkie(
        css("styl.css", "table", "border", "1px solid Maroon"),
        css("styl.css", "td", "border", "1px solid Maroon"),
        css("styl.css", "table", "border-collapse", "collapse"),
    ),
)
kryterium(
    "R.4.9",
    "Przyciski: border none i border-radius 20px",
    wszystkie(
        css_dla("styl.css", strona_get, "border", ("none", "0"), selektor_html="button, input[type='submit']", wszystkie=True),
        css_dla("styl.css", strona_get, "border-radius", "20px", selektor_html="button, input[type='submit']", wszystkie=True),
    ),
)
kryterium(
    "R.4.10",
    "Przycisk :hover: tło białe, kolor czcionki Maroon",
    wszystkie(
        css_dla("styl.css", strona_get, "background-color", "white", selektor_html="button, input[type='submit']", pseudoklasa="hover", wszystkie=True),
        css_dla("styl.css", strona_get, "color", "Maroon", selektor_html="button, input[type='submit']", pseudoklasa="hover", wszystkie=True),
    ),
)

# R.5 Skrypt połączenia z bazą
strona_dodaj = wyslij_formularz("index.php", "2", indeks_form=1)


def _tabela_personelu(sekcja, status):
    """Tabela ma mieć wiersz nagłówka i dokładnie te osoby, które w bazie mają podany status."""
    osoby = sql_wiersze(f"SELECT id, imie, nazwisko FROM personel WHERE status = '{status}'")
    return html_wiersze_tabeli(sekcja, [("Id", "Imię", "Nazwisko"), *osoby], kolejnosc=False, tylko_te=True)


kryterium(
    "R.5.1",
    "Połączenie z bazą zgloszenia, zamknięcie połączenia oraz brak błędów PHP",
    wszystkie(
        php_ok(strona_get),
        php_ok(strona_rat),
        php_ok(strona_dodaj),
        php_polaczenie("index.php", "zgloszenia", wymagaj_zamkniecia=True),
    ),
)
kryterium(
    "R.5.2",
    "Wysłane przynajmniej jedno zapytanie do bazy",
    kod_php("index.php", r"mysqli_query|->\s*query\s*\("),
)
kryterium(
    "R.5.3",
    "Skrypt 1 filtruje personel wg wybranej opcji (domyślnie 11 policjantów; po POST 7 ratowników)",
    wszystkie(
        html_tabela(b_lewa, wierszy=12, kolumn=3, wymagaj_th=True, wymagaj_td=True),
        _tabela_personelu(b_lewa_rat, "ratownik"),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla <h3> 'Wybrano opcję: <opcja>' (policjant / ratownik)",
    wszystkie(
        html_tekst(b_lewa, "h3", "Wybrano opcję: policjant"),
        html_tekst(b_lewa_rat, "h3", "Wybrano opcję: ratownik"),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 1 wypełnia tabelę wszystkimi zwróconymi wierszami (id, imię, nazwisko we właściwych kolumnach)",
    _tabela_personelu(b_lewa, "policjant"),
)
kryterium(
    "R.5.6",
    "Skrypt 2 wyświetla w <ol> osoby spoza rejestru (2 Nowak, 3 Nosowska, 4 Mizera)",
    html_wartosci(
        b_prawa,
        "ol li",
        [re.compile(rf"^{osoba}$", re.I) for osoba in (r"2\W+Nowak", r"3\W+Nosowska", r"4\W+Mizera")],
        kolejnosc=False,
    ),
)
kryterium(
    "R.5.7",
    "Skrypt 3 wstawia do tabeli rejestr rekord dla id_personel z formularza (id=2)",
    sql_sprawdz(
        "SELECT id_personel, id_pojazd FROM rejestr WHERE id_personel = 2 AND data >= CURDATE() - INTERVAL 1 DAY",
        min_wierszy=1,
    ),
)
kryterium("R.5.8", "Skrypt pobiera dane z $_POST / $_GET / $_REQUEST", kod_php("index.php", r"\$_(POST|GET|REQUEST)"))
recznie("R.5.9", "Zastosowana zmienna oraz nazwy wszystkich zmiennych znaczące (PL lub EN)")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
