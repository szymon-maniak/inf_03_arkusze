import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *
from PIL import ImageOps, ImageStat

start("inf03-2025-06-09", baza="remonty")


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
    zapytanie(
        1,
        wierszy=1,
        kolumn=3,
        nazwy_kolumn=["średnia", "najmniej", "najwięcej"],
        warunek_wierszy=lambda w: (abs(float(w[0][0]) - 27.3333) < 0.5 and int(w[0][1]) == 11 and int(w[0][2]) == 55, f"wartości: {w[0]}"),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwy firm i liczba pracowników >= 40 (5 rekordów: BBud, GBud, KBud, RBud, SBud)",
    zapytanie(2, wierszy=5, kolumn=2, warunek_wierszy=lambda w: ({r[0] for r in w} == {"BBud", "GBud", "KBud", "RBud", "SBud"}, f"firmy: {[r[0] for r in w]}")),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: miasta klientów bez powtórzeń rosnąco (16 rekordów: pierwszy Darłowo, ostatni Wrocław)",
    zapytanie(3, wierszy=16, kolumn=1, warunek_wierszy=lambda w: (w[0][0] == "Darłowo" and w[-1][0] == "Wrocław" and len({r[0] for r in w}) == 16, f"pierwszy {w[0][0]}, ostatni {w[-1][0]}")),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: imiona i ceny zleceń na malowanie klientów z Poznania (Paweł 2500, Paweł 6500, Adam 777, Paulina 1200)",
    zapytanie(4, wierszy=4, kolumn=2, wszystkie_wiersze=[("Paweł", 2500), ("Paweł", 6500), ("Adam", 777), ("Paulina", 1200)], kolejnosc=False),
)
kryterium("R.1.7", "Zapytanie 5: imiona klientów i nazwy firm wykonujących zlecenia (52 rekordy)", zapytanie(5, wierszy=52, kolumn=2))

