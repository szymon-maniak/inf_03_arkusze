import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2022-06-03", baza="hurtownia", import_sql="baza.sql")

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import tabel z baza.sql do bazy hurtownia udokumentowany plikiem import.jpg")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: imie, nazwisko, punkty trzech klientów z największą liczbą punktów, malejąco",
    zapytanie(
        1,
        wierszy=3,
        kolumn=3,
        nazwy_kolumn=["imie", "nazwisko", "punkty"],
        wszystkie_wiersze=[
            ("Jan", "Nowak", 3305),
            ("Judy", "Beck", 3055),
            ("Ewa", "Nowakowska", 2045),
        ],
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa typu i liczba klientów (platynowy 2, złoty 3, zwykły 4)",
    zapytanie(
        2,
        wierszy=3,
        kolumn=2,
        nazwy_kolumn={0: "nazwa"},
        wszystkie_wiersze=[("platynowy", 2), ("złoty", 3), ("zwykły", 4)],
        kolejnosc=False,
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: zdjecie, imie, opinia dla klientów typu 2 i 3 (Anna, Ewa, Jan, John, Judy)",
    zapytanie(
        3,
        wierszy=5,
        kolumn=3,
        nazwy_kolumn=["zdjecie", "imie", "opinia"],
        warunek_wierszy=lambda w: (
            {str(r[1]) for r in w} == {"Anna", "Ewa", "Jan", "John", "Judy"},
            f"imiona: {[r[1] for r in w]}",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: dodanie do tabeli klienci kolumny adres typu VARCHAR(50)",
    wszystkie(
        zapytanie(4),
        sql_sprawdz(
            "SHOW COLUMNS FROM klienci",
            warunek_wierszy=lambda w: (
                any(str(r[0]).lower() == "adres" and str(r[1]).lower().replace(" ", "") == "varchar(50)" for r in w),
                "brak kolumny adres typu varchar(50)",
            ),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("opinie.php")

b_baner = blok(s, zawiera_selektor="h1")
b_glowny = blok(s, zawiera_tekst="Opinie naszych klientów")
b_opinia = blok(s, zawiera_selektor="img[alt]")
b_stopka1 = blok(s, zawiera_selektor="a")
b_stopka2 = blok(s, zawiera_selektor="ol")
b_stopka3 = blok(s, zawiera_tekst="Skontaktuj się")
b_stopka4 = blok(s, zawiera_tekst="Autor:")
b_stopki = [b_stopka1, b_stopka2, b_stopka3, b_stopka4]

kryterium(
    "R.2.1",
    "Obraz ewa.jpg: skalowany z zachowaniem proporcji do szerokości 150 px, wysokość 200 px (±2 px)",
    wszystkie(
        obraz("ewa.jpg", szerokosc=150, tolerancja=0, format="JPEG"),
        obraz("ewa.jpg", wysokosc=200, tolerancja=2),
    ),
)

kryterium("R.2.2", "Witrynę zapisano w pliku opinie.php", plik_istnieje("opinie.php"))

kryterium("R.2.3", "Kodowanie polskich znaków, <!DOCTYPE html> i język polski (lang='pl')", html5(s))

kryterium("R.2.4", "Tytuł strony: Opinie klientów", html_tytul(s, "Opinie klientów"))


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.5",
    "Podział na bloki (znaczniki sekcji): baner, główny i cztery bloki stopki",
    wszystkie(
        _rozne_bloki(b_baner, b_glowny, *b_stopki),
        html_element(s, "header, section, div, article, aside, main, nav, footer", min_ile=6),
    ),
)

kryterium(
    "R.2.6",
    "Baner h1 'Hurtownia spożywcza'; główny h2 'Opinie naszych klientów' i h4; stopki: h3 i paragraf 'telefon 111222333'",
    wszystkie(
        html_tekst(b_baner, "h1", "Hurtownia spożywcza"),
        html_tekst(b_glowny, "h2", "Opinie naszych klientów"),
        html_element(b_glowny, "h4", min_ile=1),
        html_tekst(b_stopka1, "h3", "Współpracują z nami"),
        html_tekst(b_stopka2, "h3", "Nasi top klienci"),
        html_tekst(b_stopka3, "h3", "Skontaktuj się"),
        html_tekst(b_stopka4, "h3", "Autor:"),
        ktorykolwiek(
            html_tekst(b_stopka3, "p", "telefon: 111222333"),
            html_tekst(b_stopka3, "p", "telefon 111222333"),
        ),
    ),
)

kryterium(
    "R.2.7",
    "W drugim bloku stopki lista numerowana (<ol>, <li>)",
    html_element(b_stopka2, "ol li", min_ile=1),
)

kryterium(
    "R.2.8",
    "W bloku głównym przynajmniej jeden obraz z tekstem alternatywnym 'klient'",
    html_atrybut(b_glowny, "img", "alt", "klient"),
)

kryterium(
    "R.2.9",
    "W bloku głównym przynajmniej jeden cytat (<blockquote>, <q> lub <cite>)",
    html_element(b_glowny, "blockquote, q, cite", min_ile=1),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu (baner, główny, 4 bloki stopki obok siebie)")

kryterium(
    "R.3.2",
    "Odnośnik 'Sklep 1' otwierający stronę http://sklep.pl/",
    html_link(b_stopka1, href="http://sklep.pl/", tekst="Sklep 1"),
)

kryterium(
    "R.3.3",
    "Zewnętrzny arkusz styl3.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl3.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

_CYTAT = [t for t in ("blockquote", "q", "cite") if b_glowny.tag is not None and b_glowny.tag.select(t)] or ["blockquote", "q", "cite"]


def _stopki(wlasciwosc, wartosc, **kw):
    return wszystkie(*(css_dla("styl3.css", b, wlasciwosc, wartosc, **kw) for b in b_stopki))


kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla wszystkich selektorów (*): Tahoma, sans-serif",
    css("styl3.css", "*", "font-family", "Tahoma, sans-serif"),
)

kryterium(
    "R.4.2",
    "Tło Tomato dla banera i wszystkich bloków stopki, Seashell dla bloku głównego",
    wszystkie(
        css_dla("styl3.css", b_baner, "background-color", "Tomato"),
        _stopki("background-color", "Tomato"),
        css_dla("styl3.css", b_glowny, "background-color", "Seashell"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera, wszystkich bloków stopki i odnośnika",
    wszystkie(
        css_dla("styl3.css", b_baner, "color", "white"),
        _stopki("color", "white"),
        css_dla("styl3.css", b_stopka1, "color", "white", selektor_html="a"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość: główny 500px (overflow: auto), stopki 160px; szerokość stopek 25%",
    wszystkie(
        css_dla("styl3.css", b_glowny, "height", "500px"),
        css_dla("styl3.css", b_glowny, "overflow", "auto"),
        _stopki("height", "160px"),
        wszystkie(*(css_dla("styl3.css", b, "width", "25%", akceptuj_flex_grid=True) for b in b_stopki)),
    ),
)

kryterium(
    "R.4.5",
    "Cytat i h4: czcionka pochylona (italic) o rozmiarze 150%",
    wszystkie(
        css("styl3.css", _CYTAT, "font-style", "italic"),
        css("styl3.css", _CYTAT, "font-size", "150%"),
        css("styl3.css", "h4", "font-style", "italic"),
        css("styl3.css", "h4", "font-size", "150%"),
    ),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka dla h1 i h2, do prawej dla h4",
    wszystkie(
        css("styl3.css", "h1", "text-align", "center"),
        css("styl3.css", "h2", "text-align", "center"),
        css("styl3.css", "h4", "text-align", "right"),
    ),
)

kryterium(
    "R.4.7",
    "Margin 10px dla img, margin-right 40px dla h4, padding 10px dla banera i cytatu",
    wszystkie(
        css("styl3.css", "img", "margin", "10px"),
        css("styl3.css", "h4", "margin-right", "40px"),
        css_dla("styl3.css", b_baner, "padding", "10px"),
        css("styl3.css", _CYTAT, "padding", "10px"),
    ),
)

kryterium(
    "R.4.8",
    "Blok opinii (klasa, nie id): tło białe, kolor DimGray, szerokość 60%, wysokość 220px, margin 40px / auto",
    wszystkie(
        css_dla("styl3.css", b_opinia, "background-color", "white", zakaz_id=True),
        css_dla("styl3.css", b_opinia, "color", "DimGray", zakaz_id=True),
        css_dla("styl3.css", b_opinia, "width", "60%", zakaz_id=True),
        css_dla("styl3.css", b_opinia, "height", "220px", zakaz_id=True),
        css_dla("styl3.css", b_opinia, "margin-top", "40px", zakaz_id=True),
        css_dla("styl3.css", b_opinia, "margin-bottom", "40px", zakaz_id=True),
        css_dla("styl3.css", b_opinia, "margin-left", "auto", zakaz_id=True),
        css_dla("styl3.css", b_opinia, "margin-right", "auto", zakaz_id=True),
    ),
)

kryterium(
    "R.4.9",
    "Cień bloku opinii: box-shadow 0 0 10px 5px DimGray",
    css_dla("styl3.css", b_opinia, "box-shadow", "0 0 10px 5px DimGray", zakaz_id=True),
)

kryterium(
    "R.4.10",
    "Obraz (selektor img): opływanie tekstem po prawej (float: left) i border-radius 10px",
    wszystkie(
        css("styl3.css", "img", "float", "left"),
        css("styl3.css", "img", "border-radius", "10px"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Połączenie z serwerem bazy danych i wybór bazy hurtownia; brak błędów PHP",
    wszystkie(php_ok(s), php_polaczenie("opinie.php", "hurtownia")),
)

kryterium("R.5.2", "Ostatnią operacją na bazie jest jej zamknięcie", php_zamkniecie("opinie.php"))

kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 3 (klienci + opinie, typ 2, 3) lub skrypt 2 zapytanie 1 (ORDER BY punkty DESC LIMIT 3)",
    ktorykolwiek(
        kod_php("opinie.php", r"SELECT.+(?:FROM|JOIN)\s+`?klienci`?.+(?:JOIN|,)\s*`?opinie`?|SELECT.+FROM\s+`?opinie`?.+(?:JOIN|,)\s*`?klienci`?"),
        kod_php("opinie.php", r"ORDER\s+BY\s+`?punkty`?\s+DESC.+LIMIT\s+3"),
    ),
)


def _bloki_opinii():
    if b_glowny.tag is None:
        return []
    obrazy = b_glowny.tag.select("img[alt]")
    return [img.parent for img in obrazy]


_bloki = _bloki_opinii()

kryterium(
    "R.5.4",
    "Skrypt 1 dla każdego z 5 zwróconych wierszy tworzy blok z obrazem i tekstem",
    (
        len(_bloki) == 5
        and len({id(b) for b in _bloki}) == 5
        and all(b.select("blockquote, q, cite, p") for b in _bloki)
        and all(b.name in ("div", "section", "article", "aside") for b in _bloki),
        f"znaleziono {len(_bloki)} bloków opinii z obrazem i tekstem, oczekiwano 5 oddzielnych",
    ),
)

kryterium(
    "R.5.5",
    "Skrypt 1 wyświetla obrazy o nazwach pobranych z bazy (anna, ewa, janek, john, judy .jpg)",
    wszystkie(*(
        html_atrybut(b_glowny, "img", "src", n)
        for n in ("anna.jpg", "ewa.jpg", "janek.jpg", "john.jpg", "judy.jpg")
    )),
)

kryterium(
    "R.5.6",
    "Skrypt 1 wyświetla opinię (cytat) i imię (h4) każdego zwróconego wiersza",
    wszystkie(
        html_element(b_glowny, "h4", min_ile=5),
        html_tekst(b_glowny, "h4", ["Anna", "Ewa", "Jan", "John", "Judy"]),
        html_tekst(b_glowny, "blockquote, q, cite", [
            "Dobra współpraca, zawsze świeże towary i miła obsługa",
            "Polecam hurtownię za profesjonalne podejście do klienta",
            "Polecam hurtownię za profesjonalne podejście do klienta",
            "Wszystkie transakcje przebiegły sprawnie",
            "Truskawki, które zakupiłam były nieświeże, poza tym wszystko ok",
        ]),
    ),
)

kryterium(
    "R.5.7",
    "Skrypt 2 wyświetla wiersze według wzoru '<imie> <nazwisko>, <punkty> pkt.'",
    html_tekst(b_stopka2, "li", ["Jan Nowak, 3305 pkt.", "Judy Beck, 3055 pkt.", "Ewa Nowakowska, 2045 pkt."]),
)

kryterium(
    "R.5.8",
    "Skrypt 2 wyświetla zwrócone wiersze jako elementy listy (3 elementy <li>)",
    html_element(b_stopka2, "ol li", dokladnie=3),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
