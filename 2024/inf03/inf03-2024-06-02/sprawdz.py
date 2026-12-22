import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from PIL import Image
from sprawdzarka import *

start("inf03-2024-06-02", baza="chat", uzytkownicy=["uczestnik@localhost"], bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy chat udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: wstawienie do logowanie (3, 'Jeremi', 'Jer123')",
    wszystkie(
        zapytanie(1),
        sql_sprawdz(
            "SELECT id, nick, haslo FROM logowanie WHERE id = 3",
            zawiera_wiersz=(3, "Jeremi", "Jer123"),
        ),
        zapytanie_jak_wzor(1, "INSERT INTO logowanie (id, nick, haslo) VALUES (3, 'Jeremi', 'Jer123')"),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: średni rok urodzenia zaokrąglony w dół (2001), alias 'Średni rok urodzenia'",
    wszystkie(
        zapytanie(2, wartosc=2001, nazwy_kolumn=["Średni rok urodzenia"]),
        zapytanie_jak_wzor(2, "SELECT FLOOR(AVG(rokUr)) FROM uczestnicy", przed="UPDATE uczestnicy SET rokUr = 2004 WHERE id = 1"),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: imię, nazwisko, nick, hasło dla imion na 'J' (2 rekordy)",
    wszystkie(
        zapytanie(
            3,
            wierszy=2,
            kolumn=4,
            wszystkie_wiersze=[
                ("Jolanta", "Nowak", "Jolka", "Jol123"),
                ("Jeremi", "Kowalski", "Jeremi", "Jer123"),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            3,
            "SELECT imie, nazwisko, nick, haslo FROM uczestnicy JOIN logowanie ON logowanie.id = logowanie_id WHERE imie LIKE 'J%'",
            przed="INSERT INTO logowanie (id, nick, haslo) VALUES (3, 'Jeremi', 'Jer123'), (4, 'Janek', 'Jan123'), (5, 'Majka', 'Maj123'); "
            "INSERT INTO uczestnicy (logowanie_id, imie, nazwisko) VALUES (4, 'Jan', 'Lis'), (5, 'Maja', 'Kos')",
        ),
    ),

)
kryterium(
    "R.1.6",
    "Zapytanie 4: utworzenie użytkownika uczestnik@localhost z hasłem Ucz123&",
    wszystkie(
        zapytanie(4, sql_zawiera=r"Ucz123&"),
        sql_haslo("uczestnik", "Ucz123&", "localhost"),
    ),
)
kryterium(
    "R.1.7",
    "Zapytanie 5: uprawnienia SELECT i UPDATE jedynie dla tabeli uczestnicy",
    wszystkie(
        zapytanie(5),
        sql_uprawnienia("uczestnik", ["SELECT", "UPDATE"], tabela="uczestnicy", host="localhost"),
    ),
)

# Bloki strony
b_baner = blok("chat.html", selektor="header")
b_stopka = blok("chat.html", selektor="footer")
b_boczny = blok("chat.html", zawiera_tekst="Uczestnicy")
b_glowny = blok("chat.html", zawiera_selektor="input")
b_jolka = blok("chat.html", zawiera_tekst="Cześć idziesz jutro do kina")
b_krzysiek = blok("chat.html", zawiera_tekst="Tak! A ty?")
b_chat = rodzic(b_jolka, "okno chatu")
PRZYCISKI = "button, input[type=button], input[type=submit]"
POLE = "input[type=text], input:not([type])"
SEMANTYCZNE = ["main", "section", "article", "aside", "nav"]
# 9 wypowiedzi Krzysztofa z pliku pomocniczego
WYPOWIEDZI = re.findall(r'"([^"]+)"', sprawdzarka._czytaj_tekst(Path(__file__).resolve().parent / "materialy" / "tekstyDoChatu.txt"))


def _blok_semantyczny(b):
    """Czy blok jest semantycznym znacznikiem HTML5 albo blokiem div zagnieżdżonym w takim znaczniku?"""
    ok = b.tag is not None and (b.tag.name in SEMANTYCZNE or b.tag.find_parent(SEMANTYCZNE) is not None)
    return ok, f"blok nie jest semantycznym znacznikiem sekcji: {b.opis}"


def _nie_scisniety():
    """Czy Jolka.jpg to fragment oryginału, a nie całe zdjęcie ściśnięte do kwadratu?"""
    ok, powod = plik_istnieje("Jolka.jpg")
    if not ok:
        return False, powod
    obrazy = [Image.open(folder / "Jolka.jpg") for folder in (sprawdzarka._stan.folder_rozwiazania, sprawdzarka._stan.folder_materialow)]
    roznica = sprawdzarka._roznica_obrazow(*(sprawdzarka._szary_na_bialym(im).resize((70, 70)) for im in obrazy))
    return roznica > 10, "Jolka.jpg: całe zdjęcie jest ściśnięte do kwadratu zamiast wykadrowane"


STYLE = ("float", "margin-top", "margin-left", "padding-top", "padding-left", "border-top-left-radius")


def _po_kliknieciu(*kroki):
    return uruchom_js("chat.html", kroki, style=STYLE)


def _nowe_wypowiedzi(strona):
    """Bloki dodane przez skrypt na końcu okna chatu (za dwiema początkowymi wypowiedziami)."""
    okno = rodzic(blok(strona, zawiera_tekst="Cześć idziesz jutro do kina"), "okno chatu")
    return [ElementRef(strona, el, "nowa wypowiedź") for el in okno.tag.find_all(recursive=False)[2:]] if okno.tag is not None else []


s_wyslij = _po_kliknieciu(("wpisz", POLE, "Pewnie, o której?"), ("klik", PRZYCISKI, "Wyślij"))
# kolejne kliknięcia dla losowych liczb z całego zakresu od 0 do 1: każda wypowiedź powinna pojawić się w chacie
LOSOWE = [0, *((i + 0.5) / 9 for i in range(9)), 0.9999]
s_generuj = _po_kliknieciu(*(
    krok for los in LOSOWE for krok in (("js", f"Math.random = () => {los}"), ("klik", PRZYCISKI, "Generuj losową odpowiedź"))
))
n_wyslij, n_generuj = _nowe_wypowiedzi(s_wyslij), _nowe_wypowiedzi(s_generuj)


def _wyslana_wypowiedz():
    """Czy tekst z pola edycyjnego jest ostatnią wypowiedzią w oknie chatu?"""
    if s_wyslij.blad:
        return False, s_wyslij.blad
    return len(n_wyslij) == 1 and html_tekst(n_wyslij[0], None, "Pewnie, o której?", dokladnie=True)[0], "wpisany tekst nie jest ostatnią wypowiedzią w oknie chatu"


def _losowe_wypowiedzi():
    """Czy skrypt losuje wszystkie 9 wypowiedzi z tablicy i nic poza nimi?"""
    if s_generuj.blad:
        return False, s_generuj.blad
    teksty = [normalizuj_tekst(b.tag.get_text(" ", strip=True)) for b in n_generuj]
    oczekiwane = {normalizuj_tekst(w) for w in WYPOWIEDZI}
    inne = [t for t in teksty if t not in oczekiwane]
    if len(teksty) != len(LOSOWE) or inne:
        return False, f"skrypt dodaje niewłaściwą wypowiedź: {inne[0]!r}" if inne else f"po {len(LOSOWE)} kliknięciach dodanych wypowiedzi jest {len(teksty)}"
    brak = oczekiwane - set(teksty)
    return not brak, f"skrypt nigdy nie losuje wypowiedzi: {', '.join(sorted(brak))}"


def _jak_wypowiedz(strona, nowe, nr, zdjecie):
    """Czy nowe wypowiedzi mają obraz i paragraf oraz wyglądają tak samo jak początkowa wypowiedź nr (0 lub 1)?"""
    if strona.blad:
        return False, strona.blad
    if not nowe:
        return False, "skrypt nie dodaje bloku wypowiedzi do okna chatu"
    okno = nowe[0].tag.parent.find_all(recursive=False)

    def wyglad(tag):
        obrazek = tag.find("img")
        styl = json.loads(tag["data-js-styl"])
        styl_obrazu = json.loads(obrazek["data-js-styl"]) if obrazek is not None else {}
        cechy = ("background-color", "text-align", "width", "height", *STYLE)
        return [styl[c] for c in cechy], [styl_obrazu.get(c) for c in STYLE]

    for b in nowe:
        ok, powod = wszystkie(html_atrybut(b, "img", "src", zdjecie), html_element(b, "p"))
        if not ok:
            return False, powod
        if wyglad(b.tag) != wyglad(okno[nr]):
            return False, f"nowa wypowiedź jest sformatowana inaczej niż początkowa wypowiedź z obrazem {zdjecie}"
    return True, ""


# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "Jolka.jpg wykadrowana (nie ściśnięta) do kwadratu, dokładnie 70x70 px (format JPG)",
    wszystkie(obraz("Jolka.jpg", 70, 70, format="JPG"), _nie_scisniety()),
)
kryterium(
    "R.2.2",
    "chat.html: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(plik_istnieje("chat.html"), html5("chat.html")),
)
kryterium("R.2.3", "Tytuł strony 'Chat'", html_tytul("chat.html", "Chat"))
kryterium(
    "R.2.4",
    "Podział strony na baner (header), boczny, główny, stopkę (footer) ze znacznikami semantycznymi",
    wszystkie(
        html_semantyczne("chat.html", ["header", "footer"]),
        _blok_semantyczny(b_boczny),
        _blok_semantyczny(b_glowny),
    ),
)
kryterium(
    "R.2.5",
    "Nagłówki h2/h3/h5 (h5 z numerem zdającego) oraz paragrafy w bloku bocznym i oknie chatu",
    wszystkie(
        html_tekst(b_baner, "h2", "Chat"),
        html_tekst(b_boczny, "h3", ["Chaty", "Uczestnicy"]),
        html_element(b_boczny, "p", min_ile=2),
        html_podpis(b_stopka, "h5", "Chat wykonał:"),
        html_element(b_chat, "p", min_ile=2),
    ),
)
kryterium(
    "R.2.6",
    "W oknie chatu i bloku bocznym umieszczono obrazy Jolka.jpg i Krzysiek.jpg",
    wszystkie(
        html_atrybut(b_boczny, "img", "src", "Jolka.jpg"),
        html_atrybut(b_boczny, "img", "src", "Krzysiek.jpg"),
        html_atrybut(b_chat, "img", "src", "Jolka.jpg"),
        html_atrybut(b_chat, "img", "src", "Krzysiek.jpg"),
    ),
)
kryterium(
    "R.2.7",
    "W bloku bocznym teksty alt: 'Jolanta Nowak' dla Jolka.jpg i 'Krzysztof Łukasiński' dla Krzysiek.jpg",
    wszystkie(
        html_atrybut(b_boczny, "img[src='Jolka.jpg']", "alt", "Jolanta Nowak", tolerancyjnie=True),
        html_atrybut(b_boczny, "img[src='Krzysiek.jpg']", "alt", "Krzysztof Łukasiński", tolerancyjnie=True),
    ),
)
kryterium(
    "R.2.8",
    "W bloku bocznym lista <ul> (2 elementy), drugi zagnieżdża <ol> (4 elementy)",
    wszystkie(
        html_element(b_boczny, "ul", dokladnie=1),
        html_element(b_boczny, "ul > li", dokladnie=2),
        html_element(b_boczny, "ul > li > ol", dokladnie=1),
        html_element(b_boczny, "ul > li > ol > li", dokladnie=4),
    ),
)
kryterium(
    "R.2.9",
    "W bloku głównym pole edycyjne oraz przyciski 'Wyślij' i 'Generuj losową odpowiedź'",
    wszystkie(
        ktorykolwiek(
            html_element(b_glowny, "input[type='text']"),
            html_element(b_glowny, "input:not([type])"),
        ),
        ktorykolwiek(
            html_tekst(b_glowny, "button", "Wyślij"),
            html_atrybut(b_glowny, "input[type='button'], input[type='submit']", "value", "Wyślij", tolerancyjnie=True),
        ),
        ktorykolwiek(
            html_tekst(b_glowny, "button", "Generuj losową odpowiedź"),
            html_atrybut(
                b_glowny,
                "input[type='button'], input[type='submit']",
                "value",
                "Generuj losową odpowiedź",
                tolerancyjnie=True,
            ),
        ),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "W bloku głównym zdefiniowano blok okna chatu zawierający dwa bloki wypowiedzi",
    wszystkie(
        html_element(b_chat, "img", dokladnie=2),
        html_tekst(b_jolka, "p", "Cześć idziesz jutro do kina"),
        html_tekst(b_krzysiek, "p", "Tak! A ty?"),
    ),
)
kryterium(
    "R.3.3",
    "Obraz w wypowiedzi Jolanty opływany z prawej (float: left), Krzysztofa z lewej (float: right)",
    wszystkie(
        css_dla("styl.css", b_jolka, "float", "left", selektor_html="img"),
        css_dla("styl.css", b_krzysiek, "float", "right", selektor_html="img"),
    ),
)
kryterium(
    "R.3.4",
    "Zdarzenie kliknięcia przycisku odwołujące się do funkcji w skrypcie",
    wszystkie(
        html_zdarzenie("chat.html", PRZYCISKI, "onclick", istnieje_funkcja=True),
        js_funkcja("chat.html"),
    ),
)
kryterium(
    "R.3.5",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css("chat.html", "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Garamond", css("styl.css", "*", "font-family", "Garamond"))
kryterium(
    "R.4.2",
    "Tło Tomato (baner, stopka, przyciski), Coral (boczny), kolor czcionki biały (baner, stopka)",
    wszystkie(
        css_dla("styl.css", b_baner, "background-color", "Tomato"),
        css_dla("styl.css", b_stopka, "background-color", "Tomato"),
        css_dla("styl.css", "chat.html", "background-color", "Tomato", selektor_html=PRZYCISKI, wszystkie=True),
        css_dla("styl.css", b_boczny, "background-color", "Coral"),
        css_dla("styl.css", b_baner, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white"),
    ),
)
kryterium(
    "R.4.3",
    "Wysokość: baner 80px, główny 600px, boczny 680px, okno chatu 470px",
    wszystkie(
        css_dla("styl.css", b_baner, "height", "80px"),
        css_dla("styl.css", b_glowny, "height", "600px"),
        css_dla("styl.css", b_boczny, "height", "680px"),
        css_dla("styl.css", b_chat, "height", "470px"),
    ),
)
kryterium(
    "R.4.4",
    "Szerokość: baner 80%, główny 80%, boczny 20%, pole edycyjne 500px",
    wszystkie(
        css_dla("styl.css", b_baner, "width", "80%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_glowny, "width", "80%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_boczny, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl.css", "chat.html", "width", "500px", selektor_html=POLE, wszystkie=True),
    ),
)
kryterium(
    "R.4.5",
    "text-align center dla banera i stopki, font-weight bold dla przycisków",
    wszystkie(
        css_dla("styl.css", b_baner, "text-align", "center"),
        css_dla("styl.css", b_stopka, "text-align", "center"),
        css_dla("styl.css", "chat.html", "font-weight", "bold", selektor_html=PRZYCISKI, wszystkie=True),
    ),
)
kryterium(
    "R.4.6",
    "padding L/P 10px dla selektora img, 5px dla przycisków, margin 15px dla okna chatu",
    wszystkie(
        css("styl.css", "img", "padding-left", "10px"),
        css("styl.css", "img", "padding-right", "10px"),
        css_dla("styl.css", "chat.html", "padding", "5px", selektor_html=PRZYCISKI, wszystkie=True),
        css_dla("styl.css", b_chat, "margin", "15px"),
    ),
)
kryterium(
    "R.4.7",
    "border 1px solid Tomato i overflow scroll dla chatu, border 1px solid DarkRed dla przycisków",
    wszystkie(
        css_dla("styl.css", b_chat, "border", "1px solid Tomato"),
        css_dla("styl.css", b_chat, "overflow", "scroll"),
        css_dla("styl.css", "chat.html", "border", "1px solid DarkRed", selektor_html=PRZYCISKI, wszystkie=True),
    ),
)
kryterium("R.4.8", "img: border-radius 50%", css("styl.css", "img", "border-radius", "50%"))
kryterium(
    "R.4.9",
    "Bloki wypowiedzi (klasa, bez #id): border-radius 5px, width 90%, height 70px, margin 2%, padding 3px",
    wszystkie(
        css_dla("styl.css", b_jolka, "border-radius", "5px", zakaz_id=True),
        css_dla("styl.css", b_jolka, "width", "90%", zakaz_id=True),
        css_dla("styl.css", b_jolka, "height", "70px", zakaz_id=True),
        css_dla("styl.css", b_jolka, "margin", "2%", zakaz_id=True),
        css_dla("styl.css", b_jolka, "padding", "3px", zakaz_id=True),
        css_dla("styl.css", b_krzysiek, "border-radius", "5px", zakaz_id=True),
        css_dla("styl.css", b_krzysiek, "width", "90%", zakaz_id=True),
        css_dla("styl.css", b_krzysiek, "height", "70px", zakaz_id=True),
        css_dla("styl.css", b_krzysiek, "margin", "2%", zakaz_id=True),
        css_dla("styl.css", b_krzysiek, "padding", "3px", zakaz_id=True),
    ),
)
kryterium(
    "R.4.10",
    "Tło wypowiedzi Jolanty #EEE, Krzysztofa #CCC i wyrównanie do prawej",
    wszystkie(
        css_dla("styl.css", b_jolka, "background-color", "#EEE"),
        css_dla("styl.css", b_krzysiek, "background-color", "#CCC"),
        css_dla("styl.css", b_krzysiek, "text-align", "right"),
    ),
)

# R.5 Skrypt JavaScript
kryterium(
    "R.5.1",
    "Skrypt JS podpięty i zawiera instrukcje JavaScript",
    wszystkie(html_skrypt("chat.html"), js_istnieje("chat.html")),
)
kryterium(
    "R.5.2",
    "Funkcja przycisku Wyślij pobiera dane z pola edycyjnego (.value)",
    js_zawiera("chat.html", ".value"),
)
kryterium("R.5.3", "Po kliknięciu Wyślij wpisany tekst wyświetla się w oknie chatu (jako ostatni)", _wyslana_wypowiedz())
kryterium(
    "R.5.4",
    "Wypowiedź z przycisku Wyślij jest formatowana jako wypowiedź Jolanty (obraz Jolka.jpg + paragraf)",
    _jak_wypowiedz(s_wyslij, n_wyslij, 0, "Jolka.jpg"),
)
kryterium(
    "R.5.5",
    "Przewijanie okna chatu do nowo wstawionej wypowiedzi (scrollIntoView / scrollTop)",
    js_zawiera("chat.html", r"scrollIntoView|scrollTop", regex=True),
)
kryterium(
    "R.5.6",
    "W kodzie JS zdefiniowano tablicę z 9 wypowiedziami Krzysztofa",
    wszystkie(js_tablica("chat.html", dokladnie=9), *(js_zawiera("chat.html", w, bez_wielkosci=True) for w in WYPOWIEDZI)),
)
kryterium("R.5.7", "Przycisk Generuj losową odpowiedź losuje indeks 0..8 i wyświetla wypowiedź w oknie chatu", _losowe_wypowiedzi())
kryterium(
    "R.5.8",
    "Wypowiedź z przycisku Generuj jest formatowana jako wypowiedź Krzysztofa (obraz Krzysiek.jpg + paragraf)",
    _jak_wypowiedz(s_generuj, n_generuj, 1, "Krzysiek.jpg"),
)
recznie("R.5.9", "Znaczące nazewnictwo zmiennych i funkcji w kodzie JS")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
