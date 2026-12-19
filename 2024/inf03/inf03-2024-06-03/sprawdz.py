import re
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-06-03", baza="rzeki")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy rzeki udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa, rzeka, stanAlarmowy z tabeli wodowskazy (17 wierszy)",
    zapytanie(
        1,
        wierszy=17,
        kolumn=3,
        nazwy_kolumn=["nazwa", "rzeka", "stanAlarmowy"],
        zawiera_wiersz=[
            ("Lubachów", "Bystrzyca", 210),
            ("Łazany", "Strzegomka", 240),
        ],
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa, rzeka, stanOstrzegawczy, stanAlarmowy, stanWody dla 2022-05-05 (17 wierszy)",
    zapytanie(
        2,
        wierszy=17,
        kolumn=5,
        nazwy_kolumn=["nazwa", "rzeka", "stanOstrzegawczy", "stanAlarmowy", "stanWody"],
        zawiera_wiersz=[
            ("Lubachów", "Bystrzyca", 190, 210, 100),
            ("Łazany", "Strzegomka", 200, 240, 300),
        ],
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: pomiary z 2022-05-05 gdzie stanWody > stanOstrzegawczy (5 wierszy)",
    zapytanie(
        3,
        wierszy=5,
        kolumn=5,
        nazwy_kolumn=["nazwa", "rzeka", "stanOstrzegawczy", "stanAlarmowy", "stanWody"],
        wszystkie_wiersze=[
            ("Jarnołtów", "Bystrzyca", 230, 270, 240),
            ("Łazany", "Strzegomka", 200, 240, 300),
            ("Jelenia Góra", "Bóbr", 160, 220, 170),
            ("Nowogrodziec", "Kwisa", 330, 380, 340),
            ("Bardo", "Nysa Kłodzka", 180, 250, 190),
        ],
        kolejnosc=False,
    ),
)


def _sprawdz_srednie(wiersze):
    dane = {str(w[0]): float(w[1]) for w in wiersze}
    if "2022-05-05" not in dane or "2022-05-06" not in dane:
        return False, f"oczekiwano dat 2022-05-05 i 2022-05-06, otrzymano {list(dane.keys())}"
    if abs(dane["2022-05-05"] - 167.6471) > 0.5:
        return False, f"dla 2022-05-05 otrzymano {dane['2022-05-05']}, oczekiwano ok. 167.6471"
    if abs(dane["2022-05-06"] - 179.5882) > 0.5:
        return False, f"dla 2022-05-06 otrzymano {dane['2022-05-06']}, oczekiwano ok. 179.5882"
    return True, ""


kryterium(
    "R.1.6",
    "Zapytanie 4: średnie stany wody pogrupowane wg daty pomiaru (2022-05-05 ~167.65, 2022-05-06 ~179.59)",
    zapytanie(4, wierszy=2, kolumn=2, warunek_wierszy=_sprawdz_srednie),
)

# Pobranie strony i wysłanie formularza dla każdej z 3 opcji radio
strona_get = pobierz_php("poziomRzek.php")
radia = strona_get.soup.select("form input[type='radio']")


def _wyslij_opcje(indeks):
    if indeks < len(radia) and radia[indeks].get("name") and radia[indeks].get("value") is not None:
        return wyslij_formularz("poziomRzek.php", {radia[indeks]["name"]: radia[indeks]["value"]})
    return strona_get


strona_wsz = _wyslij_opcje(0)
strona_ostrz = _wyslij_opcje(1)
strona_alarm = _wyslij_opcje(2)

# Bloki strony
b_baner1 = blok(strona_get, zawiera_selektor="img[src='obraz1.png']")
b_baner2 = blok(strona_get, zawiera_selektor="h1")
b_menu = blok(strona_get, zawiera_selektor="form")
b_lewy = blok(strona_get, zawiera_tekst="Stany na dzień")
b_prawy = blok(strona_get, zawiera_tekst="Informacje")
b_stopka = blok(strona_get, selektor="footer")
b_lewy_wsz = blok(strona_wsz, zawiera_tekst="Stany na dzień")
b_lewy_ostrz = blok(strona_ostrz, zawiera_tekst="Stany na dzień")
b_lewy_alarm = blok(strona_alarm, zawiera_tekst="Stany na dzień")


def _obraz1_niebieski():
    ok, pow_o = obraz("obraz1.png", przezroczyste=True, format="PNG")
    if not ok:
        return False, pow_o
    sc = sprawdzarka._sciezka_rozwiazania("obraz1.png")
    im = Image.open(sc).convert("RGBA")
    w, h = im.size
    niebieskie = 0
    for y in range(h // 3, h):
        for x in range(0, w // 2):
            r, g, b, a = im.getpixel((x, y))
            if a > 0 and b > r + 20 and b > g + 10:
                niebieskie += 1
    if niebieskie < 15:
        return False, f"obraz1.png: nie wykryto niebieskiego wypełnienia woj. dolnośląskiego (pikseli: {niebieskie})"
    return True, ""


# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "obraz1.png ma tło przezroczyste i woj. dolnośląskie wypełnione kolorem niebieskim",
    _obraz1_niebieski(),
)
kryterium(
    "R.2.2",
    "poziomRzek.php: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(plik_istnieje("poziomRzek.php"), html5(strona_get)),
)
kryterium("R.2.3", "Tytuł strony 'Poziomy rzek'", html_tytul(strona_get, "Poziomy rzek"))
kryterium(
    "R.2.4",
    "Podział strony na bloki (2 banery, menu, lewy, prawy, stopka) ze znacznikami semantycznymi HTML5",
    wszystkie(
        html_semantyczne(strona_get, ["header", "footer"]),
        ktorykolwiek(
            html_semantyczne(strona_get, ["nav"]),
            html_semantyczne(strona_get, ["section"]),
            html_semantyczne(strona_get, ["main"]),
            html_semantyczne(strona_get, ["aside"]),
        ),
        html_element(b_baner1, "img"),
        html_element(b_baner2, "h1"),
        html_element(b_menu, "form"),
        html_element(b_lewy, "table"),
        html_element(b_prawy, "ul"),
    ),
)
kryterium(
    "R.2.5",
    "Nagłówki h1/h3 oraz paragraf z numerem zdającego w stopce",
    wszystkie(
        html_tekst(b_baner2, "h1", "Rzeki w województwie dolnośląskim"),
        html_tekst(b_lewy, "h3", "Stany na dzień 2022-05-05"),
        html_tekst(b_prawy, "h3", ["Informacje", "Średnie stany wód"]),
        html_tekst(b_stopka, "p", "Stronę wykonał:"),
    ),
)
kryterium(
    "R.2.6",
    "W bloku lewym tabela o 5 kolumnach (<table>, <tr>, <td>)",
    html_tabela(b_lewy_wsz, kolumn=5, wymagaj_th=True, wymagaj_td=True),
)
kryterium(
    "R.2.7",
    "Pierwszy wiersz tabeli zawiera <th>: Wodomierz, Rzeka, Ostrzegawczy, Alarmowy, Aktualny",
    wszystkie(
        html_element(b_lewy, "table tr:first-child th", dokladnie=5),
        html_tekst(b_lewy, "table th", ["Wodomierz", "Rzeka", "Ostrzegawczy", "Alarmowy", "Aktualny"]),
    ),
)
kryterium(
    "R.2.8",
    "W bloku prawym jedna lista punktowana <ul> o trzech elementach <li>",
    wszystkie(
        html_element(b_prawy, "ul", dokladnie=1),
        html_element(b_prawy, "ul > li", dokladnie=3),
    ),
)
kryterium(
    "R.2.9",
    "W menu formularz z 3 polami opcji (radio), etykietami (label/span/div) i przyciskiem",
    wszystkie(
        html_element(b_menu, "form input[type='radio']", dokladnie=3),
        html_tekst(b_menu, "form label, form span, form div", ["Wszystkie", "Ponad stan ostrzegawczy", "Ponad stan alarmowy"]),
        html_przycisk_submit(b_menu, tekst="Pokaż"),
    ),
)
kryterium(
    "R.2.10",
    "W pierwszym banerze obraz1.png (alt='Mapa Polski'), w prawym obraz2.jpg (alt='rzeka')",
    wszystkie(
        html_atrybut(b_baner1, "img", "src", "obraz1.png"),
        html_atrybut(b_baner1, "img[src='obraz1.png']", "alt", "Mapa Polski", tolerancyjnie=True),
        html_atrybut(b_prawy, "img", "src", "obraz2.jpg"),
        html_atrybut(b_prawy, "img[src='obraz2.jpg']", "alt", "rzeka", tolerancyjnie=True),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "Odnośnik 'Dowiedz się więcej' prowadzi do 'https://komunikaty.pl'",
    html_link(strona_get, href="https://komunikaty.pl", tekst="Dowiedz się więcej"),
)
kryterium(
    "R.3.3",
    "Formularz wysyła dane metodą POST do tego samego pliku",
    html_formularz(strona_get, metoda="post", ten_sam_plik=True),
)


def _radio_jedna_grupa():
    if len(radia) != 3:
        return False, f"znaleziono {len(radia)} pól radio, oczekiwano 3"
    nazwy = {(r.get("name") or "").strip() for r in radia}
    if len(nazwy) != 1 or "" in nazwy:
        return False, f"pola radio nie mają jednego wspólnego atrybutu name: {nazwy}"
    return True, ""


kryterium(
    "R.3.4",
    "Można zaznaczyć tylko jedno pole opcji (wspólne name) i przycisk wysyła dane (submit)",
    wszystkie(_radio_jedna_grupa(), html_przycisk_submit(b_menu, tekst="Pokaż")),
)
kryterium(
    "R.3.5",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(strona_get, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Georgia", css("styl.css", "*", "font-family", "Georgia"))
kryterium(
    "R.4.2",
    "Tło Navy (oba banery, menu, stopka), Azure (lewy, prawy)",
    wszystkie(
        css_dla("styl.css", b_baner1, "background-color", "Navy"),
        css_dla("styl.css", b_baner2, "background-color", "Navy"),
        css_dla("styl.css", b_menu, "background-color", "Navy"),
        css_dla("styl.css", b_stopka, "background-color", "Navy"),
        css_dla("styl.css", b_lewy, "background-color", "Azure"),
        css_dla("styl.css", b_prawy, "background-color", "Azure"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki white (oba banery, stopka), Silver (klasa tekstów przy polach opcji)",
    wszystkie(
        css_dla("styl.css", b_baner1, "color", "white"),
        css_dla("styl.css", b_baner2, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white"),
        css_dla("styl.css", b_menu, "color", "Silver", selektor_html="label, span, div", zakaz_id=True),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość: oba banery 100px, lewy i prawy 550px",
    wszystkie(
        css_dla("styl.css", b_baner1, "height", "100px"),
        css_dla("styl.css", b_baner2, "height", "100px"),
        css_dla("styl.css", b_lewy, "height", "550px"),
        css_dla("styl.css", b_prawy, "height", "550px"),
    ),
)
kryterium(
    "R.4.5",
    "Szerokość: oba banery 50%, lewy 70%, prawy 30%, selektor table 70%, obraz w prawym 90%",
    wszystkie(
        css_dla("styl.css", b_baner1, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_baner2, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_lewy, "width", "70%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "width", "30%", akceptuj_flex_grid=True),
        css("styl.css", "table", "width", "70%"),
        css_dla("styl.css", b_prawy, "width", "90%", selektor_html="img"),
    ),
)
kryterium(
    "R.4.6",
    "text-align center dla obu banerów",
    wszystkie(
        css_dla("styl.css", b_baner1, "text-align", "center"),
        css_dla("styl.css", b_baner2, "text-align", "center"),
    ),
)
kryterium(
    "R.4.7",
    "padding 20px dla menu, margin 50px dla klasy tekstów opcji, margin auto dla table",
    wszystkie(
        css_dla("styl.css", b_menu, "padding", "20px"),
        css_dla("styl.css", b_menu, "margin", "50px", selektor_html="label, span, div", zakaz_id=True),
        css("styl.css", "table", "margin", "auto"),
    ),
)
kryterium("R.4.8", "table: border 1px solid Navy", css("styl.css", "table", "border", "1px solid Navy"))
kryterium(
    "R.4.9",
    "Hover na tekście przy polu opcji: color white i text-decoration underline",
    wszystkie(
        css_dla("styl.css", b_menu, "color", "white", selektor_html="label, span, div", pseudoklasa="hover"),
        css_dla("styl.css", b_menu, "text-decoration", "underline", selektor_html="label, span, div", pseudoklasa="hover"),
    ),
)
kryterium(
    "R.4.10",
    "Hover na wierszu tabeli (tr:hover): background-color SkyBlue",
    css_dla("styl.css", b_lewy_wsz, "background-color", "SkyBlue", selektor_html="tr", pseudoklasa="hover"),
)

# R.5 Skrypt połączenia z bazą
kryterium(
    "R.5.1",
    "Skrypt PHP bez błędów wykonania, połączenie z bazą rzeki",
    wszystkie(
        php_ok(strona_get),
        php_ok(strona_wsz),
        php_ok(strona_ostrz),
        php_ok(strona_alarm),
        php_polaczenie("poziomRzek.php", "rzeki"),
    ),
)
kryterium("R.5.2", "Zamknięcie połączenia z bazą", php_zamkniecie("poziomRzek.php"))
kryterium(
    "R.5.3",
    "Skrypt formularza wysyła zapytanie 2 lub skrypt 2 zapytanie 4",
    ktorykolwiek(
        kod_php("poziomRzek.php", r"SELECT.+FROM\s+wodowskazy"),
        kod_php("poziomRzek.php", r"AVG\s*\(\s*stanWody\s*\)"),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt formularza wyświetla w tabeli wszystkie 17 wodomierzy (opcja 'Wszystkie')",
    wszystkie(
        html_tabela(b_lewy_wsz, wierszy=18, kolumn=5, wymagaj_th=True, wymagaj_td=True),
        html_tekst(b_lewy_wsz, "table td", ["Lubachów", "Bystrzyca", "Ślęza"]),
    ),
)
kryterium(
    "R.5.5",
    "Po wybraniu 'Ponad stan ostrzegawczy' wyświetla tylko 5 rekordów (stanWody > stanOstrzegawczy)",
    wszystkie(
        html_tabela(b_lewy_ostrz, wierszy=6, kolumn=5, wymagaj_th=True, wymagaj_td=True),
        html_tekst(b_lewy_ostrz, "table td", ["Jarnołtów", "Łazany", "Jelenia Góra", "Nowogrodziec", "Bardo"]),
        nie_(html_tekst(b_lewy_ostrz, "table td", "Lubachów"), "wyświetlono rekord poniżej stanu ostrzegawczego"),
    ),
)
kryterium(
    "R.5.6",
    "Po wybraniu 'Ponad stan alarmowy' wyświetla tylko 1 rekord (Łazany)",
    wszystkie(
        html_tabela(b_lewy_alarm, wierszy=2, kolumn=5, wymagaj_th=True, wymagaj_td=True),
        html_tekst(b_lewy_alarm, "table td", ["Łazany", "Strzegomka", "300"]),
        nie_(html_tekst(b_lewy_alarm, "table td", "Jarnołtów"), "wyświetlono rekord poniżej stanu alarmowego"),
    ),
)


def _skrypt2_srednie():
    if b_prawy.tag is None:
        return False, "brak bloku prawego"
    teksty = [p.get_text(" ", strip=True) for p in b_prawy.tag.find_all("p")]
    caly = "\n".join(teksty)
    ok1 = bool(re.search(r"2022-05-05\s*:\s*16[78]", caly))
    ok2 = bool(re.search(r"2022-05-06\s*:\s*(?:179|180)", caly))
    if not (ok1 and ok2):
        return False, f"w paragrafach bloku prawego brak par '<data>: <średnia>' (znaleziono: {teksty})"
    return True, ""


kryterium(
    "R.5.7",
    "Skrypt 2 wyświetla w paragrafach '<data>: <średnia>' dla 2022-05-05 i 2022-05-06",
    _skrypt2_srednie(),
)
recznie("R.5.8", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
