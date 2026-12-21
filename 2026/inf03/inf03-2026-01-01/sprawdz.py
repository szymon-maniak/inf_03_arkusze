import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-01-01", baza="samochody", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy samochody udokumentowany w pliku import.jpg (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))


def _sprawdz_q1(wiersze):
    ceny = [float(w[2]) for w in wiersze]
    if any(str(w[0]) != "BM" for w in wiersze):
        return False, "nie wszystkie rekordy mają markę 'BM'"
    if ceny != sorted(ceny, reverse=True):
        return False, "wyniki nie są posortowane malejąco po cenie"
    if ceny[0] != 94000 or ceny[-1] != 84000:
        return False, f"zakres cen to {ceny[0]}..{ceny[-1]}, oczekiwano 94000..84000"
    return True, ""


kryterium(
    "R.1.3",
    "Zapytanie 1: pierwsze 15 pojazdów marki BM posortowane malejąco po cenie (94000..84000)",
    zapytanie(1, wierszy=15, kolumn=3, warunek_wierszy=_sprawdz_q1),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: średnia (92071.43) i maks. cena (98000) dla modelu 'meta', aliasy kolumn",
    zapytanie(
        2,
        wierszy=1,
        kolumn=2,
        nazwy_kolumn=["Średnia cena", "Maksymalna cena"],
        warunek_wierszy=lambda w: (
            abs(float(w[0][0]) - 92071.4286) < 1.0 and abs(float(w[0][1]) - 98000) < 0.01,
            f"otrzymano {w[0]}, oczekiwano ~92071.4286 i 98000",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: marka, model, cena, nazwa koloru i dopłata dla modelu 'alfa' (6 wierszy)",
    zapytanie(
        3,
        kolejnosc=False,
        wszystkie_wiersze=[
            ("BM", "alfa", 70000, "zielony", 0),
            ("BM", "alfa", 73000, "czarny", 0),
            ("BM", "alfa", 70000, "czarny", 0),
            ("BM", "alfa", 72000, "zielony metalik", 1000),
            ("BM", "alfa", 71000, "czerwony metalik", 1000),
            ("BM", "alfa", 70000, "czarny metalik", 1000),
        ],
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: 2 losowe rekordy z tabeli pojazdy (marka, model, cena)",
    zapytanie(4, wierszy=2, kolumn=3, sql_zawiera=r"RAND\s*\(\s*\)"),
)

strona = pobierz_php("index.php")
b_header = blok(strona, selektor="header")
b_nav = blok(strona, selektor="nav")
b_lewa = blok(strona, selektor="main > section", indeks=0)
b_srodkowa = blok(strona, selektor="main > section", indeks=1)
b_prawa = blok(strona, selektor="main > section", indeks=2)
b_footer = blok(strona, selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "index.php: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    wszystkie(plik_istnieje("index.php"), html5(strona, wymagaj_charset=False, wymagaj_head_body=False)),
)
kryterium(
    "R.2.2",
    "W head kodowanie polskich znaków i tytuł 'Konfigurator samochodów'",
    wszystkie(
        html5(strona, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
        html_tytul(strona, "Konfigurator samochodów"),
    ),
)
kryterium(
    "R.2.3",
    "Podział strony: header, nav, main -> 3x section, footer",
    wszystkie(
        html_semantyczne(strona, ["header", "nav", "main", "section", "footer"]),
        html_element(strona, "main section", min_ile=3),
    ),
)
kryterium(
    "R.2.4",
    "Nagłówki h1/h2/h3 ('111 222 444') oraz paragraf 'Stronę wykonał:' z numerem zdającego w stopce",
    wszystkie(
        html_tekst(b_header, "h1", "Serwis konfiguracji samochodów"),
        html_tekst(b_nav, "h2", ["Samochody", "Konfigurator", "Kontakt"]),
        html_tekst(b_prawa, "h3", "111 222 444"),
        html_podpis(b_footer, "p", "Stronę wykonał:"),
    ),
)
kryterium(
    "R.2.5",
    "Obrazy a1.jpg ('Konfiguracja 1'), a2.jpg ('Konfiguracja 2'), a3.png ('Samochód')",
    wszystkie(
        html_atrybut(strona, "img[src='a1.jpg']", "alt", "Konfiguracja 1", tolerancyjnie=True),
        html_atrybut(strona, "img[src='a2.jpg']", "alt", "Konfiguracja 2", tolerancyjnie=True),
        html_atrybut(strona, "img[src='a3.png']", "alt", "Samochód", tolerancyjnie=True),
    ),
)


def _kolumny_srodkowej(oczekiwane):
    """Liczy kolumny tabeli z uwzględnieniem scalonych komórek (colspan i rowspan)."""
    tabela = b_srodkowa.tag.select_one("table") if b_srodkowa.tag else None
    if tabela is None:
        return False, "brak tabeli w sekcji środkowej"
    zajete = set()
    for y, tr in enumerate(tabela.find_all("tr")):
        x = 0
        for komorka in tr.find_all(["td", "th"], recursive=False):
            while (y, x) in zajete:
                x += 1
            szer, wys = (int(w) if (w := komorka.get(a, "1")).isdigit() else 1 for a in ("colspan", "rowspan"))
            zajete |= {(y + dy, x + dx) for dy in range(wys) for dx in range(szer)}
    ile = max((x + 1 for _, x in zajete), default=0)
    return ile == oczekiwane, f"tabela w sekcji środkowej ma {ile} kolumn, oczekiwano {oczekiwane}"


kryterium(
    "R.2.6",
    "W sekcji lewej tabela 4-kolumnowa, w środkowej 3-kolumnowa z 7 wierszami (table, tr, td)",
    wszystkie(
        html_tabela(b_lewa, kolumn=4, wymagaj_td=True),
        html_tabela(b_srodkowa, wierszy=7, wymagaj_td=True),
        _kolumny_srodkowej(3),
    ),
)
kryterium(
    "R.2.7",
    "Tabela środkowa: colspan='2' w 1. wierszu, colspan='3' przy obrazie, rowspan='2' przy cenie",
    wszystkie(
        html_atrybut(b_srodkowa, "table tr:first-child > :first-child", "colspan", "2"),
        html_element(b_srodkowa, "table [colspan='3'] img"),
        html_tekst(b_srodkowa, "table [rowspan='2']", re.compile(r"^\d{4,}")),
    ),
)
kryterium(
    "R.2.8",
    "Pierwszy wiersz tabeli środkowej zawiera <th> 'Konfiguracja' i 'Cena'",
    wszystkie(
        html_tekst(b_srodkowa, "table tr:first-child th", "Konfiguracja"),
        html_tekst(b_srodkowa, "table tr:first-child th", "Cena"),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(strona, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "*: text-align center, font-family Helvetica, sans-serif",
    wszystkie(
        css("styl.css", "*", "text-align", "center"),
        css("styl.css", "*", "font-family", "Helvetica, sans-serif"),
    ),
)
kryterium(
    "R.4.2",
    "Tło: header i footer DarkGreen, nav ForestGreen, wszystkie sekcje LightGreen",
    wszystkie(
        css_dla("styl.css", b_header, "background-color", "DarkGreen"),
        css_dla("styl.css", b_footer, "background-color", "DarkGreen"),
        css_dla("styl.css", b_nav, "background-color", "ForestGreen"),
        css_dla("styl.css", b_lewa, "background-color", "LightGreen"),
        css_dla("styl.css", b_srodkowa, "background-color", "LightGreen"),
        css_dla("styl.css", b_prawa, "background-color", "LightGreen"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki biały dla header, nav i footer",
    wszystkie(
        css_dla("styl.css", b_header, "color", "white"),
        css_dla("styl.css", b_nav, "color", "white"),
        css_dla("styl.css", b_footer, "color", "white"),
    ),
)
kryterium(
    "R.4.4",
    "Sekcje: height 550px, width 33.3%; table: width 90%; h2: width 33%",
    wszystkie(
        css_dla("styl.css", b_lewa, "height", "550px"),
        css_dla("styl.css", b_srodkowa, "height", "550px"),
        css_dla("styl.css", b_prawa, "height", "550px"),
        css_dla("styl.css", b_lewa, "width", "33.3%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_srodkowa, "width", "33.3%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawa, "width", "33.3%", akceptuj_flex_grid=True),
        css("styl.css", "table", "width", "90%"),
        css("styl.css", "h2", "width", "33%"),
    ),
)
kryterium(
    "R.4.5",
    "Paski przewijania (overflow: auto) dla wszystkich sekcji",
    wszystkie(
        css_dla("styl.css", b_lewa, "overflow", "auto"),
        css_dla("styl.css", b_srodkowa, "overflow", "auto"),
        css_dla("styl.css", b_prawa, "overflow", "auto"),
    ),
)
kryterium(
    "R.4.6",
    "padding 2px dla header/nav/footer, jedynie górny padding 10px dla wszystkich sekcji",
    wszystkie(
        css_dla("styl.css", b_header, "padding", "2px"),
        css_dla("styl.css", b_nav, "padding", "2px"),
        css_dla("styl.css", b_footer, "padding", "2px"),
        css_jedynie("styl.css", b_lewa, "padding", {"top": "10px"}),
        css_jedynie("styl.css", b_srodkowa, "padding", {"top": "10px"}),
        css_jedynie("styl.css", b_prawa, "padding", {"top": "10px"}),
    ),
)
kryterium(
    "R.4.7",
    "table, td, th: border 1px solid DarkGreen; table: border-collapse collapse",
    wszystkie(
        css("styl.css", "table", "border", "1px solid DarkGreen"),
        css("styl.css", "td", "border", "1px solid DarkGreen"),
        css("styl.css", "th", "border", "1px solid DarkGreen"),
        css("styl.css", "table", "border-collapse", "collapse"),
    ),
)
kryterium("R.4.8", "h2: display inline-block", css("styl.css", "h2", "display", "inline-block"))
kryterium(
    "R.4.9",
    "Jedynie obrazy z sekcji środkowej: width 95%, border-radius 8px",
    wszystkie(
        css_dla("styl.css", b_srodkowa, "width", "95%", selektor_html="img"),
        css_dla("styl.css", b_srodkowa, "border-radius", "8px", selektor_html="img"),
        nie_(css_dla("styl.css", b_prawa, "border-radius", "8px", selektor_html="img"), "styl obrazów działa też poza sekcją środkową"),
    ),
)
kryterium(
    "R.4.10",
    "Jedynie wiersze tabeli z sekcji lewej :hover: background-color ForestGreen",
    wszystkie(
        css_dla("styl.css", b_lewa, "background-color", "ForestGreen", selektor_html="tr", pseudoklasa="hover"),
        nie_(
            css_dla("styl.css", b_srodkowa, "background-color", "ForestGreen", selektor_html="tr", pseudoklasa="hover"),
            "styl :hover dla tr działa też na tabeli środkowej",
        ),
    ),
)

# R.5 Skrypt połączenia z bazą
kryterium(
    "R.5.1",
    "Połączenie z serwerem bazy i wybór bazy samochody (bez błędów PHP)",
    wszystkie(php_ok(strona), php_polaczenie("index.php", "samochody")),
)
kryterium("R.5.2", "Zamknięcie połączenia z bazą", php_zamkniecie("index.php"))
kryterium(
    "R.5.3",
    "Skrypty wysyłają zapytanie 3 lub zapytanie 4",
    wszystkie(
        kod_php("index.php", r"(mysqli_query|->\s*(query|prepare))\s*\("),
        ktorykolwiek(
            kod_php("index.php", r"SELECT\b[^;]*\bkolory\b[^;]*\bmodel\b[^;]*\balfa\b"),
            kod_php("index.php", r"SELECT\b[^;]*\bpojazdy\b[^;]*\bRAND\s*\(\s*\)\s*LIMIT\s+2\b"),
        ),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt 1 oblicza cenę całkowitą jako sumę ceny i dopłaty za kolor",
    ktorykolwiek(
        kod_php("index.php", r"\+\s*\$|\+\s*doplata"),
        kod_php("index.php", r"cena\s*\+\s*doplata"),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 1 używa pętli przechodzącej po wszystkich zwróconych rekordach (6 wierszy)",
    wszystkie(
        kod_php("index.php", r"\b(while|foreach|for)\s*\("),
        html_tabela(b_lewa, wierszy=6, kolumn=4, wymagaj_td=True),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt 1 wyświetla markę, model, kolor i cenę całkowitą w tabeli lewej (70000, 73000, 70000, 73000, 72000, 71000)",
    html_wiersze_tabeli(
        b_lewa,
        [
            ("BM", "alfa", kolor, re.compile(rf"^{cena}([.,]0+)?( ?zł)?$"))
            for kolor, cena in (
                ("zielony", 70000),
                ("czarny", 73000),
                ("czarny", 70000),
                ("zielony metalik", 73000),
                ("czerwony metalik", 72000),
                ("czarny metalik", 71000),
            )
        ],
        kolejnosc=False,
    ),
)


def _sprawdz_skrypt2():
    if b_srodkowa.tag is None:
        return False, "brak sekcji środkowej"
    wiersze_marka = [tr for tr in b_srodkowa.tag.select("table tr") if "marka" in normalizuj_tekst(tr.get_text())]
    wiersze_model = [tr for tr in b_srodkowa.tag.select("table tr") if "model" in normalizuj_tekst(tr.get_text())]
    if len(wiersze_marka) < 2 or len(wiersze_model) < 2:
        return False, f"oczekiwano 2 rekordów (Marka + Model), znaleziono {len(wiersze_marka)}x Marka, {len(wiersze_model)}x Model"
    for tr in wiersze_marka:
        tds = tr.find_all("td")
        if len(tds) < 3 or not tds[1].get_text(strip=True) or not tds[2].get_text(strip=True).isdigit():
            return False, f"niepełny wiersz marki/ceny w tabeli środkowej: {[t.get_text(strip=True) for t in tds]}"
    for tr in wiersze_model:
        tds = tr.find_all("td")
        if len(tds) < 2 or not tds[1].get_text(strip=True):
            return False, f"pusty model w tabeli środkowej"
    return True, ""


kryterium(
    "R.5.7",
    "Skrypt 2 wyświetla dwa wylosowane rekordy (markę, model i cenę)",
    _sprawdz_skrypt2(),
)
recznie("R.5.8", "Zastosowana zmienna oraz nazwy wszystkich zmiennych znaczące (PL lub EN)")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
