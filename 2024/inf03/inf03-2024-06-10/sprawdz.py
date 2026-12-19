import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2024-06-10", baza="kadra")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy kadra udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: liczba wierszy i pensja pogrupowane wg pensji, malejąco wg pensji (7 rekordów)",
    ktorykolwiek(
        zapytanie(
            1,
            wierszy=7,
            kolumn=2,
            wszystkie_wiersze=[
                (1, 8000), (2, 6000), (1, 5050), (3, 5000),
                (2, 4700), (3, 4000), (2, 3800),
            ],
            kolejnosc=True,
        ),
        zapytanie(
            1,
            wierszy=7,
            kolumn=2,
            wszystkie_wiersze=[
                (8000, 1), (6000, 2), (5050, 1), (5000, 3),
                (4700, 2), (4000, 3), (3800, 2),
            ],
            kolejnosc=True,
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: imie, nazwisko i nazwa stanowiska dla stażu > 10 lat (4 rekordy)",
    zapytanie(
        2,
        wierszy=4,
        kolumn=3,
        nazwy_kolumn=["imie", "nazwisko", "nazwa"],
        wszystkie_wiersze=[
            ("Krzysztof", "Dobromilski", "Dyrektor"),
            ("Ewa", "Nowak", "Kadrowa"),
            ("Joanna", "Trojanowska", "Kierownik"),
            ("Konrad", "Grzegorzewski", "Kierownik"),
        ],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwisko i pensja dla stażu od 10 do 20 lat (5 rekordów)",
    zapytanie(
        3,
        wierszy=5,
        kolumn=2,
        nazwy_kolumn=["nazwisko", "pensja"],
        wszystkie_wiersze=[
            ("Nowak", 5000),
            ("Trojanowska", 6000),
            ("Nowacki", 5050),
            ("Grzegorzewski", 6000),
            ("Trębosz", 4000),
        ],
        kolejnosc=False,
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie kolumny minPensja typu całkowitego do tabeli stanowiska",
    wszystkie(
        zapytanie(4),
        sql_tabela_istnieje("stanowiska", kolumny={"minPensja": "int"}),
    ),
)

# Bloki strony
b_baner1 = blok("pracownicy.html", zawiera_selektor="img[src='logo.png']")
b_baner2 = blok("pracownicy.html", zawiera_selektor="h1")
b_stopka = blok("pracownicy.html", selektor="footer")
b_karta1 = blok("pracownicy.html", zawiera_tekst="Krzysztof Dobromilski")
b_karta2 = blok("pracownicy.html", zawiera_tekst="Joanna Trojanowska")
b_karta3 = blok("pracownicy.html", zawiera_tekst="Ewa Nowak")
karty = [b_karta1, b_karta2, b_karta3]
b_glowny = rodzic(b_karta1, "blok główny") if b_karta1.tag is not None else blok("pracownicy.html", selektor="main")
b_cytaty = blok("pracownicy.html", zawiera_tekst="Każdego dnia")
b_cyt1 = blok("pracownicy.html", selektor="blockquote, q", zawiera_tekst="Każdego dnia")
b_cyt2 = blok("pracownicy.html", selektor="blockquote, q", zawiera_tekst="Nie bój się")
b_cyt3 = blok("pracownicy.html", selektor="blockquote, q", zawiera_tekst="Niezadowolony pracownik")

# Jeśli cytaty są w osobnych podblokach (div/section), użyj ich rodzica jako b_cytaty
if b_cytaty.tag is not None and b_cyt2.tag is not None and b_cyt2.tag not in b_cytaty.tag.descendants:
    b_cytaty = rodzic(b_cytaty, "blok cytatów")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "logo.png ma przezroczyste tło i wymiary ok. 102x100 px (± 10 px)",
    obraz("logo.png", szerokosc=102, wysokosc=100, tolerancja=10, przezroczyste=True, format="PNG"),
)
kryterium(
    "R.2.2",
    "pracownicy.html: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(plik_istnieje("pracownicy.html"), html5("pracownicy.html")),
)
kryterium("R.2.3", "Tytuł strony 'Nasz zespół'", html_tytul("pracownicy.html", "Nasz zespół"))
kryterium(
    "R.2.4",
    "Podział strony na 2 banery, główny, blok cytatów i stopkę ze znacznikami semantycznymi HTML5",
    wszystkie(
        html_semantyczne("pracownicy.html", ["header", "footer"]),
        ktorykolwiek(
            html_semantyczne("pracownicy.html", ["main"]),
            html_semantyczne("pracownicy.html", ["section"]),
            html_semantyczne("pracownicy.html", ["article"]),
        ),
        html_element(b_baner1, "img"),
        html_element(b_baner2, "h1"),
        html_element(b_glowny, "h2", min_ile=3),
        html_element(b_cytaty, "blockquote, q", min_ile=1),
    ),
)
kryterium(
    "R.2.5",
    "W 1. bloku banera obraz logo.png z alt='logo firmy'",
    wszystkie(
        html_atrybut(b_baner1, "img", "src", "logo.png"),
        html_atrybut(b_baner1, "img[src='logo.png']", "alt", "logo firmy", tolerancyjnie=True),
    ),
)
kryterium(
    "R.2.6",
    "W 2. banerze h1 ('Nasz zespół'), paragraf w bloku cytatów oraz paragraf w stopce",
    wszystkie(
        html_tekst(b_baner2, "h1", "Nasz zespół"),
        html_element(b_cytaty, "p", min_ile=1),
        html_tekst(b_stopka, "p", "Stronę wykonał:"),
    ),
)
kryterium(
    "R.2.7",
    "Obrazy osoba1.jpg ('Dyrektor'), osoba2.jpg ('Kierownik logistyków') lub osoba3.jpg ('Kadry')",
    ktorykolwiek(
        wszystkie(
            html_atrybut(b_glowny, "img", "src", "osoba1.jpg"),
            html_atrybut(b_glowny, "img[src='osoba1.jpg']", "alt", "Dyrektor", tolerancyjnie=True),
        ),
        wszystkie(
            html_atrybut(b_glowny, "img", "src", "osoba2.jpg"),
            html_atrybut(b_glowny, "img[src='osoba2.jpg']", "alt", "Kierownik logistyków", tolerancyjnie=True),
        ),
        wszystkie(
            html_atrybut(b_glowny, "img", "src", "osoba3.jpg"),
            html_atrybut(b_glowny, "img[src='osoba3.jpg']", "alt", "Kadry", tolerancyjnie=True),
        ),
    ),
)
kryterium(
    "R.2.8",
    "W karcie pracowniczej h2 (imię i nazwisko), h3 (stanowisko), h5 z odnośnikiem i 2 paragrafy",
    ktorykolwiek(
        *(
            wszystkie(
                html_element(k, "h2", min_ile=1),
                html_element(k, "h3", min_ile=1),
                html_element(k, "h5 a", min_ile=1),
                html_element(k, "p", min_ile=2),
            )
            for k in karty
        )
    ),
)
kryterium(
    "R.2.9",
    "W bloku cytatów co najmniej jeden cytat w znaczniku <blockquote> lub <q>",
    html_element(b_cytaty, "blockquote, q", min_ile=1),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "W bloku głównym 3 bloki kart pracowniczych umieszczone obok siebie",
    wszystkie(
        *(html_element(k, "img") for k in karty),
        ktorykolwiek(
            css_dla("styl.css", b_karta1, "float", ("left", "right")),
            css_dla("styl.css", b_karta1, "display", "inline-block"),
            css_dla("styl.css", b_glowny, "display", ("flex", "grid")),
        ),
    ),
)
kryterium(
    "R.3.3",
    "Co najmniej jeden odnośnik pocztowy (mailto:) o treści 'Kontakt'",
    wszystkie(
        html_tekst(b_glowny, "a[href^='mailto:']", "Kontakt"),
        html_atrybut(b_glowny, "a[href^='mailto:']", "href", "@", zawiera=True),
    ),
)
kryterium(
    "R.3.4",
    "Dla cytatu zdefiniowano zdarzenie kliknięcia uruchamiające funkcję skryptu",
    wszystkie(
        ktorykolwiek(
            html_zdarzenie(b_cytaty, "blockquote, q", "onclick"),
            html_zdarzenie("pracownicy.html", "section, div, blockquote, q", "onclick"),
        ),
        js_funkcja("pracownicy.html"),
    ),
)
kryterium(
    "R.3.5",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css("pracownicy.html", "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "*: font-family 'Bookman Old Style', Serif (w tej kolejności)",
    css("styl.css", "*", "font-family", "Bookman Old Style, Serif"),
)
kryterium(
    "R.4.2",
    "Tło: DarkCyan (oba banery, stopka), Azure (karty pracownicze), Teal (h5)",
    wszystkie(
        css_dla("styl.css", b_baner1, "background-color", "DarkCyan"),
        css_dla("styl.css", b_baner2, "background-color", "DarkCyan"),
        css_dla("styl.css", b_stopka, "background-color", "DarkCyan"),
        *(css_dla("styl.css", k, "background-color", "Azure") for k in karty),
        css_dla("styl.css", b_karta1, "background-color", "Teal", selektor_html="h5"),
    ),
)
kryterium(
    "R.4.3",
    "Biały kolor czcionki dla obu banerów, stopki oraz selektora a",
    wszystkie(
        css_dla("styl.css", b_baner1, "color", "white"),
        css_dla("styl.css", b_baner2, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white"),
        css("styl.css", "a", "color", "white"),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość obu banerów: 100px",
    wszystkie(
        css_dla("styl.css", b_baner1, "height", "100px"),
        css_dla("styl.css", b_baner2, "height", "100px"),
    ),
)
kryterium(
    "R.4.5",
    "Szerokość: banery 50%, karty 30%, h5 100%, jedynie obrazy w kartach 100%",
    wszystkie(
        css_dla("styl.css", b_baner1, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_baner2, "width", "50%", akceptuj_flex_grid=True),
        *(css_dla("styl.css", k, "width", "30%", akceptuj_flex_grid=True) for k in karty),
        css_dla("styl.css", b_karta1, "width", "100%", selektor_html="h5"),
        css_dla("styl.css", b_karta1, "width", "100%", selektor_html="img"),
        nie_(css_dla("styl.css", b_baner1, "width", "100%", selektor_html="img"), "width: 100% dotyczy też logo.png w banerze"),
    ),
)
kryterium(
    "R.4.6",
    "text-align center dla h5 i bloku cytatów",
    wszystkie(
        css_dla("styl.css", b_karta1, "text-align", "center", selektor_html="h5"),
        ktorykolwiek(
            css_dla("styl.css", b_cytaty, "text-align", "center"),
            css_dla("styl.css", b_cyt1, "text-align", "center"),
        ),
    ),
)
kryterium(
    "R.4.7",
    "padding 10px 0 (h5), 30px 0 (cytaty); margin 15px (p, h2, h3), 1% (karty)",
    wszystkie(
        css_dla("styl.css", b_karta1, "padding-top", "10px", selektor_html="h5"),
        css_dla("styl.css", b_karta1, "padding-bottom", "10px", selektor_html="h5"),
        css_dla("styl.css", b_karta1, "padding-left", "0", selektor_html="h5"),
        css_dla("styl.css", b_karta1, "padding-right", "0", selektor_html="h5"),
        ktorykolwiek(
            wszystkie(
                css_dla("styl.css", b_cytaty, "padding-top", "30px"),
                css_dla("styl.css", b_cytaty, "padding-bottom", "30px"),
                css_dla("styl.css", b_cytaty, "padding-left", "0"),
                css_dla("styl.css", b_cytaty, "padding-right", "0"),
            ),
            wszystkie(
                css_dla("styl.css", b_cyt1, "padding-top", "30px"),
                css_dla("styl.css", b_cyt1, "padding-bottom", "30px"),
                css_dla("styl.css", b_cyt1, "padding-left", "0"),
                css_dla("styl.css", b_cyt1, "padding-right", "0"),
            ),
        ),
        css_dla("styl.css", b_karta1, "margin", "15px", selektor_html="p"),
        css_dla("styl.css", b_karta1, "margin", "15px", selektor_html="h2"),
        css_dla("styl.css", b_karta1, "margin", "15px", selektor_html="h3"),
        *(css_dla("styl.css", k, "margin", "1%") for k in karty),
    ),
)
kryterium(
    "R.4.8",
    "Karty pracownicze: box-shadow 4px 4px 8px DimGray",
    wszystkie(*(css_dla("styl.css", k, "box-shadow", "4px 4px 8px DimGray") for k in karty)),
)
kryterium(
    "R.4.9",
    "Oba banery: letter-spacing 15px; blok cytatów: font-style italic",
    wszystkie(
        css_dla("styl.css", b_baner1, "letter-spacing", "15px"),
        css_dla("styl.css", b_baner2, "letter-spacing", "15px"),
        ktorykolwiek(
            css_dla("styl.css", b_cytaty, "font-style", ("italic", "oblique")),
            css_dla("styl.css", b_cyt1, "font-style", ("italic", "oblique")),
        ),
    ),
)
kryterium(
    "R.4.10",
    "h5:hover: background-color LightSeaGreen",
    css_dla("styl.css", b_karta1, "background-color", "LightSeaGreen", selektor_html="h5", pseudoklasa="hover"),
)

# R.5 Skrypt
kryterium(
    "R.5.1",
    "Skrypt JavaScript podpięty i zawiera instrukcje JS",
    wszystkie(html_skrypt("pracownicy.html"), js_istnieje("pracownicy.html")),
)


def _cytat_ukryty(ref_cyt):
    return ktorykolwiek(
        css_dla("styl.css", ref_cyt, "display", "none"),
        css_dla("styl.css", ref_cyt, "visibility", "hidden"),
        css_dla("styl.css", rodzic(ref_cyt), "display", "none"),
        css_dla("styl.css", rodzic(ref_cyt), "visibility", "hidden"),
    )


kryterium(
    "R.5.2",
    "W stanie początkowym widoczny tylko 1. cytat, 2. i 3. ukryte (display: none / visibility: hidden)",
    wszystkie(
        nie_(_cytat_ukryty(b_cyt1), "pierwszy cytat nie powinien być ukryty"),
        _cytat_ukryty(b_cyt2),
        _cytat_ukryty(b_cyt3),
    ),
)
recznie("R.5.3", "Po kliknięciu 1. cytatu ukrywa się 1. i wyświetla 2. cytat")
recznie("R.5.4", "Po kliknięciu 2. cytatu ukrywa się 2. i wyświetla 3. cytat")
recznie("R.5.5", "Po kliknięciu 3. cytatu ukrywa się 3. i wyświetla 1. cytat")
kryterium(
    "R.5.6",
    "Ukrywanie/pokazywanie cytatów realizowane zmianą właściwości display lub visibility w JS",
    js_zawiera("pracownicy.html", r"\.style\.(?:display|visibility)", regex=True),
)
recznie("R.5.7", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
