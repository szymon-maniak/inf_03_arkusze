import sys
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *


def _tresc(nazwa):
    return sprawdzarka._czytaj_tekst(sprawdzarka._stan.folder_rozwiazania / nazwa)

start("inf03-2025-01-03", baza="kalendarz")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabeli do bazy kalendarz udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: daty imienin Karola (3 rekordy: 05-30, 06-03, 11-04)",
    zapytanie(
        1,
        wierszy=3,
        kolumn=1,
        sql_zawiera=r"%Karola%",
        warunek_wierszy=lambda w: (sorted(str(r[0]) for r in w) == ["05-30", "06-03", "11-04"], f"daty: {[r[0] for r in w]}"),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: imiona osób obchodzących imieniny 4 maja (1 rekord: Moniki, Floriana, Władysława)",
    zapytanie(2, wierszy=1, kolumn=1, wartosc="Moniki, Floriana, Władysława"),
)
kryterium("R.1.5", "Zapytanie 3: liczba dat imienin osób z cząstką 'mir' (wartość 23)", zapytanie(3, wartosc=23))
kryterium(
    "R.1.6",
    "Zapytanie 4: dodana kolumna zyczenia typu tekstowego pomieszczającego 500 znaków",
    wszystkie(
        zapytanie(4, sql_zawiera=r"ALTER\s+TABLE\s+`?imieniny`?"),
        sql_sprawdz(
            "SELECT DATA_TYPE, CHARACTER_MAXIMUM_LENGTH FROM INFORMATION_SCHEMA.COLUMNS "
            "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'imieniny' AND COLUMN_NAME = 'zyczenia'",
            warunek_wierszy=lambda w: (
                len(w) == 1 and w[0][0].lower() in ("varchar", "char", "text", "mediumtext", "longtext") and int(w[0][1] or 0) >= 500,
                f"kolumna zyczenia: {w[0] if w else None}, oczekiwano typu tekstowego o długości min. 500",
            ),
        ),
    ),
)
kryterium(
    "R.1.7",
    "Plik imieniny.csv z wyeksportowanymi rekordami tabeli imieniny",
    wszystkie(
        plik_istnieje("imieniny.csv", niepusty=True),
        sql_sprawdz(
            "SELECT COUNT(*) FROM imieniny",
            warunek_wierszy=lambda w: (
                len([l for l in _tresc("imieniny.csv").splitlines() if l.strip()]) >= int(w[0][0]),
                "plik imieniny.csv zawiera mniej wierszy niż tabela imieniny",
            ),
        ),
        plik_zawiera("imieniny.csv", "Moniki, Floriana, Władysława"),
    ),
)

