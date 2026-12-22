import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-01-07", baza="salon", uzytkownicy=["kosmetyczka"], bez_komentarzy=True)
# Brak zasad oceniania w repozytorium - kryteria A.1, A.2, ... wynikają z treści arkusza.

G, T = "index.html", "twarz.html"


def _uklad(plik):
    s = blok(plik, selektor="body").strona
    el = lambda t: ElementRef(s, t, "blok układu")
    return (
        s,
        blok(s, selektor="body > *", zawiera_selektor="h2"),
        blok(s, selektor="body > *", zawiera_selektor="h1"),
        blok(s, selektor="body > *", zawiera_selektor="h3"),
        blok(s, selektor="body > *", zawiera_selektor="img[alt='Personel']"),
        blok(s, selektor="footer, body > div:last-child"),
    )


_, lewy1, prawy1, prawy2, lewy2, stopka = _uklad(G)
_, lewy1_t, prawy1_t, prawy2_t, lewy2_t, stopka_t = _uklad(T)
_link_glowna = next((a for a in lewy1.tag.select("a") if (a.get("href") or "") == "index.html"), None) if lewy1.tag is not None else None
b_link_glowna = ElementRef(lewy1.strona, _link_glowna, "odnośnik do strony głównej")

PRZYCISK = "button, input[type=button], input[type=submit]"


def _oblicz(*etapy):
    """Strona twarz.html po zaznaczaniu pól checkbox: w każdym etapie zaznaczone są tylko podane pola (numery od 0) i wciśnięty jest przycisk."""
    kroki = []
    for pola in etapy:
        kroki += [("zaznacz" if nr in pola else "odznacz", ("input[type=checkbox]", nr)) for nr in range(4)] + [("klik", PRZYCISK)]
    return uruchom_js(T, kroki)


# (strona po obliczeniu, oczekiwana suma); kolejność pól: Peeling 45, Maska 30, Masaż 20, Makijaż 50
OBLICZONE = [
    (_oblicz([0]), 45),
    (_oblicz([1]), 30),
    (_oblicz([2]), 20),
    (_oblicz([1, 3], [0, 1, 2, 3]), 145),
]


def _sumy_ok():
    """Czy dla każdego zestawu pól skrypt wyświetla właściwą sumę?"""
    for s, suma in OBLICZONE:
        wzor = re.compile(rf"(?<![\d.,]){suma}(?![.,]?\d)")
        if s.blad:
            return False, s.blad
        if not ktorykolwiek(html_tekst(s, "body", wzor), js_komunikat(s, wzor))[0]:
            return False, f"skrypt nie wyświetla właściwej sumy {suma}"
    return True, ""


def _wyniki_w_akapicie():
    """Czy tekst 'Cena zabiegów: <suma>' jest w akapicie pod przyciskiem?"""
    for s, suma in OBLICZONE:
        wzor = re.compile(rf"Cena zabieg[óo]w:?\s*{suma}(?![.,]?\d)", re.I)
        if s.blad:
            return False, s.blad
        if not wszystkie(html_tekst(s, "p", wzor), html_tekst_po(s, PRZYCISK, wzor))[0]:
            return False, f"w akapicie pod przyciskiem brak tekstu 'Cena zabiegów: {suma}'"
    return True, ""


def _nazwy_znaczace():
    """Odrzuca nazwy zmiennych i funkcji typu a, x, x1 (dozwolone: licznik pętli i zdarzenie)."""
    kod, blad = sprawdzarka._wczytaj_js(T)
    if blad:
        return False, blad
    kod = sprawdzarka._usun_napisy_js(kod)
    nazwy = re.findall(r"\b(?:let|var|const|function)\s+([A-Za-z_$][\w$]*)|(?<![\w.$])([A-Za-z_$][\w$]*)\s*=(?![=>])", kod)
    zle = sorted({n for para in nazwy for n in para if re.fullmatch(r"[A-Za-z_$]\d*", n)} - set("ijke"))
    return not zle, f"nic nieznaczące nazwy: {', '.join(zle)}"


