import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2025-06-05", baza="fotografia", uzytkownicy=["Anna"])

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import bazy fotografia udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: plik, nr_klienta, liczba_odbitek dla papieru matowego i liczby odbitek > 100 (6 wierszy, klienci: 2, 6, 5, 8, 2, 3)",
    zapytanie(
        1,
        wierszy=6,
        kolumn=3,
        nazwy_kolumn=["plik", "nr_klienta", "liczba_odbitek"],
        warunek_wierszy=lambda w: (sorted(int(r[1]) for r in w) == sorted([2, 6, 5, 8, 2, 3]), f"numery klientów: {[r[1] for r in w]}"),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: wartości zamówień klienta 3 (alias 'Do zapłaty'): 157, 157, 16.50, 157, 7, 15.40, 219.8",
    zapytanie(
        2,
        wierszy=7,
        nazwy_kolumn={0: "Do zapłaty"},
        warunek_wierszy=lambda w: (
            sorted(round(float(r[0]), 2) for r in w) == sorted([157, 157, 16.5, 157, 7, 15.4, 219.8]),
            f"wartości: {[r[0] for r in w]}",
        ),
    ),
)
kryterium("R.1.5", "Zapytanie 3: suma odbitek na papierze błyszczącym (wartość 4291)", zapytanie(3, wartosc=4291))
kryterium(
    "R.1.6",
    "Zapytanie 4: użytkownik Anna na localhost z hasłem @NNa",
    wszystkie(zapytanie(4, sql_zawiera=[r"@NNa", r"localhost"]), sql_uzytkownik("Anna", host="localhost")),
)

