import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2025-06-11", baza="opony")

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy opony udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: 10 najtańszych opon (wszystkie pola)",
    zapytanie(
        1,
        wierszy=10,
        kolumn=5,
        sql_zawiera=[r"ORDER\s+BY\s+`?cena`?", r"LIMIT\s+10"],
        warunek_wierszy=lambda w: ([float(r[4]) for r in w] == sorted(float(r[4]) for r in w), "opony nie są posortowane rosnąco po cenie"),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: producent, model, sezon, cena opony o numerze katalogowym 9 (uLFA, AL135, zimowa)",
    zapytanie(2, wierszy=1, kolumn=4, warunek_wierszy=lambda w: ((w[0][0].lower(), w[0][1], w[0][2]) == ("ulfa", "AL135", "zimowa"), f"rekord: {w[0]}")),
)
kryterium("R.1.5", "Zapytanie 3: id_zam, ilosc, model, cena - jeden losowy rekord", zapytanie(3, wierszy=1, kolumn=4, nazwy_kolumn=["id_zam", "ilosc", "model", "cena"], sql_zawiera=[r"RAND\s*\(\s*\)", r"LIMIT\s+1\b"]))
kryterium(
    "R.1.6",
    "Zapytanie 4: obniżka ceny opon letnich o 25%",
    wszystkie(
        zapytanie(4, sql_zawiera=[r"UPDATE\s+`?opony`?", r"letnia"]),
        sql_sprawdz("SELECT COUNT(*) FROM opony WHERE sezon = 'letnia'", warunek_wierszy=lambda w: (int(w[0][0]) > 0, "brak opon letnich")),
        (sprawdzarka._stan.wyniki_zapytan.get(4, {}).get("zmieniono", 0) > 0, "zapytanie 4 nie zmieniło żadnych rekordów"),
    ),
)