# Strona zlecenia.php
S = "zlecenia.php"
s_get = pobierz_php(S)
s_firmy = wyslij_formularz(S, wartosci={"pracownicy": "40"}, indeks_form=0)
s_klienci = wyslij_formularz(S, wartosci={"miasto": "Poznań", "rodzaj": "malowanie"}, indeks_form=1)
b_header = blok(s_get, selektor="header")
b_main = blok(s_get, selektor="main")
b_nav = blok(s_get, selektor="main nav")
b_aside = blok(s_get, selektor="main aside")
b_lewa = blok(s_get, selektor="main section", indeks=0)
b_srodek = blok(s_get, selektor="main section", indeks=1)
b_footer = blok(s_get, selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "cegla.jpg: wysokość 60 px (cała cegła - sprawdzić ręcznie); tapeta_prawa.png jest odbiciem poziomym tapeta_lewa.png",
    wszystkie(obraz("cegla.jpg", wysokosc=60), _odbicie_poziome("tapeta_lewa.png", "tapeta_prawa.png")),
)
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
        html_element(b_footer, "p"),
    ),
)
kryterium("R.2.6", "W bloku bocznym grafika z tapetą z alt='usługi'", html_atrybut(b_aside, "img", "alt", "usługi"))
kryterium("R.2.7", "W sekcji środkowej jedna lista punktowana (ul, li) - elementy wypełniane skryptem", wszystkie(html_element(b_srodek, "ul", dokladnie=1), html_element(wyslij_formularz(S, wartosci={"miasto": "Poznań", "rodzaj": "malowanie"}, indeks_form=1), "main section:nth-of-type(2) ul li")))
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
kryterium("R.2.10", "Treść stopki w znaczniku <strong>", html_element(b_footer, "strong"))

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
        html_link(s_get, href="kontakt.html", tekst="Kontakt"),
        ktorykolwiek(html_link(s_get, href="https://remonty.pl", tekst="Partnerzy"), html_link(s_get, href="https://remonty.pl/", tekst="Partnerzy")),
        html_atrybut(s_get, "a[href*='remonty.pl']", "target", "_blank"),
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
            s_get.soup.select("input[type=radio]")[0].has_attr("checked") and len({r.get("name") for r in s_get.soup.select("input[type=radio]")}) == 1 and None not in {r.get("name") for r in s_get.soup.select("input[type=radio]")},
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
    "Szerokość: nawigacja 80%, boczny 20%, obie sekcje 40%; obrazy w bloku bocznym 100%",
    wszystkie(
        css_dla("styl.css", b_nav, "width", "80%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_aside, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_lewa, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_srodek, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_aside, "width", "100%", selektor_html="img"),
    ),
)
kryterium(
    "R.4.6",
    "text-align: center - nagłówek, stopka i h2; right - blok boczny",
    wszystkie(css_dla("styl.css", b_header, "text-align", "center"), css_dla("styl.css", b_footer, "text-align", "center"), css("styl.css", "h2", "text-align", "center"), css_dla("styl.css", b_aside, "text-align", "right")),
)
kryterium("R.4.7", "Odnośniki: jedynie padding-left 100px", css("styl.css", "a", "padding-left", "100px"))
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
kryterium("R.5.3", "Przynajmniej jeden skrypt zawiera instrukcję wysyłającą do bazy danych zapytanie", wszystkie(php_ok(s_get), php_ok(s_firmy), php_ok(s_klienci), kod_php(S, r"mysqli_query|->query\(|->prepare\(")))
kryterium(
    "R.5.4",
    "Skrypt 1: zmodyfikowane zapytanie 2 z wartością z formularza w warunku (liczba pracowników >= 40: 5 firm)",
    wszystkie(
        kod_php(S, r"SELECT\s+`?nazwa_firmy`?\s*,\s*`?liczba_pracownikow`?\s+FROM\s+`?wykonawcy`?\s+WHERE\s+`?liczba_pracownikow`?\s*>=\s*['\"]?\s*[\$']"),
        (len(s_firmy.soup.select("main section")[0].select("p")) == 5, "po wysłaniu formularza (40) nie wyświetlono 5 firm"),
    ),
)
kryterium(
    "R.5.5",
    "Dane wyświetlone w postaci '<firma>, <liczbaPracownikow> pracowników'",
    sql_sprawdz(
        "SELECT nazwa_firmy, liczba_pracownikow FROM wykonawcy WHERE liczba_pracownikow >= 40",
        warunek_wierszy=lambda w: (
            all(html_tekst(blok(s_firmy, selektor="main section", indeks=0), None, f"{r[0]}, {r[1]} pracowników")[0] for r in w),
            "w sekcji brak wierszy w postaci '<firma>, <liczbaPracownikow> pracowników'",
        ),
    ),
)
kryterium("R.5.6", "Skrypt 2: nazwy miast (zapytanie 3) jako opcje listy rozwijanej (16 opcji)", html_element(s_get, "form select option", dokladnie=16))
kryterium(
    "R.5.7",
    "Skrypt 3: zmodyfikowane zapytanie 4 z miastem i rodzajem remontu z formularza (Poznań, malowanie: 4 rekordy)",
    wszystkie(
        kod_php(S, r"SELECT\s+`?imie`?\s*,\s*`?cena`?\s+FROM\s+`?klienci`?\s+JOIN\s+`?zlecenia`?.*WHERE\s+`?miasto`?\s*=\s*['\"]?\s*[\$'].*`?rodzaj`?\s*=\s*['\"]?\s*[\$']"),
        html_element(blok(s_klienci, selektor="main section", indeks=1), "ul li", dokladnie=4),
    ),
)
kryterium(
    "R.5.8",
    "Dane wyświetlane w postaci elementów listy (imię i cena)",
    html_tekst(blok(s_klienci, selektor="main section", indeks=1), "ul li", ["Paweł", "2500", "6500", "Adam", "777", "Paulina", "1200"]),
)
kryterium("R.5.9", "Skrypt obsługujący formularz działa tylko wtedy, gdy formularz wypełniono", wszystkie(kod_php(S, r"(isset|empty)\s*\(|\$_SERVER\s*\[\s*['\"]REQUEST_METHOD['\"]\s*\]"), (len(s_get.soup.select("main section p")) == 0 and len(s_get.soup.select("main section ul li")) == 0, "bez wysłania formularza wyświetlono wyniki")))
kryterium("R.5.10", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
