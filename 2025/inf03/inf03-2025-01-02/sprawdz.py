import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2025-01-02", baza="przewozy", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy przewozy udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: imiona i nazwiska osób o imieniu na literę A (2 wiersze: Anna A., Arkadiusz G.)",
    wszystkie(
        zapytanie(1, wszystkie_wiersze=[("Anna", "A."), ("Arkadiusz", "G.")], kolejnosc=False),
        zapytanie_jak_wzor(1, "SELECT imie, nazwisko FROM osoby WHERE imie LIKE 'A%'"),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: zadanie i data dla zadań ze słowem 'mebli', rosnąco po dacie (2 rekordy: 2019-11-06, 2021-01-26)",
    wszystkie(
        zapytanie(
            2,
            wierszy=2,
            kolumn=2,
            warunek_wierszy=lambda w: ([str(r[1]) for r in w] == ["2019-11-06", "2021-01-26"], f"daty: {[str(r[1]) for r in w]}"),
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT zadanie, data FROM zadania WHERE zadanie LIKE '%mebli%' ORDER BY data",
            przed="UPDATE zadania SET data = '2018-01-01' WHERE id_zadania = 7",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwiska i liczba zadań (alias 'Liczba zadań'): A. 2, G. 2, K. 1, W. 2 (ew. z zerami C., L. - 6 rekordów)",
    wszystkie(
        zapytanie(3, kolumn=2, nazwy_kolumn={1: "Liczba zadań"}, sql_zawiera=r"GROUP\s+BY"),
        zapytanie_jak_wzor(
            3,
            [
                f"SELECT nazwisko, COUNT(id_zadania) FROM osoby {zlaczenie} JOIN zadania ON id_osoba = osoba_id GROUP BY nazwisko"
                for zlaczenie in ("INNER", "LEFT")
            ],
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: usunięcie kolumny telefon z tabeli osoby",
    wszystkie(
        zapytanie(4, sql_zawiera=r"ALTER\s+TABLE\s+`?osoby`?\s+DROP"),
        sql_sprawdz(
            "SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'osoby' AND COLUMN_NAME = 'telefon'",
            wartosc=0,
        ),
        zapytanie_jak_wzor(4, "ALTER TABLE osoby DROP COLUMN telefon"),
    ),
)

# Strony
G, O, K = "index.html", "oferta.html", "koszty.html"
b_header = blok(G, selektor="header")
b_nav = blok(G, selektor="nav")
b_main = blok(G, selektor="main")
b_footer = blok(G, selektor="footer")
b_main_o = blok(O, selektor="main")
b_main_k = blok(K, selektor="main")
TLO_NAGL = ["linear-gradient(#A0522D, #F5DEB3)", "linear-gradient(to bottom, #A0522D, #F5DEB3)", "linear-gradient(180deg, #A0522D, #F5DEB3)"]
TLO_STOPKA = ["linear-gradient(#F5DEB3, #A0522D)", "linear-gradient(to bottom, #F5DEB3, #A0522D)", "linear-gradient(180deg, #F5DEB3, #A0522D)"]

PRZYCISK = "main button, main input[type=button], main input[type=submit]"


def _oblicz(szerokosc, dlugosc, panel=0):
    """Wypełnia pola na stronie koszty.html (panel: 0 - laminowany, 1 - winylowy, 2 - deska), klika 'Oblicz' i zwraca stronę."""
    pola = [
        ("wpisz", ("main input[type=number], main input[type=text]", nr), wartosc)
        for nr, wartosc in enumerate((szerokosc, dlugosc))
    ]
    return uruchom_js(K, [*pola, ("klik", ("main input[type=radio]", panel)), ("klik", PRZYCISK)])


def _wzorzec(pole=None, koszt=None):
    """Tekst 'Pole powierzchni pomieszczenia: <pole>, koszt montażu <koszt>' z podanymi liczbami (None - dowolna)."""
    p, k = (r"\d" if n is None else rf"(?<![\d.,]){n}(?!\d|[.,]0*[1-9])" for n in (pole, koszt))
    return re.compile(rf"Pole powierzchni pomieszczenia\D*{p}.*koszt monta\D*{k}", re.I)


def _wyswietla(s, tekst):
    """Czy skrypt wyświetlił tekst dowolną metodą (na stronie lub w oknie alert)?"""
    return wszystkie(js_bez_bledow(s), ktorykolwiek(html_tekst(s, "body", tekst), js_komunikat(s, tekst)))


BLEDNE_DANE = "Wprowadź poprawne dane"
s_laminowany = _oblicz(5, 4, 0)  # pole 20, koszt 240
s_winylowy = _oblicz(3, 7, 1)  # pole 21, koszt 294
s_deska = _oblicz(2.5, 4, 2)  # pole 10, koszt 180
s_bez_szerokosci = _oblicz("", 4)
s_bez_dlugosci = _oblicz(5, "")

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Grafika montaz_paneli.png ma wymiary 400x50 px i przezroczyste tło", obraz("montaz_paneli.png", 400, 50, przezroczyste=True))
recznie("R.2.2", "Na grafice napis 'Montaż paneli podłogowych' czcionką bezszeryfową w odcieniu brązowego")
kryterium(
    "R.2.3",
    "Grafiki laminowane.png, winylowe.png, deska.png mają wymiary 500x70 px",
    wszystkie(obraz("laminowane.png", 500, 70), obraz("winylowe.png", 500, 70), obraz("deska.png", 500, 70)),
)
kryterium(
    "R.2.4",
    "index.html, oferta.html, koszty.html: HTML5, lang='pl', kodowanie, tytuł 'Montaż paneli podłogowych', head i body",
    wszystkie(
        pliki_istnieja(G, O, K),
        html5(G), html5(O), html5(K),
        ktorykolwiek(
            html_tytul(G, "Montaż paneli podłogowych"), html_tytul(O, "Montaż paneli podłogowych"), html_tytul(K, "Montaż paneli podłogowych")
        ),
    ),
)
kryterium(
    "R.2.5",
    "Semantyczny podział: header, nav (menu), main, footer",
    ktorykolwiek(
        html_semantyczne(G, ["header", "nav", "main", "footer"]),
        html_semantyczne(O, ["header", "nav", "main", "footer"]),
        html_semantyczne(K, ["header", "nav", "main", "footer"]),
    ),
)
kryterium(
    "R.2.6",
    "h1 w bloku głównym: 'Panele podłogowe' / 'Koszt montażu paneli podłogowych' / 'Kalkulator kosztów montażu'; h5 w stopce; 3 paragrafy na stronie głównej",
    wszystkie(
        ktorykolwiek(
            html_tekst(b_main, "h1", "Panele podłogowe"),
            html_tekst(b_main_o, "h1", "Koszt montażu paneli podłogowych"),
            html_tekst(b_main_k, "h1", "Kalkulator kosztów montażu"),
        ),
        html_podpis(b_footer, "h5", "Autor strony:"),
        html_element(b_main, "p", min_ile=3),
    ),
)
kryterium("R.2.7", "W bloku nagłówkowym obraz montaz_paneli.png z alt='firma usługowa'", html_atrybut(b_header, "img[src='montaz_paneli.png']", "alt", "firma usługowa"))
kryterium(
    "R.2.8",
    "W bloku głównym strony głównej 3 obrazy (laminowane.png, winylowe.png, deska.png) z tekstem alternatywnym",
    wszystkie(
        html_element(b_main, "img", dokladnie=3),
        html_znacznik(b_main, "img", {"src": "laminowane.png", "alt": None}),
        html_znacznik(b_main, "img", {"src": "winylowe.png", "alt": None}),
        html_znacznik(b_main, "img", {"src": "deska.png", "alt": None}),
    ),
)
kryterium(
    "R.2.9",
    "Oferta: tabela 4 kolumny x 5 wierszy z rowspan i colspan (układ zgodny z ilustracją 4)",
    wszystkie(
        html_tabela(b_main_o, wierszy=5, wymagaj_td=True),
        (
            b_main_o.tag is not None
            and [
                [(int(k.get("rowspan", 1)), int(k.get("colspan", 1))) for k in tr.find_all(["td", "th"])]
                for tr in b_main_o.tag.find_all("tr")
            ]
            == [[(2, 1), (1, 2), (2, 1)], [(1, 1)] * 2, *([(1, 1)] * 4 for _ in range(3))],
            "scalenia komórek inne niż na ilustracji 4 (rowspan=2, colspan=2, rowspan=2 w pierwszym wierszu)",
        ),
    ),
)
kryterium(
    "R.2.10",
    "Koszty: dwa pola edycyjne, trzy pola opcji i przycisk 'Oblicz'; przynajmniej z jednym polem powiązana etykieta",
    wszystkie(
        html_element(b_main_k, "input[type=number], input[type=text]", dokladnie=2),
        html_element(b_main_k, "input[type=radio]", dokladnie=3),
        html_tekst(b_main_k, "button", "Oblicz") if b_main_k.tag is not None and b_main_k.tag.select("button") else html_przycisk_submit(b_main_k, selektor_rodzica=None, tekst="Oblicz"),
        (
            b_main_k.tag is not None
            and any(
                (l.get("for") and b_main_k.tag.find(id=l["for"]) is not None) or l.find(["input", "select"])
                for l in b_main_k.tag.select("label")
            ),
            "żadna etykieta nie jest powiązana z polem",
        ),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Odnośniki: 'Strona Główna' -> index.html, 'Oferta' -> oferta.html, 'Kalkulator kosztów' -> koszty.html",
    wszystkie(
        html_link(G, href="index.html", tekst="Strona Główna"),
        html_link(G, href="oferta.html", tekst="Oferta"),
        html_link(G, href="koszty.html", tekst="Kalkulator kosztów"),
    ),
)
kryterium(
    "R.3.3",
    "Koszty: dla przycisku zdarzenie wciśnięcia uruchamia funkcję skryptu",
    html_zdarzenie(K, selektor="button, input[type=button], input[type=submit]", zdarzenie="onclick", plik_js="skrypt.js", istnieje_funkcja=True),
)
kryterium(
    "R.3.4",
    "Koszty: pola edycyjne typu number, pola opcji typu radio z tym samym name",
    wszystkie(
        html_element(b_main_k, "input[type=number]", dokladnie=2),
        (
            b_main_k.tag is not None
            and len({r.get("name") for r in b_main_k.tag.select("input[type=radio]")}) == 1
            and None not in {r.get("name") for r in b_main_k.tag.select("input[type=radio]")},
            "pola opcji nie mają wspólnego atrybutu name",
        ),
    ),
)
kryterium(
    "R.3.5",
    "Działające połączenie z style.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(G, "style.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Georgia", css("style.css", "*", "font-family", "Georgia"))
kryterium(
    "R.4.2",
    "Tło Wheat: menu i główny; selektor a: tło Sienna, kolor biały",
    wszystkie(
        css_dla("style.css", b_nav, "background-color", "Wheat"),
        css_dla("style.css", b_main, "background-color", "Wheat"),
        css("style.css", "a", "background-color", "Sienna"),
        css("style.css", "a", "color", "white"),
    ),
)
kryterium(
    "R.4.3",
    "Gradient liniowy pionowy: nagłówek #A0522D -> #F5DEB3, stopka #F5DEB3 -> #A0522D",
    wszystkie(
        ktorykolwiek(css_dla("style.css", b_header, "background-image", TLO_NAGL), css_dla("style.css", b_header, "background", TLO_NAGL)),
        ktorykolwiek(css_dla("style.css", b_footer, "background-image", TLO_STOPKA), css_dla("style.css", b_footer, "background", TLO_STOPKA)),
    ),
)
kryterium("R.4.4", "Selektor table: width 70%", css("style.css", "table", "width", "70%"))
kryterium(
    "R.4.5",
    "Odnośnik: font-weight bold, bez podkreślenia",
    wszystkie(css("style.css", "a", "font-weight", "bold"), css("style.css", "a", "text-decoration", ["none", "underline none"])),
)
kryterium(
    "R.4.6",
    "Padding: nagłówek i stopka 30px, menu 14px, główny 50px, a 10px, td 5px",
    wszystkie(
        css_dla("style.css", b_header, "padding", "30px"),
        css_dla("style.css", b_footer, "padding", "30px"),
        css_dla("style.css", b_nav, "padding", "14px"),
        css_dla("style.css", b_main, "padding", "50px"),
        css("style.css", "a", "padding", "10px"),
        css("style.css", "td", "padding", "5px"),
    ),
)
kryterium("R.4.7", "Margin: tabela auto, odnośnik 20px", wszystkie(css("style.css", "table", "margin", "auto"), css("style.css", "a", "margin", "20px")))
kryterium("R.4.8", "body: text-align center", css("style.css", "body", "text-align", "center"))
kryterium(
    "R.4.9",
    "Tabela i td: obramowanie 1px solid Sienna; table: border-collapse collapse",
    wszystkie(
        css("style.css", "table", "border", "1px solid Sienna"),
        css("style.css", "td", "border", "1px solid Sienna"),
        css("style.css", "table", "border-collapse", "collapse"),
    ),
)
kryterium("R.4.10", "a:hover: podkreślenie tekstu", css("style.css", "a:hover", "text-decoration", "underline"))

# R.5 Skrypt JavaScript
kryterium("R.5.1", "Skrypt JavaScript istnieje, jest podpięty i zawiera instrukcje", wszystkie(js_istnieje("skrypt.js"), html_skrypt(K, "skrypt.js")))
kryterium(
    "R.5.2",
    "Skrypt pobiera dane z pola edycyjnego (pole .value)",
    wszystkie(js_zawiera("skrypt.js", r"\.value\b", regex=True), js_bez_bledow(s_laminowany)),
)
kryterium(
    "R.5.3",
    "Skrypt pobiera dane z pola opcji (pole .checked)",
    wszystkie(js_zawiera("skrypt.js", r"\.checked\b|:checked", regex=True), js_bez_bledow(s_laminowany)),
)
kryterium(
    "R.5.4",
    "Pole powierzchni = szerokość * długość (5 x 4 = 20, 3 x 7 = 21, 2.5 x 4 = 10)",
    wszystkie(*(_wyswietla(s, _wzorzec(pole=p)) for s, p in ((s_laminowany, 20), (s_winylowy, 21), (s_deska, 10)))),
)
kryterium(
    "R.5.5",
    "Koszt montażu: pole * 12 (laminowany: 240), * 14 (winylowy: 294), * 18 (deska: 180)",
    wszystkie(*(_wyswietla(s, _wzorzec(koszt=k)) for s, k in ((s_laminowany, 240), (s_winylowy, 294), (s_deska, 180)))),
)
kryterium(
    "R.5.6",
    "Gdy jedno z pól puste (szerokość lub długość): tekst 'Wprowadź poprawne dane.'",
    wszystkie(
        _wyswietla(s_bez_szerokosci, BLEDNE_DANE),
        _wyswietla(s_bez_dlugosci, BLEDNE_DANE),
        nie_(_wyswietla(s_laminowany, BLEDNE_DANE), "tekst 'Wprowadź poprawne dane.' pojawia się mimo wypełnionych pól"),
    ),
)
kryterium(
    "R.5.7",
    "Gdy oba pola wypełnione: 'Pole powierzchni pomieszczenia: <pole>, koszt montażu <koszt>'",
    wszystkie(_wyswietla(s_laminowany, _wzorzec(20, 240)), _wyswietla(s_winylowy, _wzorzec(21, 294))),
)
kryterium(
    "R.5.8",
    "Przynajmniej jeden tekst wyświetlany w paragrafie pod przyciskiem",
    ktorykolwiek(
        *(
            wszystkie(html_tekst(s, "main p", tekst), html_tekst_po(s, PRZYCISK, tekst))
            for s, tekst in ((s_laminowany, _wzorzec()), (s_bez_dlugosci, BLEDNE_DANE))
        )
    ),
)
kryterium("R.5.9", "Zastosowana zmienna lub funkcja o znaczącej nazwie", js_funkcja("skrypt.js"))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