# Strona opony.php
S = "opony.php"
s_get = pobierz_php(S)
b_main = blok(s_get, selektor="main")
b_aside = blok(s_get, selektor="main aside")
b_sek1 = blok(s_get, selektor="main section", indeks=0)
b_sek2 = blok(s_get, selektor="main section", indeks=1)
b_footer = blok(s_get, selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Grafika opona.png: przezroczyste tło (widoczna opona - sprawdzić ręcznie)", obraz("opona.png", przezroczyste=True))
kryterium("R.2.2", "Grafika opona.png: wysokość 250 px, szerokość 178 px (±5 px)", obraz("opona.png", 178, 250, tolerancja=5))
kryterium("R.2.3", "opony.php: <!DOCTYPE HTML>, lang='pl', kodowanie znaków w head", wszystkie(plik_istnieje(S), html5(s_get)))
kryterium("R.2.4", "Tytuł strony 'OPONY'", html_tytul(s_get, "OPONY"))
kryterium(
    "R.2.5",
    "Semantyczny podział: main -> aside + section + section, footer",
    wszystkie(html_semantyczne(s_get, ["main", "aside", "section", "footer"]), html_element(b_main, "aside", dokladnie=1), html_element(b_main, "section", dokladnie=2)),
)
kryterium(
    "R.2.6",
    "h2 'Opona dnia' w pierwszej sekcji; h2 'Najnowsze zamówienie' w drugiej; paragraf z numerem zdającego w stopce",
    wszystkie(html_tekst(b_sek1, "h2", "Opona dnia"), html_tekst(b_sek2, "h2", "Najnowsze zamówienie"), html_element(b_footer, "p")),
)
kryterium("R.2.7", "W pierwszej sekcji grafika opona z alt='Opona'", html_atrybut(b_sek1, "img[src='opona.png']", "alt", "Opona"))
kryterium("R.2.8", "W bloku bocznym blok z klasą opona oraz nagłówki h3 i h4", wszystkie(html_element(b_aside, ".opona"), html_element(b_aside, "h3"), html_element(b_aside, "h4")))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_get, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium("R.3.3", "Odnośnik 'więcej ofert' otwiera https://opona.pl/", ktorykolwiek(html_link(s_get, href="https://opona.pl/", tekst="więcej ofert"), html_link(s_get, href="https://opona.pl", tekst="więcej ofert")))

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family 'Trebuchet MS', sans-serif", css("styl.css", "*", "font-family", "Trebuchet MS, sans-serif"))
kryterium(
    "R.4.2",
    "Tło: blok boczny #C5CAE9; pierwsza sekcja #9FA8DA; druga sekcja i selektor h3 #7986CB; stopka #283593",
    wszystkie(
        css_dla("styl.css", b_aside, "background-color", "#C5CAE9"),
        css_dla("styl.css", b_sek1, "background-color", "#9FA8DA"),
        css_dla("styl.css", b_sek2, "background-color", "#7986CB"),
        css("styl.css", "h3", "background-color", "#7986CB"),
        css_dla("styl.css", b_footer, "background-color", "#283593"),
    ),
)
kryterium("R.4.3", "Biały kolor czcionki: stopka i h3", wszystkie(css_dla("styl.css", b_footer, "color", "white"), css("styl.css", "h3", "color", "white")))
kryterium(
    "R.4.4",
    "Wysokość: boczny 600px, obie sekcje 300px; szerokość: boczny 40%, obie sekcje 60%",
    wszystkie(
        css_dla("styl.css", b_aside, "height", "600px"),
        css_dla("styl.css", b_sek1, "height", "300px"),
        css_dla("styl.css", b_sek2, "height", "300px"),
        css_dla("styl.css", b_aside, "width", "40%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_sek1, "width", "60%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_sek2, "width", "60%", akceptuj_flex_grid=True),
    ),
)
kryterium(
    "R.4.5",
    "Selektor h2: text-align center, margin 0, padding 15px",
    wszystkie(css("styl.css", "h2", "text-align", "center"), css("styl.css", "h2", "margin", "0"), css("styl.css", "h2", "padding", "15px")),
)
kryterium("R.4.6", "Padding 20px: stopka i selektor img", wszystkie(css_dla("styl.css", b_footer, "padding", "20px"), css("styl.css", "img", "padding", "20px")))
kryterium("R.4.7", "Blok boczny: overflow auto", ktorykolwiek(css_dla("styl.css", b_aside, "overflow", "auto"), css_dla("styl.css", b_aside, "overflow-y", "auto")))
kryterium("R.4.8", "Obraz: float left", css("styl.css", "img", "float", "left"))
kryterium("R.4.9", "h3: font-size 140%", css("styl.css", "h3", "font-size", "140%"))
kryterium(
    "R.4.10",
    "Klasa .opona: tło #9FA8DA, margin 40px, border 2px dotted #283593, border-radius 30px",
    wszystkie(
        css("styl.css", ".opona", "background-color", "#9FA8DA"),
        css("styl.css", ".opona", "margin", "40px"),
        css("styl.css", ".opona", "border", "2px dotted #283593"),
        css("styl.css", ".opona", "border-radius", "30px"),
    ),
)

# R.5 Skrypty PHP
def _obrazy_sezonowe(w):
    mapa = {"letnia": "lato.png", "zimowa": "zima.png", "uniwersalna": "uniwer.png"}
    bloki = b_aside.tag.select(".opona") if b_aside.tag is not None else []
    if len(bloki) != len(w):
        return False, f"liczba bloków {len(bloki)} różna od liczby rekordów {len(w)}"
    for r, blk in zip(w, bloki):
        img = blk.find("img")
        if img is None or img.get("src") != mapa.get(r[0]):
            return False, f"opona sezonu {r[0]!r}: obraz {img.get('src') if img else None}, oczekiwano {mapa.get(r[0])}"
    return True, ""


def _wartosc_zamowienia():
    tekst = b_sek2.tag.get_text(" ", strip=True) if b_sek2.tag is not None else ""
    m = re.search(r"(\d+)\s+(\d+)\s+sztuki\s+modelu\s+(\S+)", tekst)
    m2 = re.search(r"Wartość\s+zamówienia\s+([\d.,]+)\s*zł", tekst, re.I)
    if not m or not m2:
        return False, "w drugiej sekcji brak tekstów '<id_zam> <ilosc> sztuki modelu <model>' i 'Wartość zamówienia <wartość> zł'"
    id_zam, ilosc = int(m.group(1)), int(m.group(2))
    with sprawdzarka._stan.conn.cursor() as cur:
        cur.execute("SELECT zamowienie.ilosc * opony.cena, zamowienie.ilosc FROM zamowienie JOIN opony USING (nr_kat) WHERE id_zam = %s", (id_zam,))
        rek = cur.fetchone()
    if rek is None or int(rek[1]) != ilosc:
        return False, f"zamówienie {id_zam} nie istnieje w bazie lub ma inną ilość"
    if abs(float(m2.group(1).replace(",", ".")) - float(rek[0])) > 0.01:
        return False, f"wartość zamówienia {m2.group(1)} zamiast {rek[0]}"
    return True, ""


kryterium("R.5.1", "Strona jest odświeżana co 10 sekund (nagłówek Refresh: 10 lub meta refresh)", ktorykolwiek(kod_php(S, r"header\s*\(\s*['\"]Refresh\s*:\s*10", regex=True), html_atrybut(s_get, "meta[http-equiv]", "content", "10", zawiera=True)))
kryterium("R.5.2", "Połączenie z serwerem bazy danych i wybór bazy opony; ostatnią operacją jest zamknięcie połączenia", php_polaczenie(S, "opony", wymagaj_zamkniecia=True))
kryterium(
    "R.5.3",
    "Skrypt 1 zawiera zapytanie 1 lub skrypt 2 - zapytanie 2 lub skrypt 3 - zapytanie 3",
    wszystkie(
        php_ok(s_get),
        ktorykolwiek(
            kod_php(S, r"SELECT\s+.*FROM\s+`?opony`?\s+ORDER\s+BY\s+`?cena`?\s+(ASC\s+)?LIMIT\s+10"),
            kod_php(S, r"SELECT\s+.*FROM\s+`?opony`?\s+WHERE\s+`?nr_kat`?\s*=\s*9"),
            kod_php(S, r"SELECT\s+.*FROM\s+`?zamowienie`?\s+JOIN\s+`?opony`?.*ORDER\s+BY\s+RAND"),
        ),
    ),
)
kryterium("R.5.4", "Skrypt 1 tworzy tyle bloków, ile wybiera zapytanie (10)", html_element(b_aside, ".opona", dokladnie=10))
kryterium(
    "R.5.5",
    "Skrypt 1 wyświetla teksty 'Opona: <producent> <model>' i 'Cena: <cena>'",
    sql_sprawdz(
        "SELECT producent, model, cena FROM opony ORDER BY cena ASC LIMIT 1",
        warunek_wierszy=lambda w: (
            html_tekst(b_aside, ".opona", f"Opona: {w[0][0]} {w[0][1]}")[0] and html_tekst(b_aside, ".opona", "Cena:")[0],
            "bloki w bloku bocznym nie zawierają tekstów 'Opona: <producent> <model>' i 'Cena: <cena>'",
        ),
    ),
)
kryterium("R.5.6", "Skrypt 1: obraz lato.png (letnia), zima.png (zimowa), uniwer.png (uniwersalna)", sql_sprawdz("SELECT sezon FROM opony ORDER BY cena ASC LIMIT 10", warunek_wierszy=_obrazy_sezonowe))
kryterium(
    "R.5.7",
    "Skrypt 2: '<producent> model <model>', 'Sezon: <sezon>', 'Tylko <cena> zł!' dla opony nr 9",
    sql_sprawdz(
        "SELECT producent, model, sezon, cena FROM opony WHERE nr_kat = 9",
        warunek_wierszy=lambda w: (
            html_tekst(b_sek1, None, f"{w[0][0]} model {w[0][1]}")[0]
            and html_tekst(b_sek1, None, f"Sezon: {w[0][2]}")[0]
            and re.search(r"Tylko\s+[\d.,]+\s*zł!", b_sek1.tag.get_text(" ", strip=True)) is not None,
            "pierwsza sekcja nie zawiera tekstów '<producent> model <model>', 'Sezon: <sezon>', 'Tylko <cena> zł!'",
        ),
    ),
)
kryterium("R.5.8", "Skrypt 3 wylicza wartość zamówienia jako iloczyn ceny i ilości opon", wszystkie(_wartosc_zamowienia(), kod_php(S, r"\$\w+(\[[^\]]+\])?\s*\*\s*\$\w+")))
kryterium("R.5.9", "Skrypt 3 wyświetla '<id_zam> <ilosc> sztuki modelu <model>' lub 'Wartość zamówienia <wartość> zł' z wyliczoną wartością", _wartosc_zamowienia())
kryterium("R.5.10", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
