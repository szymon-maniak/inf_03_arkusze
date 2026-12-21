import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2026-06-03", baza="sklep", bez_komentarzy=True)


def _przyciety_do_krawedzi(nazwa, tol=3):
    """Obraz PNG z przezroczystym tłem, przycięty do krawędzi (widoczne piksele sięgają brzegów)."""
    ok, powod = plik_istnieje(nazwa)
    if not ok:
        return False, powod
    im = Image.open(sprawdzarka._stan.folder_rozwiazania / nazwa).convert("RGBA")
    alfa = im.getchannel("A")
    if alfa.getextrema()[0] != 0:
        return False, f"{nazwa}: brak przezroczystego tła"
    bbox = alfa.point(lambda a: 255 if a > 0 else 0).getbbox()
    w, h = im.size
    if bbox is None or bbox[0] > tol or bbox[1] > tol or w - bbox[2] > tol or h - bbox[3] > tol:
        return False, f"{nazwa}: grafika nie jest przycięta do krawędzi fotela (kadr {bbox}, rozmiar {w}x{h})"
    return True, ""


# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy sklep udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa, styl, cena nowych mebli o cenie <= 1000, rosnąco po cenie (3 wiersze: 700, 800, 1000)",
    wszystkie(
        zapytanie(1, wierszy=3, kolumn=3, warunek_wierszy=lambda w: (
            [float(r[2]) for r in w] == [700, 800, 1000], f"ceny: {[r[2] for r in w]}, oczekiwano 700, 800, 1000")),
        zapytanie_jak_wzor(
            1,
            "SELECT nazwa, styl, cena FROM meble WHERE czyNowy = 1 AND cena <= 1000 ORDER BY cena",
            # używany mebel za 800 zł - w danych z arkusza wszystkie tanie meble są nowe
            przed="UPDATE meble SET czyNowy = 0 WHERE idMeble = 9",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: widok komody (jedynie idMeble, nazwa, kategoria, cena) dla kategorii 3 (5 rekordów o id 4-8)",
    wszystkie(
        zapytanie(2, sql_zawiera=r"CREATE\s+(OR\s+REPLACE\s+)?VIEW\s+`?komody`?"),
        sql_sprawdz(
            "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'komody'",
            wszystkie_wiersze=[("idMeble",), ("nazwa",), ("kategoria",), ("cena",)],
            kolejnosc=False,
        ),
        sql_sprawdz(
            "SELECT idMeble, nazwa, kategoria, cena FROM komody ORDER BY idMeble",
            wierszy=5,
            warunek_wierszy=lambda w: ([int(r[0]) for r in w] == [4, 5, 6, 7, 8], f"id w widoku: {[r[0] for r in w]}"),
        ),
        zapytanie_jak_wzor(
            2,
            "CREATE VIEW komody AS SELECT idMeble, nazwa, kategoria, cena FROM meble WHERE kategoria = 3",
            # fotel przeniesiony do kategorii 3 - sprawdza warunek na kategorii, a nie na nazwie lub id
            przed="UPDATE meble SET kategoria = 3 WHERE idMeble = 9",
            kontrola="SELECT idMeble, nazwa, kategoria, cena FROM komody",
        ),
    ),
)
kryterium("R.1.5", "W zapytaniu 3 zastosowano widok komody", zapytanie(3, sql_zawiera=r"\bFROM\s+`?komody`?"))
kryterium(
    "R.1.6",
    "Zapytanie 3: aliasy 'Średnia cena komód', 'Minimalna', 'Maksymalna'; wartości 2180, 700, 4000",
    zapytanie(
        3,
        wierszy=1,
        kolumn=3,
        nazwy_kolumn=["Średnia cena komód", "Minimalna", "Maksymalna"],
        pierwszy_wiersz=(2180, 700, 4000),
    ),
)
kryterium(
    "R.1.7",
    "Zapytanie 4: usunięcie klienta Tomasz Nowak (w tabeli klienci zostają 2 rekordy)",
    wszystkie(
        zapytanie(4, sql_zawiera=r"DELETE\s+FROM\s+`?klienci`?"),
        sql_sprawdz(
            "SELECT imie, nazwisko FROM klienci",
            wszystkie_wiersze=[("Anna", "Kowalska"), ("Julita", "Nowakowska")],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            4,
            "DELETE FROM klienci WHERE imie = 'Tomasz' AND nazwisko = 'Nowak'",
            # klienci z tym samym imieniem albo nazwiskiem - sprawdza oba warunki
            przed="INSERT INTO klienci (imie, nazwisko) VALUES ('Tomasz', 'Kowal'), ('Ewa', 'Nowak'), ('Tomasz', 'Nowak')",
        ),
    ),
)

# Strony
s_kp = "kartaProduktu.html"
b_header = blok(s_kp, selektor="header")
b_main = blok(s_kp, selektor="main")
b_section = blok(s_kp, selektor="main section")
b_article = blok(s_kp, selektor="main article")
b_footer = blok(s_kp, selektor="footer")
b_okno = blok(s_kp, zawiera_selektor="span", zawiera_tekst="×")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "Grafiki fotel1.png, fotel2.png, fotel3.png; przynajmniej jedna przycięta do krawędzi fotela, z przezroczystym tłem",
    wszystkie(
        pliki_istnieja("fotel1.png", "fotel2.png", "fotel3.png"),
        ktorykolwiek(*(_przyciety_do_krawedzi(f"fotel{i}.png") for i in (1, 2, 3))),
    ),
)
kryterium(
    "R.2.2",
    "Pliki kartaProduktu.html i sklep.html; w kartaProduktu.html <!DOCTYPE HTML> i lang='pl'",
    wszystkie(pliki_istnieja(s_kp, "sklep.html"), html5(s_kp, wymagaj_charset=False, wymagaj_head_body=False)),
)
kryterium(
    "R.2.3",
    "W head kodowanie znaków i tytuł 'Fotel'",
    wszystkie(html5(s_kp, wymagaj_lang=False), html_tytul(s_kp, "Fotel")),
)
kryterium(
    "R.2.4",
    "Semantyczny podział: header, main -> section + article, footer",
    wszystkie(
        html_semantyczne(s_kp, ["header", "main", "section", "article", "footer"]),
        html_element(b_main, "section"),
        html_element(b_main, "article"),
    ),
)
kryterium(
    "R.2.5",
    "h1 'Sklep meblowy' w nagłówku, h2 'Żółty Fotel' i dwa paragrafy w artykule, p w stopce",
    wszystkie(
        html_tekst(b_header, "h1", "Sklep meblowy"),
        html_tekst(b_article, "h2", "Żółty Fotel"),
        # treść z pliku opisFotel.txt (paragrafy z przyciskiem i odnośnikiem to nie opis)
        html_wartosci(b_article, "p", ["w trzech wariantach", "bezpłatną dostawę"], dokladnie=False, tylko_te=False),
        html_podpis(b_footer, "p", "Autor strony:"),
    ),
)
kryterium(
    "R.2.6",
    "W sekcji cztery obrazy: fotel1.png (alt 'fotel') i trzy miniatury fotel1.png, fotel2.png, fotel3.png (alt 'miniatura')",
    wszystkie(
        html_znacznik(b_section, "img", {"src": "fotel1.png", "alt": "fotel"}),
        *(html_znacznik(b_section, "img", {"src": f"fotel{i}.png", "alt": "miniatura"}) for i in (1, 2, 3)),
    ),
)
kryterium(
    "R.2.7",
    "W artykule lista rozwijana (wariant 1-3) i przycisk 'KUP TERAZ'",
    wszystkie(
        html_wartosci(b_article, "select option", ["wariant 1", "wariant 2", "wariant 3"]),
        html_tekst(b_article, "button, input[type=button], input[type=submit]", "KUP TERAZ")
        if b_article.tag is not None and b_article.tag.select("button")
        else html_przycisk_submit(b_article, selektor_rodzica=None, tekst="KUP TERAZ"),
    ),
)
kryterium(
    "R.2.8",
    "Tekst 'Wybierz wariant fotela' w <strong>, numer zdającego w <em>",
    wszystkie(html_tekst(s_kp, "strong", "Wybierz wariant fotela"), html_podpis(b_footer, None, "Autor strony:", "em")),
)
kryterium(
    "R.2.9",
    "Blok z elementem liniowym &times; (span) i obrazem",
    wszystkie(html_tekst(b_okno, "span", "×", dokladnie=True), html_element(b_okno, "img")),
)
kryterium(
    "R.2.10",
    "W bloku nagłówkowym i stopce linia pozioma (<hr> lub obramowanie CSS)",
    wszystkie(
        ktorykolwiek(html_element(b_header, "hr"), css_dla("styl.css", b_header, "border-bottom", None)),
        ktorykolwiek(html_element(b_footer, "hr"), css_dla("styl.css", b_footer, "border-top", None)),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 5 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_kp, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "Zdarzenie kliknięcia dla obrazu lub elementu &times; uruchamia funkcję skryptu",
    html_zdarzenie(s_kp, selektor="img, span", zdarzenie="onclick", plik_js="skrypt.js", istnieje_funkcja=True),
)
kryterium(
    "R.3.4",
    "Klasy: obraz, miniatury (3 obrazy), okno, zamknij, obrazOkno",
    wszystkie(
        html_element(b_section, "img.obraz"),
        html_element(s_kp, "img.miniatury", dokladnie=3),
        html_tekst(s_kp, ".okno .zamknij", "×"),
        html_element(s_kp, ".okno img.obrazOkno"),
    ),
)
kryterium(
    "R.3.5",
    "Odnośnik 'Do strony głównej' otwiera sklep.html",
    html_link(s_kp, href="sklep.html", tekst="Do strony głównej"),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family 'Century Gothic', sans-serif", css("styl.css", "*", "font-family", "Century Gothic, sans-serif"))
kryterium(
    "R.4.2",
    "Kolor tła: body Beige, przycisk Tan",
    wszystkie(
        css("styl.css", "body", "background-color", "Beige"),
        css_dla("styl.css", s_kp, "background-color", "Tan", selektor_html="button"),
    ),
)
kryterium(
    "R.4.3",
    "Rozmiar czcionki: body 140%, przycisk 150%",
    wszystkie(
        css("styl.css", "body", "font-size", "140%"),
        css_dla("styl.css", s_kp, "font-size", "150%", selektor_html="button"),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość sekcji i artykułu 600px; szerokość sekcji i artykułu 50%, .obraz 40%, .miniatury 15%",
    wszystkie(
        css_dla("styl.css", b_section, "height", "600px"),
        css_dla("styl.css", b_article, "height", "600px"),
        css_dla("styl.css", b_section, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_article, "width", "50%", akceptuj_flex_grid=True),
        css("styl.css", ".obraz", "width", "40%"),
        css("styl.css", ".miniatury", "width", "15%"),
    ),
)
kryterium(
    "R.4.5",
    "text-align center: blok nagłówkowy i stopka",
    wszystkie(
        css_dla("styl.css", b_header, "text-align", "center"),
        css_dla("styl.css", b_footer, "text-align", "center"),
    ),
)
kryterium(
    "R.4.6",
    "Padding: nagłówek, stopka, .obraz 20px; przycisk 10px",
    wszystkie(
        css_dla("styl.css", b_header, "padding", "20px"),
        css_dla("styl.css", b_footer, "padding", "20px"),
        css("styl.css", ".obraz", "padding", "20px"),
        css_dla("styl.css", s_kp, "padding", "10px", selektor_html="button"),
    ),
)
kryterium(
    "R.4.7",
    ".obraz: obramowanie 1px solid Tan; przycisk: border-radius 20px",
    wszystkie(
        css("styl.css", ".obraz", "border", "1px solid Tan"),
        css_dla("styl.css", s_kp, "border-radius", "20px", selektor_html="button"),
    ),
)
kryterium(
    "R.4.8",
    ".okno: tło czarne, opacity/RGBA 0.7, width 80%, position fixed, left 0, top 0, display none, z-index > 0",
    wszystkie(
        ktorykolwiek(
            css("styl.css", ".okno", "background-color", ["black", "rgba(0,0,0,0.7)", "rgba(0, 0, 0, 0.7)", "rgba(0,0,0,.7)"]),
            css("styl.css", ".okno", "background", ["black", "rgba(0,0,0,0.7)", "rgba(0, 0, 0, 0.7)", "rgba(0,0,0,.7)"]),
        ),
        ktorykolwiek(
            css("styl.css", ".okno", "opacity", "0.7"),
            plik_zawiera("styl.css", r"\.okno\s*\{[^}]*rgba\(\s*0\s*,\s*0\s*,\s*0\s*,\s*0?\.7\s*\)", regex=True),
        ),
        css("styl.css", ".okno", "width", "80%"),
        css("styl.css", ".okno", "position", "fixed"),
        css("styl.css", ".okno", "left", "0"),
        css("styl.css", ".okno", "top", "0"),
        css("styl.css", ".okno", "display", "none"),
        plik_zawiera("styl.css", r"\.okno\s*\{[^}]*z-index\s*:\s*[1-9]", regex=True),
    ),
)
kryterium(
    "R.4.9",
    ".obrazOkno: margin auto, display block; .zamknij: position absolute, top 15px, right 35px, kolor Beige, bold, 40px",
    wszystkie(
        css("styl.css", ".obrazOkno", "margin", "auto"),
        css("styl.css", ".obrazOkno", "display", "block"),
        css("styl.css", ".zamknij", "position", "absolute"),
        css("styl.css", ".zamknij", "top", "15px"),
        css("styl.css", ".zamknij", "right", "35px"),
        css("styl.css", ".zamknij", "color", "Beige"),
        css("styl.css", ".zamknij", "font-weight", "bold"),
        css("styl.css", ".zamknij", "font-size", "40px"),
    ),
)
kryterium("R.4.10", ".zamknij:hover: cursor pointer", css("styl.css", ".zamknij:hover", "cursor", "pointer"))

# R.5 Skrypt JavaScript
kryterium("R.5.1", "Skrypt JavaScript istnieje i zawiera instrukcje", js_istnieje("skrypt.js"))
kryterium(
    "R.5.2",
    "Zastosowana zmienna lub funkcja o znaczącej nazwie",
    js_funkcja("skrypt.js"),
)


def _plik(nazwa):
    """Wzorzec adresu grafiki - po działaniu skryptu src może być pełnym adresem."""
    return re.compile(rf"(^|/){re.escape(nazwa)}$")


def _po_kliknieciu_miniatury(*kolejne):
    """Klika po kolei miniatury o podanych numerach i sprawdza obraz główny."""
    s = uruchom_js(s_kp, [("klik", f".miniatury[src$='fotel{nr}.png']") for nr in kolejne])
    return wszystkie(js_bez_bledow(s), html_znacznik(s, "img.obraz", {"src": _plik(f"fotel{kolejne[-1]}.png")}))


s_otwarte = uruchom_js(s_kp, [("klik", ".miniatury[src$='fotel2.png']"), ("klik", "img.obraz")])
s_zamkniete = uruchom_js(s_kp, [("klik", "img.obraz"), ("klik", ".zamknij")])

kryterium(
    "R.5.3",
    "Kliknięcie każdej miniatury zamienia obraz główny na grafikę z miniatury",
    wszystkie(_po_kliknieciu_miniatury(2), _po_kliknieciu_miniatury(3), _po_kliknieciu_miniatury(3, 1)),
)
kryterium(
    "R.5.4",
    "Skrypt zmienia styl CSS bloku okna (style.display block/none)",
    js_zawiera("skrypt.js", r"\.style\.display\s*=\s*['\"](block|none|flex)['\"]", regex=True),
)
kryterium(
    "R.5.5",
    "Skrypt zmienia atrybut src obrazu głównego lub obrazu w oknie",
    js_zawiera("skrypt.js", r"\.src\s*=(?!=)|setAttribute\(\s*['\"]src['\"]", regex=True),
)
kryterium(
    "R.5.6",
    "Kliknięcie obrazu głównego pokazuje okno z tą samą grafiką (sprawdzone po wybraniu miniatury fotel2.png)",
    wszystkie(
        js_bez_bledow(s_otwarte),
        js_styl(s_otwarte, ".okno", "widoczny", "tak"),
        html_znacznik(s_otwarte, "img.obrazOkno", {"src": _plik("fotel2.png")}),
    ),
)
kryterium(
    "R.5.7",
    "Kliknięcie &times; usuwa otwarty blok okna (display none)",
    wszystkie(
        js_styl(s_otwarte, ".okno", "widoczny", "tak"),
        js_bez_bledow(s_zamkniete),
        js_styl(s_zamkniete, ".okno", "display", "none"),
    ),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
