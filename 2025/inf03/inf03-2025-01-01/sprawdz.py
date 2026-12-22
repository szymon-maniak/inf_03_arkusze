import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2025-01-01", baza="obuwie", uzytkownicy=["Marek"], bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy obuwie udokumentowany w pliku import.jpg (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: kolor i materiał produktów o wysokości buta > 10 (2 wiersze: brązowy i szary)",
    wszystkie(
        zapytanie(
            1,
            wierszy=2,
            kolumn=2,
            warunek_wierszy=lambda w: (
                {normalizuj_tekst(r[0]) for r in w} == {"brazowy", "szary"},
                f"kolory: {[r[0] for r in w]}, oczekiwano brązowy i szary",
            ),
        ),
        zapytanie_jak_wzor(
            1,
            "SELECT kolor, material FROM produkt WHERE wysokosc_buta > 10",
            przed="UPDATE produkt SET wysokosc_buta = 10 WHERE model = 'T-03-32'; "
            "UPDATE produkt SET wysokosc_buta = 10.5 WHERE model = 'P-59-03'",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa i cena buta oraz nazwa kategorii (4 rekordy: Półbuty, Trzewiki, Trampki, Obuwie sportowe)",
    wszystkie(
        zapytanie(
            2,
            wierszy=4,
            kolumn=3,
            warunek_wierszy=lambda w: (
                {r[2] for r in w} == {"Półbuty", "Trzewiki", "Trampki", "Obuwie sportowe"},
                f"kategorie: {[r[2] for r in w]}",
            ),
        ),
        zapytanie_jak_wzor(2, "SELECT nazwa, cena, nazwa_kat FROM buty JOIN kategorie ON buty.id_kat = kategorie.id_kat"),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: użytkownik Marek na localhost z hasłem M@reK",
    wszystkie(zapytanie(3), sql_uzytkownik("Marek", host="localhost"), sql_haslo("Marek", "M@reK")),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: prawa SELECT i UPDATE dla Marek jedynie do tabeli produkt w bazie obuwie",
    wszystkie(zapytanie(4), sql_uprawnienia("Marek", ["SELECT", "UPDATE"], tabela="produkt", baza="obuwie")),
)

# Strony
G, R = "index.html", "raty.html"
b_header = blok(G, selektor="header")
b_nav = blok(G, selektor="nav")
b_main = blok(G, selektor="main")
b_footer = blok(G, selektor="footer")
b_main_r = blok(R, selektor="main")
PRZYCISK = "main button, main input[type=button], main input[type=submit]"


def _oblicz(kursy, raty, miasto):
    """Wypełnia kontrolki na stronie raty.html (kursy: 0 - React.js, 1 - JavaScript), klika przycisk i zwraca stronę po działaniu skryptu."""
    return uruchom_js(
        R,
        [
            *(("zaznacz", ("main input[type=checkbox]", nr)) for nr in kursy),
            ("wpisz", "main input[type=number], main input[type=text]", raty),
            ("wybierz", "main select", miasto),
            ("klik", PRZYCISK),
        ],
    )


def _wynik_pod_przyciskiem(s, *liczby):
    """Czy pod przyciskiem są podane liczby (w tej kolejności, jako osobne liczby, np. 500, a nie 5000)?"""
    wzorzec = ".*".join(rf"(?<![\d.,]){n}(?!\d|[.,]0*[1-9])" for n in liczby)
    return wszystkie(js_bez_bledow(s), html_tekst_po(s, PRZYCISK, re.compile(wzorzec)))


# Oba kursy (8000 zł), 4 raty po 2000 zł; React.js (5000 zł), 10 rat po 500 zł; JavaScript (3000 zł), 12 rat po 250 zł
s_oba = _oblicz([0, 1], 4, "Katowice")
s_react = _oblicz([0], 10, "Gdańsk")
s_javascript = _oblicz([1], 12, "Warszawa")

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Grafika baner.png ma wymiary 1000x100 px (skadrowanie: bez cyfry 8, po prawej Insert i Delete - sprawdzić ręcznie)", obraz("baner.png", 1000, 100))
recznie("R.2.2", "W grafice napis 'Kursy komputerowe' czcionką bezszeryfową, pochyloną, białą")
kryterium(
    "R.2.3",
    "index.html i raty.html: HTML5, lang='pl', kodowanie, tytuł 'Kursy komputerowe', head i body",
    wszystkie(
        pliki_istnieja(G, R),
        html5(G),
        html5(R),
        ktorykolwiek(html_tytul(G, "Kursy komputerowe"), html_tytul(R, "Kursy komputerowe")),
    ),
)
kryterium(
    "R.2.4",
    "Semantyczny podział na bloki: header, nav (menu), main, footer",
    wszystkie(html_semantyczne(G, ["header", "nav", "main", "footer"]), html_semantyczne(R, ["header", "nav", "main", "footer"])),
)
kryterium(
    "R.2.5",
    "W bloku głównym h3 'Kursy komputerowe - programowanie' / 'Adres do korespondencji' (główna), 'Oblicz miesięczną ratę' (raty); p w stopce",
    wszystkie(
        ktorykolwiek(
            html_tekst(b_main, "h3", "Kursy komputerowe - programowanie"),
            html_tekst(b_main, "h3", "Adres do korespondencji"),
            html_tekst(b_main_r, "h3", "Oblicz miesięczną ratę"),
        ),
        html_podpis(b_footer, "p", "Autor strony:"),
    ),
)
kryterium("R.2.6", "W bloku nagłówkowym obraz baner.png z alt='kursy komputerowe'", html_atrybut(b_header, "img[src='baner.png']", "alt", "kursy komputerowe"))
kryterium(
    "R.2.7",
    "Strona główna: w bloku głównym tabela 3x3, pierwszy wiersz z th",
    wszystkie(
        html_tabela(b_main, wierszy=3, kolumn=3, wymagaj_th=True, wymagaj_td=True),
        (
            b_main.tag is not None and b_main.tag.find("tr") is not None and len(b_main.tag.find("tr").find_all("th")) == 3,
            "pierwszy wiersz tabeli nie zawiera 3 komórek nagłówkowych th",
        ),
    ),
)
kryterium("R.2.8", "Strona główna: jedna lista punktowana z trzema elementami (ul, li)", wszystkie(html_element(b_main, "ul", dokladnie=1), html_element(b_main, "ul li", dokladnie=3)))
kryterium(
    "R.2.9",
    "Strona z ratami: dwa pola wyboru (checkbox), pole edycyjne i przycisk, przynajmniej jedno pole z etykietą",
    wszystkie(
        html_element(b_main_r, "input[type=checkbox]", dokladnie=2),
        html_element(b_main_r, "input[type=number], input[type=text]"),
        html_element(b_main_r, "button, input[type=button], input[type=submit]"),
        (
            b_main_r.tag is not None
            and any(
                (l.get("for") and b_main_r.tag.find(id=l["for"]) is not None) or l.find(["input", "select"])
                for l in b_main_r.tag.select("label")
            ),
            "żadna etykieta nie jest powiązana z polem",
        ),
    ),
)
kryterium("R.2.10", "Strona z ratami: jedna lista rozwijalna z 3 elementami (select, option)", wszystkie(html_element(b_main_r, "select", dokladnie=1), html_element(b_main_r, "select option", dokladnie=3)))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Odnośniki: 'Strona główna' -> index.html, 'Koszt rat' -> raty.html, 'Nasz partner' -> https://moje-szkolenia.pl/",
    ktorykolwiek(
        wszystkie(
            html_link(G, href="index.html", tekst="Strona główna"),
            html_link(G, href="raty.html", tekst="Koszt rat"),
            html_link(G, href="https://moje-szkolenia.pl/", tekst="Nasz partner"),
        ),
        wszystkie(
            html_link(R, href="index.html", tekst="Strona główna"),
            html_link(R, href="raty.html", tekst="Koszt rat"),
            html_link(R, href="https://moje-szkolenia.pl/", tekst="Nasz partner"),
        ),
    ),
)
kryterium(
    "R.3.3",
    "Odnośnik pocztowy 'skontaktuj się' z adresem mailto:kursy@komputerowe.pl",
    ktorykolwiek(
        html_link(G, href="mailto:kursy@komputerowe.pl", tekst="skontaktuj się"),
        html_link(R, href="mailto:kursy@komputerowe.pl", tekst="skontaktuj się"),
    ),
)
kryterium(
    "R.3.4",
    "Raty: pole edycyjne typu number; dla przycisku zdarzenie wciśnięcia uruchamia funkcję skryptu",
    wszystkie(
        html_element(b_main_r, "input[type=number]"),
        html_zdarzenie(R, selektor="button, input[type=button], input[type=submit]", zdarzenie="onclick", plik_js="skrypt.js", istnieje_funkcja=True),
    ),
)
kryterium("R.3.5", "Raty: klasa kontrolki przypisana do przynajmniej jednej kontrolki", html_element(b_main_r, "input.kontrolki, select.kontrolki, button.kontrolki"))
kryterium(
    "R.3.6",
    "Działające połączenie z style.css, formatowanie jedynie z tego arkusza",
    wszystkie(
        html_arkusz_css(G, "style.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(R, "style.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Helvetica", css("style.css", "*", "font-family", "Helvetica"))
kryterium(
    "R.4.2",
    "Tło: body #EAEAEA (selektor body), nav i stopka #625B5B",
    wszystkie(
        css("style.css", "body", "background-color", "#EAEAEA"),
        css_dla("style.css", b_nav, "background-color", "#625B5B"),
        css_dla("style.css", b_footer, "background-color", "#625B5B"),
    ),
)
kryterium(
    "R.4.3",
    "Biały kolor czcionki dla bloków menu i stopki",
    wszystkie(css_dla("style.css", b_nav, "color", "white"), css_dla("style.css", b_footer, "color", "white")),
)
kryterium("R.4.4", "Selektor img: width 100%; selektor table: width 60%", wszystkie(css("style.css", "img", "width", "100%"), css("style.css", "table", "width", "60%")))
kryterium("R.4.5", "Selektor ul: list-style-type circle", css("style.css", "ul", "list-style-type", "circle"))
kryterium(
    "R.4.6",
    "Padding 20px: menu i stopka; margin-left 40px: lista punktowana (ul) i tabela",
    wszystkie(
        css_dla("style.css", b_nav, "padding", "20px"),
        css_dla("style.css", b_footer, "padding", "20px"),
        css("style.css", "ul", "margin-left", "40px"),
        css("style.css", "table", "margin-left", "40px"),
    ),
)
kryterium(
    "R.4.7",
    "text-align center: menu, stopka i tabela; obramowanie tabeli 1px dashed #625B5B",
    wszystkie(
        css_dla("style.css", b_nav, "text-align", "center"),
        css_dla("style.css", b_footer, "text-align", "center"),
        css("style.css", "table", "text-align", "center"),
        css("style.css", "table", "border", "1px dashed #625B5B"),
    ),
)
kryterium("R.4.8", "Klasa .kontrolki: margin 5px", css("style.css", ".kontrolki", "margin", "5px"))
kryterium(
    "R.4.9",
    "Odsyłacze jedynie w menu: font-weight bold, tło #EAEAEA, kolor #625B5B, padding 10px, margin 50px, border-radius 20px",
    wszystkie(
        css_tylko_dla("style.css", b_nav, "font-weight", "bold", selektor_html="a"),
        css_tylko_dla("style.css", b_nav, "background-color", "#EAEAEA", selektor_html="a"),
        css_tylko_dla("style.css", b_nav, "color", "#625B5B", selektor_html="a"),
        css_tylko_dla("style.css", b_nav, "padding", "10px", selektor_html="a"),
        css_tylko_dla("style.css", b_nav, "margin", "50px", selektor_html="a"),
        css_tylko_dla("style.css", b_nav, "border-radius", "20px", selektor_html="a"),
    ),
)
kryterium(
    "R.4.10",
    "Odsyłacz w menu po najechaniu: tło #625B5B, kolor #EAEAEA, obramowanie 1px solid #EAEAEA",
    wszystkie(
        css_dla("style.css", b_nav, "background-color", "#625B5B", selektor_html="a", pseudoklasa="hover", wszystkie=True),
        css_dla("style.css", b_nav, "color", "#EAEAEA", selektor_html="a", pseudoklasa="hover", wszystkie=True),
        css_dla("style.css", b_nav, "border", "1px solid #EAEAEA", selektor_html="a", pseudoklasa="hover", wszystkie=True),
    ),
)

# R.5 Skrypt JavaScript
kryterium("R.5.1", "Skrypt JavaScript istnieje, jest podpięty i zawiera instrukcje", wszystkie(js_istnieje("skrypt.js"), html_skrypt(R, "skrypt.js")))
kryterium(
    "R.5.2",
    "Skrypt pobiera dane z kontrolek (np. getElementById z id kontrolki)",
    wszystkie(js_zawiera("skrypt.js", r"getElement|querySelector", regex=True), js_bez_bledow(s_oba)),
)
kryterium(
    "R.5.3",
    "Skrypt ustala koszt zaznaczonych kursów (checked): React.js 5000, JavaScript 3000",
    wszystkie(_wynik_pod_przyciskiem(s_react, 5000), _wynik_pod_przyciskiem(s_javascript, 3000)),
)
kryterium(
    "R.5.4",
    "Skrypt pobiera liczbę rat i oblicza koszt jednej raty dzieląc koszt kursów przez liczbę rat",
    wszystkie(_wynik_pod_przyciskiem(s_react, 500), _wynik_pod_przyciskiem(s_javascript, 250)),
)
kryterium(
    "R.5.5",
    "Wynik pod przyciskiem zawiera nazwę miasta pobraną z listy rozwijalnej (Katowice, Gdańsk, Warszawa)",
    wszystkie(*(html_tekst_po(s, PRZYCISK, m) for s, m in ((s_oba, "Katowice"), (s_react, "Gdańsk"), (s_javascript, "Warszawa")))),
)
kryterium(
    "R.5.6",
    "Wynik pod przyciskiem zawiera obliczony koszt całkowity (oba kursy: 8000)",
    wszystkie(_wynik_pod_przyciskiem(s_oba, 8000), _wynik_pod_przyciskiem(s_react, 5000)),
)
kryterium(
    "R.5.7",
    "Wynik pod przyciskiem zawiera liczbę rat oraz koszt jednej raty (4 raty po 2000, 10 rat po 500)",
    wszystkie(_wynik_pod_przyciskiem(s_oba, 4, 2000), _wynik_pod_przyciskiem(s_react, 10, 500)),
)
kryterium("R.5.8", "Zastosowana zmienna lub funkcja o znaczącej nazwie", js_funkcja("skrypt.js"))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
