import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2025-01-04", baza="obuwie")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy obuwie udokumentowany w pliku import.jpg (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: pole model z tabeli produkt (O-23-45, P-59-03, T-02-44, T-03-32)",
    zapytanie(1, wierszy=4, kolumn=1, wszystkie_wiersze=[("O-23-45",), ("P-59-03",), ("T-02-44",), ("T-03-32",)], kolejnosc=False),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: model, nazwa, cena z buty i nazwa_pliku z produkt (4 rekordy)",
    zapytanie(
        2,
        wierszy=4,
        kolumn=4,
        warunek_wierszy=lambda w: (
            sorted(r[0] for r in w) == ["O-23-45", "P-59-03", "T-02-44", "T-03-32"],
            f"modele: {[r[0] for r in w]}",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa, cena, kolor, kod_produktu, material, nazwa_pliku dla modelu P-59-03 (1 rekord PÓŁBUTY WIZYTOWE)",
    zapytanie(
        3,
        wierszy=1,
        kolumn=6,
        warunek_wierszy=lambda w: (normalizuj_tekst(w[0][0]) == "polbuty wizytowe", f"nazwa: {w[0][0]}"),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: wstawienie kategorii 'Sandały' z automatycznie generowanym kluczem",
    wszystkie(
        zapytanie(4, sql_zawiera=r"INSERT\s+INTO\s+`?kategorie`?"),
        sql_sprawdz("SELECT id_kat, nazwa_kat FROM kategorie WHERE nazwa_kat = 'Sandały'", wierszy=1),
    ),
)

# Strony
I, Z = "index.php", "zamow.php"
s_i = pobierz_php(I)
s_z = wyslij_formularz(I, wartosci={"model": "P-59-03", "rozmiar": "42", "liczbaPar": "2"})
b_header = blok(s_i, selektor="header")
b_main = blok(s_i, selektor="main")
b_footer = blok(s_i, selektor="footer")
b_main_z = blok(s_z, selektor="main")
b_header_z = blok(s_z, selektor="header")
b_footer_z = blok(s_z, selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "index.php i zamow.php: HTML5, lang='pl', kodowanie, head i body",
    wszystkie(pliki_istnieja(I, Z), html5(s_i), html5(s_z)),
)
kryterium("R.2.2", "Tytuł strony 'Obuwie'", ktorykolwiek(html_tytul(s_i, "Obuwie"), html_tytul(s_z, "Obuwie")))
kryterium(
    "R.2.3",
    "Semantyczny podział: header, main, footer",
    ktorykolwiek(html_semantyczne(s_i, ["header", "main", "footer"]), html_semantyczne(s_z, ["header", "main", "footer"])),
)
kryterium(
    "R.2.4",
    "h1 'Obuwie męskie' w nagłówku, p w stopce, h2 'Zamówienie' w bloku głównym strony zamówień",
    wszystkie(
        ktorykolwiek(html_tekst(b_header, "h1", "Obuwie męskie"), html_tekst(b_header_z, "h1", "Obuwie męskie")),
        ktorykolwiek(html_element(b_footer, "p"), html_element(b_footer_z, "p")),
        html_tekst(b_main_z, "h2", "Zamówienie"),
    ),
)
kryterium("R.2.5", "Strona główna: w bloku głównym formularz (form)", html_element(b_main, "form"))
kryterium(
    "R.2.6",
    "W formularzu lista rozwijalna (select, option), pole edycyjne i przycisk 'Zamów'; przynajmniej jedno pole z etykietą",
    wszystkie(
        html_element(b_main, "form select option"),
        html_element(b_main, "form input[type=number], form input[type=text]"),
        html_tekst(b_main, "form button", "Zamów") if b_main.tag is not None and b_main.tag.select("form button") else html_przycisk_submit(b_main, tekst="Zamów"),
        (
            b_main.tag is not None
            and any(
                (l.get("for") and b_main.tag.find(id=l["for"]) is not None) or l.find(["input", "select"])
                for l in b_main.tag.select("form label")
            ),
            "żadna etykieta nie jest powiązana z polem",
        ),
    ),
)
kryterium(
    "R.2.7",
    "W bloku głównym obraz z alt='but męski'",
    ktorykolwiek(html_atrybut(b_main, "img", "alt", "but męski", tolerancyjnie=True), html_atrybut(b_main_z, "img", "alt", "but męski", tolerancyjnie=True)),
)
kryterium("R.2.8", "Strona główna: w bloku głównym h4 i h5", wszystkie(html_element(b_main, "h4"), html_element(b_main, "h5")))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 2 w arkuszu; obrazy opływane zawartością po prawej stronie")
kryterium(
    "R.3.2",
    "Dane z formularza wysyłane metodą POST do strony zamow.php",
    wszystkie(html_formularz(b_main, metoda="post"), html_atrybut(b_main, "form", "action", "zamow.php")),
)
kryterium(
    "R.3.3",
    "Przycisk realizuje funkcję wysłania danych (submit); przynajmniej jedno pole edycyjne typu number",
    wszystkie(html_przycisk_submit(b_main), html_element(b_main, "form input[type=number]")),
)
kryterium(
    "R.3.4",
    "Wszystkie elementy formularza mają klasę kontrolki; przynajmniej jeden blok produktu ma klasę buty",
    wszystkie(
        (
            b_main.tag is not None
            and len(b_main.tag.select("form select, form input, form button")) > 0
            and all("kontrolki" in (e.get("class") or []) for e in b_main.tag.select("form select, form input, form button")),
            "nie wszystkie elementy formularza mają klasę kontrolki",
        ),
        html_element(b_main, ".buty"),
    ),
)
kryterium("R.3.5", "Strona zamówień: odnośnik 'Strona główna' otwiera stronę główną", html_link(b_main_z, href="index.php", tekst="Strona główna"))
kryterium(
    "R.3.6",
    "Działające połączenie z style.css, formatowanie jedynie z tego arkusza",
    ktorykolwiek(
        html_arkusz_css(s_i, "style.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(s_z, "style.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Cambria", css("style.css", "*", "font-family", "Cambria"))
kryterium(
    "R.4.2",
    "Tło: nagłówek, stopka i selektor h4 Sienna; blok główny AntiqueWhite",
    wszystkie(
        css_dla("style.css", b_header, "background-color", "Sienna"),
        css_dla("style.css", b_footer, "background-color", "Sienna"),
        css("style.css", "h4", "background-color", "Sienna"),
        css_dla("style.css", b_main, "background-color", "AntiqueWhite"),
    ),
)
kryterium(
    "R.4.3",
    "Biały kolor czcionki: nagłówek, stopka i h4",
    wszystkie(css_dla("style.css", b_header, "color", "white"), css_dla("style.css", b_footer, "color", "white"), css("style.css", "h4", "color", "white")),
)
kryterium(
    "R.4.4",
    "Blok główny: font-size 120%, overflow auto",
    wszystkie(
        css_dla("style.css", b_main, "font-size", "120%"),
        ktorykolwiek(css_dla("style.css", b_main, "overflow", "auto"), css_dla("style.css", b_main, "overflow-y", "auto")),
    ),
)
kryterium("R.4.5", "Blok główny: height 700px", css_dla("style.css", b_main, "height", "700px"))
kryterium(
    "R.4.6",
    "Padding 5px: nagłówek i stopka; margin-right 30px: selektor img",
    wszystkie(
        css_dla("style.css", b_header, "padding", "5px"),
        css_dla("style.css", b_footer, "padding", "5px"),
        css("style.css", "img", "margin-right", "30px"),
    ),
)
kryterium(
    "R.4.7",
    "text-align: nagłówek i stopka center, h4 right",
    wszystkie(
        css_dla("style.css", b_header, "text-align", "center"),
        css_dla("style.css", b_footer, "text-align", "center"),
        css("style.css", "h4", "text-align", "right"),
    ),
)
kryterium("R.4.8", "Klasa .kontrolki: width 150px, margin 10px", wszystkie(css("style.css", ".kontrolki", "width", "150px"), css("style.css", ".kontrolki", "margin", "10px")))
kryterium(
    "R.4.9",
    "Klasa .buty: width 70%, margin 15px, padding 7px, border 1px solid Sienna, border-radius 30px",
    wszystkie(
        css("style.css", ".buty", "width", "70%"),
        css("style.css", ".buty", "margin", "15px"),
        css("style.css", ".buty", "padding", "7px"),
        css("style.css", ".buty", "border", "1px solid Sienna"),
        css("style.css", ".buty", "border-radius", "30px"),
    ),
)
kryterium("R.4.10", ".buty:hover: tło Linen", css("style.css", ".buty:hover", "background-color", "Linen"))

# R.5 Skrypty PHP
kryterium("R.5.1", "Skrypt PHP działa bez błędów i zawiera instrukcje zgodne z treścią zadania", wszystkie(php_ok(s_i), php_ok(s_z), kod_php(I, r"mysqli_query|->query\(|->prepare\(")))
kryterium("R.5.2", "Połączenie z serwerem i wybór bazy obuwie", ktorykolwiek(php_polaczenie(I, "obuwie"), php_polaczenie(Z, "obuwie")))
kryterium("R.5.3", "Ostatnią operacją na bazie jest jej zamknięcie", ktorykolwiek(php_zamkniecie(I), php_zamkniecie(Z)))
kryterium(
    "R.5.4",
    "Strona główna: zapytanie 1 (skrypt 1) lub zapytanie 2 (skrypt 2)",
    ktorykolwiek(
        kod_php(I, r"SELECT\s+model\s+FROM\s+`?produkt`?"),
        kod_php(I, r"SELECT\s+.*nazwa_pliku.*FROM\s+`?buty`?\s+JOIN\s+`?produkt`?"),
    ),
)
kryterium(
    "R.5.5",
    "Strona zamówień: zmodyfikowane zapytanie 3 z modelem wybranym w formularzu",
    wszystkie(
        kod_php(Z, r"SELECT\s+.*FROM\s+`?buty`?\s+JOIN\s+`?produkt`?.*WHERE\s+.*model"),
        kod_php(Z, r"\$_(POST|GET|REQUEST)\s*\["),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt 1 wyświetla w liście rozwijanej nazwy modeli pobrane z bazy (4 opcje)",
    wszystkie(html_element(b_main, "form select option", min_ile=4), html_tekst(b_main, "form select option", ["O-23-45", "P-59-03", "T-02-44", "T-03-32"])),
)
kryterium(
    "R.5.7",
    "Skrypt 2: dla każdego rekordu blok z obrazem (źródło z bazy), nazwą produktu, modelem i ceną (4 bloki)",
    wszystkie(
        html_element(b_main, ".buty", dokladnie=4) if b_main.tag is not None and b_main.tag.select(".buty") else html_element(b_main, "img", min_ile=4),
        html_atrybut(b_main, "img", "src", ["but1.png", "but2.png", "but3.png", "but4.png"]),
        html_tekst(b_main, ".buty, main", ["TRAMPKI SLIP ON", "T-03-32", "77.99"]),
    ),
)
kryterium(
    "R.5.8",
    "Skrypt 3: dla wybranego modelu obraz z bazy, nazwa produktu, kolor i materiał",
    wszystkie(
        html_atrybut(b_main_z, "img", "src", "but1.png"),
        html_tekst(b_main_z, None, "PÓŁBUTY WIZYTOWE"),
        html_tekst(b_main_z, None, "czarny"),
        html_tekst(b_main_z, None, "skóra naturalna"),
    ),
)
kryterium(
    "R.5.9",
    "Skrypt 3: wyświetla rozmiar buta i koszt (cena z bazy * liczba par: 188 * 2 = 376)",
    wszystkie(html_tekst(b_main_z, None, "42"), html_tekst(b_main_z, None, "376")),
)
kryterium("R.5.10", "Zastosowana zmienna oraz znaczące nazewnictwo", ktorykolwiek(php_zmienna(I), php_zmienna(Z)))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
