import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-01-05", baza="salon", uzytkownicy=["kosmetyczka"], bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy salon udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa i cena usług o cenie >= 50 (Farbowanie 50; Ustalenie diety 70; Paznokcie 90)",
    wszystkie(
        zapytanie(1, wierszy=3, kolumn=2, wszystkie_wiersze=[("Farbowanie", 50), ("Ustalenie diety", 70), ("Paznokcie", 90)], kolejnosc=False),
        zapytanie_jak_wzor(1, "SELECT nazwa, cena FROM uslugi WHERE cena >= 50", przed="UPDATE uslugi SET cena = 49.5 WHERE id = 1; UPDATE uslugi SET cena = 60 WHERE id = 3"),
    ),
)
kryterium(
    "R.1.4",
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
kryterium(
    "R.1.5",
    "Zapytanie 3: użytkownik kosmetyczka na localhost z hasłem Kosmet34",
    wszystkie(zapytanie(3, sql_zawiera=[r"Kosmet34", r"localhost"]), sql_haslo("kosmetyczka", "Kosmet34", host="localhost")),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: prawa SELECT i UPDATE do tabeli uslugi bazy salon dla użytkownika kosmetyczka",
    wszystkie(zapytanie(4, sql_zawiera=r"GRANT"), sql_uprawnienia("kosmetyczka", ["SELECT", "UPDATE"], tabela="uslugi", baza="salon")),
)

# Strony i bloki (zbudowane wg układu: 2 bloki lewe, 2 prawe, stopka)
G, T = "index.html", "twarz.html"


def _bloki(plik):
    s = blok(plik, selektor="body").strona
    dzieci = [c for c in s.soup.body.find_all(recursive=False) if c.name not in ("script",)]
    lewe = [c for c in dzieci[0].find_all(recursive=False)] if dzieci else []
    el = lambda t: ElementRef(s, t, "blok układu")
    return s, [el(t) for t in lewe[:2]], el(dzieci[1]) if len(dzieci) > 1 else el(None), el(dzieci[2]) if len(dzieci) > 2 else el(None), el(dzieci[3]) if len(dzieci) > 3 else el(None), el(dzieci[0]) if dzieci else el(None), len(dzieci), len(lewe)


s_g, (lewy1, lewy2), prawy1, prawy2, stopka, lewy_kont, n_dzieci, n_lewych = _bloki(G)
s_t, (lewy1_t, lewy2_t), prawy1_t, prawy2_t, stopka_t, lewy_kont_t, _, _ = _bloki(T)
_link_glowna = next((a for a in s_g.soup.select("a") if (a.get("href") or "") == "index.html"), None)
b_link_glowna = ElementRef(s_g, _link_glowna, "odnośnik do strony głównej")


def _wl(wl, b, rodzic_b, wartosc, **kw):
    """Cecha ustawiona dla bloku lub dla jego bloku nadrzędnego (kontenera)."""
    return ktorykolwiek(css_dla("styl7.css", b, wl, wartosc, **kw), css_dla("styl7.css", rodzic_b, wl, wartosc, **kw))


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
    if any(s.bledy_js for s, _ in OBLICZONE):
        # niedziałający skrypt zasady każą sprawdzić w kodzie
        return wszystkie(js_zawiera(T, r"\.checked\b", regex=True), *(js_zawiera(T, rf"\+=?\s*{c}\b", regex=True) for c in (45, 30, 20, 50)))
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


# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "Przynajmniej jedna grafika przeskalowana z zachowaniem proporcji: obraz1.jpg 240x300 px lub obraz2.jpg 700x296 px (±5 px)",
    ktorykolwiek(obraz("obraz1.jpg", 240, 300, tolerancja=5), obraz("obraz2.jpg", 700, 296, tolerancja=5)),
)
kryterium("R.2.2", "index.html i twarz.html: HTML5, lang='pl', kodowanie znaków", ktorykolwiek(wszystkie(pliki_istnieja(G, T), html5(G)), wszystkie(pliki_istnieja(G, T), html5(T))))
kryterium("R.2.3", "Tytuł strony 'Salon kosmetyczny'", ktorykolwiek(html_tytul(G, "Salon kosmetyczny"), html_tytul(T, "Salon kosmetyczny")))
kryterium(
    "R.2.4",
    "Układ: dwa bloki lewe, dwa prawe i stopka (znaczniki sekcji)",
    (n_dzieci == 4 and n_lewych == 2 and all(b.tag is not None for b in (lewy1, lewy2, prawy1, prawy2, stopka)), f"oczekiwano czterech bloków głównych (lewy z 2 blokami, 2 prawe, stopka); znaleziono {n_dzieci}, w lewym {n_lewych}"),
)
kryterium(
    "R.2.5",
    "h2 'Nasza oferta' w pierwszym lewym; h1 'Usługi kosmetyczne' w pierwszym prawym; h3 'Telefon: 111 222 333' lub 'Kalkulator ceny wizyty' w drugim prawym oraz paragraf",
    wszystkie(
        html_tekst(lewy1, "h2", "Nasza oferta"),
        html_tekst(prawy1, "h1", "Usługi kosmetyczne"),
        ktorykolwiek(html_tekst(prawy2, "h3", "Telefon: 111 222 333"), html_tekst(prawy2_t, "h3", "Kalkulator ceny wizyty")),
        ktorykolwiek(html_element(prawy2, "p"), html_element(prawy2_t, "p")),
    ),
)
kryterium(
    "R.2.6",
    "Jedna trójelementowa lista numerowana; pierwszy element zagnieżdża dwuelementową listę punktowaną (ol, ul, li)",
    wszystkie(
        html_element(lewy1, "ol", dokladnie=1),
        html_element(lewy1, "ol > li", dokladnie=3),
        html_element(lewy1, "ol > li:first-child > ul"),
        html_element(lewy1, "ol > li:first-child > ul > li", dokladnie=2),
    ),
)
kryterium(
    "R.2.7",
    "Grafika obraz1.jpg z alt='Personel' w drugim bloku lewym lub obraz2.jpg z alt='Zrelaksuj się' w drugim bloku prawym",
    ktorykolwiek(html_atrybut(lewy2, "img[src='obraz1.jpg']", "alt", "Personel"), html_atrybut(prawy2, "img[src='obraz2.jpg']", "alt", "Zrelaksuj się")),
)
kryterium(
    "R.2.8",
    "twarz.html: cztery pola checkbox z opisami Peeling, Maska, Masaż twarzy, Makijaż i przycisk 'Oblicz cenę'",
    wszystkie(
        html_element(T, "input[type=checkbox]", dokladnie=4),
        html_tekst(prawy2_t, None, ["Peeling", "Maska", "Masaż twarzy", "Makijaż"]),
        html_element(prawy2_t, PRZYCISK, dokladnie=1),
        ktorykolwiek(html_tekst(prawy2_t, "button", "Oblicz cenę"), html_atrybut(prawy2_t, "input[type=button], input[type=submit]", "value", "Oblicz cenę", tolerancyjnie=True)),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium("R.3.2", "Odnośnik 'Oczyszczanie twarzy' otwiera twarz.html", html_link(G, href="twarz.html", tekst="Oczyszczanie twarzy"))
kryterium("R.3.3", "Odnośnik 'Strona główna' otwiera index.html", html_link(G, href="index.html", tekst="Strona główna"))
kryterium("R.3.4", "Wybranie przycisku uruchamia funkcję skryptu", html_zdarzenie(T, selektor=PRZYCISK, zdarzenie="onclick", istnieje_funkcja=True))
kryterium("R.3.5", "Działające połączenie z styl7.css, formatowanie jedynie z tego arkusza", ktorykolwiek(html_arkusz_css(G, "styl7.css", tylko_zewnetrzny=True, sprawdz_selektory=True), html_arkusz_css(T, "styl7.css", tylko_zewnetrzny=True, sprawdz_selektory=True)))

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Cambria", css("styl7.css", "*", "font-family", "Cambria"))
kryterium(
    "R.4.2",
    "Tło: oba bloki lewe #E1BEE7; pierwszy prawy i stopka #9C64A6",
    wszystkie(_wl("background-color", lewy1, lewy_kont, "#E1BEE7"), _wl("background-color", lewy2, lewy_kont, "#E1BEE7"), css_dla("styl7.css", prawy1, "background-color", "#9C64A6"), css_dla("styl7.css", stopka, "background-color", "#9C64A6")),
)
kryterium(
    "R.4.3",
    "Biały kolor czcionki: pierwszy prawy i stopka; Indigo: drugi prawy",
    wszystkie(css_dla("styl7.css", prawy1, "color", "white"), css_dla("styl7.css", stopka, "color", "white"), css_dla("styl7.css", prawy2, "color", "Indigo")),
)
kryterium(
    "R.4.4",
    "Szerokość: bloki lewe 25%, bloki prawe 75%",
    wszystkie(
        _wl("width", lewy1, lewy_kont, "25%", akceptuj_flex_grid=True),
        _wl("width", lewy2, lewy_kont, "25%", akceptuj_flex_grid=True),
        css_dla("styl7.css", prawy1, "width", "75%", akceptuj_flex_grid=True),
        css_dla("styl7.css", prawy2, "width", "75%", akceptuj_flex_grid=True),
    ),
)
kryterium(
    "R.4.5",
    "Wysokość: pierwszy lewy 400px, drugi lewy 330px, pierwszy prawy 150px, drugi prawy 580px",
    wszystkie(css_dla("styl7.css", lewy1, "height", "400px"), css_dla("styl7.css", lewy2, "height", "330px"), css_dla("styl7.css", prawy1, "height", "150px"), css_dla("styl7.css", prawy2, "height", "580px")),
)
kryterium(
    "R.4.6",
    "Padding: stopka 10px, img 4px, odsyłacz do strony głównej 25px; margin img 15px",
    wszystkie(css_dla("styl7.css", stopka, "padding", "10px"), css("styl7.css", "img", "padding", "4px"), css_dla("styl7.css", b_link_glowna, "padding", "25px"), css("styl7.css", "img", "margin", "15px")),
)
kryterium(
    "R.4.7",
    "text-align center: oba bloki prawe i selektor h2",
    wszystkie(css_dla("styl7.css", prawy1, "text-align", "center"), css_dla("styl7.css", prawy2, "text-align", "center"), css("styl7.css", "h2", "text-align", "center")),
)
kryterium(
    "R.4.8",
    "Oba bloki prawe: font-size 170%; pierwszy prawy: letter-spacing 5px",
    wszystkie(css_dla("styl7.css", prawy1, "font-size", "170%"), css_dla("styl7.css", prawy2, "font-size", "170%"), css_dla("styl7.css", prawy1, "letter-spacing", "5px")),
)
kryterium("R.4.9", "Selektor ul: list-style-type circle", ktorykolwiek(css("styl7.css", "ul", "list-style-type", "circle"), css("styl7.css", "ul", "list-style", "circle")))
kryterium(
    "R.4.10",
    "Obraz po najechaniu: padding 3px, obramowanie 1px dashed Indigo",
    wszystkie(css("styl7.css", "img:hover", "padding", "3px"), css("styl7.css", "img:hover", "border", "1px dashed Indigo")),
)

# R.5 Skrypt JavaScript
kryterium("R.5.1", "Skrypt JavaScript istnieje, jest podpięty i zawiera instrukcje", wszystkie(js_istnieje(T), html_skrypt(T)))
kryterium("R.5.2", "Skrypt wykorzystuje przynajmniej jedną metodę DOM", js_zawiera(T, r"document\.(getElementById|querySelector|querySelectorAll|getElementsBy\w+)\(", regex=True))
kryterium("R.5.3", "Skrypt stosuje własność checked dla pola checkbox", js_zawiera(T, r"\.checked\b", regex=True))
kryterium(
    "R.5.4",
    "Skrypt liczy sumę zaznaczonych pól wg cen z arkusza (Peeling 45, Maska 30, Masaż twarzy 20, Makijaż 50)",
    _sumy_ok(),
)
kryterium("R.5.5", "Wynik w akapicie pod przyciskiem: 'Cena zabiegów: <suma>'", _wyniki_w_akapicie())
kryterium("R.5.6", "Znaczące nazewnictwo zmiennych i funkcji (nazwy typu a, x są błędem)", wszystkie(js_funkcja(T), _nazwy_znaczace()))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
