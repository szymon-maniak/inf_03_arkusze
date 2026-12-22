import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2025-01-10", baza="szachy", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabeli do bazy szachy udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: pseudonim, tytul, ranking, klasa dla rankingu > 2787 malejąco (10 rekordów)",
    wszystkie(
        zapytanie(1, wierszy=10, kolumn=4),
        # rankingi bez powtórzeń, żeby kolejność była jednoznaczna, oraz wartości graniczne 2787 i 2788
        zapytanie_jak_wzor(
            1,
            "SELECT pseudonim, tytul, ranking, klasa FROM zawodnicy WHERE ranking > 2787 ORDER BY ranking DESC",
            przed="UPDATE zawodnicy SET ranking = 3000 + id_zawodnika WHERE ranking > 2787; "
            "UPDATE zawodnicy SET ranking = 2787 WHERE id_zawodnika = 14; UPDATE zawodnicy SET ranking = 2788 WHERE id_zawodnika = 15",
        ),
    ),
)
kryterium("R.1.4", "Zapytanie 2: losowe dwa rekordy (pseudonim, klasa)", zapytanie(2, wierszy=2, kolumn=2, nazwy_kolumn=["pseudonim", "klasa"], sql_zawiera=r"RAND\s*\(\s*\)"))
kryterium(
    "R.1.5",
    "Zapytanie 3: aktualizacja klasy 4A na 5A (brak 4A, są wpisy 5A)",
    wszystkie(
        zapytanie(3, sql_zawiera=r"UPDATE\s+`?zawodnicy`?"),
        sql_sprawdz("SELECT COUNT(*) FROM zawodnicy WHERE klasa = '4A'", wartosc=0),
        sql_sprawdz("SELECT COUNT(*) FROM zawodnicy WHERE klasa = '5A'", warunek_wierszy=lambda w: (int(w[0][0]) > 0, "brak wpisów z klasą 5A")),
        zapytanie_jak_wzor(3, "UPDATE zawodnicy SET klasa = '5A' WHERE klasa = '4A'"),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: pseudonim, data_zdobycia i liczba dni (alias dni) dla zawodników z tytułem (30 wierszy)",
    wszystkie(
        zapytanie(4, wierszy=30, kolumn=3, nazwy_kolumn=["pseudonim", "data_zdobycia", "dni"]),
        zapytanie_jak_wzor(
            4, "SELECT pseudonim, data_zdobycia, DATEDIFF(CURDATE(), data_zdobycia) FROM zawodnicy WHERE tytul <> ''"
        ),
    ),
)

# Strona szachy.php
S = "szachy.php"
s_get = pobierz_php(S)
s_post = wyslij_formularz(S)
b_header = blok(s_get, selektor="header")
b_lewy = blok(s_get, zawiera_selektor="ul")
b_prawy = blok(s_get, zawiera_selektor="h3")
b_footer = blok(s_get, selektor="footer")

# R.2 Zawartość witryny internetowej
recznie("R.2.1", "Grafika logo.png: szachownica i cztery figury, czarna wieża na skrajnym prawym polu szachownicy, tło przezroczyste")
kryterium("R.2.2", "Grafika logo.png: szerokość 320 px, wysokość 267 px (±5 px), tło przezroczyste", obraz("logo.png", 320, 267, tolerancja=5, przezroczyste=True))
kryterium(
    "R.2.3",
    "szachy.php: HTML5, lang='pl', kodowanie, tytuł 'KOŁO SZACHOWE', head i body",
    wszystkie(plik_istnieje(S), html5(s_get), html_tytul(s_get, "KOŁO SZACHOWE")),
)
kryterium(
    "R.2.4",
    "Semantyczny podział: header, blok lewy, blok prawy, footer",
    wszystkie(html_semantyczne(s_get, ["header", "footer"]), (b_lewy.tag is not None and b_prawy.tag is not None, "brak bloku lewego lub prawego")),
)
kryterium(
    "R.2.5",
    "h2 'Koło szachowe gambit piona' w nagłówku, h4 'Polecane linki' w lewym, h3 'Najlepsi gracze naszego koła' i paragraf w prawym",
    wszystkie(
        html_tekst(b_header, "h2", "Koło szachowe gambit piona"),
        html_tekst(b_lewy, "h4", "Polecane linki"),
        html_tekst(b_prawy, "h3", "Najlepsi gracze naszego koła"),
        html_element(b_prawy, "p"),
    ),
)
kryterium("R.2.6", "W bloku lewym logo z alt='Logo koła'", html_atrybut(b_lewy, "img[src='logo.png']", "alt", "Logo koła"))
kryterium("R.2.7", "W bloku lewym jedna lista punktowana z czterema elementami", wszystkie(html_element(b_lewy, "ul", dokladnie=1), html_element(b_lewy, "ul li", dokladnie=4)))
kryterium("R.2.8", "W bloku prawym tabela o 5 kolumnach", html_tabela(b_prawy, kolumn=5, wymagaj_td=True))
kryterium(
    "R.2.9",
    "Pierwszy wiersz tabeli zawiera komórki nagłówkowe th",
    (b_prawy.tag is not None and b_prawy.tag.find("tr") is not None and len(b_prawy.tag.find("tr").find_all("th")) == 5, "pierwszy wiersz tabeli nie zawiera 5 komórek <th>"),
)
kryterium("R.2.10", "Znacznik <em> w nagłówku drugiego stopnia w bloku nagłówkowym", html_tekst(b_header, "h2 em", re.compile(r"\w{3}")))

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
        for a in s_get.soup.select("a")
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
kryterium(
    "R.3.4",
    "Przycisk 'Losuj nową parę graczy' uruchamia skrypt (przycisk submit w formularzu)",
    wszystkie(html_przycisk_submit(b_prawy, tekst="Losuj nową parę graczy"), html_formularz(b_prawy)),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Helvetica", css("styles.css", "*", "font-family", "Helvetica"))
kryterium(
    "R.4.2",
    "Tło #FFD966: nagłówek, lewy i stopka; #C5E0B4: prawy",
    wszystkie(
        css_dla("styles.css", b_header, "background-color", "#FFD966"),
        css_dla("styles.css", b_lewy, "background-color", "#FFD966"),
        css_dla("styles.css", b_footer, "background-color", "#FFD966"),
        css_dla("styles.css", b_prawy, "background-color", "#C5E0B4"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki: biały dla nagłówka i stopki; SeaGreen dla selektorów a i h4",
    wszystkie(
        css_dla("styles.css", b_header, "color", "white"),
        css_dla("styles.css", b_footer, "color", "white"),
        css("styles.css", "a", "color", "SeaGreen"),
        css("styles.css", "h4", "color", "SeaGreen"),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość 450px: lewy i prawy; szerokość: lewy 25%, prawy 75%, tabela 70%",
    wszystkie(
        css_dla("styles.css", b_lewy, "height", "450px"),
        css_dla("styles.css", b_prawy, "height", "450px"),
        css_dla("styles.css", b_lewy, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styles.css", b_prawy, "width", "75%", akceptuj_flex_grid=True),
        css("styles.css", "table", "width", "70%"),
    ),
)
kryterium(
    "R.4.5",
    "text-align center: nagłówek, prawy i stopka",
    wszystkie(css_dla("styles.css", b_header, "text-align", "center"), css_dla("styles.css", b_prawy, "text-align", "center"), css_dla("styles.css", b_footer, "text-align", "center")),
)
kryterium(
    "R.4.6",
    "Padding 20px: nagłówek i stopka; tabela: margin auto",
    wszystkie(css_dla("styles.css", b_header, "padding", "20px"), css_dla("styles.css", b_footer, "padding", "20px"), css("styles.css", "table", "margin", ["auto", "0 auto"])),
)
kryterium(
    "R.4.7",
    "ul: list-style-type square, line-height 1.5",
    wszystkie(
        ktorykolwiek(css("styles.css", "ul", "list-style-type", "square"), css("styles.css", "ul", "list-style", "square")),
        css("styles.css", "ul", "line-height", "1.5"),
    ),
)
kryterium(
    "R.4.8",
    "text-shadow 5px 5px 10px black: nagłówek i stopka; box-shadow 0 0 15px black inset: blok prawy",
    wszystkie(
        css_dla("styles.css", b_header, "text-shadow", "5px 5px 10px black"),
        css_dla("styles.css", b_footer, "text-shadow", "5px 5px 10px black"),
        css_dla("styles.css", b_prawy, "box-shadow", ["0 0 15px black inset", "inset 0 0 15px black"]),
    ),
)
kryterium(
    "R.4.9",
    "table, th, td: obramowanie 1px solid black; table: border-collapse collapse",
    wszystkie(
        css("styles.css", "table", "border", "1px solid black"),
        css("styles.css", "th", "border", "1px solid black"),
        css("styles.css", "td", "border", "1px solid black"),
        css("styles.css", "table", "border-collapse", "collapse"),
    ),
)
kryterium("R.4.10", "Stopka: font-size 120%", css_dla("styles.css", b_footer, "font-size", "120%"))

# R.5 Skrypty PHP
kryterium("R.5.1", "Skrypt PHP działa bez błędów i zawiera instrukcje zgodne z treścią zadania", wszystkie(php_ok(s_get), php_ok(s_post), kod_php(S, r"mysqli_query|->query\(|->prepare\(")))
kryterium("R.5.2", "Połączenie z serwerem i wybór bazy szachy", php_polaczenie(S, "szachy"))
kryterium("R.5.3", "Ostatnią operacją na bazie jest jej zamknięcie", php_zamkniecie(S))
kryterium(
    "R.5.4",
    "Skrypt 1 zawiera zapytanie 1 lub skrypt 2 zawiera zapytanie 2",
    ktorykolwiek(
        kod_php(S, r"SELECT\s+`?pseudonim`?\s*,\s*`?tytul`?\s*,\s*`?ranking`?\s*,\s*`?klasa`?\s+FROM\s+`?zawodnicy`?\s+WHERE\s+`?ranking`?\s*>\s*2787"),
        kod_php(S, r"SELECT\s+`?pseudonim`?\s*,\s*`?klasa`?\s+FROM\s+`?zawodnicy`?\s+ORDER\s+BY\s+RAND\s*\(\s*\)\s+LIMIT\s+2"),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 1 wyświetla w pierwszej kolumnie tabeli kolejne liczby od 1 (pętla)",
    wszystkie(
        (
            [tr.find_all("td")[0].get_text(strip=True) for tr in b_prawy.tag.select("table tr")[1:]] == [str(i) for i in range(1, 11)]
            if b_prawy.tag is not None
            else False,
            "pierwsza kolumna tabeli nie zawiera kolejnych liczb 1-10",
        ),
        kod_php(S, r"\b(while|for|foreach)\b"),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt 1 wyświetla rekordy w osobnych wierszach tabeli zgodnie z przeznaczeniem kolumn (10 wierszy po 5 komórek)",
    wszystkie(
        html_element(b_prawy, "table tr", dokladnie=11),
        (
            b_prawy.tag is not None and all(len(tr.find_all("td")) == 5 for tr in b_prawy.tag.select("table tr")[1:]),
            "nie każdy wiersz danych ma 5 komórek",
        ),
        sql_sprawdz(
            "SELECT pseudonim, tytul, ranking, klasa FROM zawodnicy WHERE ranking > 2787 ORDER BY ranking DESC",
            warunek_wierszy=lambda w: (
                b_prawy.tag is not None
                and [[td.get_text(strip=True) for td in tr.find_all("td")][1:] for tr in b_prawy.tag.select("table tr")[1:]]
                == [[str(c) for c in r] for r in w],
                "dane w tabeli nie odpowiadają kolumnom wyniku zapytania 1",
            ),
        ),
    ),
)


def _wylosowani(strona):
    """Zawodnicy (pseudonim i klasa) wypisani w bloku prawym poza tabelą, np. {("BananD", "3A"), ("WanHao", "3B")}."""
    prawy = blok(strona, zawiera_selektor="h3").tag
    if prawy is None:
        return set()
    tekst = " ".join(t for t in prawy.find_all(string=True) if t.find_parent("table") is None)
    zawodnicy = sql_wiersze("SELECT DISTINCT pseudonim, klasa FROM zawodnicy")
    return {(p, k) for p, k in zawodnicy if re.search(rf"(?<!\w){re.escape(p)}\W{{1,5}}{re.escape(k)}(?!\w)", tekst)}


# Skrypt 2 może działać od razu lub dopiero po wciśnięciu przycisku; kolejne losowania mają dawać różne pary
_pary = [_wylosowani(s) for s in (s_post, *(wyslij_formularz(S) for _ in range(3)))]
kryterium(
    "R.5.7",
    "Skrypt 2 po wciśnięciu przycisku wyświetla zwrócone zapytaniem dwa losowe rekordy (dwóch zawodników z klasami)",
    wszystkie(
        (
            all(len(para) == 2 for para in _pary),
            "poza tabelą nie wyświetlono dokładnie dwóch rekordów (pseudonim klasa) z tabeli zawodnicy",
        ),
        (len({frozenset(para) for para in _pary}) > 1, "po każdym wciśnięciu przycisku wyświetlana jest ta sama para"),
    ),
)
kryterium("R.5.8", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
