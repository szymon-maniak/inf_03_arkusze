import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *
from PIL import ImageOps, ImageSequence


def _cyfra_2():
    """2.png: cyfra niebieska, tło przezroczyste, odbita lustrzanie względem materialy/2a.png."""
    ok, powod = plik_istnieje("2.png")
    if not ok:
        return False, powod
    oryginal = sprawdzarka._stan.folder_materialow / "2a.png"
    if not oryginal.is_file():
        return False, "brak materialy/2a.png do porównania"
    wyn = Image.open(sprawdzarka._stan.folder_rozwiazania / "2.png").convert("RGBA")
    if wyn.getchannel("A").getextrema()[0] != 0:
        return False, "2.png: brak przezroczystego tła"
    dane = wyn.tobytes()
    nieprzezr = [(dane[i], dane[i + 1], dane[i + 2]) for i in range(0, len(dane), 4) if dane[i + 3] > 200]
    niebieskie = sum(1 for r, g, b in nieprzezr if b > 150 and r < 100 and g < 100)
    if not nieprzezr or niebieskie < 0.8 * len(nieprzezr):
        return False, "2.png: cyfra nie jest niebieska"
    org = Image.open(oryginal).convert("RGB").resize(wyn.size)
    tlo = org.getpixel((0, 0))
    r, g, b = org.split()
    odl = ImageChops.add(ImageChops.add(ImageChops.difference(r, Image.new("L", wyn.size, tlo[0])), ImageChops.difference(g, Image.new("L", wyn.size, tlo[1]))), ImageChops.difference(b, Image.new("L", wyn.size, tlo[2])))
    maska_org = odl.point(lambda v: 255 if v > 90 else 0)
    maska_wyn = wyn.getchannel("A").point(lambda v: 255 if v > 128 else 0)

    def iou(a, b2):
        przeciecie = sum(ImageChops.multiply(a, b2).histogram()[255:])
        suma = sum(ImageChops.lighter(a, b2).histogram()[255:])
        return przeciecie / suma if suma else 0

    lustro = iou(maska_wyn, ImageOps.mirror(maska_org))
    zwykly = iou(maska_wyn, maska_org)
    if lustro < 0.8 or lustro <= zwykly:
        return False, f"2.png: cyfra nie jest odwrócona (odbita lustrzanie) względem 2a.png (zgodność {lustro:.2f} / bez odbicia {zwykly:.2f})"
    return True, ""


def _klatki_kolejno():
    """Czy kolejne klatki animacji cyfry.gif to cyfry szesnastkowe od 0 do F?"""

    def miniatura(obrazek):
        tlo = Image.new("RGBA", obrazek.size, "white")
        tlo.alpha_composite(obrazek.convert("RGBA"))
        return tlo.convert("RGB").resize((100, 100))

    def roznica(a, b):
        return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean)

    folder = sprawdzarka._stan
    try:
        with Image.open(folder.folder_rozwiazania / "cyfry.gif") as gif:
            klatki = [miniatura(k.copy()) for k in ImageSequence.Iterator(gif)]
        cyfry = {
            c: miniatura(Image.open((folder.folder_rozwiazania if c == "2" else folder.folder_materialow) / f"{c}.png"))
            for c in "0123456789ABCDEF"
        }
    except OSError as blad:
        return False, f"cyfry.gif: {blad}"
    for klatka, cyfra in zip(klatki, cyfry):
        najblizsza = min(cyfry, key=lambda c: roznica(klatka, cyfry[c]))
        if najblizsza != cyfra:
            return False, f"w animacji zamiast cyfry {cyfra} jest {najblizsza}"
    return True, ""


