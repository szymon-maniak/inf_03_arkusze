import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *
from PIL import ImageOps, ImageStat

start("inf03-2025-06-09", baza="remonty", bez_komentarzy=True)

# Jedyna cała cegła w pierwszym od góry wierszu grafiki tapeta_lewa.png (z marginesem 1 px)
CEGLA = (95, 1, 261, 58)


def _odbicie_poziome(a, b):
    """Czy grafika b jest odbiciem poziomym grafiki a?"""
    ok1, p1 = plik_istnieje(a)
    ok2, p2 = plik_istnieje(b)
    if not ok1 or not ok2:
        return False, p1 or p2
    im_a = Image.open(sprawdzarka._stan.folder_rozwiazania / a).convert("RGBA")
    im_b = Image.open(sprawdzarka._stan.folder_rozwiazania / b).convert("RGBA")
    if im_a.size != im_b.size:
        return False, f"{b} ma inny rozmiar niż {a}"
    odbita = ImageOps.mirror(im_a)
    roznica = ImageStat.Stat(ImageChops.difference(odbita, im_b)).mean
    if max(roznica) > 6:
        return False, f"{b} nie jest odbiciem poziomym {a}"
    return True, ""


# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabeli do bazy remonty udokumentowany w pliku import.jpg (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: średnia, minimum i maksimum liczby pracowników (aliasy średnia, najmniej, najwięcej): 27.3333, 11, 55",
    wszystkie(
        zapytanie(
            1,
            wierszy=1,
            kolumn=3,
            nazwy_kolumn=["średnia", "najmniej", "najwięcej"],
            warunek_wierszy=lambda w: (abs(float(w[0][0]) - 27.3333) < 0.5 and int(w[0][1]) == 11 and int(w[0][2]) == 55, f"wartości: {w[0]}"),
        ),
        # zasady dopuszczają dowolne zaokrąglenie średniej
        zapytanie_jak_wzor(
            1,
            [
                f"SELECT {srednia}, MIN(liczba_pracownikow), MAX(liczba_pracownikow) FROM wykonawcy"
                for srednia in ("AVG(liczba_pracownikow)", *(f"ROUND(AVG(liczba_pracownikow), {n})" for n in range(4)))
            ],
            przed="UPDATE wykonawcy SET liczba_pracownikow = 5 WHERE id_wykonawcy = 1; UPDATE wykonawcy SET liczba_pracownikow = 90 WHERE id_wykonawcy = 2",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwy firm i liczba pracowników >= 40 (5 rekordów: BBud, GBud, KBud, RBud, SBud)",
    wszystkie(
        zapytanie(2, wierszy=5, kolumn=2, warunek_wierszy=lambda w: ({r[0] for r in w} == {"BBud", "GBud", "KBud", "RBud", "SBud"}, f"firmy: {[r[0] for r in w]}")),
        zapytanie_jak_wzor(
            2,
            "SELECT nazwa_firmy, liczba_pracownikow FROM wykonawcy WHERE liczba_pracownikow >= 40",
            przed="UPDATE wykonawcy SET liczba_pracownikow = 40 WHERE id_wykonawcy = 1; UPDATE wykonawcy SET liczba_pracownikow = 39 WHERE id_wykonawcy = 2",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: miasta klientów bez powtórzeń rosnąco (16 rekordów: pierwszy Darłowo, ostatni Wrocław)",
    wszystkie(
        zapytanie(3, wierszy=16, kolumn=1, warunek_wierszy=lambda w: (w[0][0] == "Darłowo" and w[-1][0] == "Wrocław" and len({r[0] for r in w}) == 16, f"pierwszy {w[0][0]}, ostatni {w[-1][0]}")),
        zapytanie_jak_wzor(
            3,
            "SELECT DISTINCT miasto FROM klienci ORDER BY miasto",
            przed="UPDATE klienci SET miasto = 'Zakopane' WHERE id_klienta = 1; UPDATE klienci SET miasto = 'Augustów' WHERE id_klienta = 2",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: imiona i ceny zleceń na malowanie klientów z Poznania (Paweł 2500, Paweł 6500, Adam 777, Paulina 1200)",
    wszystkie(
        zapytanie(4, wierszy=4, kolumn=2, wszystkie_wiersze=[("Paweł", 2500), ("Paweł", 6500), ("Adam", 777), ("Paulina", 1200)], kolejnosc=False),
        zapytanie_jak_wzor(
            4,
            "SELECT imie, cena FROM klienci JOIN zlecenia USING(id_klienta) WHERE miasto = 'Poznań' AND rodzaj = 'malowanie'",
            przed="UPDATE zlecenia SET rodzaj = 'malowanie', cena = 15 WHERE id_zlecenia = 46",
        ),
    ),
)
kryterium(
    "R.1.7",
    "Zapytanie 5: imiona klientów i nazwy firm wykonujących zlecenia (52 rekordy)",
    wszystkie(
        zapytanie(5, wierszy=52, kolumn=2),
        zapytanie_jak_wzor(
            5,
            "SELECT imie, nazwa_firmy FROM klienci JOIN zlecenia USING(id_klienta) JOIN wykonanie USING(id_zlecenia) "
            "JOIN wykonawcy USING(id_wykonawcy)",
        ),
    ),
)

# Strona zlecenia.php
S = "zlecenia.php"
s_get = pobierz_php(S)
RODZAJE = ("malowanie", "gipsowanie")  # kolejność pól opcji z arkusza


def _szukaj_klientow(miasto, rodzaj):
    """Wysyła drugi formularz z wybranym miastem i rodzajem remontu (wartości takie, jakie wysłałaby przeglądarka)."""
    opcja = next((o.get("value", miasto) for o in s_get.soup.select("form select option") if o.get_text(strip=True) == miasto), miasto)
    radia = [r.get("value", "on") for r in s_get.soup.select("form input[type=radio]")]
    nr = RODZAJE.index(rodzaj)
    return wyslij_formularz(S, [opcja, radia[nr] if nr < len(radia) else rodzaj], indeks_form=1)


# 45: granica warunku ">=" (dwie firmy mają dokładnie 45 pracowników)
S_FIRMY = {ile: wyslij_formularz(S, [ile], indeks_form=0) for ile in (40, 45)}
S_KLIENCI = {(miasto, rodzaj): _szukaj_klientow(miasto, rodzaj) for miasto, rodzaj in (("Poznań", "malowanie"), ("Gdańsk", "gipsowanie"))}
b_header = blok(s_get, selektor="header")
b_main = blok(s_get, selektor="main")
b_nav = blok(s_get, selektor="main nav")
b_aside = blok(s_get, selektor="main aside")
b_lewa = blok(s_get, selektor="main section", indeks=0)
b_srodek = blok(s_get, selektor="main section", indeks=1)
b_footer = blok(s_get, selektor="footer")


def _firmy(strona, od_ilu):
    """Czy w sekcji lewej są firmy zatrudniające co najmniej tylu pracowników i nie ma pozostałych (None = żadnych)?"""
    b = blok(strona, selektor="main section", indeks=0)
    tekst = b.tag.get_text(" ") if b.tag is not None else ""
    wyswietlone = {nazwa for (nazwa,) in sql_wiersze("SELECT nazwa_firmy FROM wykonawcy") if nazwa in tekst}
    oczekiwane = {n for n, ile in sql_wiersze("SELECT nazwa_firmy, liczba_pracownikow FROM wykonawcy") if od_ilu is not None and ile >= od_ilu}
    return wyswietlone == oczekiwane, f"liczba pracowników {od_ilu}: firmy {sorted(wyswietlone)}, oczekiwano {sorted(oczekiwane)}"


def _zlecenia(miasto, rodzaj):
    """Imiona i ceny zleceń z bazy dla podanego miasta i rodzaju remontu."""
    return sql_wiersze(f"SELECT imie, cena FROM klienci JOIN zlecenia USING(id_klienta) WHERE miasto = '{miasto}' AND rodzaj = '{rodzaj}'")


def _klienci(strona, oczekiwani):
    """Czy w sekcji środkowej są pary imię i cena dokładnie tych zleceń?"""
    b = blok(strona, selektor="main section", indeks=1)
    pary = re.findall(r"([^\W\d]+)\W+(\d+)(?:[.,]\d\d)?", b.tag.get_text(" ")) if b.tag is not None else []
    return sorted(pary) == sorted((imie, str(int(cena))) for imie, cena in oczekiwani), f"klienci i ceny: {pary}, oczekiwano {[(i, str(c)) for i, c in oczekiwani]}"


# R.2 Zawartość witryny internetowej
_opis_grafik = "cegla.jpg: jedna cała cegła, wysokość 60 px; tapeta_prawa.png jest odbiciem poziomym tapeta_lewa.png"
_grafiki = wszystkie(
    obraz("cegla.jpg", wysokosc=60),
    # cała cegła jest ok. 3 razy szersza niż wyższa
    ktorykolwiek(obraz("cegla.jpg", szerokosc=182, tolerancja=34), (False, "cegla.jpg nie ma proporcji jednej całej cegły")),
    _odbicie_poziome("tapeta_lewa.png", "tapeta_prawa.png"),
)
if not _grafiki[0] or obraz_z_oryginalu("cegla.jpg", "tapeta_lewa.png", kadr=CEGLA)[0]:
    kryterium("R.2.1", _opis_grafik, _grafiki)
else:
    recznie("R.2.1", f"{_opis_grafik} (cegla.jpg to nie cegła z pierwszego wiersza tapety - sprawdzić, czy jest cała)")
kryterium("R.2.2", "zlecenia.php: <!DOCTYPE HTML>, lang='pl', kodowanie znaków w head", wszystkie(plik_istnieje(S), html5(s_get)))
kryterium("R.2.3", "Tytuł strony 'Remonty'", html_tytul(s_get, "Remonty"))
kryterium(
    "R.2.4",
    "Semantyczny podział: header, main -> nav + aside + section + section, footer",
    wszystkie(html_semantyczne(s_get, ["header", "main", "nav", "aside", "section", "footer"]), html_element(b_main, "section", dokladnie=2), html_element(b_main, "nav", dokladnie=1), html_element(b_main, "aside", dokladnie=1)),
)
kryterium(
    "R.2.5",
    "h1 'Malowanie i gipsowanie'; h2 'Dla klientów' w sekcji lewej; h2 'Dla wykonawców' w środkowej; p z numerem zdającego w stopce",
    wszystkie(
        html_tekst(b_header, "h1", "Malowanie i gipsowanie"),
        html_tekst(b_lewa, "h2", "Dla klientów"),
        html_tekst(b_srodek, "h2", "Dla wykonawców"),
        html_podpis(b_footer, "p", "Stronę wykonał:"),
    ),
)
kryterium("R.2.6", "W bloku bocznym grafika z tapetą z alt='usługi'", html_znacznik(b_aside, "img", {"src": ["tapeta_lewa.png", "tapeta_prawa.png"], "alt": "usługi"}))
kryterium("R.2.7", "W sekcji środkowej jedna lista punktowana (ul, li) - elementy wypełniane skryptem", wszystkie(html_element(b_srodek, "ul", dokladnie=1), html_element(blok(S_KLIENCI["Poznań", "malowanie"], selektor="main section", indeks=1), "ul li")))
kryterium("R.2.8", "Na stronie przynajmniej jeden formularz", html_element(s_get, "form"))
kryterium(
    "R.2.9",
    "Kontrolki: pole edycyjne, przycisk 'Szukaj firm' lub 'Szukaj klientów', lista rozwijana, dwa pola opcji (radio)",
    wszystkie(
        html_element(s_get, "form input[type=number], form input[type=text]"),
        ktorykolwiek(html_tekst(s_get, "form button", "Szukaj firm"), html_tekst(s_get, "form button", "Szukaj klientów"), html_przycisk_submit(s_get, tekst="Szukaj firm"), html_przycisk_submit(s_get, tekst="Szukaj klientów")),
        html_element(s_get, "form select option"),
        html_element(s_get, "form input[type=radio]", dokladnie=2),
    ),
)
kryterium("R.2.10", "Treść stopki w znaczniku <strong>", ktorykolwiek(html_podpis(b_footer, "strong", "Stronę wykonał:"), html_podpis(b_footer, None, "Stronę wykonał:", "strong")))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 4 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_get, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "'Kontakt' otwiera kontakt.html; 'Partnerzy' otwiera https://remonty.pl w nowym oknie",
    wszystkie(
        plik_istnieje("kontakt.html"),
        html_link(s_get, href="kontakt.html", tekst="Kontakt"),
        html_link_zewnetrzny(s_get, "https://remonty.pl", tekst="Partnerzy", nowa_karta=True),
    ),
)
kryterium(
    "R.3.4",
    "Przynajmniej jeden formularz wysyła dane metodą POST do tego samego pliku; przycisk wysyła dane (submit)",
    wszystkie(html_formularz(s_get, metoda="post", ten_sam_plik=True, plik_strony=S), html_przycisk_submit(s_get)),
)
kryterium(
    "R.3.5",
    "Etykieta powiązana z polem edycyjnym typu number; pierwsze pole radio z atrybutem checked; pola radio zgrupowane (jedno wybrane naraz)",
    wszystkie(
        html_element(s_get, "form input[type=number]"),
        (
            any(l.get("for") and s_get.soup.find(id=l["for"]) is not None and s_get.soup.find(id=l["for"]).get("type") == "number" for l in s_get.soup.select("label")),
            "etykieta nie jest powiązana z polem edycyjnym typu number",
        ),
        (
            [r.has_attr("checked") for r in s_get.soup.select("input[type=radio]")] == [True, False] and len({r.get("name") for r in s_get.soup.select("input[type=radio]")}) == 1 and None not in {r.get("name") for r in s_get.soup.select("input[type=radio]")},
            "pierwsze pole radio nie jest zaznaczone lub pola nie mają wspólnego name",
        ),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family 'Century Gothic', Verdana", css("styl.css", "*", "font-family", "Century Gothic, Verdana"))
kryterium(
    "R.4.2",
    "Tło: nawigacja #824555, body #F0EAE2, nagłówek i stopka - obraz cegla.jpg",
    wszystkie(
        css_dla("styl.css", b_nav, "background-color", "#824555"),
        css("styl.css", "body", "background-color", "#F0EAE2"),
        ktorykolwiek(css_dla("styl.css", b_header, "background-image", ['url("cegla.jpg")', "url(cegla.jpg)", "url('cegla.jpg')"]), css_dla("styl.css", b_header, "background", ['url("cegla.jpg")', "url(cegla.jpg)", "url('cegla.jpg')"])),
        ktorykolwiek(css_dla("styl.css", b_footer, "background-image", ['url("cegla.jpg")', "url(cegla.jpg)", "url('cegla.jpg')"]), css_dla("styl.css", b_footer, "background", ['url("cegla.jpg")', "url(cegla.jpg)", "url('cegla.jpg')"])),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki: biały dla nagłówka i stopki; #F0EAE2 dla selektora a",
    wszystkie(css_dla("styl.css", b_header, "color", "white"), css_dla("styl.css", b_footer, "color", "white"), css("styl.css", "a", "color", "#F0EAE2")),
)
kryterium(
    "R.4.4",
    "Wysokość: nagłówek, nawigacja i stopka 60px; blok boczny 560px; obie sekcje 500px",
    wszystkie(
        css_dla("styl.css", b_header, "height", "60px"),
        css_dla("styl.css", b_nav, "height", "60px"),
        css_dla("styl.css", b_footer, "height", "60px"),
        css_dla("styl.css", b_aside, "height", "560px"),
        css_dla("styl.css", b_lewa, "height", "500px"),
        css_dla("styl.css", b_srodek, "height", "500px"),
    ),
)
kryterium(
    "R.4.5",
    "Szerokość: nawigacja 80%, boczny 20%, obie sekcje 40%; jedynie obrazy w bloku bocznym 100%",
    wszystkie(
        css_dla("styl.css", b_nav, "width", "80%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_aside, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_lewa, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_srodek, "width", "40%", akceptuj_flex_grid=True),
        css_tylko_dla("styl.css", b_aside, "width", "100%", selektor_html="img"),
    ),
)
kryterium(
    "R.4.6",
    "text-align: center - nagłówek, stopka i h2; right - blok boczny",
    wszystkie(css_dla("styl.css", b_header, "text-align", "center"), css_dla("styl.css", b_footer, "text-align", "center"), css("styl.css", "h2", "text-align", "center"), css_dla("styl.css", b_aside, "text-align", "right")),
)
kryterium("R.4.7", "Odnośniki: jedynie padding-left 100px", wszystkie(css("styl.css", "a", "padding-left", "100px"), css_jedynie("styl.css", b_nav, "padding", {"left": "100px"}, selektor_html="a")))
kryterium("R.4.8", "Odnośniki: font-size 180%", css("styl.css", "a", "font-size", "180%"))
kryterium(
    "R.4.9",
    "overflow: blok boczny hidden; obie sekcje auto",
    wszystkie(
        css_dla("styl.css", b_aside, "overflow", "hidden"),
        ktorykolwiek(css_dla("styl.css", b_lewa, "overflow", "auto"), css_dla("styl.css", b_lewa, "overflow-y", "auto")),
        ktorykolwiek(css_dla("styl.css", b_srodek, "overflow", "auto"), css_dla("styl.css", b_srodek, "overflow-y", "auto")),
    ),
)
kryterium("R.4.10", "Odnośnik po najechaniu: kolor czcionki biały", css("styl.css", "a:hover", "color", "white"))

# R.5 Skrypty PHP
kryterium("R.5.1", "Połączenie z serwerem bazy danych i wybór bazy remonty", php_polaczenie(S, "remonty"))
kryterium("R.5.2", "Ostatnią operacją na bazie jest jej zamknięcie", php_zamkniecie(S))
kryterium("R.5.3", "Przynajmniej jeden skrypt zawiera instrukcję wysyłającą do bazy danych zapytanie", wszystkie(php_ok(s_get), *(php_ok(s) for s in (*S_FIRMY.values(), *S_KLIENCI.values())), kod_php(S, r"mysqli_query|->query\(|->prepare\(")))
kryterium(
    "R.5.4",
    "Skrypt 1: zmodyfikowane zapytanie 2 z wartością z formularza w warunku (sprawdzone dla >= 40 i >= 45 pracowników)",
    wszystkie(*(_firmy(strona, ile) for ile, strona in S_FIRMY.items())),
)
kryterium(
    "R.5.5",
    "Dane wyświetlone w postaci '<firma>, <liczbaPracownikow> pracowników'",
    wszystkie(*(
        html_tekst(blok(strona, selektor="main section", indeks=0), None, f"{firma}, {pracownicy} pracowników")
        for ile, strona in S_FIRMY.items()
        for firma, pracownicy in sql_wiersze(f"SELECT nazwa_firmy, liczba_pracownikow FROM wykonawcy WHERE liczba_pracownikow >= {ile}")
    )),
)
kryterium("R.5.6", "Skrypt 2: nazwy miast (zapytanie 3) jako opcje listy rozwijanej (16 opcji)", html_wartosci(s_get, "form select option", [m for (m,) in sql_wiersze("SELECT DISTINCT miasto FROM klienci ORDER BY miasto")]))
kryterium(
    "R.5.7",
    "Skrypt 3: zmodyfikowane zapytanie 4 z miastem i rodzajem remontu z formularza (sprawdzone: Poznań, malowanie i Gdańsk, gipsowanie)",
    wszystkie(*(_klienci(strona, _zlecenia(*wybor)) for wybor, strona in S_KLIENCI.items())),
)
kryterium(
    "R.5.8",
    "Dane wyświetlane w postaci elementów listy (imię i cena)",
    wszystkie(*(
        html_wartosci(
            blok(strona, selektor="main section", indeks=1), "ul li",
            [re.compile(rf"^{imie}\W+{int(cena)}\b") for imie, cena in _zlecenia(*wybor)], kolejnosc=False,
        )
        for wybor, strona in S_KLIENCI.items()
    )),
)
kryterium(
    "R.5.9",
    "Przynajmniej jeden skrypt obsługujący formularz działa tylko wtedy, gdy formularz wypełniono",
    wszystkie(
        php_ok(s_get),
        kod_php(S, r"(isset|empty)\s*\(|\$_SERVER\s*\[\s*['\"]REQUEST_METHOD['\"]\s*\]|if\s*\(\s*@?\$_(POST|GET|REQUEST)\b"),
        ktorykolwiek(
            wszystkie(_firmy(s_get, None), _firmy(wyslij_formularz(S, [""], indeks_form=0), None)),
            _klienci(s_get, []),
        ),
    ),
)
kryterium("R.5.10", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
