import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-01-08", baza="fryzjer", bez_komentarzy=True)

G, F = "index.html", "fryzura.html"
PRZYCISK = "button, input[type=button], input[type=submit]"


def _uklad(plik):
    """Bloki w kolejności w dokumencie: lewy1, prawy1, lewy2, prawy2, lewy3, stopka (dzieci body)."""
    s = blok(plik, selektor="body").strona
    dzieci = [c for c in s.soup.body.find_all(recursive=False) if c.name not in ("script",)]
    el = lambda i: ElementRef(s, dzieci[i] if i < len(dzieci) else None, f"blok {i + 1} układu")
    return s, [el(i) for i in range(6)], len(dzieci)


s_g, (lewy1, prawy1, lewy2, prawy2, lewy3, stopka), n_g = _uklad(G)
s_f, (lewy1_f, prawy1_f, lewy2_f, prawy2_f, lewy3_f, stopka_f), n_f = _uklad(F)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy fryzjer udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: imie, nazwisko, stanowisko pracowników fryzjer / stylista (Aleksandra Wilk stylista, Katarzyna Nowak fryzjer)",
    wszystkie(
        zapytanie(1, wierszy=2, kolumn=3, wszystkie_wiersze=[("Aleksandra", "Wilk", "stylista"), ("Katarzyna", "Nowak", "fryzjer")], kolejnosc=False),
        zapytanie_jak_wzor(
            1,
            "SELECT imie, nazwisko, stanowisko FROM kadra WHERE stanowisko IN ('fryzjer', 'stylista')",
            przed="INSERT INTO kadra (id, imie, nazwisko, stanowisko) VALUES (6, 'Ewa', 'Lis', 'stylista'), (7, 'Jan', 'Kos', 'recepcjonista'); UPDATE kadra SET stanowisko = 'fryzjer' WHERE id = 1",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: liczba usług fryzjerskich i najwyższa cena (3 i 50)",
    wszystkie(
        zapytanie(2, wierszy=1, kolumn=2, pierwszy_wiersz=(3, 50)),
        zapytanie_jak_wzor(
            2,
            "SELECT COUNT(*), MAX(cena) FROM uslugi WHERE rodzaj = 2",
            przed="INSERT INTO uslugi (id, kadra_id, rodzaj, nazwa, cena) VALUES (11, 3, 2, 'Koloryzacja', 120), (12, 4, 3, 'Konsultacja', 300)",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa usługi i imię osoby dla rodzaju fryzjerskie albo inne (5 rekordów)",
    wszystkie(
        zapytanie(
            3,
            wierszy=5,
            kolumn=2,
            wszystkie_wiersze=[("Ustalenie diety", "Anna"), ("Farbowanie", "Katarzyna"), ("Strzyzenie", "Katarzyna"), ("Czesanie", "Katarzyna"), ("Masaz twarzy", "Piotr")],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            3,
            "SELECT nazwa, imie FROM uslugi JOIN kadra ON kadra.id = kadra_id WHERE rodzaj IN (2, 3)",
            przed="INSERT INTO uslugi (id, kadra_id, rodzaj, nazwa, cena) VALUES (11, 2, 2, 'Koloryzacja', 120); UPDATE kadra SET imie = 'Zofia' WHERE id = 4",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: nowa kolumna opinia typu napisowego w tabeli uslugi",
    wszystkie(
        zapytanie(4, sql_zawiera=r"ALTER\s+TABLE\s+`?uslugi`?"),
        sql_sprawdz("SELECT DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'uslugi' AND COLUMN_NAME = 'opinia'", warunek_wierszy=lambda w: (len(w) == 1 and w[0][0].lower() in ("varchar", "char", "text", "tinytext", "mediumtext", "longtext"), f"kolumna opinia: {w}")),
    ),
)


def _oblicz(*pola):
    """Strona fryzura.html po zaznaczaniu kolejnych pól radio (numery od 0) i wciskaniu przycisku."""
    return uruchom_js(F, [krok for nr in pola for krok in (("zaznacz", ("input[type=radio]", nr)), ("klik", PRZYCISK))])


# (strona po obliczeniu, cena promocyjna); kolejność pól: Krótkie, Średnie, Półdługie, Długie
OBLICZONE = [(_oblicz(0), 15), (_oblicz(1), 20), (_oblicz(2), 30), (_oblicz(0, 3), 40)]


def _ceny_ok(w_akapicie=False):
    """Czy skrypt wyświetla właściwe ceny promocyjne (w_akapicie=True: według wzoru w akapicie pod przyciskiem)?"""
    for s, cena in OBLICZONE:
        if s.blad:
            return False, s.blad
        # tylko drugi blok lewy, bo te same liczby są w tabeli z cenami
        b = _uklad(s)[1][2]
        wzor = re.compile(rf"{'cena promocyjna:? *' if w_akapicie else ''}(?<![\d.,]){cena}(?![.,]?\d)", re.I)
        if w_akapicie:
            if not wszystkie(html_tekst(b, "p", wzor), html_tekst_po(b, PRZYCISK, wzor))[0]:
                return False, f"w akapicie pod przyciskiem brak tekstu 'cena promocyjna: {cena}'"
        elif not ktorykolwiek(html_tekst(b, None, wzor), js_komunikat(s, wzor))[0]:
            return False, f"skrypt nie wyświetla właściwej ceny promocyjnej {cena}"
    return True, ""


def _nazwy_znaczace():
    """Odrzuca nazwy zmiennych i funkcji typu a, x, x1 (dozwolone: licznik pętli i zdarzenie)."""
    kod, blad = sprawdzarka._wczytaj_js(F)
    if blad:
        return False, blad
    kod = sprawdzarka._usun_napisy_js(kod)
    nazwy = re.findall(r"\b(?:let|var|const|function)\s+([A-Za-z_$][\w$]*)|(?<![\w.$])([A-Za-z_$][\w$]*)\s*=(?![=>])", kod)
    zle = sorted({n for para in nazwy for n in para if re.fullmatch(r"[A-Za-z_$]\d*", n)} - set("ijke"))
    return not zle, f"nic nieznaczące nazwy: {', '.join(zle)}"


# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "Przynajmniej jedna grafika przeskalowana z zachowaniem proporcji: obraz1.jpg 250x313 px lub obraz2.jpg 650x283 px (±5 px)",
    ktorykolwiek(obraz("obraz1.jpg", 250, 313, tolerancja=5), obraz("obraz2.jpg", 650, 283, tolerancja=5)),
)
kryterium("R.2.2", "index.html i fryzura.html: HTML5, lang='pl', kodowanie znaków", ktorykolwiek(wszystkie(pliki_istnieja(G, F), html5(G)), wszystkie(pliki_istnieja(G, F), html5(F))))
kryterium("R.2.3", "Tytuł strony 'Fryzjerstwo'", ktorykolwiek(html_tytul(G, "Fryzjerstwo"), html_tytul(F, "Fryzjerstwo")))
kryterium(
    "R.2.4",
    "Układ: trzy bloki lewe, dwa prawe i stopka (znaczniki sekcji)",
    ktorykolwiek((n_g == 6, f"index.html: {n_g} bloków (oczekiwano 6)"), (n_f == 6, f"fryzura.html: {n_f} bloków (oczekiwano 6)")),
)
kryterium(
    "R.2.5",
    "h1 'SALON FRYZJERSKI' w pierwszym lewym; h4 'Ceny strzyżenia' w pierwszym prawym; h4 'Kontakt: 444 555 666' w trzecim lewym; przynajmniej jeden paragraf",
    wszystkie(html_tekst(lewy1, "h1", "SALON FRYZJERSKI"), html_tekst(prawy1, "h4", "Ceny strzyżenia"), html_tekst(lewy3, "h4", "Kontakt: 444 555 666"), html_element(G, "p")),
)
kryterium("R.2.6", "Tabela o 5 wierszach i 2 kolumnach (table, tr, td)", ktorykolwiek(html_tabela(G, wierszy=5, kolumn=2, wymagaj_td=True), html_tabela(F, wierszy=5, kolumn=2, wymagaj_td=True)))
kryterium(
    "R.2.7",
    "Pierwszy wiersz tabeli zawiera komórki nagłówkowe (th)",
    (s_g.soup.select_one("table tr") is not None and len(s_g.soup.select_one("table tr").find_all("th")) == 2, "pierwszy wiersz tabeli nie zawiera 2 komórek <th>"),
)
kryterium(
    "R.2.8",
    "obraz1.jpg z alt='Fryzjerka' w drugim bloku prawym lub obraz2.jpg z alt='Strzyżenie' w drugim bloku lewym",
    ktorykolwiek(html_atrybut(prawy2, "img[src='obraz1.jpg']", "alt", "Fryzjerka"), html_atrybut(lewy2, "img[src='obraz2.jpg']", "alt", "Strzyżenie")),
)
kryterium(
    "R.2.9",
    "fryzura.html: cztery kontrolki radio z opisami Krótkie, Średnie, Półdługie, Długie oraz przycisk 'Odkryj promocję'",
    wszystkie(
        html_element(F, "input[type=radio]", dokladnie=4),
        html_tekst(lewy2_f, None, re.compile(r"Kr[óo]tkie.*[ŚS]rednie.*P[óo][łl]d[łl]ugie.*\bD[łl]ugie", re.I)),
        html_element(F, PRZYCISK, dokladnie=1),
        ktorykolwiek(html_tekst(F, "button", "Odkryj promocję"), html_atrybut(F, "input[type=button], input[type=submit]", "value", "Odkryj promocję", tolerancyjnie=True)),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium("R.3.2", "Odnośnik 'Ceny strzyżenia' otwiera fryzura.html", html_link(G, href="fryzura.html", tekst="Ceny strzyżenia"))
kryterium("R.3.3", "Odnośnik 'SALON FRYZJERSKI' otwiera index.html", html_link(G, href="index.html", tekst="SALON FRYZJERSKI"))
kryterium("R.3.4", "Wybranie przycisku uruchamia funkcję skryptu", html_zdarzenie(F, selektor=PRZYCISK, zdarzenie="onclick", istnieje_funkcja=True))
_radio = s_f.soup.select("input[type=radio]")
kryterium(
    "R.3.5",
    "W jednym momencie można wybrać tylko jeden przycisk radio (wspólny atrybut name)",
    (len({r.get("name") for r in _radio}) == 1 and bool(_radio[0].get("name")), "pola radio nie mają wspólnego atrybutu name"),
)
kryterium("R.3.6", "Działające połączenie z styl8.css, formatowanie jedynie z tego arkusza", ktorykolwiek(html_arkusz_css(G, "styl8.css", tylko_zewnetrzny=True, sprawdz_selektory=True), html_arkusz_css(F, "styl8.css", tylko_zewnetrzny=True, sprawdz_selektory=True)))

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Garamond, text-align center", wszystkie(css("styl8.css", "*", "font-family", "Garamond"), css("styl8.css", "*", "text-align", "center")))
kryterium(
    "R.4.2",
    "Tło: pierwszy blok lewy i stopka #795548; oba bloki prawe #BCAAA4",
    wszystkie(css_dla("styl8.css", lewy1, "background-color", "#795548"), css_dla("styl8.css", stopka, "background-color", "#795548"), css_dla("styl8.css", prawy1, "background-color", "#BCAAA4"), css_dla("styl8.css", prawy2, "background-color", "#BCAAA4")),
)
kryterium(
    "R.4.3",
    "Biały kolor czcionki: stopka i selektor a; #795548: oba bloki prawe",
    wszystkie(css_dla("styl8.css", stopka, "color", "white"), css("styl8.css", "a", "color", "white"), css_dla("styl8.css", prawy1, "color", "#795548"), css_dla("styl8.css", prawy2, "color", "#795548")),
)
kryterium(
    "R.4.4",
    "Szerokość: trzy bloki lewe 72%, dwa prawe 28%; selektor table 80%",
    wszystkie(*(css_dla("styl8.css", b, "width", "72%", akceptuj_flex_grid=True) for b in (lewy1, lewy2, lewy3)), *(css_dla("styl8.css", b, "width", "28%", akceptuj_flex_grid=True) for b in (prawy1, prawy2)), css("styl8.css", "table", "width", "80%")),
)
kryterium("R.4.5", "Wysokość 400px: drugi blok lewy i oba bloki prawe", wszystkie(css_dla("styl8.css", lewy2, "height", "400px"), css_dla("styl8.css", prawy1, "height", "400px"), css_dla("styl8.css", prawy2, "height", "400px")))
kryterium(
    "R.4.6",
    "Padding 20px: stopka i selektor img; margin 7px: pola radio; tabela: margin auto",
    wszystkie(
        css_dla("styl8.css", stopka, "padding", "20px"),
        css("styl8.css", "img", "padding", "20px"),
        css_dla("styl8.css", F, "margin", "7px", selektor_html="input[type=radio]", wszystkie=True),
        (len({r["id"] for r in _radio if r.get("id")}) == len([r for r in _radio if r.get("id")]), "pola radio mają to samo id"),
        css("styl8.css", "table", "margin", ["auto", "0 auto"]),
    ),
)
kryterium("R.4.7", "Tabela: obramowanie 1px solid #795548", css("styl8.css", "table", "border", "1px solid #795548"))
kryterium("R.4.8", "Font-size: pierwszy blok lewy 170%; selektor h4 200%", wszystkie(css_dla("styl8.css", lewy1, "font-size", "170%"), css("styl8.css", "h4", "font-size", "200%")))
kryterium("R.4.9", "Obraz: border-radius 40px", css("styl8.css", "img", "border-radius", "40px"))
kryterium("R.4.10", "Wiersz tabeli po najechaniu: tło Sienna, kolor czcionki biały", wszystkie(css("styl8.css", "tr:hover", "background-color", "Sienna"), css("styl8.css", "tr:hover", "color", "white")))

# R.5 Skrypt JavaScript
kryterium("R.5.1", "Skrypt JavaScript istnieje, jest podpięty i zawiera instrukcje", wszystkie(js_istnieje(F), html_skrypt(F)))
kryterium("R.5.2", "Skrypt wykorzystuje przynajmniej jedną metodę DOM", js_zawiera(F, r"document\.(getElementById|querySelector|querySelectorAll|getElementsBy\w+)\(", regex=True))
kryterium("R.5.3", "Skrypt stosuje własność checked do sprawdzenia stanu pola radio", js_zawiera(F, r"\.checked\b", regex=True))
kryterium(
    "R.5.4",
    "Cena promocyjna wg zaznaczonego pola: krótkie 15, średnie 20, półdługie 30, długie 40 (cena z tabeli minus 10 zł: 25, 30, 40, 50)",
    # niedziałający skrypt zasady każą sprawdzić w kodzie
    _ceny_ok() if not any(s.bledy_js for s, _ in OBLICZONE) else ktorykolwiek(
        wszystkie(*(js_zawiera(F, rf"\b{c}\b", regex=True) for c in (15, 20, 30, 40))),
        wszystkie(*(js_zawiera(F, rf"\b{c}\b", regex=True) for c in (25, 30, 40, 50)), js_zawiera(F, r"-=\s*10|-\s*10", regex=True)),
    ),
)
kryterium("R.5.5", "Wynik w akapicie pod przyciskiem: 'cena promocyjna: <wartość>'", _ceny_ok(w_akapicie=True))
kryterium("R.5.6", "Znaczące nazewnictwo zmiennych i funkcji (nazwy typu a, x są błędem)", wszystkie(js_funkcja(F), _nazwy_znaczace()))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
