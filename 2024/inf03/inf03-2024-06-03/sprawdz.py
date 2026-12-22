import re
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-06-03", baza="rzeki", bez_komentarzy=True)

# Zmiana danych do testów: dokładnie stan alarmowy, dokładnie stan ostrzegawczy oraz przekroczenie obu stanów
INNE_STANY = (
    "UPDATE pomiary SET stanWody = 270 WHERE id = 3; UPDATE pomiary SET stanWody = 330 WHERE id = 23; "
    "UPDATE pomiary SET stanWody = 211 WHERE id = 1"
)
RELACJA = "FROM wodowskazy JOIN pomiary ON wodowskazy.id = wodowskazy_id WHERE dataPomiaru = '2022-05-05'"
POLA = "SELECT nazwa, rzeka, stanOstrzegawczy, stanAlarmowy, stanWody"

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy rzeki udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa, rzeka, stanAlarmowy z tabeli wodowskazy (17 wierszy)",
    wszystkie(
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
        zapytanie_jak_wzor(
            1,
            "SELECT nazwa, rzeka, stanAlarmowy FROM wodowskazy",
            przed="INSERT INTO wodowskazy (id, nazwa, rzeka, stanOstrzegawczy, stanAlarmowy) VALUES (18, 'Oława', 'Odra', 500, 560)",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa, rzeka, stanOstrzegawczy, stanAlarmowy, stanWody dla 2022-05-05 (17 wierszy)",
    wszystkie(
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
        zapytanie_jak_wzor(2, f"{POLA} {RELACJA}", przed="DELETE FROM pomiary WHERE id = 5"),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: pomiary z 2022-05-05 gdzie stanWody > stanOstrzegawczy (5 wierszy)",
    wszystkie(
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
        zapytanie_jak_wzor(3, f"{POLA} {RELACJA} AND stanWody > stanOstrzegawczy", przed=INNE_STANY),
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
    wszystkie(
        zapytanie(4, wierszy=2, kolumn=2, warunek_wierszy=_sprawdz_srednie),
        zapytanie(4, sql_zawiera=[r"\bAVG\s*\(", r"\bGROUP\s+BY\b"]),
    ),
)


def _stany(warunek=""):
    """Wiersze tabeli, które powinien wyświetlić skrypt formularza."""
    return [tuple(str(k) for k in w) for w in sql_wiersze(f"{POLA} {RELACJA} {warunek}")]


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
STANY_WSZ = _stany()
STANY_OSTRZ = _stany("AND stanWody > stanOstrzegawczy")
STANY_ALARM = _stany("AND stanWody > stanAlarmowy")

# To samo na zmienionych danych: wyniki mają pochodzić z bazy, a nie z kodu strony
PRZED_ZMIANA = sql_wiersze("SELECT stanWody, id FROM pomiary WHERE id IN (1, 3, 23)")
wykonaj_sql(INNE_STANY)
strona_get2 = pobierz_php("poziomRzek.php")
strona_wsz2, strona_ostrz2, strona_alarm2 = (_wyslij_opcje(i) for i in range(3))
STANY_WSZ2 = _stany()
STANY_OSTRZ2 = _stany("AND stanWody > stanOstrzegawczy")
STANY_ALARM2 = _stany("AND stanWody > stanAlarmowy")
SREDNIE2 = sql_wiersze("SELECT dataPomiaru, AVG(stanWody) FROM pomiary GROUP BY dataPomiaru")
for stan, nr in PRZED_ZMIANA:
    wykonaj_sql(f"UPDATE pomiary SET stanWody = {stan} WHERE id = {nr}")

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
b_lewy_wsz2, b_lewy_ostrz2, b_lewy_alarm2 = (blok(s, zawiera_tekst="Stany na dzień") for s in (strona_wsz2, strona_ostrz2, strona_alarm2))
b_prawy2 = blok(strona_get2, zawiera_tekst="Informacje")
SEMANTYCZNE = ["main", "section", "article", "aside", "nav"]


def _blok_semantyczny(b):
    """Czy blok jest semantycznym znacznikiem HTML5 albo blokiem div zagnieżdżonym w takim znaczniku?"""
    ok = b.tag is not None and (b.tag.name in SEMANTYCZNE or b.tag.find_parent(SEMANTYCZNE) is not None)
    return ok, f"blok nie jest semantycznym znacznikiem sekcji: {b.opis}"


def _teksty_opcji():
    """Dla każdego pola opcji: znaczniki label / span / div z jego tekstem (wokół pola, obok pola albo połączone przez for)."""
    pola = b_menu.tag.select("form input[type='radio']") if b_menu.tag is not None else []
    znaczniki = b_menu.tag.select("form label, form span, form div") if pola else []

    def dotyczy(el, pole):
        w_srodku = el.select("input[type='radio']")
        if w_srodku:
            return len(w_srodku) == 1 and w_srodku[0] is pole
        if el.get("for"):
            return el["for"] == pole.get("id")
        # znacznik wewnątrz etykiety pola albo za polem
        przodek = next((p for p in el.parents if p.name == "label"), None)
        if przodek is not None and (przodek.get("for") or przodek.select("input[type='radio']")):
            return dotyczy(przodek, pole)
        return el.find_previous("input", type="radio") is pole

    return [[el for el in znaczniki if dotyczy(el, pole)] for pole in pola]


def _styl_klasy(wlasciwosc, wartosc, pseudoklasa=None):
    """Czy tekst KAŻDEGO pola opcji dostaje styl z klasy CSS (a nie z selektora label lub #id)?"""
    reguly, blad = sprawdzarka._reguly_z_media("styl.css", None)
    if blad:
        return False, blad
    klasy = [(sel, dekl) for sel, dekl in reguly if "." in sel]
    opis = f"{wlasciwosc}: {wartosc}" + (f" (:{pseudoklasa})" if pseudoklasa else "")
    teksty = _teksty_opcji()
    if len(teksty) != 3:
        return False, f"w menu znaleziono {len(teksty)} pól opcji, oczekiwano 3"

    def ma_styl(el):
        dekl = {}
        for d in sprawdzarka._deklaracje_tagu(klasy, strona_get.soup, el, pseudoklasa):
            dekl.update(d)
        return sprawdzarka._sprawdz_dekl(dekl, wlasciwosc, wartosc)

    for nr, znaczniki in enumerate(teksty, start=1):
        if not any(ma_styl(el) for el in znaczniki):
            return False, f"tekst przy polu opcji nr {nr} nie ma z klasy CSS stylu {opis}"
    return True, ""


def _obraz1_niebieski():
    ok, pow_o = obraz("obraz1.png", przezroczyste=True, format="PNG")
    if not ok:
        return False, pow_o
    im = Image.open(sprawdzarka._sciezka_rozwiazania("obraz1.png")).convert("RGBA")
    w, h = im.size
    if any(im.getpixel(p)[3] for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))):
        return False, "obraz1.png: tło wokół mapy nie jest przezroczyste"
    # obszar województwa z oryginalnej mapy (do konturu)
    mapa = Image.open(sprawdzarka._stan.folder_materialow / "obraz1.png").convert("L").point(lambda p: 255 if p >= 240 else 0)
    ImageDraw.floodfill(mapa, (24, 62), 128)
    dolnoslaskie = mapa.point(lambda p: 255 if p == 128 else 0).resize((w, h), Image.Resampling.NEAREST)
    dane = im.tobytes()
    kolory = (dane[i:i + 4] for i in range(0, len(dane), 4))
    niebieskie = Image.frombytes("L", (w, h), bytes(255 if a > 0 and b > r + 20 and b > g + 10 else 0 for r, g, b, a in kolory))

    def ile(obrazek):
        return obrazek.histogram()[255]

    w_woj = ile(ImageChops.multiply(niebieskie, dolnoslaskie))
    if w_woj < 0.8 * ile(dolnoslaskie):
        return False, f"obraz1.png: woj. dolnośląskie nie jest wypełnione kolorem niebieskim ({w_woj} z {ile(dolnoslaskie)} pikseli)"
    if ile(niebieskie) - w_woj > 0.25 * ile(dolnoslaskie):
        return False, "obraz1.png: kolorem niebieskim wypełniono także obszar poza woj. dolnośląskim"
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
        *(_blok_semantyczny(b) for b in (b_menu, b_lewy, b_prawy)),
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
        html_podpis(b_stopka, "p", "Stronę wykonał:"),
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
        html_wartosci(b_lewy, "table tr:first-child th", ["Wodomierz", "Rzeka", "Ostrzegawczy", "Alarmowy", "Aktualny"]),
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
    html_link_zewnetrzny(strona_get, "https://komunikaty.pl", tekst="Dowiedz się więcej"),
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
        _styl_klasy("color", "Silver"),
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
        nie_(css_dla("styl.css", b_baner1, "width", "90%", selektor_html="img"), "szerokość 90% ma też obraz w banerze"),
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
        _styl_klasy("margin", "50px"),
        css("styl.css", "table", "margin", "auto"),
    ),
)
kryterium("R.4.8", "table: border 1px solid Navy", css("styl.css", "table", "border", "1px solid Navy"))
kryterium(
    "R.4.9",
    "Hover na tekście przy polu opcji: color white i text-decoration underline",
    wszystkie(
        _styl_klasy("color", "white", pseudoklasa="hover"),
        _styl_klasy("text-decoration", "underline", pseudoklasa="hover"),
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
        html_wiersze_tabeli(b_lewy_wsz, STANY_WSZ, kolejnosc=False),
        html_wiersze_tabeli(b_lewy_wsz2, STANY_WSZ2, kolejnosc=False),
    ),
)
kryterium(
    "R.5.5",
    "Po wybraniu 'Ponad stan ostrzegawczy' wyświetla tylko 5 rekordów (stanWody > stanOstrzegawczy)",
    wszystkie(
        html_tabela(b_lewy_ostrz, wierszy=6, kolumn=5, wymagaj_th=True, wymagaj_td=True),
        html_wiersze_tabeli(b_lewy_ostrz, STANY_OSTRZ, kolejnosc=False),
        # po zmianie danych: Lubachów przekracza stan ostrzegawczy, a Nowogrodziec ma stan równy ostrzegawczemu
        html_tabela(b_lewy_ostrz2, wierszy=len(STANY_OSTRZ2) + 1, kolumn=5),
        html_wiersze_tabeli(b_lewy_ostrz2, STANY_OSTRZ2, kolejnosc=False),
    ),
)
kryterium(
    "R.5.6",
    "Po wybraniu 'Ponad stan alarmowy' wyświetla tylko 1 rekord (Łazany)",
    wszystkie(
        html_tabela(b_lewy_alarm, wierszy=2, kolumn=5, wymagaj_th=True, wymagaj_td=True),
        html_wiersze_tabeli(b_lewy_alarm, STANY_ALARM, kolejnosc=False),
        # po zmianie danych: Lubachów przekracza stan alarmowy, a Jarnołtów ma stan równy alarmowemu
        html_tabela(b_lewy_alarm2, wierszy=len(STANY_ALARM2) + 1, kolumn=5),
        html_wiersze_tabeli(b_lewy_alarm2, STANY_ALARM2, kolejnosc=False),
    ),
)


