import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2025-06-01", baza="gry", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy gry udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: id, nazwa, zdjecie z tabeli gry (min. 8 rekordów)",
    wszystkie(
        zapytanie(1, min_wierszy=8, kolumn=3),
        zapytanie_jak_wzor(1, "SELECT id, nazwa, zdjecie FROM gry", przed="INSERT INTO gry (nazwa, zdjecie) VALUES ('Inna gra', 'inna.jpg')"),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa, pierwsze 100 znaków opisu (LEFT), punkty, cena dla id = 1 (1 rekord)",
    wszystkie(
        zapytanie(2, wierszy=1, kolumn=4),
        zapytanie_jak_wzor(
            2,
            "SELECT nazwa, LEFT(opis, 100), punkty, cena FROM gry WHERE id = 1",
            przed="UPDATE gry SET nazwa = 'Test', punkty = 1000 WHERE id = 1",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa i punkty 5 gier o najwyższej punktacji, malejąco po punktach",
    wszystkie(
        zapytanie(3, wierszy=5, kolumn=2),
        zapytanie_jak_wzor(3, "SELECT nazwa, punkty FROM gry ORDER BY punkty DESC LIMIT 5"),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: wstawienie rekordu Zamczysko (200 punktów, cena 50, zamczysko.jpg) z automatycznym kluczem",
    wszystkie(
        zapytanie(4, sql_zawiera=r"INSERT\s+INTO\s+`?gry`?"),
        sql_sprawdz("SELECT nazwa, punkty, cena, zdjecie FROM gry WHERE nazwa = 'Zamczysko'", wierszy=1, zawiera_wiersz=("Zamczysko", 200, 50, "zamczysko.jpg")),
        # po dodaniu innej gry klucz ma nadać baza, a nie liczba wpisana w zapytaniu (zgodność opisu można pominąć)
        zapytanie_jak_wzor(
            4,
            "INSERT INTO gry (nazwa, opis, punkty, cena, zdjecie) VALUES ('Zamczysko', '', 200, 50, 'zamczysko.jpg')",
            przed="INSERT INTO gry (nazwa, opis, punkty, cena, zdjecie) VALUES ('Inna gra', '', 1, 1, 'inna.jpg')",
            kontrola="SELECT id, nazwa, punkty, cena, zdjecie FROM gry",
        ),
    ),
)

# Strona gry.php
S = "gry.php"
s_get = pobierz_php(S)
b_header = blok(s_get, selektor="header")
b_lewy = blok(s_get, selektor="section", indeks=0)
b_srodek = blok(s_get, selektor="section", indeks=1)
b_prawy = blok(s_get, selektor="section", indeks=2)
b_footer = blok(s_get, selektor="footer")
_span = b_lewy.tag.select_one("li span") if b_lewy.tag is not None else None
KLASA_PUNKTY = (_span.get("class") or [None])[0] if _span is not None else None
_gra = b_srodek.tag.find(["div", "article", "figure", "section"]) if b_srodek.tag is not None else None
b_gra = ElementRef(s_get, _gra, "blok gry w sekcji środkowej")

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Grafika zamczysko.jpg: szerokość 550 px, wysokość 309 px (±5 px)", obraz("zamczysko.jpg", 550, 309, tolerancja=5))
kryterium("R.2.2", "gry.php: <!DOCTYPE HTML>, lang='pl', kodowanie znaków w head", wszystkie(plik_istnieje(S), html5(s_get)))
kryterium("R.2.3", "Tytuł strony 'Gry komputerowe'", html_tytul(s_get, "Gry komputerowe"))
kryterium(
    "R.2.4",
    "Semantyczny podział: header, trzy sekcje (section), footer",
    wszystkie(html_semantyczne(s_get, ["header", "section", "footer"]), html_element(s_get, "section", dokladnie=3)),
)
kryterium(
    "R.2.5",
    "h1 'Ranking gier komputerowych' w nagłówku; h3 w lewej sekcji ('Top 5 gier w tym miesiącu' / 'Nasz sklep' / 'Stronę wykonał'); h3 'Dodaj nową grę' w prawej; przynajmniej jeden paragraf",
    wszystkie(
        html_tekst(b_header, "h1", "Ranking gier komputerowych"),
        ktorykolwiek(
            html_tekst(b_lewy, "h3", "Top 5 gier w tym miesiącu"),
            html_tekst(b_lewy, "h3", "Nasz sklep"),
            html_tekst(b_lewy, "h3", "Stronę wykonał"),
        ),
        html_tekst(b_prawy, "h3", "Dodaj nową grę"),
        html_element(s_get, "p"),
    ),
)
kryterium("R.2.6", "W sekcji lewej jedna lista punktowana (ul, li)", wszystkie(html_element(b_lewy, "ul", dokladnie=1), html_element(b_lewy, "ul li")))
kryterium(
    "R.2.7",
    "W sekcji prawej formularz z czterema polami edycyjnymi i przyciskiem 'DODAJ'; przynajmniej jedna etykieta",
    wszystkie(
        html_element(b_prawy, "form input:not([type=submit]):not([type=button])", dokladnie=4),
        html_przycisk_submit(b_prawy, tekst="DODAJ"),
        html_element(b_prawy, "form label"),
    ),
)
kryterium(
    "R.2.8",
    "W stopce formularz z jednym polem edycyjnym i przyciskiem 'Pokaż opis'",
    wszystkie(
        html_element(b_footer, "form input:not([type=submit]):not([type=button])", dokladnie=1),
        html_przycisk_submit(b_footer, tekst="Pokaż opis"),
    ),
)
kryterium("R.2.9", "Liczba punktów w sekcji lewej w dodatkowym elemencie (np. <span>)", html_element(b_lewy, "li span"))
kryterium("R.2.10", "W sekcji środkowej obraz z alt i atrybutem title", html_znacznik(b_srodek, "img", {"alt": None, "title": None}))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu (dla ekranów szerszych niż 800 px)")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_get, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "Odnośnik 'Tu kupisz gry' inicjuje otwarcie strony http://sklep.gry.pl",
    ktorykolwiek(
        html_link(s_get, href="http://sklep.gry.pl", tekst="Tu kupisz gry"),
        html_link(s_get, href="http://sklep.gry.pl/", tekst="Tu kupisz gry"),
        html_link(s_get, href="https://sklep.gry.pl", tekst="Tu kupisz gry"),
        html_link(s_get, href="https://sklep.gry.pl/", tekst="Tu kupisz gry"),
    ),
)
kryterium(
    "R.3.4",
    "Przynajmniej jeden formularz wysyła dane do tego samego pliku metodą POST",
    html_formularz(s_get, metoda="post", ten_sam_plik=True, plik_strony=S),
)
kryterium("R.3.5", "Przycisk z przynajmniej jednego formularza wysyła dane do skryptu (submit)", html_przycisk_submit(s_get))

# R.4 Styl CSS witryny internetowej
_WASKI_EKRAN = r"max-width\s*:\s*800px"


def _jedna_pod_druga():
    """Czy w @media (max-width: 800px) KAŻDA z trzech sekcji zajmuje całą szerokość (albo zmienia się układ ich rodzica)?"""
    def styl(cel, wlasciwosc, wartosc, selektor=None):
        return css_dla("styl.css", cel, wlasciwosc, wartosc, selektor_html=selektor, media=_WASKI_EKRAN)

    rodzic_sekcji = "main" if s_get.soup.select_one("main > section") else "body"
    return ktorykolwiek(
        wszystkie(*(
            ktorykolwiek(styl(b, "width", ["100%", "auto"]), styl(b, "float", "none"), styl(b, "display", "block"))
            for b in (b_lewy, b_srodek, b_prawy)
        )),
        styl(s_get, "display", "block", rodzic_sekcji),
        styl(s_get, "flex-direction", "column", rodzic_sekcji),
        styl(s_get, "grid-template-columns", ["1fr", "100%", "auto"], rodzic_sekcji),
    )


kryterium("R.4.1", "*: font-family Garamond, kolor czcionki biały", wszystkie(css("styl.css", "*", "font-family", "Garamond"), css("styl.css", "*", "color", "white")))
kryterium(
    "R.4.2",
    "Tło Indigo: nagłówek, sekcja lewa, prawa i stopka; czarne tło sekcji środkowej",
    wszystkie(
        css_dla("styl.css", b_header, "background-color", "Indigo"),
        css_dla("styl.css", b_lewy, "background-color", "Indigo"),
        css_dla("styl.css", b_prawy, "background-color", "Indigo"),
        css_dla("styl.css", b_footer, "background-color", "Indigo"),
        css_dla("styl.css", b_srodek, "background-color", "black"),
    ),
)
kryterium("R.4.3", "Pole edycyjne: kolor czcionki Indigo", css_dla("styl.css", s_get, "color", "Indigo", selektor_html="input[type=text]"))
kryterium(
    "R.4.4",
    "Wysokość: sekcje lewa, środkowa i prawa 600px; stopka 150px",
    wszystkie(
        css_dla("styl.css", b_lewy, "height", "600px"),
        css_dla("styl.css", b_srodek, "height", "600px"),
        css_dla("styl.css", b_prawy, "height", "600px"),
        css_dla("styl.css", b_footer, "height", "150px"),
    ),
)
kryterium(
    "R.4.5",
    "Sekcje obok siebie na ekranach szerszych niż 800px (20%, 60%, 20%); na węższych jedna pod drugą (@media max-width: 800px)",
    wszystkie(
        css_dla("styl.css", b_lewy, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_srodek, "width", "60%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "width", "20%", akceptuj_flex_grid=True),
        _jedna_pod_druga(),
    ),
)
kryterium("R.4.6", "Nagłówek: text-align center", css_dla("styl.css", b_header, "text-align", "center"))
kryterium(
    "R.4.7",
    "Padding: nagłówek 2px, element listy 5px; margin: pole edycyjne 10px",
    wszystkie(
        css_dla("styl.css", b_header, "padding", "2px"),
        css_dla("styl.css", s_get, "padding", "5px", selektor_html="li"),
        css_dla("styl.css", s_get, "margin", "10px", selektor_html="input[type=text]"),
    ),
)
kryterium("R.4.8", "Sekcja środkowa: overflow scroll", css_dla("styl.css", b_srodek, "overflow", "scroll"))
kryterium(
    "R.4.9",
    "Jedynie oznaczenie liczby punktów (klasa): tło Tomato, border-radius 50%, padding 5px (nie id)",
    wszystkie(
        (KLASA_PUNKTY is not None, "element z liczbą punktów nie ma klasy (zastosowanie id jest błędem)"),
        css_dla("styl.css", b_lewy, "background-color", "Tomato", selektor_html="li span", zakaz_id=True),
        css_dla("styl.css", b_lewy, "border-radius", "50%", selektor_html="li span", zakaz_id=True),
        css_dla("styl.css", b_lewy, "padding", "5px", selektor_html="li span", zakaz_id=True),
        css_tylko_dla("styl.css", b_lewy, "background-color", "Tomato", selektor_html="li span", poza="li, ul, h3, p"),
    ),
)
kryterium(
    "R.4.10",
    "Blok gry: bloki obok siebie, text-align center, padding 3px (klasa / selektor typu / potomka, nie id)",
    wszystkie(
        (_gra is not None, "brak bloku gry w sekcji środkowej"),
        ktorykolwiek(
            css_dla("styl.css", b_srodek, "float", "left", selektor_html="div", zakaz_id=True),
            css_dla("styl.css", b_srodek, "display", ["inline-block", "inline-flex"], selektor_html="div", zakaz_id=True),
            css_dla("styl.css", b_srodek, "display", ["flex", "grid"], zakaz_id=False),
        ),
        css_dla("styl.css", b_srodek, "text-align", "center", selektor_html="div", zakaz_id=True),
        css_dla("styl.css", b_srodek, "padding", "3px", selektor_html="div", zakaz_id=True),
    ),
)

# R.5 Skrypty PHP
s_dodaj = wyslij_formularz(S, wartosci=["TestowaGra", "Opis testowy", "25", "test.jpg"], przycisk_value="DODAJ")
_ile_przed = len(sql_wiersze("SELECT id FROM gry"))
s_dodaj_pusty = wyslij_formularz(S, wartosci=["", "Opis bez nazwy", "25", "test.jpg"], przycisk_value="DODAJ")
_dodano_pusty = len(sql_wiersze("SELECT id FROM gry")) - _ile_przed
wykonaj_sql("DELETE FROM gry WHERE opis = 'Opis bez nazwy'")
s_opisy = {nr: wyslij_formularz(S, wartosci=[nr], przycisk_value="Pokaż opis") for nr in (1, 3)}
s_opis_pusty = wyslij_formularz(S, wartosci=[""], przycisk_value="Pokaż opis")


def _opis_gry(nr):
    """Czy po wysłaniu id stopka zawiera '<nazwa>, <punkty> punktów, <cena> zł' i opis tej gry?"""
    b = blok(s_opisy[nr], selektor="footer")
    return sql_sprawdz(
        f"SELECT nazwa, punkty, cena, LEFT(opis, 40) FROM gry WHERE id = {nr}",
        wierszy=1,
        warunek_wierszy=lambda w: wszystkie(
            ktorykolwiek(*(html_tekst(b, None, f"{w[0][0]}, {w[0][1]} punktów, {cena} zł") for cena in (f"{w[0][2]:g}", f"{w[0][2]:.2f}"))),
            html_tekst(b, None, w[0][3]),
        ),
    )


kryterium("R.5.1", "Połączenie z serwerem bazy danych i wybór bazy gry", php_polaczenie(S, "gry"))
kryterium("R.5.2", "Ostatnią operacją na bazie jest jej zamknięcie", php_zamkniecie(S))
kryterium(
    "R.5.3",
    "Skrypt 1: zapytanie 3 / skrypt 2: zapytanie 1 / skrypt 3: zapytanie 2 z id z pola edycyjnego",
    ktorykolwiek(
        kod_php(S, r"SELECT\s+`?nazwa`?\s*,\s*`?punkty`?\s+FROM\s+`?gry`?\s+ORDER\s+BY\s+`?punkty`?\s+DESC\s+LIMIT\s+5"),
        kod_php(S, r"SELECT\s+`?id`?\s*,\s*`?nazwa`?\s*,\s*`?zdjecie`?\s+FROM\s+`?gry`?"),
        kod_php(S, r"SELECT\s+.*(LEFT|SUBSTR).*FROM\s+`?gry`?\s+WHERE\s+`?id`?\s*=\s*['\"]?\s*[\$']"),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt formularza działa tylko po wypełnieniu pola nazwa (skrypt 4) lub id (skrypt 3)",
    ktorykolwiek(
        wszystkie(
            php_ok(s_dodaj_pusty),
            (_dodano_pusty == 0, "po wysłaniu formularza z pustym polem nazwa skrypt 4 i tak wstawia rekord"),
            kod_php(S, r"\bif\s*\(|\?"),
        ),
        # samo isset() jest prawdziwe także dla pustego pola
        wszystkie(
            php_ok(s_opis_pusty),
            kod_php(S, r"!\s*empty\s*\(|[!=]==?\s*(''|\"\")|(''|\"\")\s*[!=]==?|\bif\s*\(\s*@?\$\w+\s*(\[[^\]]*\]\s*)?\)|is_numeric\s*\(|strlen\s*\("),
        ),
    ),
)
kryterium("R.5.5", "Skrypt pobiera dane z tablicy globalnej ($_POST, $_GET, $_REQUEST)", kod_php(S, r"\$_(POST|GET|REQUEST)\s*\["))
kryterium(
    "R.5.6",
    "Skrypt 1: nazwa i punkty (5 gier o najwyższej punktacji) jako elementy listy",
    wszystkie(
        php_ok(s_get),
        html_element(b_lewy, "ul li", dokladnie=5),
        sql_sprawdz(
            "SELECT nazwa, punkty FROM gry ORDER BY punkty DESC LIMIT 5",
            warunek_wierszy=lambda w: (
                all(normalizuj_tekst(r[0]) in normalizuj_tekst(li.get_text(" ")) and str(r[1]) in li.get_text(" ") for r, li in zip(w, b_lewy.tag.select("ul li"))),
                "elementy listy nie zawierają nazw i punktów 5 najlepszych gier",
            ),
        ),
    ),
)
kryterium(
    "R.5.7",
    "Skrypt 2: obrazy oraz ich nazwy zwrócone zapytaniem (wszystkie gry z tabeli)",
    sql_sprawdz(
        "SELECT nazwa, zdjecie FROM gry WHERE nazwa <> 'TestowaGra'",
        warunek_wierszy=lambda w: (
            b_srodek.tag is not None
            and len(b_srodek.tag.select("img")) == len(w)
            and all(any((i.get("src") == r[1]) for i in b_srodek.tag.select("img")) and normalizuj_tekst(r[0]) in normalizuj_tekst(b_srodek.tag.get_text(" ")) for r in w),
            "w sekcji środkowej nie ma obrazów i nazw wszystkich gier z bazy",
        ),
    ),
)
kryterium(
    "R.5.8",
    "Skrypt 3: napis '<nazwa>, <punkty> punktów, <cena> zł' oraz opis dla id z pola edycyjnego",
    wszystkie(*(php_ok(s) for s in s_opisy.values()), *(_opis_gry(nr) for nr in s_opisy)),
)
kryterium(
    "R.5.9",
    "Skrypt 4: wstawia do bazy rekord z danymi z formularza, liczba punktów = 0",
    wszystkie(
        php_ok(s_dodaj),
        sql_sprawdz("SELECT nazwa, opis, punkty, cena, zdjecie FROM gry WHERE nazwa = 'TestowaGra'", wierszy=1, zawiera_wiersz=("TestowaGra", "Opis testowy", 0, 25, "test.jpg")),
    ),
)
kryterium("R.5.10", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
