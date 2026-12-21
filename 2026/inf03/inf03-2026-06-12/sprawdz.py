import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *
from PIL import ImageOps, ImageStat

start("inf03-2026-06-12", baza="rowery", bez_komentarzy=True)


def _obrocony_1jpg():
    """1.jpg odbity w pionie (góra-dół, jak na ilustracji 2 – rower stoi na kołach) i przeskalowany do 400x306 px."""
    ok, powod = plik_istnieje("1.jpg")
    if not ok:
        return False, powod
    oryginal = sprawdzarka._stan.folder_materialow / "1.jpg"
    if not oryginal.is_file():
        return False, "brak oryginału materialy/1.jpg do porównania"
    wynik_im = Image.open(sprawdzarka._stan.folder_rozwiazania / "1.jpg").convert("L")
    wzor = Image.open(oryginal).convert("L").resize(wynik_im.size)

    def roznica(a, b):
        d = ImageChops.difference(a.resize((64, 48)), b.resize((64, 48)))
        return ImageStat.Stat(d).mean[0]

    r_pion = roznica(wynik_im, ImageOps.flip(wzor))
    inne = [wzor, ImageOps.mirror(wzor), wzor.rotate(180)]
    if r_pion >= min(roznica(wynik_im, i) for i in inne):
        return False, "1.jpg nie jest odbity w pionie (rower ma stać na kołach jak na ilustracji 2)"
    return True, ""


# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy rowery udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: model, rozmiar_ramy, rozmiar_kol, kolor, cena rowerów górskich o cenie <= 4500 (9 rekordów)",
    wszystkie(
        zapytanie(1, wierszy=9, kolumn=5, warunek_wierszy=lambda w: (
            {"Fuse Comp 22", "Rockhopper Comp 22", "Marlin 5", "Roscoe 6"} <= {r[0] for r in w},
            "w wyniku brak modeli Fuse Comp 22, Rockhopper Comp 22, Marlin 5, Roscoe 6")),
        zapytanie_jak_wzor(
            1,
            "SELECT model, rozmiar_ramy, rozmiar_kol, kolor, cena FROM rowery WHERE typ = 'górski' AND cena <= 4500",
            przed="UPDATE rowery SET cena = 4500 WHERE id = 3",  # cena graniczna
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: producent i min/średnia/max cena (aliasy najtańszy, średnia cena, najdroższy), 6 wierszy",
    wszystkie(
        zapytanie(
            2,
            wierszy=6,
            kolumn=4,
            nazwy_kolumn={1: "najtańszy", 2: "średnia cena", 3: "najdroższy"},
            sql_zawiera=r"GROUP\s+BY",
        ),
        zapytanie_jak_wzor(
            2,
            [
                f"SELECT producenci.nazwa, MIN(cena), {srednia}, MAX(cena) FROM rowery "
                "JOIN producenci ON producenci.id = rowery.producent_id GROUP BY producenci.nazwa"
                # średnia może być podana z dowolną dokładnością
                for srednia in (
                    "AVG(cena)", "ROUND(AVG(cena), 2)", "ROUND(AVG(cena), 1)", "ROUND(AVG(cena))", "FLOOR(AVG(cena))", "CEIL(AVG(cena))"
                )
            ],
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: id, model, typ, rozmiar_kol rowerów carbon w rozmiarze ramy L (7 wierszy: id 5, 7, 13, 16, 18, 29, 52)",
    wszystkie(
        zapytanie(
            3,
            wierszy=7,
            kolumn=4,
            warunek_wierszy=lambda w: (
                sorted(int(r[0]) for r in w) == [5, 7, 13, 16, 18, 29, 52], f"id: {sorted(r[0] for r in w)}"
            ),
        ),
        zapytanie_jak_wzor(
            3, "SELECT id, model, typ, rozmiar_kol FROM rowery WHERE model LIKE '%Carbon%' AND rozmiar_ramy = 'L'"
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: obniżka ceny rowerów gravel o 25% (zmienionych 5 wierszy)",
    wszystkie(
        zapytanie(4, sql_zawiera=r"UPDATE\s+`?rowery`?"),
        (sprawdzarka._stan.wyniki_zapytan.get(4, {}).get("zmieniono") == 5, "zapytanie 4 nie zmieniło 5 wierszy"),
        zapytanie_jak_wzor(4, "UPDATE rowery SET cena = cena * 0.75 WHERE typ = 'gravel'"),
    ),
)

# Strona index.html
S = "index.html"
b_header = blok(S, selektor="header")
b_main = blok(S, selektor="main")
b_aside = blok(S, selektor="aside")
b_f1 = blok(S, selektor="footer", indeks=0)
b_f2 = blok(S, selektor="footer", indeks=1)

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "1.jpg obrócony wzdłuż osi pionowej i przeskalowany do szerokości 400 px (wysokość 306 px ±5)",
    wszystkie(obraz("1.jpg", 400, 306, tolerancja=5), _obrocony_1jpg()),
)
kryterium(
    "R.2.2",
    "index.html: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    wszystkie(plik_istnieje(S), html5(S, wymagaj_charset=False, wymagaj_head_body=False)),
)
kryterium("R.2.3", "W head kodowanie znaków i tytuł 'Salon rowerowy'", wszystkie(html5(S, wymagaj_lang=False), html_tytul(S, "Salon rowerowy")))
kryterium(
    "R.2.4",
    "Semantyczny podział: header, main, aside, footer, footer",
    wszystkie(html_semantyczne(S, ["header", "main", "aside", "footer"]), html_element(S, "footer", dokladnie=2)),
)
kryterium(
    "R.2.5",
    "h1 'Dobierz rozmiar ramy roweru do wzrostu' i h2 w głównym, h1 'Polecane firmy' i p w bocznym, h4 w stopce",
    wszystkie(
        html_tekst(b_main, "h1", "Dobierz rozmiar ramy roweru do wzrostu"),
        ktorykolwiek(html_tekst(b_main, "h2", "Wybierz rodzaj roweru"), html_tekst(b_main, "h2", "Podaj swój wzrost")),
        html_tekst(b_aside, "h1", "Polecane firmy"),
        html_element(b_aside, "p"),
        ktorykolwiek(html_tekst(S, "footer h4", "Oferowane typy rowerów"), html_tekst(S, "footer h4", "Informacje")),
    ),
)
kryterium(
    "R.2.6",
    "W bloku głównym: 3 pola opcji, 3 etykiety, pole zakresu (range), pole edycyjne i przycisk 'Sprawdź'",
    wszystkie(
        html_element(b_main, "input[type=radio]", dokladnie=3),
        html_element(b_main, "label", dokladnie=3),
        html_element(b_main, "input[type=range]"),
        html_element(b_main, "input[type=number], input[type=text], input:not([type])"),
        html_tekst(b_main, "button, input[type=button], input[type=submit]", "Sprawdź") if b_main.tag is not None and b_main.tag.select("button")
        else html_przycisk_submit(b_main, selektor_rodzica=None, tekst="Sprawdź"),
    ),
)
kryterium(
    "R.2.7",
    "W bloku nagłówkowym pięć różnych obrazów z alt='rower'",
    wszystkie(
        html_element(b_header, "img", dokladnie=5),
        (
            b_header.tag is not None and len({i.get("src") for i in b_header.tag.select("img")}) == 5,
            "obrazy w nagłówku nie są różne",
        ),
        (
            b_header.tag is not None and all(normalizuj_tekst(i.get("alt")) == "rower" for i in b_header.tag.select("img")),
            "nie wszystkie obrazy mają alt='rower'",
        ),
    ),
)
kryterium(
    "R.2.8",
    "W stopce dwie listy punktowane; druga zagnieżdżona w pierwszym <li> pierwszej",
    wszystkie(
        html_element(S, "footer ul", dokladnie=2),
        html_element(S, "footer ul > li:first-child > ul"),
    ),
)
_tabela_stopki = blok(S, selektor="footer table")
_komorki_1w = _tabela_stopki.tag.select("tr:first-child td") if _tabela_stopki.tag is not None else []
kryterium(
    "R.2.9",
    "W stopce tabela 2x2 (table, tr, td); w drugiej komórce pierwszego wiersza numer zdającego",
    wszystkie(
        html_tabela(S, selektor="footer table", wierszy=2, kolumn=2, wymagaj_td=True),
        (len(_komorki_1w) == 2 and bool(_komorki_1w[1].get_text(strip=True)), "druga komórka pierwszego wiersza jest pusta"),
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
    "Dla przycisku zdarzenie wciśnięcia lub dla pola zakresu zdarzenie zmiany wartości uruchamia funkcję skryptu",
    ktorykolwiek(
        *(
            html_zdarzenie(S, selektor=selektor, zdarzenie=zdarzenie, plik_js="skrypt.js", istnieje_funkcja=True)
            for selektor, zdarzenie in (
                ("button, input[type=button], input[type=submit]", "onclick"),
                ("input[type=range]", "oninput"),
                ("input[type=range]", "onchange"),
            )
        ),
    ),
)
kryterium(
    "R.3.4",
    "Pierwsze pole opcji zaznaczone domyślnie; pola opcji zgrupowane (jedno wybrane naraz)",
    (
        b_main.tag is not None
        and len(b_main.tag.select("input[type=radio]")) >= 1
        and b_main.tag.select("input[type=radio]")[0].has_attr("checked")
        and len({r.get("name") for r in b_main.tag.select("input[type=radio]")}) == 1
        and None not in {r.get("name") for r in b_main.tag.select("input[type=radio]")},
        "pierwsze pole opcji nie jest zaznaczone lub pola nie mają wspólnego name",
    ),
)
kryterium(
    "R.3.5",
    "Pole range: min=100, max=220, value=150",
    wszystkie(
        html_atrybut(b_main, "input[type=range]", "min", "100"),
        html_atrybut(b_main, "input[type=range]", "max", "220"),
        html_atrybut(b_main, "input[type=range]", "value", "150"),
    ),
)
kryterium(
    "R.3.6",
    "Pole edycyjne typu number z wartością domyślną 150",
    wszystkie(html_element(b_main, "input[type=number]"), html_atrybut(b_main, "input[type=number]", "value", "150")),
)
kryterium(
    "R.3.7",
    "Przynajmniej jedno pole ma powiązaną etykietę (label z for i id lub zagnieżdżenie)",
    (
        b_main.tag is not None
        and any(
            (l.get("for") and b_main.tag.find(id=l["for"]) is not None) or l.find("input")
            for l in b_main.tag.select("label")
        ),
        "żadna etykieta nie jest powiązana z polem",
    ),
)
kryterium("R.3.8", "Przynajmniej jedna etykieta ma podpowiedź (atrybut title)", html_atrybut(b_main, "label", "title"))
kryterium(
    "R.3.9",
    "Etykieta lub przycisk w bloku głównym ma klasę klasa_etykiety",
    html_element(b_main, "label.klasa_etykiety, button.klasa_etykiety"),
)
kryterium(
    "R.3.10",
    "Paragraf w bloku bocznym ma dwie klasy: logo1+prawa, logo1+srodek lub logo2+prawa",
    (
        b_aside.tag is not None
        and any(
            {"logo1", "prawa"} <= set(p.get("class") or [])
            or {"logo1", "srodek"} <= set(p.get("class") or [])
            or {"logo2", "prawa"} <= set(p.get("class") or [])
            for p in b_aside.tag.select("p")
        ),
        "żaden paragraf w bloku bocznym nie ma wymaganej pary klas",
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "Tło: nagłówek biały, dwa bloki stopki #02220a; kolor czcionki stopek biały",
    wszystkie(
        css_dla("styl.css", b_header, "background-color", "white"),
        css_dla("styl.css", b_f1, "background-color", "#02220a"),
        css_dla("styl.css", b_f2, "background-color", "#02220a"),
        css_dla("styl.css", b_f1, "color", "white"),
        css_dla("styl.css", b_f2, "color", "white"),
    ),
)
kryterium(
    "R.4.2",
    "Szerokość: body 80%, główny 60%, boczny 20%, stopki 50%, img 16%; wysokość: nagłówek 200px, główny i boczny 650px, stopki 170px",
    wszystkie(
        css("styl.css", "body", "width", "80%"),
        css_dla("styl.css", b_main, "width", "60%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_aside, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_f1, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_f2, "width", "50%", akceptuj_flex_grid=True),
        css("styl.css", "img", "width", "16%"),
        css_dla("styl.css", b_header, "height", "200px"),
        css_dla("styl.css", b_main, "height", "650px"),
        css_dla("styl.css", b_aside, "height", "650px"),
        css_dla("styl.css", b_f1, "height", "170px"),
        css_dla("styl.css", b_f2, "height", "170px"),
    ),
)
kryterium(
    "R.4.3",
    "text-align: nagłówek i .srodek center, .prawa right",
    wszystkie(
        css_dla("styl.css", b_header, "text-align", "center"),
        css("styl.css", ".srodek", "text-align", "center"),
        css("styl.css", ".prawa", "text-align", "right"),
    ),
)
kryterium(
    "R.4.4",
    "Padding: główny jedynie lewy i prawy 2%, obrazy 3px; margin: body auto, obrazy 8px, główny i boczny jedynie górny 200px",
    wszystkie(
        css_jedynie("styl.css", b_main, "padding", {"left": "2%", "right": "2%"}),
        css("styl.css", "img", "padding", "3px"),
        css("styl.css", "body", "margin", "auto"),
        css("styl.css", "img", "margin", "8px"),
        css_jedynie("styl.css", b_main, "margin", {"top": "200px"}),
        css_jedynie("styl.css", b_aside, "margin", {"top": "200px"}),
    ),
)
kryterium(
    "R.4.5",
    "Blok nagłówkowy: position fixed, top 0",
    wszystkie(css_dla("styl.css", b_header, "position", "fixed"), css_dla("styl.css", b_header, "top", "0")),
)
kryterium("R.4.6", "Blok boczny: box-shadow 0px 0px 100px #02220a", css_dla("styl.css", b_aside, "box-shadow", "0 0 100px #02220a"))
kryterium(
    "R.4.7",
    "Obrazy: border-radius 50%; ul: brak punktora",
    wszystkie(
        css("styl.css", "img", "border-radius", "50%"),
        ktorykolwiek(css("styl.css", "ul", "list-style-type", "none"), css("styl.css", "ul", "list-style", "none")),
    ),
)
kryterium(
    "R.4.8",
    ".logo1: font-size 50px, uppercase, pochylenie; .logo2: font-size 30px, podkreślenie, Impact",
    wszystkie(
        css("styl.css", ".logo1", "font-size", "50px"),
        css("styl.css", ".logo1", "text-transform", "uppercase"),
        css("styl.css", ".logo1", "font-style", ["italic", "oblique"]),
        css("styl.css", ".logo2", "font-size", "30px"),
        css("styl.css", ".logo2", "text-decoration", "underline"),
        css("styl.css", ".logo2", "font-family", "Impact"),
    ),
)
_cechy_etykiety = [
    css("styl.css", ".klasa_etykiety", "width", "18%"),
    css("styl.css", ".klasa_etykiety", "height", "60px"),
    css("styl.css", ".klasa_etykiety", "line-height", "60px"),
    css("styl.css", ".klasa_etykiety", "display", "inline-block"),
    css("styl.css", ".klasa_etykiety", "background-color", "#02220a"),
    css("styl.css", ".klasa_etykiety", "color", "white"),
    css("styl.css", ".klasa_etykiety", "text-align", "center"),
    css("styl.css", ".klasa_etykiety", "overflow", "hidden"),
]
kryterium(
    "R.4.9",
    ".klasa_etykiety: wystarczy 5 cech z 8 (width 18%, height 60px, line-height 60px, inline-block, tło #02220a, biały kolor, text-align center, overflow hidden)",
    (
        sum(1 for r in _cechy_etykiety if r[0]) >= 5,
        f"spełnione tylko {sum(1 for r in _cechy_etykiety if r[0])} z 8 cech, wymagane 5",
    ),
)
kryterium("R.4.10", ".klasa_etykiety:hover: tło ForestGreen", css("styl.css", ".klasa_etykiety:hover", "background-color", "ForestGreen"))

# R.5 Skrypt JavaScript
kryterium("R.5.1", "Skrypt JavaScript istnieje, jest podpięty i zawiera instrukcje", wszystkie(js_istnieje("skrypt.js"), html_skrypt(S, "skrypt.js")))
kryterium("R.5.2", "Zastosowana zmienna lub funkcja o znaczącej nazwie", js_funkcja("skrypt.js"))
kryterium("R.5.3", "Skrypt pobiera dane z przynajmniej jednej kontrolki", js_zawiera("skrypt.js", r"\.value\b|\.checked\b", regex=True))
s_suwak = uruchom_js(S, [("wpisz", "main input[type=range]", 187)])
kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla w polu edycyjnym wartość pobraną z suwaka (sprawdzone dla 187)",
    wszystkie(js_bez_bledow(s_suwak), html_atrybut(s_suwak, "main input[type=number]", "value", "187")),
)
kryterium("R.5.5", "Sprawdzone dla przynajmniej jednego pola radio czy jest wybrane (checked)", js_zawiera("skrypt.js", r"\.checked\b|:checked", regex=True))
_WZROST = 220
_PRZYCISK = "main button, main input[type=button], main input[type=submit]"
_WYNIK = r"Zalecany rozmiar ramy to:\s*(\d+(?:[.,]\d+)?)\s*cali"
s_rama = uruchom_js(
    S,
    [
        ("wpisz", "main input[type=range]", _WZROST),
        ("wpisz", "main input[type=number]", _WZROST),
        *(
            krok
            for nr in range(3)
            for krok in (
                ("zaznacz", ("main input[type=radio]", nr)),
                ("klik", _PRZYCISK, "Sprawdź"),
                ("js", f"document.body.dataset.rama{nr} = document.querySelector('main').textContent"),
            )
        ),
    ],
)


def _rozmiary(warunek, powod):
    """Sprawdza rozmiar ramy (tekst) wyświetlony dla kolejnych pól radio: warunek(rozmiar, dokładna wartość)."""
    if s_rama.blad:
        return False, s_rama.blad
    for nr, wspolczynnik in enumerate((0.26, 0.3, 0.28)):
        znalezione = re.findall(_WYNIK, s_rama.soup.body[f"data-rama{nr}"], re.I)
        dokladny = _WZROST * wspolczynnik / 2.54
        if not znalezione:
            return False, f"dla pola radio nr {nr + 1} nie wyświetlono rozmiaru ramy"
        if not warunek(znalezione[-1], dokladny):
            return False, f"dla pola radio nr {nr + 1} i wzrostu {_WZROST} wyświetlono {znalezione[-1]} ({powod} {dokladny:.2f})"
    return True, ""


kryterium(
    "R.5.6",
    "Skrypt 2: wzrost * 0.26 / 0.3 / 0.28 dla pierwszego, drugiego i trzeciego radio, następnie / 2.54",
    wszystkie(
        js_bez_bledow(s_rama),
        _rozmiary(lambda r, dokladny: abs(float(r.replace(",", ".")) - dokladny) < 1, "z wzoru wychodzi"),
    ),
)
kryterium(
    "R.5.7",
    "Skrypt 2 zaokrągla obliczony rozmiar do liczby całkowitej",
    _rozmiary(lambda r, dokladny: r.isdigit(), "bez zaokrąglenia:"),
)
kryterium(
    "R.5.8",
    "Skrypt 2 wyświetla pod przyciskiem 'Zalecany rozmiar ramy to: <rozmiar> cali'",
    html_tekst_po(s_rama, _PRZYCISK, re.compile(_WYNIK, re.I)),
)
kryterium("R.5.9", "Skrypt 3 tworzy obiekt typu Date", js_zawiera("skrypt.js", r"new\s+Date\s*\(", regex=True))
_dzien, _miesiac, _rok = time.localtime()[2], time.localtime()[1], time.localtime()[0]
_dzisiaj = re.compile(
    rf"(?<!\d)(0?{_dzien}[.\-/] ?0?{_miesiac}[.\-/] ?{_rok}|{_rok}[.\-/]0?{_miesiac}[.\-/]0?{_dzien})(?!\d)"
)
s_start = uruchom_js(S)
kryterium(
    "R.5.10",
    "Skrypt 3 po załadowaniu strony wyświetla w stopce aktualną datę",
    wszystkie(
        js_bez_bledow(s_start),
        nie_(html_tekst(S, "footer", _dzisiaj), "data jest wpisana na stałe w HTML"),
        html_tekst(s_start, "footer", _dzisiaj),
    ),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
