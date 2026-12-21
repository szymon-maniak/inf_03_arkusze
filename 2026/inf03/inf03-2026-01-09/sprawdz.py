import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-01-09", baza="paznokcie", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy paznokcie udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: 6 ważnych klientów (imie, kolor, cena)",
    zapytanie(
        1,
        wierszy=6,
        kolumn=3,
        warunek_wierszy=lambda w: (
            sorted(normalizuj_tekst(r[0]) for r in w)
            == sorted(normalizuj_tekst(i) for i in ["Anna", "Monika", "Ewelina", "Joanna", "Małgorzata", "Jagna"]),
            f"niezgodne imiona: {[r[0] for r in w]}",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: 6 klientów na dzień 2024-05-23 (imie, cena)",
    zapytanie(
        2,
        wierszy=6,
        kolumn=2,
        warunek_wierszy=lambda w: (
            sorted(normalizuj_tekst(r[0]) for r in w)
            == sorted(normalizuj_tekst(i) for i in ["Marta", "Agnieszka", "Zuza", "Roma", "Małgorzata", "Jagna"]),
            f"niezgodne imiona: {[r[0] for r in w]}",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: 5 klientów z kształtem 'migdał' (imie, kolor, ksztalt)",
    zapytanie(
        3,
        wierszy=5,
        kolumn=3,
        warunek_wierszy=lambda w: (
            sorted(normalizuj_tekst(r[0]) for r in w)
            == sorted(normalizuj_tekst(i) for i in ["Urszula", "Anna", "Ewa", "Monika", "Sylwia"]),
            f"niezgodne imiona: {[r[0] for r in w]}",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie kolumny doplata typu całkowitego do tabeli wzory",
    wszystkie(
        zapytanie(4),
        sql_tabela_istnieje("wzory", kolumny={"doplata": "int"}),
    ),
)

plik_strony = "paznokcie.php" if plik_istnieje("paznokcie.php")[0] else "paznokcie.html"
strona = pobierz_php(plik_strony) if plik_strony.endswith(".php") else plik_strony

b_aside = blok(strona, selektor="aside")
b_main = blok(strona, selektor="main")
b_header = blok(strona, selektor="header")
b_nav = blok(strona, selektor="nav")
b_sekcja1 = blok(strona, selektor="main > section", indeks=0)
b_sekcja2 = blok(strona, selektor="main > section", indeks=1)
b_sekcja3 = blok(strona, selektor="main > section", indeks=2)
b_footer = blok(strona, selektor="footer")

# Obrazy może generować PHP (są wtedy w odpowiedzi serwera) albo JS (są dopiero po uruchomieniu strony)
strona_wzory = strona
if not html_element(strona, "section img.wzory")[0]:
    strona_wzory = uruchom_js(strona)
b_wzory = blok(strona_wzory, selektor="main > section", indeks=2)

b_btn1 = blok(strona, selektor="nav button", indeks=0)
b_btn2 = blok(strona, selektor="nav button", indeks=1)
b_btn3 = blok(strona, selektor="nav button", indeks=2)

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "Grafika kolory.png ma wysokość dokładnie 70 px (5 butelek przyciętych do krawędzi sprawdzić wizualnie)",
    obraz("kolory.png", wysokosc=70, format="PNG"),
)
kryterium(
    "R.2.2",
    "Plik paznokcie.php / paznokcie.html: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    wszystkie(
        ktorykolwiek(plik_istnieje("paznokcie.php"), plik_istnieje("paznokcie.html")),
        html5(strona, wymagaj_charset=False, wymagaj_head_body=False),
    ),
)
kryterium(
    "R.2.3",
    "W head kodowanie polskich znaków i tytuł 'Stylizacja paznokci'",
    wszystkie(
        html5(strona, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
        html_tytul(strona, "Stylizacja paznokci"),
    ),
)
kryterium(
    "R.2.4",
    "Podział strony: aside, main -> header + nav + 3x section, footer",
    wszystkie(
        html_semantyczne(strona, ["aside", "main", "header", "nav", "section", "footer"]),
        html_element(strona, "main section", min_ile=3),
    ),
)
kryterium(
    "R.2.5",
    "h1 'Twoje wymarzone paznokcie', h2 ('Kolor'/'Kształt'/'Wzór'), <p> z numerem zdającego w stopce",
    wszystkie(
        html_tekst(b_header, "h1", "Twoje wymarzone paznokcie"),
        ktorykolwiek(
            html_tekst(b_sekcja1, "h2", "Kolor"),
            html_tekst(b_sekcja2, "h2", "Kształt"),
            html_tekst(b_sekcja3, "h2", "Wzór"),
        ),
        html_podpis(b_footer, "p", "Autor strony:"),
    ),
)
kryterium(
    "R.2.6",
    "manicure.jpg ('Stylizacja paznokci') w aside oraz kolory.png ('Kolory paznokci') lub ksztalt.png ('Kształty paznokci')",
    wszystkie(
        html_atrybut(b_aside, "img[src='manicure.jpg']", "alt", "Stylizacja paznokci", tolerancyjnie=True),
        ktorykolwiek(
            html_atrybut(b_sekcja1, "img[src='kolory.png']", "alt", "Kolory paznokci", tolerancyjnie=True),
            html_atrybut(b_sekcja2, "img[src='ksztalt.png']", "alt", "Kształty paznokci", tolerancyjnie=True),
        ),
    ),
)
kryterium(
    "R.2.7",
    "W bloku nawigacyjnym 3 przyciski: 'Kolor', 'Kształt', 'Wzór'",
    html_wartosci(b_nav, "button", ["Kolor", "Kształt", "Wzór"]),
)
kryterium("R.2.8", "W blokach sekcji przynajmniej jedno pole edycyjne <input>", html_element(strona, "section input"))
kryterium(
    "R.2.9",
    "Jedna lista rozwijana <select> z 5 opcjami: migdał, zaokrąglony, kwadratowy, balerina, zaokrąglony kwadrat",
    wszystkie(
        html_element(strona, "select", dokladnie=1),
        html_wartosci(
            strona, "select option", ["migdał", "zaokrąglony", "kwadratowy", "balerina", "zaokrąglony kwadrat"]
        ),
    ),
)
kryterium("R.2.10", "Numer zdającego w stopce formatowany znacznikiem <em>", html_podpis(b_footer, None, "Autor strony:", "em"))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 4 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(strona, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "Dla przycisku zdefiniowane zdarzenie onmouseover (lub focus/mouseenter) uruchamiające skrypt",
    wszystkie(
        ktorykolwiek(
            html_zdarzenie(strona, "nav button", "onmouseover"),
            html_zdarzenie(strona, "nav button", "onmouseenter"),
            html_zdarzenie(strona, "nav button", "onfocus"),
        ),
        js_funkcja(plik_strony),
    ),
)
kryterium(
    "R.3.4",
    "W sekcji 1 pole input[type='color'] z value='#FF0000'",
    wszystkie(
        html_element(b_sekcja1, "input[type='color']"),
        html_atrybut(b_sekcja1, "input[type='color']", "value", "#FF0000"),
    ),
)
kryterium(
    "R.3.5",
    "W sekcji 3 pole input[type='number'] z min='1' i max='10'",
    wszystkie(
        html_element(b_sekcja3, "input[type='number']"),
        html_atrybut(b_sekcja3, "input[type='number']", "min", "1"),
        html_atrybut(b_sekcja3, "input[type='number']", "max", "10"),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family 'Trebuchet MS', sans-serif", css("styl.css", "*", "font-family", "Trebuchet MS, sans-serif"))
kryterium(
    "R.4.2",
    "Tło: body BlanchedAlmond; sekcje i 1. przycisk Salmon; 2. i 3. przycisk Crimson",
    wszystkie(
        css("styl.css", "body", "background-color", "BlanchedAlmond"),
        css_dla("styl.css", b_sekcja1, "background-color", "Salmon"),
        css_dla("styl.css", b_sekcja2, "background-color", "Salmon"),
        css_dla("styl.css", b_sekcja3, "background-color", "Salmon"),
        css_dla("styl.css", b_btn1, "background-color", "Salmon"),
        css_dla("styl.css", b_btn2, "background-color", "Crimson"),
        css_dla("styl.css", b_btn3, "background-color", "Crimson"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki przycisków: biały",
    css_dla("styl.css", strona, "color", "white", selektor_html="nav button", wszystkie=True),
)
kryterium(
    "R.4.4",
    "Sekcje: height 250px; aside 20%, main 80%, przyciski 26%",
    wszystkie(
        css_dla("styl.css", b_sekcja1, "height", "250px"),
        css_dla("styl.css", b_sekcja2, "height", "250px"),
        css_dla("styl.css", b_sekcja3, "height", "250px"),
        css_dla("styl.css", b_aside, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_main, "width", "80%", akceptuj_flex_grid=True),
        css_dla("styl.css", strona, "width", "26%", selektor_html="nav button", wszystkie=True),
    ),
)
kryterium(
    "R.4.5",
    "text-align: body center, nav left",
    wszystkie(
        css("styl.css", "body", "text-align", "center"),
        css_dla("styl.css", b_nav, "text-align", "left"),
    ),
)
kryterium(
    "R.4.6",
    "padding 10px dla sekcji, jedynie margin-left 10% dla nav i sekcji",
    wszystkie(
        css_dla("styl.css", b_sekcja1, "padding", "10px"),
        css_dla("styl.css", b_sekcja2, "padding", "10px"),
        css_dla("styl.css", b_sekcja3, "padding", "10px"),
        css_jedynie("styl.css", b_nav, "margin", {"left": "10%"}),
        css_jedynie("styl.css", b_sekcja1, "margin", {"left": "10%"}),
        css_jedynie("styl.css", b_sekcja2, "margin", {"left": "10%"}),
        css_jedynie("styl.css", b_sekcja3, "margin", {"left": "10%"}),
    ),
)
kryterium(
    "R.4.7",
    "Przyciski: border none, font-size 200%",
    wszystkie(
        css_dla("styl.css", strona, "border", ("none", "0"), selektor_html="nav button", wszystkie=True),
        css_dla("styl.css", strona, "font-size", "200%", selektor_html="nav button", wszystkie=True),
    ),
)
kryterium(
    "R.4.8",
    "Jedynie obraz w aside: width 100%",
    wszystkie(
        css_dla("styl.css", b_aside, "width", "100%", selektor_html="img"),
        nie_(
            css_dla("styl.css", b_sekcja1, "width", "100%", selektor_html="img"),
            "width: 100% dotyczy również obrazów poza aside",
        ),
    ),
)
kryterium(
    "R.4.9",
    "display: 1. sekcja block, 2. i 3. sekcja none",
    wszystkie(
        css_dla("styl.css", b_sekcja1, "display", "block"),
        css_dla("styl.css", b_sekcja2, "display", "none"),
        css_dla("styl.css", b_sekcja3, "display", "none"),
    ),
)
kryterium(
    "R.4.10",
    ".wzory: width 70px, margin 5px, border-radius 100%",
    wszystkie(
        css("styl.css", ".wzory", "width", "70px"),
        css("styl.css", ".wzory", "margin", "5px"),
        css("styl.css", ".wzory", "border-radius", "100%"),
    ),
)

# R.5 Skrypty
kryterium(
    "R.5.1",
    "Skrypt 1 (PHP lub JS) oraz Skrypt 2 (JS) bez błędów",
    wszystkie(
        php_ok(strona) if plik_strony.endswith(".php") else (True, ""),
        html_skrypt(strona),
        js_istnieje(plik_strony),
    ),
)
kryterium(
    "R.5.2",
    "Wyświetlonych w pętli 10 obrazów 1.jpg..10.jpg",
    wszystkie(
        ktorykolwiek(
            kod_php(plik_strony, r"\b(for|while)\s*\("),
            js_zawiera(plik_strony, r"\b(for|while)\s*\(", regex=True),
        ),
        html_wartosci(b_wzory, "img", [f"{nr}.jpg" for nr in range(1, 11)], atrybut="src"),
    ),
)
kryterium(
    "R.5.3",
    "Każdy generowany obraz ma klasę 'wzory' oraz atrybut title z nazwą (numerem) pliku",
    wszystkie(
        html_element(b_wzory, "img.wzory", dokladnie=10),
        *(
            html_znacznik(b_wzory, "img.wzory", {"src": f"{nr}.jpg", "title": re.compile(rf"(?<!\d){nr}(\.jpg)?$", re.I)})
            for nr in range(1, 11)
        ),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt 2 używa metod DOM (getElementById / querySelector) do zmiany stylu sekcji/przycisków",
    js_zawiera(plik_strony, r"(getElementById|querySelector|getElementsBy)", regex=True),
)
recznie("R.5.5", "Aktywacja zakładki 'Kolor': 1. przycisk Salmon, pozostałe Crimson, widoczna tylko 1. sekcja")
recznie("R.5.6", "Aktywacja zakładki 'Kształt': 2. przycisk Salmon, pozostałe Crimson, widoczna tylko 2. sekcja")
recznie("R.5.7", "Aktywacja zakładki 'Wzór': 3. przycisk Salmon, pozostałe Crimson, widoczna tylko 3. sekcja")
recznie("R.5.8", "Zastosowana zmienna/funkcja oraz znaczące nazewnictwo (PL lub EN)")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
