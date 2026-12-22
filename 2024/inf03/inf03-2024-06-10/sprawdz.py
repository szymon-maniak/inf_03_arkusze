import json
import re
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-06-10", baza="kadra", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy kadra udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: liczba wierszy i pensja pogrupowane wg pensji, malejąco wg pensji (7 rekordów)",
    wszystkie(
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
        zapytanie_jak_wzor(
            1,
            [f"SELECT {pola} FROM pracownicy GROUP BY pensja ORDER BY pensja DESC" for pola in ("COUNT(*), pensja", "pensja, COUNT(*)")],
            przed="UPDATE pracownicy SET pensja = 9000 WHERE id = 14; UPDATE pracownicy SET pensja = 5050 WHERE id = 2",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: imie, nazwisko i nazwa stanowiska dla stażu > 10 lat (4 rekordy)",
    wszystkie(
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
        zapytanie_jak_wzor(
            2,
            "SELECT imie, nazwisko, nazwa FROM pracownicy JOIN stanowiska ON stanowiska_id = stanowiska.id WHERE staz > 10",
            przed="UPDATE pracownicy SET staz = 11, stanowiska_id = 5 WHERE id = 6",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwisko i pensja dla stażu od 10 do 20 lat (5 rekordów)",
    wszystkie(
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
        zapytanie_jak_wzor(
            3,
            "SELECT nazwisko, pensja FROM pracownicy WHERE staz BETWEEN 10 AND 20",
            przed="UPDATE pracownicy SET staz = 21 WHERE id = 3; UPDATE pracownicy SET staz = 19 WHERE id = 5",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie kolumny minPensja typu całkowitego do tabeli stanowiska",
    wszystkie(
        zapytanie(4),
        zapytanie_jak_wzor(4, "ALTER TABLE stanowiska ADD COLUMN minPensja INT"),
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

cytaty = [b_cyt1, b_cyt2, b_cyt3]
SEMANTYCZNE = ["main", "section", "article", "aside", "nav"]


def _blok_semantyczny(b):
    """Czy blok jest semantycznym znacznikiem HTML5 albo blokiem div zagnieżdżonym w takim znaczniku?"""
    ok = b.tag is not None and (b.tag.name in SEMANTYCZNE or b.tag.find_parent(SEMANTYCZNE) is not None)
    return ok, f"blok nie jest semantycznym znacznikiem sekcji: {b.opis}"


def _logo_wykadrowane():
    """Czy tło logo jest przezroczyste, a kształt wypełnia cały obraz (nie ma wokół niego pustych marginesów)?"""
    ok, powod = obraz("logo.png", szerokosc=102, wysokosc=100, tolerancja=10, tolerancja_wys=0, przezroczyste=True, format="PNG")
    if not ok:
        return False, powod
    im = Image.open(sprawdzarka._sciezka_rozwiazania("logo.png")).convert("RGBA")
    w, h = im.size
    if any(im.getpixel(p)[3] > 10 for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))):
        return False, "logo.png: tło wokół kształtu nie jest przezroczyste"
    lewo, gora, prawo, dol = sprawdzarka._szary_na_bialym(im).point(lambda p: 255 if p < 235 else 0).getbbox() or (0, 0, 0, 0)
    margines = max(lewo, gora, w - prawo, h - dol)
    return margines <= 5, f"logo.png: kształt nie wypełnia całego obrazu (margines {margines} px)"


def _sciezka(b):
    """Selektor CSS prowadzący do tego jednego elementu (dla kroków "js" w uruchom_js)."""
    czesci, el = [], b.tag
    while el is not None and el.name not in ("body", "html", "[document]"):
        czesci.append(f"{el.name}:nth-of-type({len(el.find_previous_siblings(el.name)) + 1})")
        el = el.parent
    return " > ".join(["body", *reversed(czesci)])


# Widoczność trzech cytatów na początku oraz przed kliknięciem i po kliknięciu każdego z nich
SCIEZKI = [_sciezka(b) for b in cytaty]
WIDOCZNY = "(e => e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden')"
ZAPISZ = ("js", f"console.log('@cytaty ' + {json.dumps(SCIEZKI)}.map(s => {WIDOCZNY}(document.querySelector(s)) ? 'tak' : 'nie').join(' '))")


def _klik_w_cytat(sciezka):
    """Klika cytat; gdy skrypt wcześniej go nie wyświetlił, najpierw go pokazuje (błąd jednego kliknięcia nie psuje następnych)."""
    pokaz = f"(e => {{ if (!{WIDOCZNY}(e)) {{ e.style.display = 'block'; e.style.visibility = 'visible'; }} }})(document.querySelector({json.dumps(sciezka)}))"
    return [("js", pokaz), ZAPISZ, ("klik", sciezka), ZAPISZ]


s_cytaty = uruchom_js("pracownicy.html", [ZAPISZ, *(krok for sciezka in SCIEZKI for krok in _klik_w_cytat(sciezka))])


def _widoczne_cytaty(nr):
    """Zapisana widoczność trzech cytatów, np. ["tak", "nie", "nie"] (nr 0 - na początku strony)."""
    return [k.split()[1:] for k in s_cytaty.konsola if k.startswith("@cytaty ")][nr]


def _zmiana_cytatu(ukryty, widoczny):
    """Czy po kliknięciu cytatu nr `ukryty` znika on, pojawia się cytat nr `widoczny`, a trzeci się nie zmienia?"""
    if s_cytaty.blad:
        return False, s_cytaty.blad
    przed, po = _widoczne_cytaty(2 * ukryty - 1), _widoczne_cytaty(2 * ukryty)
    oczekiwane = list(przed)
    oczekiwane[ukryty - 1], oczekiwane[widoczny - 1] = "nie", "tak"
    return po == oczekiwane, f"widoczność cytatów 1-3 po kliknięciu: {' '.join(po)}, oczekiwano: {' '.join(oczekiwane)}"


# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "logo.png ma przezroczyste tło, kształt wypełnia cały obraz, wysokość 100 px i szerokość 102 px (± 10 px)",
    _logo_wykadrowane(),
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
        *(_blok_semantyczny(b) for b in (b_glowny, b_cytaty)),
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
OSOBY = [
    ("Krzysztof Dobromilski", "Dyrektor", "111222333"),
    ("Joanna Trojanowska", "Kierownik logistyków", "222333444"),
    ("Ewa Nowak", "Księgowość i kadry", "333444555"),
]
kryterium(
    "R.2.8",
    "W karcie pracowniczej h2 (imię i nazwisko), h3 (stanowisko), h5 z odnośnikiem i 2 paragrafy",
    ktorykolwiek(
        *(
            wszystkie(
                html_tekst(k, "h2", osoba),
                html_tekst(k, "h3", stanowisko),
                html_element(k, "h5 a", min_ile=1),
                html_element(k, "p", min_ile=2),
                html_tekst(k, "p", telefon),
            )
            for k, (osoba, stanowisko, telefon) in zip(karty, OSOBY)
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
        *(html_element(k, "img", dokladnie=1) for k in karty),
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
    html_znacznik(b_glowny, "a", {"href": re.compile(r"^mailto:[\w.]+@[\w.]+\.\w+$", re.I)}, tekst="Kontakt"),
)
kryterium(
    "R.3.4",
    "Dla cytatu zdefiniowano zdarzenie kliknięcia uruchamiające funkcję skryptu",
    wszystkie(
        ktorykolwiek(
            html_zdarzenie(b_cytaty, "blockquote, q, :has(blockquote, q), blockquote *, q *", "onclick", istnieje_funkcja=True),
            html_zdarzenie("pracownicy.html", "section:has(blockquote, q), div:has(blockquote, q)", "onclick", istnieje_funkcja=True),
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
        *(css_dla("styl.css", k, "background-color", "Teal", selektor_html="h5") for k in karty),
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
        *(css_dla("styl.css", k, "width", "100%", selektor_html="h5") for k in karty),
        *(css_dla("styl.css", k, "width", "100%", selektor_html="img") for k in karty),
        nie_(css_dla("styl.css", b_baner1, "width", "100%", selektor_html="img"), "width: 100% dotyczy też logo.png w banerze"),
    ),
)
kryterium(
    "R.4.6",
    "text-align center dla h5 i bloku cytatów",
    wszystkie(
        *(css_dla("styl.css", k, "text-align", "center", selektor_html="h5") for k in karty),
        ktorykolwiek(
            css_dla("styl.css", b_cytaty, "text-align", "center"),
            wszystkie(*(css_dla("styl.css", b, "text-align", "center") for b in cytaty)),
        ),
    ),
)
kryterium(
    "R.4.7",
    "padding 10px 0 (h5), 30px 0 (cytaty); margin 15px (p, h2, h3), 1% (karty)",
    wszystkie(
        *(css_jedynie("styl.css", k, "padding", {"top": "10px", "bottom": "10px"}, selektor_html="h5") for k in karty),
        ktorykolwiek(
            css_jedynie("styl.css", b_cytaty, "padding", {"top": "30px", "bottom": "30px"}),
            wszystkie(*(css_jedynie("styl.css", b, "padding", {"top": "30px", "bottom": "30px"}) for b in cytaty)),
        ),
        *(css_dla("styl.css", k, "margin", "15px", selektor_html="p", wszystkie=True) for k in karty),
        *(css_dla("styl.css", k, "margin", "15px", selektor_html="h2") for k in karty),
        *(css_dla("styl.css", k, "margin", "15px", selektor_html="h3") for k in karty),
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
            wszystkie(*(css_dla("styl.css", b, "font-style", ("italic", "oblique")) for b in cytaty)),
        ),
    ),
)
kryterium(
    "R.4.10",
    "h5:hover: background-color LightSeaGreen",
    wszystkie(*(css_dla("styl.css", k, "background-color", "LightSeaGreen", selektor_html="h5", pseudoklasa="hover") for k in karty)),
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


def _stan_poczatkowy():
    """Wynik działania w przeglądarce (cytaty może ukryć też skrypt), a bez Chrome wystarczy poprawny styl CSS."""
    if s_cytaty.blad:
        ok, _ = wszystkie(nie_(_cytat_ukryty(b_cyt1)), _cytat_ukryty(b_cyt2), _cytat_ukryty(b_cyt3))
        return ok, s_cytaty.blad
    widoczne = " ".join(_widoczne_cytaty(0))
    return widoczne == "tak nie nie", f"widoczność cytatów 1-3: {widoczne}, oczekiwano: tak nie nie"


kryterium(
    "R.5.2",
    "W stanie początkowym widoczny tylko 1. cytat, 2. i 3. ukryte (display: none / visibility: hidden)",
    _stan_poczatkowy(),
)
kryterium("R.5.3", "Po kliknięciu 1. cytatu ukrywa się 1. i wyświetla 2. cytat", _zmiana_cytatu(1, 2))
kryterium("R.5.4", "Po kliknięciu 2. cytatu ukrywa się 2. i wyświetla 3. cytat", _zmiana_cytatu(2, 3))
kryterium("R.5.5", "Po kliknięciu 3. cytatu ukrywa się 3. i wyświetla 1. cytat", _zmiana_cytatu(3, 1))
kryterium(
    "R.5.6",
    "Ukrywanie/pokazywanie cytatów realizowane zmianą właściwości display lub visibility w JS",
    js_zawiera(
        "pracownicy.html",
        r"\.style\s*(\.\s*|\[\s*['\"])(display|visibility)\b['\"\]\s]*=(?!=)|setProperty\(\s*['\"](display|visibility)\b",
        regex=True,
    ),
)
recznie("R.5.7", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