# Operacje na bazie danych
recznie("A.1", "Import tabel do bazy salon udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("A.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL (zrzuty kw1-kw4.jpg - sprawdzić ręcznie)", kwerendy_istnieja(1))
kryterium(
    "A.3",
    "Zapytanie 1: nazwa i cena usług o cenie >= 50 (Farbowanie 50; Ustalenie diety 70; Paznokcie 90)",
    wszystkie(
        zapytanie(1, wierszy=3, kolumn=2, wszystkie_wiersze=[("Farbowanie", 50), ("Ustalenie diety", 70), ("Paznokcie", 90)], kolejnosc=False),
        zapytanie_jak_wzor(1, "SELECT nazwa, cena FROM uslugi WHERE cena >= 50", przed="UPDATE uslugi SET cena = 49.5 WHERE id = 1; UPDATE uslugi SET cena = 60 WHERE id = 3"),
    ),
)
kryterium(
    "A.4",
    "Zapytanie 2: średnia cena i liczba usług kosmetycznych (36 i 5)",
    wszystkie(
        zapytanie(2, wierszy=1, kolumn=2, pierwszy_wiersz=(36, 5)),
        zapytanie_jak_wzor(
            2,
            "SELECT AVG(cena), COUNT(*) FROM uslugi WHERE rodzaj = 1",
            przed="INSERT INTO uslugi (kadra_id, rodzaj, nazwa, cena) VALUES (1, 1, 'Manicure', 126), (2, 3, 'Konsultacja', 10)",
        ),
    ),
)
kryterium("A.5", "Zapytanie 3: użytkownik kosmetyczka na localhost z hasłem Kosmet34", wszystkie(zapytanie(3, sql_zawiera=[r"Kosmet34", r"localhost"]), sql_haslo("kosmetyczka", "Kosmet34", host="localhost")))
kryterium("A.6", "Zapytanie 4: prawa SELECT i UPDATE do tabeli uslugi bazy salon dla kosmetyczka", wszystkie(zapytanie(4, sql_zawiera=r"GRANT"), sql_uprawnienia("kosmetyczka", ["SELECT", "UPDATE"], tabela="uslugi", baza="salon")))

# Grafika
kryterium("A.7", "obraz1.jpg przeskalowany z zachowaniem proporcji do szerokości dokładnie 240 px (wysokość 300 px)", wszystkie(obraz("obraz1.jpg", szerokosc=240, tolerancja=0), obraz("obraz1.jpg", wysokosc=300, tolerancja=5)))
kryterium("A.8", "obraz2.jpg przeskalowany z zachowaniem proporcji do szerokości dokładnie 700 px (wysokość 296 px)", wszystkie(obraz("obraz2.jpg", szerokosc=700, tolerancja=0), obraz("obraz2.jpg", wysokosc=296, tolerancja=5)))

# Witryna internetowa
kryterium("A.9", "index.html i twarz.html: HTML5, lang='pl', jawne kodowanie znaków", wszystkie(pliki_istnieja(G, T), html5(G), html5(T)))
kryterium("A.10", "Tytuł strony 'Salon kosmetyczny' na obu stronach", wszystkie(html_tytul(G, "Salon kosmetyczny"), html_tytul(T, "Salon kosmetyczny")))
kryterium("A.11", "Działające połączenie z styl7.css, formatowanie jedynie z tego arkusza", wszystkie(html_arkusz_css(G, "styl7.css", tylko_zewnetrzny=True, sprawdz_selektory=True), html_arkusz_css(T, "styl7.css", tylko_zewnetrzny=True, sprawdz_selektory=True)))
kryterium(
    "A.12",
    "Podział na bloki: dwa po lewej, dwa po prawej i stopka (znaczniki sekcji)",
    wszystkie(*((b.tag is not None, "brak jednego z bloków (lewy1, lewy2, prawy1, prawy2, stopka)") for b in (lewy1, lewy2, prawy1, prawy2, stopka)), (len({id(b.tag) for b in (lewy1, lewy2, prawy1, prawy2, stopka)}) == 5, "bloki nie są osobne")),
)
kryterium(
    "A.13",
    "Pierwszy blok lewy: h2 'Nasza oferta'; lista numerowana (Oczyszczanie twarzy, Masaż, Makijaż); zagnieżdżona lista punktowana (Peeling, Maska); 'Oczyszczanie twarzy' odnośnikiem do twarz.html; odnośnik 'Strona główna' do index.html",
    wszystkie(
        html_tekst(lewy1, "h2", "Nasza oferta"),
        html_element(lewy1, "ol", dokladnie=1),
        html_element(lewy1, "ol > li", dokladnie=3),
        html_tekst(lewy1, "ol > li", ["Oczyszczanie twarzy", "Masaż", "Makijaż"]),
        html_element(lewy1, "ol > li:first-child ul > li", dokladnie=2),
        html_tekst(lewy1, "ol > li:first-child ul > li", ["Peeling", "Maska"]),
        html_link(lewy1, href="twarz.html", tekst="Oczyszczanie twarzy"),
        html_link(lewy1, href="index.html", tekst="Strona główna"),
    ),
)
kryterium("A.14", "Pierwszy blok prawy: h1 'Usługi kosmetyczne'", html_tekst(prawy1, "h1", "Usługi kosmetyczne"))
kryterium("A.15", "Drugi blok lewy: obraz obraz1.jpg z alt='Personel'", html_atrybut(lewy2, "img[src='obraz1.jpg']", "alt", "Personel"))
kryterium("A.16", "Stopka: paragraf 'Autor: ' i numer zdającego", html_podpis(stopka, "p", "Autor:"))
kryterium(
    "A.17",
    "index.html - drugi blok prawy: paragraf 'Witaj! Miło nam, że odwiedziłeś nasz salon. Zapoznaj się z ofertą lub skontaktuj się z nami.', obraz2.jpg z alt='Zrelaksuj się', h3 'Telefon: 111 222 333'",
    wszystkie(
        html_tekst(prawy2, "p", "Witaj! Miło nam, że odwiedziłeś nasz salon. Zapoznaj się z ofertą lub skontaktuj się z nami."),
        html_atrybut(prawy2, "img[src='obraz2.jpg']", "alt", "Zrelaksuj się"),
        html_tekst(prawy2, "h3", "Telefon: 111 222 333"),
    ),
)
kryterium(
    "A.18",
    "twarz.html - drugi blok prawy: h3 'Kalkulator ceny wizyty'; cztery pola checkbox (Peeling, Maska, Masaż twarzy, Makijaż); przycisk 'Oblicz cenę'",
    wszystkie(
        html_tekst(prawy2_t, "h3", "Kalkulator ceny wizyty"),
        html_element(prawy2_t, "input[type=checkbox]", dokladnie=4),
        html_tekst(prawy2_t, None, ["Peeling", "Maska", "Masaż twarzy", "Makijaż"]),
        html_element(prawy2_t, PRZYCISK, dokladnie=1),
        ktorykolwiek(html_tekst(prawy2_t, "button", "Oblicz cenę"), html_atrybut(prawy2_t, "input[type=button], input[type=submit]", "value", "Oblicz cenę", tolerancyjnie=True)),
    ),
)
recznie("A.19", "Układ bloków w przeglądarce zgodny z Obrazem 2 w arkuszu")

# Styl CSS
kryterium("A.20", "Domyślnie dla wszystkich selektorów (*): font-family Cambria", css("styl7.css", "*", "font-family", "Cambria"))
kryterium(
    "A.21",
    "Bloki lewe: tło #E1BEE7, szerokość 25%; wysokość: pierwszy 400px, drugi 330px",
    wszystkie(
        css_dla("styl7.css", lewy1, "background-color", "#E1BEE7"), css_dla("styl7.css", lewy2, "background-color", "#E1BEE7"),
        css_dla("styl7.css", lewy1, "width", "25%", akceptuj_flex_grid=True), css_dla("styl7.css", lewy2, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl7.css", lewy1, "height", "400px"), css_dla("styl7.css", lewy2, "height", "330px"),
    ),
)
kryterium(
    "A.22",
    "Bloki prawe: szerokość 75%, font-size 170%, text-align center; pierwszy: tło #9C64A6, kolor biały, wysokość 150px, letter-spacing 5px; drugi: kolor Indigo, wysokość 580px",
    wszystkie(
        *(css_dla("styl7.css", b, w, v, **kw) for b in (prawy1, prawy2) for w, v, kw in (("width", "75%", {"akceptuj_flex_grid": True}), ("font-size", "170%", {}), ("text-align", "center", {}))),
        css_dla("styl7.css", prawy1, "background-color", "#9C64A6"), css_dla("styl7.css", prawy1, "color", "white"), css_dla("styl7.css", prawy1, "height", "150px"), css_dla("styl7.css", prawy1, "letter-spacing", "5px"),
        css_dla("styl7.css", prawy2, "color", "Indigo"), css_dla("styl7.css", prawy2, "height", "580px"),
    ),
)
kryterium("A.23", "Stopka: tło #9C64A6, biały kolor czcionki, padding 10px", wszystkie(css_dla("styl7.css", stopka, "background-color", "#9C64A6"), css_dla("styl7.css", stopka, "color", "white"), css_dla("styl7.css", stopka, "padding", "10px")))
kryterium("A.24", "Selektor h2: text-align center", css("styl7.css", "h2", "text-align", "center"))
kryterium("A.25", "Selektor ul: punktor - okrąg (circle)", ktorykolwiek(css("styl7.css", "ul", "list-style-type", "circle"), css("styl7.css", "ul", "list-style", "circle")))
kryterium("A.26", "Selektor img: padding 4px, margin 15px", wszystkie(css("styl7.css", "img", "padding", "4px"), css("styl7.css", "img", "margin", "15px")))
kryterium("A.27", "Obraz po najechaniu: padding 3px, obramowanie 1px dashed Indigo", wszystkie(css("styl7.css", "img:hover", "padding", "3px"), css("styl7.css", "img:hover", "border", "1px dashed Indigo")))
kryterium("A.28", "Odsyłacz do Strony głównej: padding 25px", css_dla("styl7.css", b_link_glowna, "padding", "25px"))

# Skrypt
kryterium("A.29", "Skrypt po stronie przeglądarki uruchamiany przyciskiem na stronie twarz.html", wszystkie(js_istnieje(T), html_skrypt(T), js_funkcja(T), html_zdarzenie(T, selektor=PRZYCISK, zdarzenie="onclick", istnieje_funkcja=True)))
kryterium("A.30", "Skrypt oblicza łączną cenę zabiegów wybranych polami checkbox wg cennika (Peeling 45, Maska 30, Masaż 20, Makijaż 50)", _sumy_ok())
kryterium("A.31", "Wynik w akapicie pod przyciskiem: 'Cena zabiegów: <suma>'", _wyniki_w_akapicie())
kryterium("A.32", "Znaczące nazewnictwo zmiennych i funkcji (nazwy typu a, x są błędem)", wszystkie(js_funkcja(T), _nazwy_znaczace()))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