# Strona kalendarz.php
S = "kalendarz.php"
dzis = datetime.now(timezone.utc).date()  # PHP domyślnie używa strefy UTC
DNI = ["poniedziałek", "wtorek", "środa", "czwartek", "piątek", "sobota", "niedziela"]
s_get = pobierz_php(S)
s_post = wyslij_formularz(S, wartosci={"data": "2024-05-04"})
b_header = blok(s_get, selektor="header")
b_footer = blok(s_get, selektor="footer")
b_main = blok(s_get, selektor="main")
b_napis = blok(s_get, selektor="body > section")
b_lewy = blok(s_get, selektor="main > section", indeks=0)
b_srodek = blok(s_get, selektor="main > section", indeks=1)
b_prawy = blok(s_get, selektor="main > section", indeks=2)
b_srodek_post = blok(s_post, selektor="main > section", indeks=1)

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "Animacja kalendarz.gif: 500x500 px, przezroczystość, 12 klatek",
    obraz("kalendarz.gif", 500, 500, przezroczyste=True, klatki=12, format="GIF"),
)
kryterium("R.2.2", "Czas wyświetlenia klatki animacji 350 ms (parametry_animacji.png - sprawdzić dodatkowo ręcznie)", obraz("kalendarz.gif", czas_klatki=350, czas_tolerancja=10))
kryterium(
    "R.2.3",
    "kalendarz.php: HTML5, lang='pl', kodowanie, tytuł 'Kalendarz', head i body",
    wszystkie(plik_istnieje(S), html5(s_get), html_tytul(s_get, "Kalendarz")),
)
kryterium(
    "R.2.4",
    "Semantyczny podział: header (nagłówkowy), blok napisu, blok lewy, środkowy, prawy, footer",
    wszystkie(
        html_semantyczne(s_get, ["header", "footer"]),
        (
            len(s_get.soup.select("body section, body main, body aside, body article, body nav, body div")) >= 4,
            "za mało bloków (napisu, lewy, środkowy, prawy)",
        ),
    ),
)
kryterium(
    "R.2.5",
    "h1 'Dni, miesiące, lata…' w nagłówku, h2 'Sprawdź kto ma urodziny' w środkowym, h2 'Rodzaje kalendarzy' i paragraf w prawym",
    wszystkie(
        html_tekst(b_header, "h1", "Dni, miesiące, lata"),
        html_tekst(b_srodek, "h2", "Sprawdź kto ma urodziny"),
        html_tekst(b_prawy, "h2", "Rodzaje kalendarzy"),
        html_element(s_get, "p", min_ile=1),
    ),
)
kryterium(
    "R.2.6",
    "W bloku lewym tabela o 2 kolumnach i 13 wierszach ze scalonymi komórkami (rowspan)",
    wszystkie(
        html_tabela(b_lewy, wierszy=13, wymagaj_td=True),
        html_element(b_lewy, "td[rowspan]", min_ile=2),
        (
            b_lewy.tag is not None
            and all(
                sum(int(c.get("colspan", 1)) for c in tr.find_all(["td", "th"])) <= 2
                for tr in b_lewy.tag.find_all("tr")
            ),
            "tabela ma więcej niż 2 kolumny",
        ),
    ),
)
kryterium(
    "R.2.7",
    "Pierwszy wiersz tabeli zawiera komórki nagłówkowe th",
    (b_lewy.tag is not None and b_lewy.tag.find("tr") is not None and len(b_lewy.tag.find("tr").find_all("th")) == 2, "pierwszy wiersz nie ma dwóch <th>"),
)
kryterium(
    "R.2.8",
    "W bloku środkowym formularz z polem edycyjnym i przyciskiem 'wyślij'",
    wszystkie(html_element(b_srodek, "form input"), html_przycisk_submit(b_srodek, tekst="wyślij")),
)
kryterium(
    "R.2.9",
    "W bloku prawym jedna lista numerowana z dwoma elementami, każdy zagnieżdża listę punktowaną (3 i 2 elementy)",
    wszystkie(
        html_element(b_prawy, "ol", dokladnie=1),
        html_element(b_prawy, "ol > li", dokladnie=2),
        (
            b_prawy.tag is not None
            and [len(li.select("ul > li")) for li in b_prawy.tag.select("ol > li")] == [3, 2],
            "listy punktowane zagnieżdżone w <li> listy numerowanej nie mają 3 i 2 elementów",
        ),
    ),
)
kryterium("R.2.10", "W bloku prawym animacja kalendarz.gif z alt='Kalendarz Majów'", html_atrybut(b_prawy, "img[src='kalendarz.gif']", "alt", "Kalendarz Majów"))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 2 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_get, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "Kliknięcie animacji otwiera https://pl.wikipedia.org/wiki/Kalendarz_Majów w nowym oknie (target=_blank)",
    (
        any(
            urllib.parse.unquote(a.get("href") or "").rstrip("/") == "https://pl.wikipedia.org/wiki/Kalendarz_Majów"
            and a.get("target") == "_blank"
            and a.find("img", src="kalendarz.gif")
            for a in s_get.soup.find_all("a")
        ),
        "obraz kalendarz.gif nie jest odnośnikiem do https://pl.wikipedia.org/wiki/Kalendarz_Majów otwieranym w nowym oknie",
    ),
)
kryterium(
    "R.3.4",
    "Pole edycyjne typu date, min 2024-01-01, max 2024-12-31, atrybut required",
    wszystkie(
        html_atrybut(b_srodek, "input[type=date]", "min", "2024-01-01"),
        html_atrybut(b_srodek, "input[type=date]", "max", "2024-12-31"),
        html_atrybut(b_srodek, "input[type=date]", "required"),
    ),
)
kryterium("R.3.5", "Formularz wysyła dane metodą POST do tego samego pliku", html_formularz(b_srodek, metoda="post", ten_sam_plik=True, plik_strony=S))
kryterium("R.3.6", "Przycisk realizuje funkcję wysłania danych (submit)", html_przycisk_submit(b_srodek))

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "Ciało strony: font-family Bookman, Serif", ktorykolwiek(css("styl.css", "body", "font-family", "Bookman, Serif"), css("styl.css", "html", "font-family", "Bookman, Serif")))
kryterium(
    "R.4.2",
    "Tło: nagłówek i stopka Indigo, napis BlueViolet, lewy i prawy Lavender, środkowy GhostWhite",
    wszystkie(
        css_dla("styl.css", b_header, "background-color", "Indigo"),
        css_dla("styl.css", b_footer, "background-color", "Indigo"),
        css_dla("styl.css", b_napis, "background-color", "BlueViolet"),
        css_dla("styl.css", b_lewy, "background-color", "Lavender"),
        css_dla("styl.css", b_prawy, "background-color", "Lavender"),
        css_dla("styl.css", b_srodek, "background-color", "GhostWhite"),
    ),
)
kryterium(
    "R.4.3",
    "Biały kolor czcionki: nagłówek i stopka",
    wszystkie(css_dla("styl.css", b_header, "color", "white"), css_dla("styl.css", b_footer, "color", "white")),
)
kryterium(
    "R.4.4",
    "Wysokość 500px: lewy, środkowy, prawy; szerokość: lewy 25%, środkowy 40%, prawy 35%; img: width 50%",
    wszystkie(
        css_dla("styl.css", b_lewy, "height", "500px"),
        css_dla("styl.css", b_srodek, "height", "500px"),
        css_dla("styl.css", b_prawy, "height", "500px"),
        css_dla("styl.css", b_lewy, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_srodek, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "width", "35%", akceptuj_flex_grid=True),
        css("styl.css", "img", "width", "50%"),
    ),
)
kryterium(
    "R.4.5",
    "text-align: nagłówek, środkowy i stopka center; napis right",
    wszystkie(
        css_dla("styl.css", b_header, "text-align", "center"),
        css_dla("styl.css", b_srodek, "text-align", "center"),
        css_dla("styl.css", b_footer, "text-align", "center"),
        css_dla("styl.css", b_napis, "text-align", "right"),
    ),
)
kryterium(
    "R.4.6",
    "Padding 10px: nagłówek, napis, stopka, obraz; 3px: komórki tabeli; margin 30px: tabela i formularz",
    wszystkie(
        css_dla("styl.css", b_header, "padding", "10px"),
        css_dla("styl.css", b_napis, "padding", "10px"),
        css_dla("styl.css", b_footer, "padding", "10px"),
        css("styl.css", "img", "padding", "10px"),
        ktorykolwiek(css("styl.css", "td", "padding", "3px"), css("styl.css", "th, td", "padding", "3px")),
        css("styl.css", "table", "margin", "30px"),
        css("styl.css", "form", "margin", "30px"),
    ),
)
kryterium("R.4.7", "Obraz: float right", css("styl.css", "img", "float", "right"))
kryterium(
    "R.4.8",
    "Selektor p: font-size 150%, pochylenie, biały kolor",
    wszystkie(
        css("styl.css", "p", "font-size", "150%"),
        css("styl.css", "p", "font-style", ["italic", "oblique"]),
        css("styl.css", "p", "color", "white"),
    ),
)
kryterium(
    "R.4.9",
    "Tabela i komórki tabeli: obramowanie 1px solid Indigo",
    wszystkie(css("styl.css", "table", "border", "1px solid Indigo"), css("styl.css", "td", "border", "1px solid Indigo")),
)
kryterium("R.4.10", "Tabela: border-collapse collapse", css("styl.css", "table", "border-collapse", "collapse"))

