import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2025-01-12", baza="piekarnia")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabeli do bazy piekarnia udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: Rodzaj, Nazwa, Gramatura, Cena dla wyrobów z rodzaju INNE (3 rekordy)",
    zapytanie(1, wierszy=3, kolumn=4, nazwy_kolumn=["Rodzaj", "Nazwa", "Gramatura", "Cena"], warunek_wierszy=lambda w: (all(r[0] == "INNE" for r in w), "rekordy nie dotyczą rodzaju INNE")),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: rodzaje wyrobów malejąco, bez powtórzeń (11 rekordów)",
    zapytanie(
        2,
        wierszy=11,
        kolumn=1,
        sql_zawiera=r"ORDER\s+BY\s+`?Rodzaj`?\s+DESC",
        warunek_wierszy=lambda w: (len({normalizuj_tekst(r[0]) for r in w}) == 11, "rodzaje się powtarzają"),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: ID i Nazwa wyrobów zawierających 'Chałka' (4 rekordy: 57, 58, 61, 62)",
    zapytanie(3, wierszy=4, kolumn=2, warunek_wierszy=lambda w: (sorted(int(r[0]) for r in w) == [57, 58, 61, 62], f"id: {[r[0] for r in w]}")),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: Rodzaj i średnia cena (alias Średnia_cena) dla każdego rodzaju (11 rekordów, pierwszy INNE 13.88)",
    zapytanie(
        4,
        wierszy=11,
        kolumn=2,
        nazwy_kolumn={1: "Średnia_cena"},
        sql_zawiera=r"ROUND\s*\(",
        warunek_wierszy=lambda w: (any(r[0] == "INNE" and abs(float(r[1]) - 13.88) < 0.005 for r in w), "brak rekordu INNE 13.88"),
    ),
)

# Strona piekarnia.php
S = "piekarnia.php"
s_get = pobierz_php(S)
s_post = wyslij_formularz(S, wartosci={"rodzaj": "INNE"})
_pole_select = s_get.soup.select_one("form select")
if _pole_select is not None and _pole_select.get("name"):
    s_post = wyslij_formularz(S, wartosci={_pole_select["name"]: "INNE"})
b_nav = blok(s_get, selektor="nav")
b_header = blok(s_get, selektor="header")
b_main = blok(s_get, selektor="main")
b_footer = blok(s_get, selektor="footer")
b_main_post = blok(s_post, selektor="main")

