import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2025-01-02", baza="przewozy")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy przewozy udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: imiona i nazwiska osób o imieniu na literę A (2 wiersze: Anna A., Arkadiusz G.)",
    zapytanie(
        1,
        wierszy=2,
        kolumn=2,
        warunek_wierszy=lambda w: (
            {(r[0], str(r[1])[:1]) for r in w} == {("Anna", "A"), ("Arkadiusz", "G")},
            f"wiersze: {w}, oczekiwano Anna A. i Arkadiusz G.",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: zadanie i data dla zadań ze słowem 'mebli', rosnąco po dacie (2 rekordy: 2019-11-06, 2021-01-26)",
    zapytanie(
        2,
        wierszy=2,
        kolumn=2,
        sql_zawiera=r"ORDER\s+BY\s+`?data`?",
        warunek_wierszy=lambda w: ([str(r[1]) for r in w] == ["2019-11-06", "2021-01-26"], f"daty: {[str(r[1]) for r in w]}"),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwiska i liczba zadań (alias 'Liczba zadań'): A. 2, G. 2, K. 1, W. 2 (ew. z zerami C., L. - 6 rekordów)",
    zapytanie(
        3,
        kolumn=2,
        nazwy_kolumn={1: "Liczba zadań"},
        sql_zawiera=r"GROUP\s+BY",
        warunek_wierszy=lambda w: (
            len(w) in (4, 6)
            and sorted(int(r[1]) for r in w if int(r[1]) > 0) == [1, 2, 2, 2]
            and (len(w) == 4 or sorted(int(r[1]) for r in w) == [0, 0, 1, 2, 2, 2]),
            f"wiersze: {w}",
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
        html_element(b_footer, "h5"),
        html_element(b_main, "p", min_ile=3),
    ),
)
kryterium("R.2.7", "W bloku nagłówkowym obraz montaz_paneli.png z alt='firma usługowa'", html_atrybut(b_header, "img[src='montaz_paneli.png']", "alt", "firma usługowa"))
kryterium(
    "R.2.8",
    "W bloku głównym strony głównej 3 obrazy (laminowane.png, winylowe.png, deska.png) z tekstem alternatywnym",
    wszystkie(
        html_element(b_main, "img", dokladnie=3),
        html_atrybut(b_main, "img[src='laminowane.png']", "alt"),
        html_atrybut(b_main, "img[src='winylowe.png']", "alt"),
        html_atrybut(b_main, "img[src='deska.png']", "alt"),
    ),
)
kryterium(
    "R.2.9",
    "Oferta: tabela 4 kolumny x 5 wierszy z rowspan i colspan (układ zgodny z ilustracją 4)",
    wszystkie(
        html_tabela(b_main_o, wierszy=5, wymagaj_td=True),
        html_element(b_main_o, "td[rowspan], th[rowspan]", min_ile=2),
        html_element(b_main_o, "td[colspan], th[colspan]"),
        (
            b_main_o.tag is not None
            and len(b_main_o.tag.find_all("tr")) == 5
            and sum(int(c.get("colspan", 1)) for c in b_main_o.tag.find_all("tr")[0].find_all(["td", "th"])) == 4,
            "pierwszy wiersz tabeli nie obejmuje 4 kolumn",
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
    html_zdarzenie(K, selektor="button, input[type=button], input[type=submit]", zdarzenie="onclick", plik_js="skrypt.js"),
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
kryterium("R.5.2", "Skrypt pobiera dane z pola edycyjnego (pole .value)", js_zawiera("skrypt.js", r"\.value\b", regex=True))
kryterium("R.5.3", "Skrypt pobiera dane z pola opcji (pole .checked)", js_zawiera("skrypt.js", r"\.checked\b", regex=True))
kryterium("R.5.4", "Pole powierzchni = szerokość * długość", js_zawiera("skrypt.js", r"\w+(\)|\b)\s*\*\s*(Number\(|parseFloat\(|parseInt\(|\+)?\w+", regex=True))
kryterium(
    "R.5.5",
    "Koszt montażu: pole * 12 (laminowany), * 14 (winylowy), * 18 (deska)",
    wszystkie(js_zawiera("skrypt.js", r"\b12\b", regex=True), js_zawiera("skrypt.js", r"\b14\b", regex=True), js_zawiera("skrypt.js", r"\b18\b", regex=True)),
)
kryterium("R.5.6", "Gdy jedno z pól puste: tekst 'Wprowadź poprawne dane.'", js_zawiera("skrypt.js", "Wprowadź poprawne dane.", bez_wielkosci=True))
kryterium(
    "R.5.7",
    "Gdy oba pola wypełnione: 'Pole powierzchni pomieszczenia: <pole>, koszt montażu <koszt>'",
    js_zawiera("skrypt.js", r"Pole powierzchni pomieszczenia:\s*['\"]?\s*\+?.*koszt monta", regex=True, bez_wielkosci=True),
)
kryterium(
    "R.5.8",
    "Przynajmniej jeden tekst wyświetlany w paragrafie pod przyciskiem",
    wszystkie(
        js_zawiera("skrypt.js", r"(innerHTML|innerText|textContent)\s*=", regex=True),
        html_element(b_main_k, "button + p, button ~ p"),
    ),
)
kryterium("R.5.9", "Zastosowana zmienna lub funkcja o znaczącej nazwie", js_funkcja("skrypt.js"))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