def _skrypt2_srednie(b, srednie):
    """Czy każda para '<data>: <średnia>' jest w osobnym paragrafie (średnia z dowolną dokładnością)?"""
    if b.tag is None:
        return False, "brak bloku prawego"
    teksty = [p.get_text(" ", strip=True) for p in b.tag.find_all("p")]
    pary = {}
    for t in teksty:
        m = re.fullmatch(r"(\d{4}-\d\d-\d\d)\s*:\s*(\d+(?:[.,]\d+)?)", t)
        if m:
            pary[m.group(1)] = float(m.group(2).replace(",", "."))
    if set(pary) != {str(data) for data, _ in srednie} or any(abs(pary[str(data)] - float(sr)) >= 1 for data, sr in srednie):
        oczekiwane = ", ".join(f"{data}: {sr}" for data, sr in srednie)
        return False, f"w paragrafach bloku prawego brak par '<data>: <średnia>' ({oczekiwane}), znaleziono: {teksty}"
    return True, ""


kryterium(
    "R.5.7",
    "Skrypt 2 wyświetla w paragrafach '<data>: <średnia>' dla 2022-05-05 i 2022-05-06",
    wszystkie(
        _skrypt2_srednie(b_prawy, [("2022-05-05", 167.6471), ("2022-05-06", 179.5882)]),
        _skrypt2_srednie(b_prawy2, SREDNIE2),
    ),
)
recznie("R.5.8", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