# R.2 Zawartość witryny internetowej
recznie("R.2.1", "Obraz wypieków: rogal po prawej stronie zachodzi pod precel; cień przesunięty w prawo i w dół dla wszystkich wypieków")
kryterium("R.2.2", "Obraz wypieki.png: tło przezroczyste, szerokość 1700 px, wysokość 240 px", obraz("wypieki.png", 1700, 240, przezroczyste=True))
kryterium(
    "R.2.3",
    "piekarnia.php: HTML5, lang='pl', kodowanie, tytuł 'PIEKARNIA', head i body",
    wszystkie(plik_istnieje(S), html5(s_get), html_tytul(s_get, "PIEKARNIA")),
)
kryterium("R.2.4", "Semantyczny podział: nav, header, main, footer", html_semantyczne(s_get, ["nav", "header", "main", "footer"]))
kryterium(
    "R.2.5",
    "W bloku głównym tabela o 4 kolumnach z wierszem nagłówkowym (th)",
    wszystkie(
        html_tabela(b_main_post, kolumn=4, wymagaj_th=True, wymagaj_td=True),
        (b_main.tag is not None and b_main.tag.find("tr") is not None and len(b_main.tag.find("tr").find_all("th")) == 4, "pierwszy wiersz tabeli nie zawiera 4 komórek <th>"),
    ),
)
kryterium("R.2.6", "Grafika z wypiekami z alt='Produkty naszej piekarni'", html_atrybut(s_get, "img[src='wypieki.png']", "alt", "Produkty naszej piekarni"))
kryterium(
    "R.2.7",
    "W bloku nawigacyjnym 4 odnośniki KWERENDA1-KWERENDA4",
    wszystkie(html_element(b_nav, "a", dokladnie=4), html_tekst(b_nav, "a", ["KWERENDA1", "KWERENDA2", "KWERENDA3", "KWERENDA4"])),
)
kryterium(
    "R.2.8",
    "W bloku głównym formularz z listą rozwijaną (select, option) i przyciskiem 'Wybierz'",
    wszystkie(
        html_element(b_main, "form select option"),
        html_przycisk_submit(b_main, tekst="Wybierz") if not (b_main.tag is not None and b_main.tag.select("form button")) else html_tekst(b_main, "form button", "Wybierz"),
    ),
)
kryterium(
    "R.2.9",
    "h1 'WITAMY', h4 'NA STRONIE PIEKARNI' i h4 'Wybierz rodzaj wypieków:'",
    wszystkie(
        html_tekst(s_get, "h1", "WITAMY"),
        html_tekst(s_get, "h4", "NA STRONIE PIEKARNI"),
        html_tekst(s_get, "h4", "Wybierz rodzaj wypieków:"),
    ),
)
kryterium("R.2.10", "W stopce paragraf z numerem zdającego i paragraf z datą egzaminu", html_element(b_footer, "p", min_ile=2))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 2 w arkuszu (bez położenia obrazu)")
kryterium(
    "R.3.2",
    "Działające połączenie z styles.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_get, "styles.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
_linki_kw = [a for a in b_nav.tag.select("a")] if b_nav.tag is not None else []
kryterium(
    "R.3.3",
    "Po wybraniu przynajmniej jednego odnośnika (KWERENDA1-4) otwiera/pobiera się plik graficzny",
    (
        any(
            (a.get("href") or "").lower().endswith((".png", ".jpg", ".jpeg", ".gif")) and plik_istnieje(a["href"].lstrip("./"))[0]
            for a in _linki_kw
        ),
        "żaden odnośnik z bloku nawigacyjnego nie prowadzi do istniejącego pliku graficznego"
        + "".join(f" ({a['href']}: brak pliku)" for a in _linki_kw[:1] if a.get("href") and not plik_istnieje(a["href"].lstrip("./"))[0]),
    ),
)
kryterium("R.3.4", "Formularz wysyła dane metodą POST do tego samego pliku", html_formularz(b_main, metoda="post", ten_sam_plik=True, plik_strony=S))
kryterium("R.3.5", "Przycisk realizuje funkcję wysłania danych (submit)", html_przycisk_submit(b_main))

# R.4 Styl CSS witryny internetowej
_body = blok(s_get, selektor="body")
_tlo_body = ["linear-gradient(Teal, AliceBlue)", "linear-gradient(to bottom, Teal, AliceBlue)"]
kryterium(
    "R.4.1",
    "*: font-family Verdana; body: gradientowe tło, kolor biały, text-align center, margin-left i margin-right 20px",
    wszystkie(
        css("styles.css", "*", "font-family", "Verdana"),
        ktorykolwiek(css("styles.css", "body", "background", _tlo_body), css("styles.css", "body", "background-image", _tlo_body)),
        css("styles.css", "body", "color", "white"),
        css("styles.css", "body", "text-align", "center"),
        css("styles.css", "body", "margin-left", "20px"),
        css("styles.css", "body", "margin-right", "20px"),
    ),
)
kryterium(
    "R.4.2",
    "Tło: nagłówek RGBA(160,82,45,0.6) lub opacity 0.6, główny SandyBrown, stopka i table Sienna",
    wszystkie(
        ktorykolwiek(
            css_dla("styles.css", b_header, "background-color", "rgba(160, 82, 45, 0.6)"),
            wszystkie(css_dla("styles.css", b_header, "background-color", "rgb(160, 82, 45)"), css_dla("styles.css", b_header, "opacity", "0.6")),
        ),
        css_dla("styles.css", b_main, "background-color", "SandyBrown"),
        css_dla("styles.css", b_footer, "background-color", "Sienna"),
        css("styles.css", "table", "background-color", "Sienna"),
    ),
)
kryterium(
    "R.4.3",
    "Odnośnik: kolor biały; h1: text-shadow (np. 2px 2px 5px black)",
    wszystkie(css("styles.css", "a", "color", "white"), css("styles.css", "h1", "text-shadow", None)),
)
kryterium(
    "R.4.4",
    "Obraz: display block, położenie stałe/absolutne z top 70px (lub margin-top 70px)",
    wszystkie(
        css("styles.css", "img", "display", "block"),
        ktorykolwiek(
            wszystkie(css("styles.css", "img", "position", ["fixed", "absolute"]), css("styles.css", "img", "top", "70px")),
            css("styles.css", "img", "margin-top", "70px"),
        ),
    ),
)
kryterium(
    "R.4.5",
    "Obraz pod spodem innych elementów (z-index ujemny)",
    plik_zawiera("styles.css", r"img\s*(,[^{]*)?\{[^}]*z-index\s*:\s*-\s*\d+", regex=True),
)
kryterium("R.4.6", "Szerokość: obraz 100%, tabela 70%", wszystkie(css("styles.css", "img", "width", "100%"), css("styles.css", "table", "width", "70%")))
kryterium("R.4.7", "Odnośnik: font-size 130%", css("styles.css", "a", "font-size", "130%"))
kryterium(
    "R.4.8",
    "Padding 30px: odnośnik, blok główny, stopka; 10px: nagłówek; margin-top 100px: nagłówek; tabela margin auto",
    wszystkie(
        css("styles.css", "a", "padding", "30px"),
        css_dla("styles.css", b_main, "padding", "30px"),
        css_dla("styles.css", b_footer, "padding", "30px"),
        css_dla("styles.css", b_header, "padding", "10px"),
        css_dla("styles.css", b_header, "margin-top", "100px"),
        css("styles.css", "table", "margin", ["auto", "0 auto"]),
    ),
)
kryterium(
    "R.4.9",
    "Zaokrąglenie: górne rogi nagłówka (15px 15px 0 0), dolne rogi stopki (0 0 15px 15px)",
    wszystkie(
        ktorykolwiek(
            css_dla("styles.css", b_header, "border-radius", ["15px 15px 0 0", "15px 15px 0px 0px"]),
            wszystkie(
                css_dla("styles.css", b_header, "border-top-left-radius", "15px"),
                css_dla("styles.css", b_header, "border-top-right-radius", "15px"),
            ),
        ),
        ktorykolwiek(
            css_dla("styles.css", b_footer, "border-radius", ["0 0 15px 15px", "0px 0px 15px 15px"]),
            wszystkie(
                css_dla("styles.css", b_footer, "border-bottom-left-radius", "15px"),
                css_dla("styles.css", b_footer, "border-bottom-right-radius", "15px"),
            ),
        ),
    ),
)
kryterium(
    "R.4.10",
    "Tabela i komórki: obramowanie 1px solid SandyBrown; tabela: border-collapse collapse",
    wszystkie(
        css("styles.css", "table", "border", "1px solid SandyBrown"),
        css("styles.css", "td", "border", "1px solid SandyBrown"),
        css("styles.css", "th", "border", "1px solid SandyBrown"),
        css("styles.css", "table", "border-collapse", "collapse"),
    ),
)

# R.5 Skrypty PHP
kryterium("R.5.1", "Skrypt PHP działa bez błędów i zawiera instrukcje zgodne z treścią zadania", wszystkie(php_ok(s_get), php_ok(s_post), kod_php(S, r"mysqli_query|->query\(|->prepare\(")))
kryterium("R.5.2", "Połączenie z serwerem i wybór bazy piekarnia", php_polaczenie(S, "piekarnia"))
kryterium("R.5.3", "Ostatnią operacją na bazie jest jej zamknięcie", php_zamkniecie(S))
kryterium(
    "R.5.4",
    "Skrypt 1: zapytanie 2 (DISTINCT Rodzaj) lub skrypt 2: zapytanie 1 z wartością Rodzaj z formularza",
    ktorykolwiek(
        kod_php(S, r"SELECT\s+DISTINCT\s+`?Rodzaj`?\s+FROM\s+`?wyroby`?\s+ORDER\s+BY\s+`?Rodzaj`?\s+DESC"),
        kod_php(S, r"SELECT\s+.*FROM\s+`?wyroby`?\s+WHERE\s+`?Rodzaj`?\s*=\s*['\"]?\s*[\$']"),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 1 wyświetla zwrócone wiersze w kolejnych elementach listy rozwijanej (11 opcji)",
    html_element(b_main, "form select option", dokladnie=11),
)
kryterium("R.5.6", "Skrypty działają uniwersalnie, z wykorzystaniem pętli", kod_php(S, r"\b(while|for|foreach)\b"))
kryterium(
    "R.5.7",
    "Skrypt 2 wyświetla rekordy w kolejnych wierszach tabeli, w przeznaczonych do tego komórkach (INNE: 3 rekordy po 4 komórki)",
    wszystkie(
        html_element(b_main_post, "table tr", dokladnie=4),
        (
            b_main_post.tag is not None
            and all(len(tr.find_all("td")) == 4 and tr.find_all("td")[0].get_text(strip=True) == "INNE" for tr in b_main_post.tag.select("table tr")[1:]),
            "wiersze danych nie mają 4 komórek lub pierwsza komórka nie zawiera rodzaju INNE",
        ),
    ),
)
kryterium(
    "R.5.8",
    "Skrypt 2 zabezpieczony na wypadek braku danych z formularza (bez wysłania formularza brak wierszy danych i błędów)",
    wszystkie(html_element(b_main, "table tr", dokladnie=1), kod_php(S, r"isset\s*\(|!\s*empty\s*\(|\$_SERVER\s*\[\s*['\"]REQUEST_METHOD['\"]\s*\]|==\s*['\"]POST['\"]")),
)
kryterium("R.5.9", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
