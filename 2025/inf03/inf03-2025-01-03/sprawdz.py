import sys
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from PIL import ImageSequence

import sprawdzarka
from sprawdzarka import *


def _tresc(nazwa):
    return sprawdzarka._czytaj_tekst(sprawdzarka._stan.folder_rozwiazania / nazwa)

start("inf03-2025-01-03", baza="kalendarz", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabeli do bazy kalendarz udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: daty imienin Karola (3 rekordy: 05-30, 06-03, 11-04)",
    wszystkie(
        zapytanie(1, kolumn=1, wszystkie_wiersze=[("05-30",), ("06-03",), ("11-04",)], kolejnosc=False),
        zapytanie_jak_wzor(1, "SELECT data FROM imieniny WHERE imiona LIKE '%Karola%'"),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: imiona osób obchodzących imieniny 4 maja (1 rekord: Moniki, Floriana, Władysława)",
    wszystkie(
        zapytanie(2, wierszy=1, kolumn=1, wartosc="Moniki, Floriana, Władysława"),
        zapytanie_jak_wzor(
            2,
            "SELECT imiona FROM imieniny WHERE data = '05-04'",
            przed="UPDATE imieniny SET imiona = 'Jana' WHERE data = '05-04'",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: liczba dat imienin osób z cząstką 'mir' (jedynie wartość 23)",
    wszystkie(
        zapytanie(3, wierszy=1, kolumn=1, wartosc=23),
        zapytanie_jak_wzor(
            3,
            "SELECT COUNT(data) FROM imieniny WHERE imiona LIKE '%mir%'",
            przed="UPDATE imieniny SET imiona = 'Dobromira, Jana' WHERE data = '01-01'",
        ),
    ),
)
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
# PHP domyślnie używa strefy UTC, ale w php.ini może być ustawiony czas lokalny
DZIS = sorted({datetime.now(timezone.utc).date(), date.today()})
DNI = ["poniedziałek", "wtorek", "środa", "czwartek", "piątek", "sobota", "niedziela"]
s_get = pobierz_php(S)
s_post = wyslij_formularz(S, ["2024-05-04"])
s_post2 = wyslij_formularz(S, ["2024-02-20"])
b_header = blok(s_get, selektor="header")
b_footer = blok(s_get, selektor="footer")
b_napis = blok(s_get, selektor="header + *")
b_lewy = blok(s_get, zawiera_selektor="table")
b_srodek = blok(s_get, zawiera_selektor="form")
b_prawy = blok(s_get, zawiera_selektor="ol")


def _klatki_kolejno():
    """Czy kolejne klatki animacji to obrazy od kalendarz01.png do kalendarz12.png?"""

    def miniatura(obrazek):
        tlo = Image.new("RGBA", obrazek.size, "white")
        tlo.alpha_composite(obrazek.convert("RGBA"))
        return tlo.convert("RGB").resize((100, 100))

    def roznica(a, b):
        return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean)

    folder = sprawdzarka._stan
    try:
        with Image.open(folder.folder_rozwiazania / "kalendarz.gif") as gif:
            klatki = [miniatura(k.copy()) for k in ImageSequence.Iterator(gif)]
    except OSError as blad:
        return False, f"kalendarz.gif: {blad}"
    oryginaly = [miniatura(Image.open(folder.folder_materialow / f"kalendarz{nr:02}.png")) for nr in range(1, 13)]
    for nr, klatka in enumerate(klatki):
        najblizszy = min(range(12), key=lambda i: roznica(klatka, oryginaly[i]))
        if najblizszy != nr:
            return False, f"klatka {nr + 1} animacji to kalendarz{najblizszy + 1:02}.png"
    return True, ""


def _imieniny_dnia(strona, data, imiona):
    """Czy pod formularzem jest tekst 'Dnia <data> są imieniny: <imiona>'?"""
    return html_tekst_po(blok(strona, zawiera_selektor="form"), "form", f"Dnia {data} są imieniny: {imiona}")


# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "Animacja kalendarz.gif: 500x500 px, przezroczystość, 12 klatek kolejno od kalendarz01.png do kalendarz12.png",
    wszystkie(obraz("kalendarz.gif", 500, 500, przezroczyste=True, klatki=12, format="GIF"), _klatki_kolejno()),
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
    "W bloku lewym tabela o 2 kolumnach i 13 wierszach ze scalonymi komórkami jak na ilustracji 3 (rowspan 7 i 4)",
    wszystkie(
        html_tabela(b_lewy, wierszy=13, wymagaj_td=True),
        (
            b_lewy.tag is not None
            and [
                [(int(k.get("rowspan", 1)), int(k.get("colspan", 1))) for k in tr.find_all(["td", "th"])]
                for tr in b_lewy.tag.find_all("tr")
            ]
            == [
                [(1, 1), (1, 1)],
                [(7, 1), (1, 1)], *([(1, 1)] for _ in range(6)),
                [(4, 1), (1, 1)], *([(1, 1)] for _ in range(3)),
                [(1, 1), (1, 1)],
            ],
            "układ i scalenia komórek inne niż na ilustracji 3",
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
        css_dla("styl.css", b_lewy, "padding", "3px", selektor_html="td, th", wszystkie=True),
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
kryterium("R.5.1", "Skrypt PHP działa bez błędów i zawiera instrukcje zgodne z treścią zadania", wszystkie(php_ok(s_get), php_ok(s_post), php_ok(s_post2), kod_php(S, r"mysqli_query|->query\(|->prepare\(")))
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
        ktorykolwiek(
            *(
                wszystkie(html_tekst(b_napis, None, d.strftime("%d-%m-%Y")), html_tekst(b_napis, None, DNI[d.weekday()]))
                for d in DZIS
            )
        ),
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
    wszystkie(
        html_tekst(blok(s_post, zawiera_selektor="form"), None, "Moniki, Floriana, Władysława"),
        html_tekst(blok(s_post2, zawiera_selektor="form"), None, "Leona, Ludomira, Zenobiusza"),
    ),
)
kryterium(
    "R.5.8",
    "Skrypt 1 wyświetla w bloku napisu 'Dzisiaj jest <dzień>, <dd-mm-yyyy>, imieniny: <imiona>'",
    ktorykolwiek(
        *(
            html_tekst(
                b_napis,
                None,
                re.compile(
                    rf"Dzisiaj jest[^\d,]+,?\s*{d:%d-%m-%Y}\s*,?\s*imieniny:?\s*"
                    + "".join(re.escape(w[0]) for w in sql_wiersze(f"SELECT imiona FROM imieniny WHERE data = '{d:%m-%d}'")),
                    re.I,
                ),
            )
            for d in DZIS
        )
    ),
)
kryterium(
    "R.5.9",
    "Skrypt 2 wyświetla pod formularzem 'Dnia <yyyy-mm-dd> są imieniny: <imiona>' (sprawdzone dla 2024-05-04 i 2024-02-20)",
    wszystkie(
        _imieniny_dnia(s_post, "2024-05-04", "Moniki, Floriana, Władysława"),
        _imieniny_dnia(s_post2, "2024-02-20", "Leona, Ludomira, Zenobiusza"),
    ),
)
kryterium("R.5.10", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