# Strona zamowienie.html
S = "zamowienie.html"
b_header = blok(S, selektor="header")
b_obrazy = blok(S, selektor="body > section, body > figure")
b_main = blok(S, selektor="main")
b_lewy = blok(S, selektor="main section", indeks=0)
b_nav = blok(S, selektor="main nav")
b_prawy = blok(S, selektor="main section", indeks=1)
b_footer = blok(S, selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Grafika 10.jpg: wysokość 200 px, szerokość 267 px (±5 px)", obraz("10.jpg", 267, 200, tolerancja=5))
kryterium("R.2.2", "zamowienie.html: <!DOCTYPE HTML>, lang='pl', kodowanie znaków w head", wszystkie(plik_istnieje(S), html5(S)))
kryterium("R.2.3", "Tytuł strony 'Fotografia'", html_tytul(S, "Fotografia"))
kryterium(
    "R.2.4",
    "Semantyczny podział: header, blok obrazów (section/figure), main -> section + nav + section, footer",
    wszystkie(
        html_semantyczne(S, ["header", "main", "nav", "section", "footer"]),
        html_element(b_main, "section", dokladnie=2),
        html_element(b_main, "nav", dokladnie=1),
        (b_obrazy.tag is not None, "brak bloku sekcji obrazów"),
    ),
)
kryterium(
    "R.2.5",
    "h1 'Fotografia artystyczna' w nagłówku; h3 'Zamówienie' w sekcji lewej, h3 'Koszyk' w prawej; p w stopce",
    wszystkie(
        html_tekst(b_header, "h1", "Fotografia artystyczna"),
        html_tekst(b_lewy, "h3", "Zamówienie"),
        html_tekst(b_prawy, "h3", "Koszyk"),
        html_element(b_footer, "p"),
    ),
)
kryterium(
    "R.2.6",
    "Blok obrazów: 10 obrazów 1.jpg-10.jpg z alt='obrazy do sprzedaży' i title równym nazwie pliku",
    wszystkie(
        html_element(b_obrazy, "img", dokladnie=10),
        (
            b_obrazy.tag is not None
            and sorted((i.get("src") or "") for i in b_obrazy.tag.select("img")) == sorted(f"{n}.jpg" for n in range(1, 11))
            and all(normalizuj_tekst(i.get("alt")) == "obrazy do sprzedazy" and i.get("title") == i.get("src") for i in b_obrazy.tag.select("img")),
            "obrazy nie mają alt 'obrazy do sprzedaży' i title zgodnego z nazwą pliku",
        ),
    ),
)
kryterium(
    "R.2.7",
    "Sekcja lewa: dwa pola edycyjne z etykietami 'Wybierz obraz:' i 'Liczba kopii:', dwa pola opcji 'Papier błyszczący' i 'Papier matowy', przycisk 'Dodaj do koszyka'",
    wszystkie(
        html_element(b_lewy, "input:not([type=radio]):not([type=button]):not([type=submit])", dokladnie=2),
        html_element(b_lewy, "input[type=radio]", dokladnie=2),
        html_tekst(b_lewy, "label", ["Wybierz obraz:", "Liczba kopii:", "Papier błyszczący", "Papier matowy"]),
        html_tekst(b_lewy, "button", "Dodaj do koszyka"),
        (
            b_lewy.tag is not None
            and all((l.get("for") and b_lewy.tag.find(id=l["for"]) is not None) or l.find("input") for l in b_lewy.tag.select("label")),
            "nie każda etykieta jest powiązana z polem",
        ),
    ),
)
kryterium("R.2.8", "W bloku nawigacyjnym jedna lista punktowana z trzema elementami", wszystkie(html_element(b_nav, "ul", dokladnie=1), html_element(b_nav, "ul li", dokladnie=3)))
kryterium("R.2.9", "W sekcji prawej element blokowy (np. div)", html_element(b_prawy, "div, section, article, aside"))
kryterium("R.2.10", "W stopce numer zdającego w znaczniku <em>", html_element(b_footer, "em"))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z style.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(S, "style.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "Odnośniki: 'Regulamin' -> regulamin.html, 'Usługi' -> uslugi.html, 'Zdjęcia' -> https://pixabay.com",
    wszystkie(
        html_link(S, href="regulamin.html", tekst="Regulamin"),
        html_link(S, href="uslugi.html", tekst="Usługi"),
        ktorykolwiek(html_link(S, href="https://pixabay.com", tekst="Zdjęcia"), html_link(S, href="https://pixabay.com/", tekst="Zdjęcia")),
    ),
)
kryterium("R.3.4", "Dla przycisku zdarzenie wciśnięcia uruchamia funkcję skryptu", html_zdarzenie(S, selektor="button, input[type=button]", zdarzenie="onclick", plik_js="skrypt.js"))
kryterium(
    "R.3.5",
    "Pierwsze pole opcji domyślnie zaznaczone; pola opcji zgrupowane (wspólne name)",
    (
        b_lewy.tag is not None
        and b_lewy.tag.select("input[type=radio]")[0].has_attr("checked")
        and len({r.get("name") for r in b_lewy.tag.select("input[type=radio]")}) == 1
        and None not in {r.get("name") for r in b_lewy.tag.select("input[type=radio]")},
        "pierwsze pole opcji nie jest zaznaczone lub pola nie mają wspólnego name",
    ),
)
kryterium(
    "R.3.6",
    "Pierwsze pole edycyjne typu file z atrybutem accept (image/jpeg lub .jpg), drugie typu number",
    (
        b_lewy.tag is not None
        and (lambda inputy: len(inputy) >= 2 and inputy[0].get("type") == "file" and inputy[1].get("type") == "number" and any(x in (inputy[0].get("accept") or "").lower() for x in ("image/jpeg", ".jpg", ".jpeg")))(
            [i for i in b_lewy.tag.select("input") if i.get("type") not in ("radio", "button", "submit")]
        ),
        "pierwsze pole nie jest typu file z accept=jpeg lub drugie nie jest typu number",
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family 'Century Gothic', Arial", css("style.css", "*", "font-family", "Century Gothic, Arial"))
kryterium(
    "R.4.2",
    "Tło: body BlanchedAlmond; nagłówek i stopka Sienna; sekcja lewa NavajoWhite",
    wszystkie(
        css("style.css", "body", "background-color", "BlanchedAlmond"),
        css_dla("style.css", b_header, "background-color", "Sienna"),
        css_dla("style.css", b_footer, "background-color", "Sienna"),
        css_dla("style.css", b_lewy, "background-color", "NavajoWhite"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki: biały dla nagłówka i stopki; Sienna dla selektora a",
    wszystkie(css_dla("style.css", b_header, "color", "white"), css_dla("style.css", b_footer, "color", "white"), css("style.css", "a", "color", "Sienna")),
)
kryterium(
    "R.4.4",
    "Szerokość: sekcja lewa 35%, nawigacja i sekcja prawa 50%, img 10%; wysokość: lewa 400px, nawigacja 50px, prawa 420px",
    wszystkie(
        css_dla("style.css", b_lewy, "width", "35%", akceptuj_flex_grid=True),
        css_dla("style.css", b_nav, "width", "50%", akceptuj_flex_grid=True),
        css_dla("style.css", b_prawy, "width", "50%", akceptuj_flex_grid=True),
        css("style.css", "img", "width", "10%"),
        css_dla("style.css", b_lewy, "height", "400px"),
        css_dla("style.css", b_nav, "height", "50px"),
        css_dla("style.css", b_prawy, "height", "420px"),
    ),
)
kryterium("R.4.5", "text-align center: nagłówek i stopka", wszystkie(css_dla("style.css", b_header, "text-align", "center"), css_dla("style.css", b_footer, "text-align", "center")))
_cechy_odstepow = [
    css_dla("style.css", b_header, "padding", "5px"),
    css_dla("style.css", b_footer, "padding", "5px"),
    css_dla("style.css", b_lewy, "padding", "20px"),
    css_dla("style.css", b_lewy, "margin", "10px"),
    css_dla("style.css", b_lewy, "margin-top", "20px", selektor_html="input"),
    css_dla("style.css", b_lewy, "margin-top", "20px", selektor_html="button"),
    css_dla("style.css", S, "margin-right", "30px", selektor_html="a"),
]
kryterium(
    "R.4.6",
    "Odstępy: padding nagłówka i stopki 5px, sekcji lewej 20px, margin sekcji lewej 10px, margin-top 20px dla pola edycyjnego i przycisku, margin-right 30px dla odnośnika (min. 6 właściwości)",
    (
        sum(1 for r in _cechy_odstepow if r[0]) >= 6,
        f"spełnionych tylko {sum(1 for r in _cechy_odstepow if r[0])} z 7 właściwości, wymagane min. 6",
    ),
)
kryterium(
    "R.4.7",
    "Font-size 130%: nagłówek i stopka; sekcja prawa: overflow auto",
    wszystkie(
        css_dla("style.css", b_header, "font-size", "130%"),
        css_dla("style.css", b_footer, "font-size", "130%"),
        ktorykolwiek(css_dla("style.css", b_prawy, "overflow", "auto"), css_dla("style.css", b_prawy, "overflow-y", "auto")),
    ),
)
kryterium("R.4.8", "Sekcja lewa: box-shadow 5px 5px 10px DimGray", css_dla("style.css", b_lewy, "box-shadow", "5px 5px 10px DimGray"))
kryterium("R.4.9", "li: display inline-block; img: float left", wszystkie(css("style.css", "li", "display", "inline-block"), css("style.css", "img", "float", "left")))
kryterium("R.4.10", "a:hover: kolor czcionki #4C1900", css("style.css", "a:hover", "color", "#4C1900"))

# R.5 Skrypt JavaScript
kryterium("R.5.1", "Skrypt JavaScript istnieje, jest podpięty i zawiera instrukcje", wszystkie(js_istnieje("skrypt.js"), html_skrypt(S, "skrypt.js")))
kryterium("R.5.2", "Skrypt pobiera dane z kontrolek (getElementById z id kontrolki)", js_zawiera("skrypt.js", r"getElementById\(\s*['\"][^'\"]+['\"]\s*\)\.(value|checked)", regex=True))
kryterium(
    "R.5.3",
    "Cena na podstawie liczby kopii i rodzaju papieru: błyszczący 1.5 zł, matowy 2 zł",
    wszystkie(js_zawiera("skrypt.js", r"\b1\.5\b|1,5", regex=True), js_zawiera("skrypt.js", r"\b2\b", regex=True), js_zawiera("skrypt.js", r"\.checked", regex=True)),
)
kryterium(
    "R.5.4",
    "Skrypt ustala nazwę pliku (np. lastIndexOf('\\\\') i substr / split)",
    js_zawiera("skrypt.js", r"lastIndexOf\(|\.split\(|\.replace\(|substr|substring|slice|files\[0\]\.name", regex=True),
)
kryterium(
    "R.5.5",
    "Skrypt tworzy element img z ustaloną nazwą pliku i dodaje go do bloku w sekcji prawej",
    wszystkie(js_zawiera("skrypt.js", r"createElement\(\s*['\"]img['\"]\s*\)", regex=True), js_zawiera("skrypt.js", r"\.appendChild\(|\.append\(", regex=True)),
)
kryterium(
    "R.5.6",
    "Skrypt tworzy 2 elementy p z treścią i dodaje je do bloku w sekcji prawej",
    js_zawiera("skrypt.js", r"createElement\(\s*['\"]p['\"]\s*\)[\s\S]*createElement\(\s*['\"]p['\"]\s*\)", regex=True),
)
kryterium(
    "R.5.7",
    "Skrypt wyświetla napisy 'Liczba kopii: <kopie>' i 'Cena: <cena>'",
    wszystkie(js_zawiera("skrypt.js", r"Liczba kopii:", bez_wielkosci=True), js_zawiera("skrypt.js", r"Cena:", bez_wielkosci=True)),
)
kryterium(
    "R.5.8",
    "Poprzednie zamówienie nie znika, następne jest dodawane pod nim (brak czyszczenia koszyka, appendChild)",
    wszystkie(
        js_zawiera("skrypt.js", r"\.appendChild\(|\.append\(|innerHTML\s*\+=", regex=True),
        nie_(js_zawiera("skrypt.js", r"(koszyk|prawy|prawa)\w*\.innerHTML\s*=\s*['\"]{2}|\.innerHTML\s*=\s*['\"]{2}|removeChild|replaceChildren|textContent\s*=\s*['\"]{2}", regex=True), "skrypt czyści zawartość bloku koszyka"),
    ),
)
kryterium("R.5.9", "Zastosowana zmienna lub funkcja o znaczącej nazwie", js_funkcja("skrypt.js"))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
