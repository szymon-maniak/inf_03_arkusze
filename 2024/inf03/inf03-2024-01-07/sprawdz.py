import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-01-07", baza="salon", uzytkownicy=["kosmetyczka"])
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

# Operacje na bazie danych
recznie("A.1", "Import tabel do bazy salon udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("A.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL (zrzuty kw1-kw4.jpg - sprawdzić ręcznie)", kwerendy_istnieja(1))
kryterium("A.3", "Zapytanie 1: nazwa i cena usług o cenie >= 50 (Farbowanie 50; Ustalenie diety 70; Paznokcie 90)", zapytanie(1, wierszy=3, kolumn=2, wszystkie_wiersze=[("Farbowanie", 50), ("Ustalenie diety", 70), ("Paznokcie", 90)], kolejnosc=False))
kryterium("A.4", "Zapytanie 2: średnia cena i liczba usług kosmetycznych (36 i 5)", zapytanie(2, wierszy=1, kolumn=2, pierwszy_wiersz=(36, 5)))
kryterium("A.5", "Zapytanie 3: użytkownik kosmetyczka na localhost z hasłem Kosmet34", wszystkie(zapytanie(3, sql_zawiera=[r"Kosmet34", r"localhost"]), sql_uzytkownik("kosmetyczka", host="localhost")))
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
kryterium("A.16", "Stopka: paragraf 'Autor: ' i numer zdającego", wszystkie(html_tekst(stopka, "p", "Autor:"), html_element(stopka, "p")))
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
        html_tekst(prawy2_t, "button", "Oblicz cenę") if prawy2_t.tag is not None and prawy2_t.tag.select("button") else html_przycisk_submit(prawy2_t, selektor_rodzica=None, tekst="Oblicz cenę"),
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
kryterium("A.29", "Skrypt po stronie przeglądarki uruchamiany przyciskiem na stronie twarz.html", wszystkie(js_istnieje("skrypt.js"), html_skrypt(T, "skrypt.js"), js_funkcja("skrypt.js"), html_zdarzenie(T, selektor="button, input[type=button]", zdarzenie="onclick", plik_js="skrypt.js")))
kryterium("A.30", "Skrypt oblicza łączną cenę zabiegów wybranych polami checkbox wg cennika (Peeling 45, Maska 30, Masaż 20, Makijaż 50)", wszystkie(js_zawiera("skrypt.js", r"\.checked\b", regex=True), *(js_zawiera("skrypt.js", rf"\b{c}\b", regex=True) for c in (45, 30, 20, 50))))
kryterium("A.31", "Wynik w akapicie pod przyciskiem: 'Cena zabiegów: <suma>'", wszystkie(js_zawiera("skrypt.js", r"Cena zabiegów:\s*['\"]?\s*\+", regex=True, bez_wielkosci=True), html_element(prawy2_t, "button + p, button ~ p")))
kryterium("A.32", "Znaczące nazewnictwo zmiennych i funkcji", js_funkcja("skrypt.js"))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
