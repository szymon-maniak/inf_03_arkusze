import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("ee09-2022-06-03", baza="hurtownia", import_sql="baza.sql", bez_komentarzy=True)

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
    wszystkie(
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
        # inni klienci mają najwięcej punktów
        zapytanie_jak_wzor(
            1,
            "SELECT imie, nazwisko, punkty FROM klienci ORDER BY punkty DESC LIMIT 3",
            przed="UPDATE klienci SET punkty = 9000 WHERE id = 3; UPDATE klienci SET punkty = 8000 WHERE id = 9; UPDATE klienci SET punkty = 5 WHERE id = 4",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa typu i liczba klientów (platynowy 2, złoty 3, zwykły 4)",
    wszystkie(
        zapytanie(
            2,
            wierszy=3,
            kolumn=2,
            nazwy_kolumn={0: "nazwa"},
            wszystkie_wiersze=[("platynowy", 2), ("złoty", 3), ("zwykły", 4)],
            kolejnosc=False,
        ),
        # klienci przypisani do innych typów
        zapytanie_jak_wzor(
            2,
            "SELECT nazwa, COUNT(*) FROM klienci JOIN typy ON Typy_id = typy.id GROUP BY nazwa",
            przed="UPDATE klienci SET Typy_id = 3 WHERE id IN (1, 7, 8)",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: zdjecie, imie, opinia dla klientów typu 2 i 3 (Anna, Ewa, Jan, John, Judy)",
    wszystkie(
        zapytanie(
            3,
            wierszy=5,
            kolumn=3,
            nazwy_kolumn=["zdjecie", "imie", "opinia"],
            wszystkie_wiersze=[
                ("anna.jpg", "Anna", "Dobra współpraca, zawsze świeże towary i miła obsługa"),
                ("ewa.jpg", "Ewa", "Polecam hurtownię za profesjonalne podejście do klienta"),
                ("janek.jpg", "Jan", "Polecam hurtownię za profesjonalne podejście do klienta"),
                ("john.jpg", "John", "Wszystkie transakcje przebiegły sprawnie"),
                ("judy.jpg", "Judy", "Truskawki, które zakupiłam były nieświeże, poza tym wszystko ok"),
            ],
            kolejnosc=False,
        ),
        # zamienieni autorzy opinii i inny typ klienta
        zapytanie_jak_wzor(
            3,
            "SELECT zdjecie, imie, opinia FROM klienci JOIN opinie ON klienci.id = Klienci_id WHERE Typy_id = 2 OR Typy_id = 3",
            przed="UPDATE opinie SET Klienci_id = 6 WHERE id = 1; UPDATE opinie SET Klienci_id = 1 WHERE id = 6; "
            "UPDATE klienci SET Typy_id = 2 WHERE id = 3; UPDATE klienci SET Typy_id = 1 WHERE id = 2",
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
        # pozostałe kolumny i dane bez zmian
        sql_sprawdz("SELECT id, Typy_id, imie, nazwisko, zdjecie, punkty FROM klienci", wierszy=9),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("opinie.php")
OPINIE = "SELECT zdjecie, imie, opinia FROM klienci JOIN opinie ON klienci.id = Klienci_id WHERE Typy_id IN (2, 3)"
NAJLEPSI = "SELECT CONCAT(imie, ' ', nazwisko, ', ', punkty, ' pkt.') FROM klienci ORDER BY punkty DESC LIMIT 3"
opinie = sql_wiersze(OPINIE)
najlepsi = [wiersz[0] for wiersz in sql_wiersze(NAJLEPSI)]

# Strona po zmianie danych w bazie: Krystyna ma typ 2 i najwięcej punktów, a skrypty mają wypisywać dane z bazy
wykonaj_sql("UPDATE klienci SET Typy_id = 2, punkty = 9000 WHERE id = 3")
s2 = pobierz_php("opinie.php")
opinie2 = sql_wiersze(OPINIE)
najlepsi2 = [wiersz[0] for wiersz in sql_wiersze(NAJLEPSI)]
wykonaj_sql("UPDATE klienci SET Typy_id = 1, punkty = 100 WHERE id = 3")

b_baner = blok(s, zawiera_selektor="h1")
b_glowny = blok(s, zawiera_tekst="Opinie naszych klientów")
b_opinia = blok(s, zawiera_selektor="img[alt]")
b_stopka1 = blok(s, zawiera_selektor="a")
b_stopka2 = blok(s, zawiera_selektor="ol")
b_stopka3 = blok(s, zawiera_tekst="Skontaktuj się")
b_stopka4 = blok(s, zawiera_tekst="Autor:")
b_glowny2 = blok(s2, zawiera_tekst="Opinie naszych klientów")
b_stopka22 = blok(s2, zawiera_selektor="ol")
b_stopki = [b_stopka1, b_stopka2, b_stopka3, b_stopka4]

kryterium(
    "R.2.1",
    "Obraz ewa.jpg: skalowany z zachowaniem proporcji do szerokości 150 px, wysokość 200 px (±2 px)",
    wszystkie(
        obraz("ewa.jpg", szerokosc=150, wysokosc=200, tolerancja_wys=2, format="JPEG"),
        obraz_z_oryginalu("ewa.jpg"),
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
    "Baner h1 'Hurtownia spożywcza'; główny h2 'Opinie naszych klientów' i h4; stopki: h3 (Autor: z numerem zdającego) i paragraf 'telefon 111222333'",
    wszystkie(
        html_tekst(b_baner, "h1", "Hurtownia spożywcza"),
        html_tekst(b_glowny, "h2", "Opinie naszych klientów"),
        html_tekst(b_glowny, "h4", re.compile(r"\w")),
        html_tekst(b_stopka1, "h3", "Współpracują z nami"),
        html_tekst(b_stopka2, "h3", "Nasi top klienci"),
        html_tekst(b_stopka3, "h3", "Skontaktuj się"),
        html_podpis(b_stopka4, "h3", "Autor:"),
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
    wszystkie(php_ok(s), php_ok(s2), php_polaczenie("opinie.php", "hurtownia", wymagaj_localhost_root=True)),
)

kryterium(
    "R.5.2",
    "Ostatnią operacją na bazie jest zamknięcie połączenia",
    wszystkie(
        php_zamkniecie("opinie.php"),
        # po ostatnim zamknięciu połączenia nie ma już zapytań ani odczytu wyników
        kod_php("opinie.php", r"(mysqli_close\s*\(|->\s*close\s*\(|=\s*null\s*;)(?!.*(mysqli_(query|fetch\w*)|->\s*(query|fetch\w*|execute))\s*\()"),
    ),
)

kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 3 (klienci + opinie, typ 2, 3) lub skrypt 2 zapytanie 1 (ORDER BY punkty DESC LIMIT 3)",
    ktorykolwiek(
        kod_php("opinie.php", r"SELECT.+(?:FROM|JOIN)\s+`?klienci`?.+(?:JOIN|,)\s*`?opinie`?|SELECT.+FROM\s+`?opinie`?.+(?:JOIN|,)\s*`?klienci`?"),
        kod_php("opinie.php", r"ORDER\s+BY\s+`?punkty`?\s+DESC.+LIMIT\s+3"),
    ),
)


def _bloki_opinii(b):
    """Bloki opinii (rodzice obrazów) w bloku głównym."""
    return [ElementRef(b.strona, img.parent, "blok opinii") for img in b.tag.select("img[alt]")] if b.tag is not None else []


def _osobne_bloki(b, ile):
    """Czy w bloku głównym jest `ile` osobnych bloków z obrazem i tekstem?"""
    tagi = [x.tag for x in _bloki_opinii(b)]
    return (
        len(tagi) == len({id(t) for t in tagi}) == ile
        and all(t.name in ("div", "section", "article", "aside") and t.select("blockquote, q, cite, p") for t in tagi),
        f"znaleziono {len(tagi)} bloków opinii z obrazem i tekstem, oczekiwano {ile} oddzielnych",
    )


def _opinie_z_imionami(b, wiersze):
    """Czy każda opinia (cytat) jest w jednym bloku ze zdjęciem i imieniem (h4) właściwego klienta?"""
    bloki = _bloki_opinii(b)
    for zdjecie, imie, opinia in wiersze:
        ok = any(
            wszystkie(
                html_atrybut(x, "img", "src", zdjecie),
                html_tekst(x, "h4", re.compile(rf"^\W*{re.escape(imie)}\W*$")),
                html_tekst(x, "blockquote, q, cite", opinia),
            )[0]
            for x in bloki
        )
        if not ok:
            return False, f"brak bloku, w którym są razem: {zdjecie}, imię {imie} w <h4> i opinia {opinia[:30]!r}..."
    return bool(wiersze), "brak opinii w bazie"

kryterium(
    "R.5.4",
    "Skrypt 1 dla każdego z 5 zwróconych wierszy tworzy blok z obrazem i tekstem",
    # po zmianie w bazie zapytanie zwraca o jeden wiersz więcej
    wszystkie(_osobne_bloki(b_glowny, 5), _osobne_bloki(b_glowny2, 6)),
)

kryterium(
    "R.5.5",
    "Skrypt 1 wyświetla obrazy o nazwach pobranych z bazy (anna, ewa, janek, john, judy .jpg)",
    wszystkie(
        html_wartosci(b_glowny, "img", ["anna.jpg", "ewa.jpg", "janek.jpg", "john.jpg", "judy.jpg"], atrybut="src", kolejnosc=False),
        # po zmianie w bazie także zdjęcie Krystyny
        html_wartosci(b_glowny2, "img", [zdjecie for zdjecie, _, _ in opinie2], atrybut="src", kolejnosc=False),
    ),
)

kryterium(
    "R.5.6",
    "Skrypt 1 wyświetla opinię (cytat) i imię jej autora (h4) każdego zwróconego wiersza",
    wszystkie(_opinie_z_imionami(b_glowny, opinie), _opinie_z_imionami(b_glowny2, opinie2)),
)

kryterium(
    "R.5.7",
    "Skrypt 2 wyświetla wiersze według wzoru '<imie> <nazwisko>, <punkty> pkt.'",
    # druga strona: po zmianie punktów w bazie
    wszystkie(html_tekst(b_stopka2, None, najlepsi), html_tekst(b_stopka22, None, najlepsi2)),
)

kryterium(
    "R.5.8",
    "Skrypt 2 wyświetla zwrócone wiersze jako elementy listy (3 elementy <li>)",
    wszystkie(html_wartosci(b_stopka2, "ol li", najlepsi), html_wartosci(b_stopka22, "ol li", najlepsi2)),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
