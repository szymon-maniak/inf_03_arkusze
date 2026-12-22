import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2025-01-09", baza="zdobywcy", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabeli do bazy zdobywcy udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: pasmo, nazwa_gory, wysokosc - 10 rekordów malejąco po wysokości",
    wszystkie(
        zapytanie(1, wierszy=10, kolumn=3),
        # wysokości bez powtórzeń, żeby kolejność była jednoznaczna
        zapytanie_jak_wzor(
            1,
            "SELECT pasmo, nazwa_gory, wysokosc FROM gory ORDER BY wysokosc DESC LIMIT 10",
            przed="UPDATE gory SET wysokosc = wysokosc * 1000 + id_gory",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwisko, imie, funkcja, email z tabeli osoby (min. 15 rekordów)",
    wszystkie(
        zapytanie(2, min_wierszy=15, kolumn=4), zapytanie_jak_wzor(2, "SELECT nazwisko, imie, funkcja, email FROM osoby")
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: wstawienie osiągnięcia - góra 'Łysica - Skała Agaty' (182) zdobyta przez B. Urszula (4) w dniu 2024-06-08 (klucz nadany automatycznie)",
    wszystkie(
        zapytanie(3, sql_zawiera=r"INSERT\s+INTO\s+`?osiagniecia`?"),
        sql_sprawdz("SELECT gora_id, osoba_id, data_zdobycia FROM osiagniecia", zawiera_wiersz=(182, 4, '2024-06-08')),
        # po dodaniu innego osiągnięcia klucz ma nadać baza, a nie liczba wpisana w zapytaniu
        zapytanie_jak_wzor(
            3,
            "INSERT INTO osiagniecia (gora_id, osoba_id, data_zdobycia) VALUES (182, 4, '2024-06-08')",
            przed="INSERT INTO osiagniecia (gora_id, osoba_id, data_zdobycia) VALUES (1, 1, '2024-01-01')",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: wstawienie osoby M. Miłosz, uczestnik, m.milosz@zdobywcyxyz.pl (klucz nadany automatycznie)",
    wszystkie(
        zapytanie(4, sql_zawiera=r"INSERT\s+INTO\s+`?osoby`?"),
        sql_sprawdz("SELECT nazwisko, imie, funkcja, email FROM osoby WHERE email = 'm.milosz@zdobywcyxyz.pl'", zawiera_wiersz=("M.", "Miłosz", "uczestnik", "m.milosz@zdobywcyxyz.pl")),
        zapytanie_jak_wzor(
            4,
            "INSERT INTO osoby (nazwisko, imie, funkcja, email) VALUES ('M.', 'Miłosz', 'uczestnik', 'm.milosz@zdobywcyxyz.pl')",
            przed="INSERT INTO osoby (nazwisko, imie, funkcja, email) VALUES ('T.', 'Test', 'uczestnik', 't.test@example.com')",
        ),
    ),
)

# Strona zdobywcy.php
S = "zdobywcy.php"
s_get = pobierz_php(S)
OSOBY = [tuple(w) for w in sql_wiersze("SELECT nazwisko, imie, funkcja, email FROM osoby")]  # dane w tabeli na stronie s_get
b_header = blok(s_get, selektor="header")
b_nav = blok(s_get, selektor="nav")
b_lewy = blok(s_get, zawiera_selektor="h3")
b_prawy = blok(s_get, zawiera_selektor="h2")
b_footer = blok(s_get, selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Grafika logo.png: przezroczyste tło, szerokość 600 px, wysokość 500 px (±5 px)", obraz("logo.png", 600, 500, tolerancja=5, przezroczyste=True))
recznie("R.2.2", "Na grafice tekst 'ZDOBYWCY GÓR' czcionką szeryfową w kolorze zielonym, nie wychodzi poza obszar mapy")
kryterium(
    "R.2.3",
    "zdobywcy.php: HTML5, lang='pl', kodowanie, tytuł 'ZDOBYWCY GÓR', head i body",
    wszystkie(plik_istnieje(S), html5(s_get), html_tytul(s_get, "ZDOBYWCY GÓR")),
)
kryterium(
    "R.2.4",
    "Semantyczny podział: header, nav, blok lewy, blok prawy, footer",
    wszystkie(html_semantyczne(s_get, ["header", "nav", "footer"]), (b_lewy.tag is not None and b_prawy.tag is not None, "brak bloku lewego lub prawego")),
)
kryterium(
    "R.2.5",
    "h1 'Klub zdobywców gór polskich' w nagłówku, h3 'razem z nami:' w lewym, h2 'Dołącz do naszego zespołu!' i paragraf w prawym",
    wszystkie(
        html_tekst(b_header, "h1", "Klub zdobywców gór polskich"),
        html_tekst(b_lewy, "h3", "razem z nami:"),
        html_tekst(b_prawy, "h2", "Dołącz do naszego zespołu!"),
        html_element(b_prawy, "p"),
    ),
)
kryterium("R.2.6", "W bloku lewym logo z alt='logo zdobywcy'", html_atrybut(b_lewy, "img[src='logo.png']", "alt", "logo zdobywcy"))
kryterium("R.2.7", "W bloku lewym jedna lista punktowana z pięcioma elementami", wszystkie(html_element(b_lewy, "ul", dokladnie=1), html_element(b_lewy, "ul li", dokladnie=5)))
kryterium("R.2.8", "W bloku prawym tabela o 4 kolumnach", html_tabela(b_prawy, kolumn=4, wymagaj_td=True))
kryterium(
    "R.2.9",
    "Pierwszy wiersz tabeli zawiera komórki nagłówkowe th",
    (b_prawy.tag is not None and b_prawy.tag.find("tr") is not None and len(b_prawy.tag.find("tr").find_all("th")) == 4, "pierwszy wiersz tabeli nie zawiera 4 komórek <th>"),
)
kryterium(
    "R.2.10",
    "W bloku prawym formularz z trzema polami edycyjnymi, listą rozwijalną i przyciskiem; przynajmniej jedno pole z etykietą",
    wszystkie(
        html_element(b_prawy, "form input:not([type=submit]):not([type=button])", dokladnie=3),
        html_element(b_prawy, "form select"),
        html_przycisk_submit(b_prawy),
        (
            b_prawy.tag is not None
            and any((l.get("for") and b_prawy.tag.find(id=l["for"]) is not None) or l.find(["input", "select"]) for l in b_prawy.tag.select("form label")),
            "żadna etykieta nie jest powiązana z polem",
        ),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 2 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styles.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_get, "styles.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)


def _odnosniki_do_zrzutow():
    """R.3.3: odnośniki kwerenda1-4 do plików graficznych. Otwarcie pliku zostaje do sprawdzenia ręcznego, gdy nie ma zrzutów."""
    opis = "Cztery odnośniki kwerenda1-kwerenda4; po wybraniu przynajmniej jednego otwiera/pobiera się plik graficzny"
    odnosniki = {
        normalizuj_tekst(a.get_text()).replace(" ", ""): (a.get("href") or "").strip().removeprefix("./")
        for a in s_get.soup.select("nav a")
    }
    pliki = [odnosniki.get(f"kwerenda{nr}") for nr in range(1, 5)]
    graficzne = [p for p in pliki if p and re.search(r"\.(png|jpe?g|gif|bmp|webp)$", p, re.I)]
    if None in pliki:
        kryterium("R.3.3", opis, (False, "w bloku nawigacji brak czterech odnośników kwerenda1-kwerenda4"))
    elif not graficzne:
        kryterium("R.3.3", opis, (False, f"żaden odnośnik nie prowadzi do pliku graficznego: {', '.join(pliki)}"))
    elif any(plik_istnieje(p)[0] for p in graficzne):
        kryterium("R.3.3", opis, True)
    else:
        recznie("R.3.3", f"{opis} (odnośniki poprawne, brak plików ze zrzutami: {', '.join(graficzne)})")


_odnosniki_do_zrzutow()
kryterium("R.3.4", "Formularz wysyła dane metodą POST do tego samego pliku", html_formularz(b_prawy, metoda="post", ten_sam_plik=True, plik_strony=S))
kryterium("R.3.5", "Przycisk realizuje funkcję wysłania danych (submit)", html_przycisk_submit(b_prawy))
kryterium("R.3.6", "Pole adresu email jest typu email", html_element(b_prawy, "form input[type=email]"))

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "body: tło #DDEEDD, font-family Tahoma, text-align center",
    wszystkie(
        css("styles.css", "body", "background-color", "#DDEEDD"),
        css("styles.css", "body", "font-family", "Tahoma"),
        css("styles.css", "body", "text-align", "center"),
    ),
)
kryterium(
    "R.4.2",
    "Tło: nagłówek #409FFF, nawigacja biały, lewy #E4C0A8, stopka #A0A0A0",
    wszystkie(
        css_dla("styles.css", b_header, "background-color", "#409FFF"),
        css_dla("styles.css", b_nav, "background-color", "white"),
        css_dla("styles.css", b_lewy, "background-color", "#E4C0A8"),
        css_dla("styles.css", b_footer, "background-color", "#A0A0A0"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki: biały dla nagłówka i stopki; #009900 dla selektora a",
    wszystkie(css_dla("styles.css", b_header, "color", "white"), css_dla("styles.css", b_footer, "color", "white"), css("styles.css", "a", "color", "#009900")),
)
kryterium(
    "R.4.4",
    "Wysokość 650px: lewy i prawy; szerokość: lewy 30%, prawy 70%; img 90%",
    wszystkie(
        css_dla("styles.css", b_lewy, "height", "650px"),
        css_dla("styles.css", b_prawy, "height", "650px"),
        css_dla("styles.css", b_lewy, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styles.css", b_prawy, "width", "70%", akceptuj_flex_grid=True),
        css("styles.css", "img", "width", "90%"),
    ),
)
kryterium("R.4.5", "Blok prawy: overflow auto", ktorykolwiek(css_dla("styles.css", b_prawy, "overflow", "auto"), css_dla("styles.css", b_prawy, "overflow-y", "auto")))
kryterium(
    "R.4.6",
    "Padding 10px: nagłówek, nawigacja, stopka; tabela: margin-top 20px lub margin auto",
    wszystkie(
        css_dla("styles.css", b_header, "padding", "10px"),
        css_dla("styles.css", b_nav, "padding", "10px"),
        css_dla("styles.css", b_footer, "padding", "10px"),
        ktorykolwiek(css("styles.css", "table", "margin-top", "20px"), css("styles.css", "table", "margin", "auto"), css("styles.css", "table", "margin", "20px auto")),
    ),
)
kryterium(
    "R.4.7",
    "ul: list-style-type square; li: text-align left",
    wszystkie(ktorykolwiek(css("styles.css", "ul", "list-style-type", "square"), css("styles.css", "ul", "list-style", "square")), css("styles.css", "li", "text-align", "left")),
)
kryterium("R.4.8", "Blok nawigacji: word-spacing 30px", css_dla("styles.css", b_nav, "word-spacing", "30px"))
kryterium(
    "R.4.9",
    "Tabela i wszystkie komórki tabeli (td, th): obramowanie 1px solid black",
    wszystkie(
        css("styles.css", "table", "border", "1px solid black"),
        css_dla("styles.css", b_prawy, "border", "1px solid black", selektor_html="td, th", wszystkie=True),
    ),
)
kryterium(
    "R.4.10",
    "Font-size 120%: nagłówek i stopka",
    wszystkie(css_dla("styles.css", b_header, "font-size", "120%"), css_dla("styles.css", b_footer, "font-size", "120%")),
)

# R.5 Skrypty PHP
wykonaj_sql("DELETE FROM osoby WHERE email = 'test.anna@example.com'")
s_z_danymi = wyslij_formularz(S, ["Testowa", "Anna", "ratownik", "test.anna@example.com"])
kryterium("R.5.1", "Skrypt PHP działa bez błędów i zawiera instrukcje zgodne z treścią zadania", wszystkie(php_ok(s_get), php_ok(s_z_danymi), kod_php(S, r"mysqli_query|->query\(|->prepare\(")))
kryterium("R.5.2", "Połączenie z serwerem i wybór bazy zdobywcy", php_polaczenie(S, "zdobywcy"))
kryterium("R.5.3", "Ostatnią operacją na bazie jest jej zamknięcie", php_zamkniecie(S))
kryterium("R.5.4", "Skrypt 1 zawiera zapytanie 2 (nazwisko, imie, funkcja, email z tabeli osoby)", kod_php(S, r"SELECT\s+`?nazwisko`?\s*,\s*`?imie`?\s*,\s*`?funkcja`?\s*,\s*`?email`?\s+FROM\s+`?osoby`?"))
kryterium(
    "R.5.5",
    "Skrypt 1 wyświetla w wierszach tabeli dane zwrócone zapytaniem (po 4 pola w odpowiednich komórkach)",
    wszystkie(
        html_tabela(b_prawy, wierszy=len(OSOBY) + 1, kolumn=4),
        html_wiersze_tabeli(b_prawy, OSOBY, kolejnosc=False),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt 2 wysyła zmodyfikowane zapytanie 4 z danymi z formularza (sprawdzenie w bazie)",
    sql_sprawdz(
        "SELECT nazwisko, imie, funkcja, email FROM osoby WHERE email = 'test.anna@example.com'",
        wierszy=1,
        zawiera_wiersz=("Testowa", "Anna", "ratownik", "test.anna@example.com"),
    ),
)
kryterium(
    "R.5.7",
    "Skrypt 2 pobiera dane z tablicy globalnej ($_POST/$_GET/$_REQUEST) i jest zabezpieczony na wypadek braku danych (otwarcie strony bez wysłania formularza nie wstawia osoby)",
    wszystkie(
        kod_php(S, r"\$_(POST|GET|REQUEST)\s*\["),
        kod_php(S, r"isset\s*\(|!\s*empty\s*\(|\$_SERVER\s*\[\s*['\"]REQUEST_METHOD['\"]\s*\]|==\s*['\"]POST['\"]|if\s*\(\s*\$_(POST|GET|REQUEST)\b"),
        sql_sprawdz("SELECT COUNT(*) FROM osoby WHERE nazwisko = '' OR email = ''", wartosc=0),
    ),
)
kryterium("R.5.8", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