# R.5 Skrypty PHP
kryterium("R.5.1", "Skrypt PHP działa bez błędów i zawiera instrukcje zgodne z treścią zadania", wszystkie(php_ok(s_get), php_ok(s_post), kod_php(S, r"mysqli_query|->query\(|->prepare\(")))
kryterium("R.5.2", "Połączenie z bazą kalendarz i zamknięcie połączenia", php_polaczenie(S, "kalendarz", wymagaj_zamkniecia=True))
kryterium(
    "R.5.3",
    "Instrukcja wysyłająca zmodyfikowane zapytanie 2 (data z formularza lub bieżąca data)",
    kod_php(S, r"SELECT\s+imiona\s+FROM\s+`?imieniny`?\s+WHERE\s+`?data`?\s*=\s*['\"]?\s*[\$']"),
)
kryterium(
    "R.5.4",
    "Skrypt 1: bieżący dzień tygodnia przekształcony na dzień tygodnia w języku polskim",
    wszystkie(
        kod_php(S, r"date\(\s*['\"](w|N|l|D)['\"]"),
        kod_php(S, r"poniedzia"),
        html_tekst(b_napis, None, "Dzisiaj jest"),
        (any(d in normalizuj_tekst(b_napis.tag.get_text()) for d in map(normalizuj_tekst, DNI)) if b_napis.tag is not None else False, "w bloku napisu brak polskiej nazwy dnia tygodnia"),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 1: bieżąca data w formacie mm-dd oraz dd-mm-yyyy",
    wszystkie(kod_php(S, r"date\(\s*['\"]m-d['\"]"), kod_php(S, r"date\(\s*['\"]d-m-Y['\"]")),
)
kryterium("R.5.6", "Skrypt 2 pobiera dane z tablicy globalnej ($_POST, $_GET lub $_REQUEST)", kod_php(S, r"\$_(POST|GET|REQUEST)\s*\["))
kryterium(
    "R.5.7",
    "Skrypt 2 ustala datę z formatu pola edycyjnego na format w bazie mm-dd",
    kod_php(S, r"date\(\s*['\"]m-d['\"]\s*,\s*strtotime\(|DATE_FORMAT\(|substr\(|explode\(", regex=True),
)
kryterium(
    "R.5.8",
    "Skrypt 1 wyświetla w bloku napisu 'Dzisiaj jest <dzień>, <dd-mm-yyyy>, imieniny: <imiona>'",
    wszystkie(
        html_tekst(b_napis, None, f"{dzis.strftime('%d-%m-%Y')}"),
        html_tekst(b_napis, None, "imieniny:"),
        sql_sprawdz(
            f"SELECT imiona FROM imieniny WHERE data = '{dzis.strftime('%m-%d')}'",
            warunek_wierszy=lambda w: (
                len(w) == 0 or html_tekst(b_napis, None, w[0][0])[0],
                f"w bloku napisu brak imion obchodzących dziś imieniny: {w[0][0] if w else ''}",
            ),
        ),
    ),
)
kryterium(
    "R.5.9",
    "Skrypt 2 wyświetla pod formularzem 'Dnia <yyyy-mm-dd> są imieniny: <imiona>' (dla 2024-05-04: Moniki, Floriana, Władysława)",
    html_tekst(b_srodek_post, None, "Dnia 2024-05-04 są imieniny: Moniki, Floriana, Władysława"),
)
kryterium("R.5.10", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