start("inf03-2025-01-06", baza="szachy", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabeli do bazy szachy udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: pseudonimy zawodników z tytułem zdobytym w lipcu 2020 (3 rekordy: Hiikar, BananD, WanHao)",
    wszystkie(
        zapytanie(1, kolumn=1, wszystkie_wiersze=[("Hiikar",), ("BananD",), ("WanHao",)], kolejnosc=False),
        zapytanie_jak_wzor(
            1,
            "SELECT pseudonim FROM zawodnicy WHERE data_zdobycia BETWEEN '2020-07-01' AND '2020-07-31'",
            przed="UPDATE zawodnicy SET data_zdobycia = '2020-07-01' WHERE id_zawodnika = 2; "
            "UPDATE zawodnicy SET data_zdobycia = '2020-07-31' WHERE id_zawodnika = 3; "
            "UPDATE zawodnicy SET data_zdobycia = '2021-07-10' WHERE id_zawodnika = 4",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: pseudonim i tytuł zawodników z klasy 3A z niepustym tytułem (Botas Bross KM; BananD PM; DavNav OM; JanNie OM)",
    wszystkie(
        zapytanie(
            2,
            wierszy=4,
            kolumn=2,
            wszystkie_wiersze=[("Botas Bross", "KM"), ("BananD", "PM"), ("DavNav", "OM"), ("JanNie", "OM")],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(2, "SELECT pseudonim, tytul FROM zawodnicy WHERE klasa = '3A' AND tytul != ''"),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: pseudonim, klasa, ranking dla 10 zawodników (ORDER BY ranking, LIMIT 10)",
    wszystkie(
        zapytanie(3, wierszy=10, kolumn=3),
        # najniższa pozycja: ranking rosnąco lub malejąco; pozycje bez powtórzeń, żeby wynik był jednoznaczny
        zapytanie_jak_wzor(
            3,
            [f"SELECT pseudonim, klasa, ranking FROM zawodnicy ORDER BY ranking {k} LIMIT 10" for k in ("ASC", "DESC")],
            przed="UPDATE zawodnicy SET ranking = ranking * 100 + id_zawodnika",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: pseudonim, data zdobycia i liczba dni (alias dni) dla zawodników z tytułem (30 rekordów, pierwszy Hiikar 2020-07-12)",
    wszystkie(
        zapytanie(
            4,
            wierszy=30,
            kolumn=3,
            nazwy_kolumn={2: "dni"},
            warunek_wierszy=lambda w: (
                w[0][0] in ("Hiikar", "Hikar") and str(w[0][1]) == "2020-07-12" and float(w[0][2] or 0) > 0,
                f"pierwszy rekord: {w[0]}",
            ),
        ),
        zapytanie_jak_wzor(
            4, "SELECT pseudonim, data_zdobycia, DATEDIFF(CURDATE(), data_zdobycia) FROM zawodnicy WHERE tytul != ''"
        ),
    ),
)

# Strona systemy.html
S = "systemy.html"
b_header = blok(S, selektor="header")
b_footer = blok(S, selektor="footer")
b_lewy = blok(S, zawiera_selektor="table")
b_srodek = blok(S, zawiera_selektor="input")
b_prawy = blok(S, zawiera_selektor="dl")
PRZYCISK = "button, input[type=button], input[type=submit]"


def _przelicz(liczba):
    """Wpisuje liczbę, klika przycisk i zwraca blok środkowy po działaniu skryptu."""
    s = uruchom_js(S, [("wpisz", "input:not([type=button]):not([type=submit])", liczba), ("klik", PRZYCISK)])
    return blok(s, zawiera_selektor="input") if s.blad is None else ElementRef(s, None, "blok środkowy")


# 537 - przykład z ilustracji 5; pozostałe liczby mają pełne bloki albo tylko jeden blok
PRZYKLADY = [(_przelicz(liczba), binarna) for liczba, binarna in ((537, "10 0001 1001"), (2024, "111 1110 1000"), (240, "1111 0000"), (5, "101"))]


def _wyniki(wzorzec):
    """Czy dla każdej liczby pod przyciskiem, w paragrafie, jest tekst pasujący do wzorca(liczba binarna)?"""
    return wszystkie(
        *(
            wszystkie(js_bez_bledow(b.strona), html_tekst(b, "p", w), html_tekst_po(b, PRZYCISK, w))
            for b, w in ((b, re.compile(wzorzec(binarna))) for b, binarna in PRZYKLADY)
        )
    )


def _bez_odstepow(binarna):
    return r"(?<![01])" + r"\s*".join(binarna.replace(" ", "")) + r"(?!\s*[01])"


# R.2 Wygląd witryny internetowej
kryterium(
    "R.2.1",
    "cyfry.gif: 200x200 px, przezroczystość, animacja cyfr 0-F (16 klatek), czas klatki 750 ms",
    wszystkie(
        obraz("cyfry.gif", 200, 200, przezroczyste=True, klatki=16, czas_klatki=750, czas_tolerancja=10, format="GIF"),
        _klatki_kolejno(),
    ),
)
kryterium("R.2.2", "2.png: cyfra niebieska, odwrócona w poprawną stronę, tło przezroczyste", _cyfra_2())
kryterium(
    "R.2.3",
    "systemy.html: HTML5, lang='pl', kodowanie, tytuł 'Systemy liczbowe', head i body",
    wszystkie(plik_istnieje(S), html5(S), html_tytul(S, "Systemy liczbowe")),
)
kryterium(
    "R.2.4",
    "Semantyczny podział: header, bloki lewy, środkowy i prawy, footer",
    wszystkie(
        html_semantyczne(S, ["header", "footer"]),
        (b_lewy.tag is not None and b_srodek.tag is not None and b_prawy.tag is not None and len({id(b_lewy.tag), id(b_srodek.tag), id(b_prawy.tag)}) == 3, "brak trzech osobnych bloków: lewego, środkowego i prawego"),
    ),
)
kryterium(
    "R.2.5",
    "h1 'Pozycyjne systemy liczbowe' w nagłówku, h2 'Słowniczek' w bloku prawym, paragraf w stopce",
    wszystkie(html_tekst(b_header, "h1", "Pozycyjne systemy liczbowe"), html_tekst(b_prawy, "h2", "Słowniczek"), html_podpis(b_footer, "p", "Stronę opracował:")),
)
kryterium(
    "R.2.6",
    "W bloku lewym tabela o 3 kolumnach i 7 wierszach z cyframi A-F, ich odpowiednikami binarnymi i dziesiętnymi",
    wszystkie(
        html_tabela(b_lewy, wierszy=7, kolumn=3, wymagaj_td=True),
        html_wiersze_tabeli(
            b_lewy,
            [("A", "1010", "10"), ("B", "1011", "11"), ("C", "1100", "12"), ("D", "1101", "13"), ("E", "1110", "14"), ("F", "1111", "15")],
        ),
    ),
)
kryterium(
    "R.2.7",
    "Pierwszy wiersz tabeli zawiera komórki nagłówkowe th",
    (b_lewy.tag is not None and b_lewy.tag.find("tr") is not None and len(b_lewy.tag.find("tr").find_all("th")) == 3, "pierwszy wiersz tabeli nie zawiera 3 komórek <th>"),
)
kryterium(
    "R.2.8",
    "W bloku prawym jedna lista definicji <dl> z terminami (dt) 'Binarny', 'Decymalny', 'Heksadecymalny' i ich znaczeniami (dd)",
    wszystkie(
        html_element(b_prawy, "dl", dokladnie=1),
        html_wartosci(b_prawy, "dl dt", ["Binarny", "Decymalny", "Heksadecymalny"], kolejnosc=False),
        html_wartosci(b_prawy, "dl dd", [re.compile(r"\w{3}")] * 3, tylko_te=False),
    ),
)
kryterium("R.2.9", "W bloku nagłówkowym animacja z alt='Cyfry szesnastkowe'", html_atrybut(b_header, "img[src='cyfry.gif']", "alt", "Cyfry szesnastkowe"))
kryterium(
    "R.2.10",
    "W bloku środkowym pole edycyjne i przycisk 'Przelicz na binarny'",
    wszystkie(
        html_element(b_srodek, "input"),
        ktorykolwiek(
            html_tekst(b_srodek, "button", "Przelicz na binarny"),
            html_atrybut(b_srodek, "input[type=button], input[type=submit]", "value", "Przelicz na binarny", tolerancyjnie=True),
        ),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(S, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "Kliknięcie napisu 'Heksadecymalny' otwiera https://szesnastkowy_system_liczbowy.pl",
    html_link(S, href="https://szesnastkowy_system_liczbowy.pl", tekst="Heksadecymalny"),
)
kryterium("R.3.4", "Pole edycyjne typu numerycznego", html_element(b_srodek, "input[type=number]"))
kryterium("R.3.5", "Pole edycyjne: placeholder 'Wpisz liczbę dziesiętną'", html_atrybut(b_srodek, "input", "placeholder", "Wpisz liczbę dziesiętną", tolerancyjnie=True))
kryterium("R.3.6", "Dla przycisku zdarzenie wciśnięcia uruchamia funkcję skryptu", html_zdarzenie(S, selektor=PRZYCISK, zdarzenie="onclick", istnieje_funkcja=True))
kryterium("R.3.7", "Numer zdającego w znaczniku <em>", html_podpis(b_footer, "p", "Stronę opracował:", "em"))

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "Ciało strony: font-family Georgia, kolor czcionki biały",
    ktorykolwiek(
        wszystkie(css("styl.css", "body", "font-family", "Georgia"), css("styl.css", "body", "color", "white")),
        wszystkie(css("styl.css", "*", "font-family", "Georgia"), css("styl.css", "*", "color", "white")),
        wszystkie(css("styl.css", "html", "font-family", "Georgia"), css("styl.css", "html", "color", "white")),
    ),
)
kryterium(
    "R.4.2",
    "Tło: nagłówek i stopka #824555, lewy #A26475, środkowy #824555, prawy #A26470",
    wszystkie(
        css_dla("styl.css", b_header, "background-color", "#824555"),
        css_dla("styl.css", b_footer, "background-color", "#824555"),
        css_dla("styl.css", b_lewy, "background-color", "#A26475"),
        css_dla("styl.css", b_srodek, "background-color", "#824555"),
        css_dla("styl.css", b_prawy, "background-color", "#A26470"),
    ),
)
kryterium(
    "R.4.3",
    "Wysokość 350px: lewy, środkowy, prawy",
    wszystkie(css_dla("styl.css", b_lewy, "height", "350px"), css_dla("styl.css", b_srodek, "height", "350px"), css_dla("styl.css", b_prawy, "height", "350px")),
)
kryterium(
    "R.4.4",
    "Szerokość: lewy i środkowy 30%, prawy 40%; obraz 50px",
    wszystkie(
        css_dla("styl.css", b_lewy, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_srodek, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "width", "40%", akceptuj_flex_grid=True),
        css("styl.css", "img", "width", "50px"),
    ),
)
kryterium(
    "R.4.5",
    "Padding: nagłówek i stopka 20px; td i th 5px; dt jedynie padding-top 20px",
    wszystkie(
        css_dla("styl.css", b_header, "padding", "20px"),
        css_dla("styl.css", b_footer, "padding", "20px"),
        css("styl.css", "td", "padding", "5px"),
        css("styl.css", "th", "padding", "5px"),
        css_jedynie("styl.css", b_prawy, "padding", {"top": "20px"}, selektor_html="dt", wszystkie=True),
    ),
)
kryterium(
    "R.4.6",
    "Margin 10px dla selektorów table, p oraz dt",
    wszystkie(css("styl.css", "table", "margin", "10px"), css("styl.css", "p", "margin", "10px"), css("styl.css", "dt", "margin", "10px")),
)
kryterium("R.4.7", "Obraz: float left", css("styl.css", "img", "float", "left"))
kryterium(
    "R.4.8",
    "Komórki td i th: obramowanie 3px solid #824555",
    wszystkie(css("styl.css", "td", "border", "3px solid #824555"), css("styl.css", "th", "border", "3px solid #824555")),
)
kryterium(
    "R.4.9",
    "text-align center: nagłówek i stopka",
    wszystkie(css_dla("styl.css", b_header, "text-align", "center"), css_dla("styl.css", b_footer, "text-align", "center")),
)
kryterium("R.4.10", "Blok prawy: overflow auto", ktorykolwiek(css_dla("styl.css", b_prawy, "overflow", "auto"), css_dla("styl.css", b_prawy, "overflow-y", "auto")))

# R.5 Skrypt JavaScript (arkusz nie podaje nazwy pliku: może to być dowolny plik .js albo skrypt w pliku systemy.html)
kryterium(
    "R.5.1",
    "Skrypt JavaScript istnieje, jest podpięty i zawiera instrukcje",
    wszystkie(html_skrypt(S), js_istnieje(S)),
)
kryterium(
    "R.5.2",
    "Skrypt pobiera dane z pola edycyjnego (np. getElementById z id pola)",
    wszystkie(js_zawiera(S, r"\.value(AsNumber)?\b", regex=True), js_bez_bledow(PRZYKLADY[0][0].strona)),
)
kryterium("R.5.3", "Skrypt przelicza liczbę dziesiętną na binarną (537, 2024, 240 i 5)", _wyniki(_bez_odstepow))
kryterium(
    "R.5.4",
    "Wynik wyświetlany pod przyciskiem w paragrafie",
    wszystkie(*(wszystkie(html_tekst(b, "p", w), html_tekst_po(b, PRZYCISK, w)) for b, w in ((b, re.compile("[01]")) for b, _ in PRZYKLADY))),
)
kryterium(
    "R.5.5",
    "Liczba binarna wyświetlana w 4-cyfrowych blokach oddzielonych spacją, od prawej strony (537 to 10 0001 1001)",
    _wyniki(lambda binarna: rf"(?<![01])(?<![01] ){binarna}(?! ?[01])"),
)
kryterium(
    "R.5.6",
    "Na końcu liczby binarnej w indeksie dolnym (sub): '(2)'",
    wszystkie(html_tekst(PRZYKLADY[0][0], "p sub", "(2)", dokladnie=True), html_tekst(PRZYKLADY[0][0], "p", re.compile(r"[01]\s*\(2\)$"))),
)
kryterium("R.5.7", "Zastosowana zmienna lub funkcja o znaczącej nazwie", js_funkcja(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
