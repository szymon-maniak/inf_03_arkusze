import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2025-01-04", baza="obuwie", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy obuwie udokumentowany w pliku import.jpg (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: pole model z tabeli produkt (O-23-45, P-59-03, T-02-44, T-03-32)",
    wszystkie(
        zapytanie(1, wierszy=4, kolumn=1, wszystkie_wiersze=[("O-23-45",), ("P-59-03",), ("T-02-44",), ("T-03-32",)], kolejnosc=False),
        zapytanie_jak_wzor(1, "SELECT model FROM produkt", przed="DELETE FROM produkt WHERE model = 'T-03-32'"),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: model, nazwa, cena z buty i nazwa_pliku z produkt (4 rekordy)",
    wszystkie(
        zapytanie(
            2,
            wierszy=4,
            kolumn=4,
            warunek_wierszy=lambda w: (
                sorted(str(r[0]) for r in w) == ["O-23-45", "P-59-03", "T-02-44", "T-03-32"],
                f"modele: {[r[0] for r in w]}",
            ),
        ),
        zapytanie_jak_wzor(2, "SELECT model, nazwa, cena, nazwa_pliku FROM buty JOIN produkt USING(model)"),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa, cena, kolor, kod_produktu, material, nazwa_pliku dla modelu P-59-03 (1 rekord PÓŁBUTY WIZYTOWE)",
    wszystkie(
        zapytanie(3, wierszy=1, kolumn=6),
        zapytanie_jak_wzor(
            3,
            "SELECT nazwa, cena, kolor, kod_produktu, material, nazwa_pliku FROM buty JOIN produkt USING(model) "
            "WHERE model = 'P-59-03'",
            przed="UPDATE produkt SET kod_produktu = 999999 WHERE model = 'P-59-03'",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: wstawienie kategorii 'Sandały' z automatycznie generowanym kluczem",
    wszystkie(
        zapytanie(4, sql_zawiera=r"INSERT\s+INTO\s+`?kategorie`?"),
        sql_sprawdz("SELECT id_kat, nazwa_kat FROM kategorie WHERE nazwa_kat = 'Sandały'", wierszy=1),
        # po dodaniu innej kategorii klucz ma nadać baza, a nie liczba wpisana w zapytaniu
        zapytanie_jak_wzor(
            4,
            "INSERT INTO kategorie (nazwa_kat) VALUES ('Sandały')",
            przed="INSERT INTO kategorie (nazwa_kat) VALUES ('Klapki')",
        ),
    ),
)

# Strony
I, Z = "index.php", "zamow.php"
s_i = pobierz_php(I)
s_z = wyslij_formularz(I, ["T-02-44", "43", "3"])
s_z2 = wyslij_formularz(I, ["T-03-32", "41", "4"])

# Strony po dodaniu do bazy nowego buta (dane mają być pobierane z bazy, a nie wpisane w kod); potem but jest usuwany
_USUN_NOWY = (
    "DELETE FROM produkt WHERE model = 'N-11-77'; DELETE FROM buty WHERE model = 'N-11-77'; DELETE FROM kategorie WHERE id_kat = 99"
)
wykonaj_sql(
    f"{_USUN_NOWY}; INSERT INTO kategorie VALUES (99, 'Kalosze'); INSERT INTO buty VALUES ('N-11-77', 99, 'KALOSZE WYSOKIE', 65.00); "
    "INSERT INTO produkt VALUES (999, 'N-11-77', 'zielony', 'guma', 30.0, 'but9.png')"
)
s_i_nowy = pobierz_php(I)
s_z_nowy = wyslij_formularz(I, ["N-11-77", "40", "2"])
wykonaj_sql(_USUN_NOWY)
b_header = blok(s_i, selektor="header")
b_main = blok(s_i, selektor="main")
b_footer = blok(s_i, selektor="footer")
b_main_z = blok(s_z, selektor="main")
b_header_z = blok(s_z, selektor="header")
b_footer_z = blok(s_z, selektor="footer")
b_main_z2 = blok(s_z2, selektor="main")
b_main_z_nowy = blok(s_z_nowy, selektor="main")


def _blok_buta(strona, plik, nazwa, model, cena):
    """Czy na stronie głównej jest osobny blok z obrazem, nazwą, modelem i ceną buta?"""
    b = blok(strona, zawiera_selektor=f"img[src$='{plik}']")
    return wszystkie(html_element(b, "img", dokladnie=1), *(html_tekst(b, None, t) for t in (nazwa, model, cena)))


def _zamowiony_but(b, plik, nazwa, kolor, material):
    """Czy na stronie zamówień jest jeden obraz (źródło z bazy) oraz nazwa, kolor i materiał wybranego buta?"""
    return wszystkie(
        html_wartosci(b, "img", [plik], atrybut="src"), *(html_tekst(b, None, t) for t in (nazwa, kolor, material))
    )


def _rozmiar_i_koszt(b, rozmiar, koszt):
    """Czy na stronie zamówień jest wybrany rozmiar i obliczony koszt (jako osobne liczby)?"""
    return wszystkie(
        html_tekst(b, None, re.compile(rf"rozmiar\D*{rozmiar}(?!\d)", re.I)),
        html_tekst(b, None, re.compile(rf"(?<![\d.,]){koszt}(?!\d|[.,]0*[1-9])")),
    )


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
        ktorykolwiek(html_podpis(b_footer, "p", "Autor strony:"), html_podpis(b_footer_z, "p", "Autor strony:")),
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
kryterium("R.5.1", "Skrypt PHP działa bez błędów i zawiera instrukcje zgodne z treścią zadania", wszystkie(php_ok(s_i), php_ok(s_z), php_ok(s_z2), kod_php(I, r"mysqli_query|->query\(|->prepare\(")))
kryterium("R.5.2", "Połączenie z serwerem i wybór bazy obuwie", ktorykolwiek(php_polaczenie(I, "obuwie"), php_polaczenie(Z, "obuwie")))
kryterium("R.5.3", "Ostatnią operacją na bazie jest jej zamknięcie", ktorykolwiek(php_zamkniecie(I), php_zamkniecie(Z)))
kryterium(
    "R.5.4",
    "Strona główna: zapytanie 1 (skrypt 1) lub zapytanie 2 (skrypt 2)",
    ktorykolwiek(
        kod_php(I, r"SELECT\s+[`\w.]*model`?\s+FROM\s+`?produkt\b"),
        kod_php(I, r"SELECT\s[^;]*nazwa_pliku[^;]*\sFROM\s[^;]*(\bbuty\b[^;]*\bprodukt\b|\bprodukt\b[^;]*\bbuty\b)"),
    ),
)
kryterium(
    "R.5.5",
    "Strona zamówień: zmodyfikowane zapytanie 3 z modelem wybranym w formularzu",
    wszystkie(
        kod_php(Z, r"SELECT\s[^;]*\sFROM\s[^;]*(\bbuty\b[^;]*\bprodukt\b|\bprodukt\b[^;]*\bbuty\b)[^;]*\sWHERE\s[^;]*model"),
        kod_php(Z, r"\$_(POST|GET|REQUEST)\s*\["),
        html_tekst(b_main_z, None, "TRZEWIKI SZNUROWANE"),
        html_tekst(b_main_z2, None, "TRAMPKI SLIP ON"),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt 1 wyświetla w liście rozwijanej nazwy modeli pobrane z bazy (4 opcje)",
    wszystkie(
        html_wartosci(b_main, "form select option", ["O-23-45", "P-59-03", "T-02-44", "T-03-32"], tylko_te=False, kolejnosc=False),
        html_tekst(blok(s_i_nowy, selektor="main"), "form select option", "N-11-77"),
    ),
)
kryterium(
    "R.5.7",
    "Skrypt 2: dla każdego rekordu blok z obrazem (źródło z bazy), nazwą produktu, modelem i ceną (4 bloki)",
    wszystkie(
        _blok_buta(s_i, "but1.png", "PÓŁBUTY WIZYTOWE", "P-59-03", "188"),
        _blok_buta(s_i, "but2.png", "TRZEWIKI SZNUROWANE", "T-02-44", "399"),
        _blok_buta(s_i, "but3.png", "TRAMPKI SLIP ON", "T-03-32", re.compile(r"77[.,]99")),
        _blok_buta(s_i, "but4.png", "OBUWIE TRENINGOWE", "O-23-45", "179"),
        _blok_buta(s_i_nowy, "but9.png", "KALOSZE WYSOKIE", "N-11-77", "65"),
    ),
)
kryterium(
    "R.5.8",
    "Skrypt 3: dla wybranego modelu obraz z bazy, nazwa produktu, kolor i materiał",
    wszystkie(
        _zamowiony_but(b_main_z, "but2.png", "TRZEWIKI SZNUROWANE", "brązowy", "skóra naturalna - zamsz"),
        _zamowiony_but(b_main_z2, "but3.png", "TRAMPKI SLIP ON", "granatowy", "materał tekstylny"),
        _zamowiony_but(b_main_z_nowy, "but9.png", "KALOSZE WYSOKIE", "zielony", "guma"),
    ),
)
kryterium(
    "R.5.9",
    "Skrypt 3: wyświetla rozmiar buta i koszt (cena z bazy * liczba par: 399 * 3 = 1197, 77.99 * 4 = 311.96)",
    wszystkie(_rozmiar_i_koszt(b_main_z, 43, "1 ?197"), _rozmiar_i_koszt(b_main_z2, 41, "311[.,]96")),
)
kryterium("R.5.10", "Zastosowana zmienna oraz znaczące nazewnictwo", ktorykolwiek(php_zmienna(I), php_zmienna(Z)))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
