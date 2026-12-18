import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2025-01-11", baza="konkurs")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabeli do bazy konkurs udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: losowo dokładnie 5 rekordów (nazwa, opis, cena)",
    zapytanie(1, wierszy=5, kolumn=3, nazwy_kolumn=["nazwa", "opis", "cena"], sql_zawiera=[r"RAND\s*\(\s*\)", r"LIMIT\s+5"]),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: wszystkie pola nagród o cenie 100-1000 i ilości 2 sztuk (2 rekordy: id 7 i 14)",
    zapytanie(
        2,
        wierszy=2,
        warunek_wierszy=lambda w: (sorted(int(r[0]) for r in w) == [7, 14], f"id: {[r[0] for r in w]}, oczekiwano 7 i 14"),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: usunięcie rekordów bez ceny lub z ceną 0 (5 rekordów)",
    wszystkie(
        zapytanie(3, sql_zawiera=r"DELETE\s+FROM\s+`?nagrody`?"),
        (sprawdzarka._stan.wyniki_zapytan.get(3, {}).get("zmieniono") == 5, "zapytanie 3 nie usunęło 5 rekordów"),
        sql_sprawdz("SELECT COUNT(*) FROM nagrody WHERE cena IS NULL OR cena = 0", wartosc=0),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: nazwa, cena, data_dodania nagród z sierpnia 2021, rosnąco po dacie",
    zapytanie(
        4,
        kolumn=3,
        min_wierszy=1,
        nazwy_kolumn=["nazwa", "cena", "data_dodania"],
        warunek_wierszy=lambda w: (
            all(str(r[2]).startswith("2021-08-") for r in w) and [str(r[2]) for r in w] == sorted(str(r[2]) for r in w),
            "rekordy nie pochodzą z sierpnia 2021 lub nie są posortowane rosnąco po dacie",
        ),
    ),
)

# Strona konkurs.php
S = "konkurs.php"
s_get = pobierz_php(S)
b_header = blok(s_get, selektor="header")
b_lewy = blok(s_get, selektor="section")
b_prawy = blok(s_get, selektor="aside")
b_footer = blok(s_get, selektor="footer")

# R.2 Zawartość witryny internetowej
recznie("R.2.1", "Grafika puchar.png zawiera cień przesunięty w prawo i w dół")
kryterium("R.2.2", "Grafika puchar.png: rozmiar dokładnie 260x260 px, tło przezroczyste", obraz("puchar.png", 260, 260, przezroczyste=True))
kryterium(
    "R.2.3",
    "konkurs.php: HTML5, lang='pl', kodowanie, tytuł 'WOLONTARIAT SZKOLNY', head i body",
    wszystkie(plik_istnieje(S), html5(s_get), html_tytul(s_get, "WOLONTARIAT SZKOLNY")),
)
kryterium(
    "R.2.4",
    "Semantyczny podział: header, blok lewy, blok prawy, footer",
    wszystkie(html_semantyczne(s_get, ["header", "footer"]), (b_lewy.tag is not None and b_prawy.tag is not None, "brak bloku lewego lub prawego")),
)
kryterium("R.2.5", "W bloku lewym tabela o 4 kolumnach", html_tabela(b_lewy, kolumn=4, wymagaj_td=True))
kryterium(
    "R.2.6",
    "Tabela zawiera wiersz z komórkami nagłówkowymi (th)",
    (b_lewy.tag is not None and b_lewy.tag.find("tr") is not None and len(b_lewy.tag.find("tr").find_all("th")) == 4, "pierwszy wiersz tabeli nie zawiera 4 komórek <th>"),
)
kryterium("R.2.7", "W bloku prawym grafika puchar.png z alt='Puchar dla wolontariusza'", html_atrybut(b_prawy, "img[src='puchar.png']", "alt", "Puchar dla wolontariusza"))
kryterium("R.2.8", "W bloku prawym jedna lista punktowana z czterema elementami", wszystkie(html_element(b_prawy, "ul", dokladnie=1), html_element(b_prawy, "ul li", dokladnie=4)))
kryterium("R.2.9", "W bloku lewym przycisk 'Losuj nowe nagrody'", html_tekst(b_lewy, "button, input[type=submit], input[type=button]", "Losuj nowe nagrody") if b_lewy.tag is not None and b_lewy.tag.select("button") else html_przycisk_submit(b_lewy, tekst="Losuj nowe nagrody"))
kryterium(
    "R.2.10",
    "h1 'KONKURS - WOLONTARIAT SZKOLNY' w nagłówku, h3 'Konkursowe nagrody' w lewym, h4 'Polecane linki' w prawym, p w stopce",
    wszystkie(
        html_tekst(b_header, "h1", "KONKURS - WOLONTARIAT SZKOLNY"),
        html_tekst(b_lewy, "h3", "Konkursowe nagrody"),
        html_tekst(b_prawy, "h4", "Polecane linki"),
        html_element(b_footer, "p"),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 2 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styles.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_get, "styles.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
_linki_kw = [a for a in s_get.soup.select("a") if re.fullmatch(r"kwerenda[1-4]", normalizuj_tekst(a.get_text()))]
kryterium(
    "R.3.3",
    "Cztery odnośniki kwerenda1-kwerenda4; po wybraniu przynajmniej jednego otwiera/pobiera się plik graficzny",
    (
        len({normalizuj_tekst(a.get_text()) for a in _linki_kw}) == 4
        and any(
            (a.get("href") or "").lower().endswith((".png", ".jpg", ".jpeg", ".gif")) and plik_istnieje(a["href"].lstrip("./"))[0]
            for a in _linki_kw
        ),
        "brak czterech odnośników kwerenda1-4 albo żaden nie prowadzi do istniejącego pliku graficznego"
        + "".join(f" ({a['href']}: brak pliku)" for a in _linki_kw[:1] if a.get("href") and not plik_istnieje(a["href"].lstrip("./"))[0]),
    ),
)
kryterium(
    "R.3.4",
    "Kliknięcie przycisku przeładowuje stronę (przycisk submit w formularzu kierującym do tej samej strony)",
    wszystkie(html_przycisk_submit(b_lewy), html_formularz(b_lewy, ten_sam_plik=True, plik_strony=S)),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "Ciało strony: font-family Verdana, text-align center, padding górny i dolny 0, prawy i lewy 3%",
    wszystkie(
        css("styles.css", "body", "font-family", "Verdana"),
        css("styles.css", "body", "text-align", "center"),
        css("styles.css", "body", "padding-top", "0"),
        css("styles.css", "body", "padding-bottom", "0"),
        css("styles.css", "body", "padding-left", "3%"),
        css("styles.css", "body", "padding-right", "3%"),
    ),
)
_grad = ["linear-gradient(#FDFAAA, #5BBB77)", "linear-gradient(to bottom, #FDFAAA, #5BBB77)", "linear-gradient(180deg, #FDFAAA, #5BBB77)"]
kryterium(
    "R.4.2",
    "Tło: nagłówek #FDFAAA, lewy #FFA6A6, prawy linear-gradient(#FDFAAA, #5BBB77), stopka #5BBB77",
    wszystkie(
        css_dla("styles.css", b_header, "background-color", "#FDFAAA"),
        css_dla("styles.css", b_lewy, "background-color", "#FFA6A6"),
        ktorykolwiek(css_dla("styles.css", b_prawy, "background", _grad), css_dla("styles.css", b_prawy, "background-image", _grad)),
        css_dla("styles.css", b_footer, "background-color", "#5BBB77"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki: a #680808, h4 zielony, nagłówek #5BBB77, stopka #FFF555",
    wszystkie(
        css("styles.css", "a", "color", "#680808"),
        css("styles.css", "h4", "color", ["green", "darkgreen", "lime", "limegreen", "forestgreen", "seagreen", "#008000", "#00ff00", "#0f0", "#080", "#090", "#0a0", "#00a000", "#006400"]),
        css_dla("styles.css", b_header, "color", "#5BBB77"),
        css_dla("styles.css", b_footer, "color", "#FFF555"),
    ),
)
kryterium(
    "R.4.4",
    "ul: line-height 1.5, list-style-type square; th: tło #5BBB77, height 40px, font-size 16px",
    wszystkie(
        css("styles.css", "ul", "line-height", "1.5"),
        css("styles.css", "ul", "list-style-type", "square"),
        css("styles.css", "th", "background-color", "#5BBB77"),
        css("styles.css", "th", "height", "40px"),
        css("styles.css", "th", "font-size", "16px"),
    ),
)
kryterium("R.4.5", "Wysokość: lewy 600px, prawy 630px", wszystkie(css_dla("styles.css", b_lewy, "height", "600px"), css_dla("styles.css", b_prawy, "height", "630px")))
kryterium(
    "R.4.6",
    "Szerokość: lewy 79%, prawy 20%, table 80%",
    wszystkie(
        css_dla("styles.css", b_lewy, "width", "79%", akceptuj_flex_grid=True),
        css_dla("styles.css", b_prawy, "width", "20%", akceptuj_flex_grid=True),
        css("styles.css", "table", "width", "80%"),
    ),
)
kryterium(
    "R.4.7",
    "Padding: nagłówek 10px, stopka 15px; margin lewego: góra i dół 15px, prawy i lewy 0; tabela margin auto",
    wszystkie(
        css_dla("styles.css", b_header, "padding", "10px"),
        css_dla("styles.css", b_footer, "padding", "15px"),
        css_dla("styles.css", b_lewy, "margin-top", "15px"),
        css_dla("styles.css", b_lewy, "margin-bottom", "15px"),
        css_dla("styles.css", b_lewy, "margin-left", "0"),
        css_dla("styles.css", b_lewy, "margin-right", "0"),
        css("styles.css", "table", "margin", ["auto", "0 auto"]),
    ),
)
kryterium(
    "R.4.8",
    "text-shadow 5px 5px 10px black: nagłówek; box-shadow 5px 6px 10px black: blok lewy",
    wszystkie(css_dla("styles.css", b_header, "text-shadow", "5px 5px 10px black"), css_dla("styles.css", b_lewy, "box-shadow", "5px 6px 10px black")),
)
kryterium("R.4.9", "Stopka: font-weight bold, font-size 120%", wszystkie(css_dla("styles.css", b_footer, "font-weight", "bold"), css_dla("styles.css", b_footer, "font-size", "120%")))
kryterium("R.4.10", "Parzyste wiersze tabeli (tr:nth-child(even)): tło #FDFAAA", css("styles.css", "tr:nth-child(even)", "background-color", "#FDFAAA"))

# R.5 Skrypty PHP
def _tabela_ok(w):
    wiersze = b_lewy.tag.select("table tr")[1:] if b_lewy.tag is not None else []
    if len(wiersze) != 5:
        return False, f"w tabeli {len(wiersze)} wierszy danych, oczekiwano 5"
    baza = {(str(r[0]).strip(), str(r[1]).strip(), float(r[2])) for r in w}
    for nr, tr in enumerate(wiersze, 1):
        td = [t.get_text(strip=True) for t in tr.find_all("td")]
        if len(td) != 4 or td[0] != str(nr):
            return False, f"wiersz {nr}: komórki {td}"
        try:
            if (td[1], td[2], float(td[3])) not in baza:
                return False, f"wiersz {nr} ({td[1]}) nie odpowiada rekordowi tabeli nagrody"
        except ValueError:
            return False, f"wiersz {nr}: wartość {td[3]!r} nie jest liczbą"
    return True, ""


kryterium("R.5.1", "Skrypt PHP działa bez błędów i zawiera instrukcje zgodne z treścią zadania", wszystkie(php_ok(s_get), kod_php(S, r"mysqli_query|->query\(|->prepare\(")))
kryterium("R.5.2", "Połączenie z serwerem i wybór bazy konkurs", php_polaczenie(S, "konkurs"))
kryterium("R.5.3", "Ostatnią operacją na bazie jest jej zamknięcie", php_zamkniecie(S))
kryterium("R.5.4", "Skrypt zawiera zapytanie 1 (losowanie 5 nagród)", kod_php(S, r"SELECT\s+`?nazwa`?\s*,\s*`?opis`?\s*,\s*`?cena`?\s+FROM\s+`?nagrody`?\s+ORDER\s+BY\s+RAND\s*\(\s*\)\s+LIMIT\s+5"))
kryterium(
    "R.5.5",
    "Skrypt wyświetla w tabeli wartości od 1 do 5 w kolumnie Nr",
    (
        b_lewy.tag is not None and [tr.find_all("td")[0].get_text(strip=True) for tr in b_lewy.tag.select("table tr")[1:]] == ["1", "2", "3", "4", "5"],
        "pierwsza kolumna tabeli nie zawiera wartości 1-5",
    ),
)
kryterium(
    "R.5.6",
    "Skrypt wyświetla rekordy w osobnych wierszach tabeli zgodnie z przeznaczeniem kolumn (Nr, Nazwa, Opis, Wartość)",
    sql_sprawdz("SELECT nazwa, opis, cena FROM nagrody", warunek_wierszy=_tabela_ok),
)
kryterium("R.5.7", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
