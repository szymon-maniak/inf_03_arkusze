import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-06-07", baza="wazenietirow", bez_komentarzy=True)

# Czy dzien i czas to chwila obecna (z dokładnością do 2 minut)?
TERAZ = "COALESCE(ABS(TIMESTAMPDIFF(SECOND, TIMESTAMP(dzien, czas), NOW())) < 120, 0)"

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy wazenietirow udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: aktualizacja dzien i czas na bieżące dla lokalizacje_id 2..4",
    wszystkie(
        zapytanie(1, sql_zawiera=r"CUR(?:DATE|TIME)|CURRENT_(?:DATE|TIME)|NOW\s*\("),
        sql_sprawdz(
            "SELECT COUNT(*) FROM wagi WHERE lokalizacje_id IN (2, 3, 4) AND dzien = CURDATE()",
            wartosc=13,
        ),
        sql_sprawdz(
            "SELECT COUNT(*) FROM wagi WHERE lokalizacje_id IN (1, 6) AND dzien != '2022-01-20'",
            wartosc=0,
        ),
        # aktualne mają być data i czas, a pozostałe wiersze i pola (także dla lokalizacje_id 5) bez zmian
        zapytanie_jak_wzor(
            1,
            "UPDATE wagi SET dzien = CURRENT_DATE, czas = CURRENT_TIME WHERE lokalizacje_id BETWEEN 2 AND 4",
            przed="UPDATE wagi SET lokalizacje_id = 3 WHERE id = 2",
            kontrola=f"SELECT id, lokalizacje_id, waga, rejestracja, {TERAZ}, IF({TERAZ}, '', CONCAT(dzien, ' ', czas)) FROM wagi",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: wybór kolumny ulica z tabeli lokalizacje (6 ulic)",
    wszystkie(
        zapytanie(
            2,
            wierszy=6,
            kolumn=1,
            nazwy_kolumn=["ulica"],
            wszystkie_wiersze=[
                ("Ślężna",), ("Tyska",), ("Średzka",),
                ("Wilanowska",), ("Żmigrodzka",), ("Karkonowska",),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(2, "SELECT ulica FROM lokalizacje", przed="INSERT INTO lokalizacje (ulica) VALUES ('Opolska')"),
    ),
)


def _sprawdz_wstawiony_rekord(wiersze):
    if not wiersze:
        return False, "brak wstawionego wiersza (id > 22) w tabeli wagi"
    lok_id, waga, rej = wiersze[0][0], float(wiersze[0][1]), str(wiersze[0][2])
    if lok_id != 5:
        return False, f"lokalizacje_id={lok_id}, oczekiwano 5"
    if not (1 <= waga <= 10):
        return False, f"waga={waga} poza przedziałem 1..10"
    if rej != "DW12345":
        return False, f"rejestracja={rej!r}, oczekiwano 'DW12345'"
    return True, ""


def _losowe_wagi(ile=300):
    """Powtarza zapytanie 3: wagi mają być losowe z całego przedziału 1..10, a data i czas aktualne."""
    wynik_zap = sprawdzarka._stan.wyniki_zapytan.get(3)
    if not wynik_zap or not wynik_zap["ok"]:
        return False, "zapytanie 3 nie działa"
    try:
        wykonaj_sql(f"DELETE FROM wagi WHERE id > 22; START TRANSACTION; {(wynik_zap['sql'].rstrip().rstrip(';') + ';') * ile} COMMIT")
    except Exception as e:
        return False, f"zapytania 3 nie można wykonać kilka razy: {e}"
    wiersze = sql_wiersze(f"SELECT lokalizacje_id, waga, rejestracja, {TERAZ} FROM wagi WHERE id > 22")
    wykonaj_sql("DELETE FROM wagi WHERE id > 22; ALTER TABLE wagi AUTO_INCREMENT = 23")
    if len(wiersze) != ile or any((lok, rej, teraz) != (5, "DW12345", 1) for lok, _, rej, teraz in wiersze):
        return False, "zapytanie 3 nie wstawia zawsze lokalizacje_id 5, rejestracji DW12345 oraz aktualnej daty i czasu"
    wagi = [float(waga or 0) for _, waga, _, _ in wiersze]
    # przy 300 losowaniach z przedziału 1..10 muszą się trafić wartości z obu jego końców
    ok = min(wagi) >= 1 and max(wagi) <= 10 and min(wagi) < 2 and max(wagi) > 9
    return ok, f"waga jest losowana z przedziału {min(wagi):g}..{max(wagi):g}, oczekiwano 1..10"


kryterium(
    "R.1.5",
    "Zapytanie 3: wstawienie do wagi (lokalizacje_id=5, losowa waga 1..10, DW12345, bieżąca data i czas)",
    wszystkie(
        zapytanie(3, sql_zawiera=[r"RAND\s*\(", r"CUR(?:DATE|TIME)|CURRENT_(?:DATE|TIME)|NOW\s*\("]),
        sql_sprawdz(
            "SELECT lokalizacje_id, waga, rejestracja FROM wagi WHERE id > 22 AND dzien = CURDATE()",
            warunek_wierszy=_sprawdz_wstawiony_rekord,
        ),
        _losowe_wagi(),
    ),
)


def _sprawdz_zap4(wiersze):
    # W wierszu mogą być różne kolejności kolumn (rejestracja, ulica, waga, dzien, czas) lub (rejestracja, waga, dzien, czas, ulica)
    for r in wiersze:
        liczby = [x for x in r if isinstance(x, (int, float))]
        if not liczby or max(liczby) <= 5:
            return False, f"znaleziono wiersz z wagą <= 5: {r}"
    return True, ""


# Kolejność pól w zapytaniu 4 jest dowolna, więc wzór ma taką samą kolejność jak sprawdzane zapytanie
POLA4 = ["rejestracja", "ulica", "waga", "dzien", "czas"]
kolumny4 = [k.lower() for k in sprawdzarka._stan.wyniki_zapytan.get(4, {}).get("kolumny", [])]
kolejnosc4 = kolumny4 if sorted(kolumny4) == sorted(POLA4) else POLA4

kryterium(
    "R.1.6",
    "Zapytanie 4: rejestracja, waga, dzien, czas, ulica dla pojazdów o wadze > 5 (min. 9 wierszy)",
    wszystkie(
        zapytanie(4, min_wierszy=9, kolumn=5, warunek_wierszy=_sprawdz_zap4),
        zapytanie_jak_wzor(
            4,
            f"SELECT {', '.join(kolejnosc4)} FROM wagi JOIN lokalizacje ON lokalizacje_id = lokalizacje.id WHERE waga > 5",
            przed="UPDATE wagi SET waga = 5.5 WHERE id = 1; UPDATE wagi SET waga = 5 WHERE id = 2",
        ),
    ),
)

# Zgodnie z uwagą z zasad: przed sprawdzeniem strony usuwamy wstawione wiersze (id > 22)
wykonaj_sql("DELETE FROM `wagi` WHERE id > 22")

# Pobranie strony PHP (uruchamia też Skrypt 3, który wstawia nowy rekord)
WAZENIA_SQL = (
    "SELECT rejestracja, ulica, waga, CAST(dzien AS CHAR), CAST(czas AS CHAR) "
    "FROM wagi JOIN lokalizacje ON lokalizacje_id = lokalizacje.id WHERE waga > 5"
)


def _wazenia():
    """Wiersze, które powinien wyświetlić skrypt 2 (waga tak, jak wyświetla ją PHP, np. 6, a nie 6.0)."""
    return [(rej, ulica, f"{waga:g}", dzien, czas) for rej, ulica, waga, dzien, czas in sql_wiersze(WAZENIA_SQL)]


WAZENIA = _wazenia()
wykonaj_sql("SET time_zone = 'SYSTEM'")  # baza.sql ustawia czas UTC, a skrypt PHP zapisuje czas lokalny
strona = pobierz_php("wazenie.php")
WSTAWIONE = f"SELECT lokalizacje_id, waga, rejestracja FROM wagi WHERE id > 22 AND rejestracja = 'DW12345' AND {TERAZ}"
wstawiony = sql_wiersze(WSTAWIONE)

# Druga strona po zmianie danych: wyniki mają pochodzić z bazy, a nie z kodu strony
wykonaj_sql(
    "DELETE FROM wagi WHERE id > 22; UPDATE lokalizacje SET ulica = 'Opolska' WHERE id = 1; UPDATE wagi SET waga = 5.5 WHERE id = 3"
)
WAZENIA2 = _wazenia()
strona2 = pobierz_php("wazenie.php")
wykonaj_sql(
    "DELETE FROM wagi WHERE id > 22; UPDATE lokalizacje SET ulica = 'Ślężna' WHERE id = 1; UPDATE wagi SET waga = 2 WHERE id = 3"
)
ULICE = ["Ślężna", "Tyska", "Średzka", "Wilanowska", "Żmigrodzka", "Karkonowska"]

# Bloki strony
b_baner1 = blok(strona, zawiera_selektor="h1")
b_baner2 = blok(strona, zawiera_selektor="img[src='obraz1.png']")
b_lewy = blok(strona, zawiera_tekst="Lokalizacje wag")
b_srodkowy = blok(strona, zawiera_tekst="Alerty")
b_prawy = blok(strona, zawiera_selektor="img[src='obraz2.jpg']")
b_stopka = blok(strona, selektor="footer")


b_lewy2 = blok(strona2, zawiera_tekst="Lokalizacje wag")
b_srodkowy2 = blok(strona2, zawiera_tekst="Alerty")
SEMANTYCZNE = ["main", "section", "article", "aside", "nav"]


def _blok_semantyczny(b):
    """Czy blok jest semantycznym znacznikiem HTML5 albo blokiem div zagnieżdżonym w takim znaczniku?"""
    ok = b.tag is not None and (b.tag.name in SEMANTYCZNE or b.tag.find_parent(SEMANTYCZNE) is not None)
    return ok, f"blok nie jest semantycznym znacznikiem sekcji: {b.opis}"


def _wiersze_skryptu2(b, wazenia):
    """Czy tabela zawiera dokładnie wiersze zwrócone zapytaniem 4 (i ewentualnie rekord wstawiony przez skrypt 3)?"""
    return wszystkie(
        html_tabela(b, min_wierszy=len(wazenia) + 1, kolumn=5, wymagaj_th=True, wymagaj_td=True),
        html_element(b, "table tr", max_ile=len(wazenia) + 2),
        html_wiersze_tabeli(b, wazenia, kolejnosc=False),
    )


# R.2 Zawartość witryny internetowej
recznie("R.2.1", "obraz1.png zmodyfikowano: widnieje tonaż 5T, napis 8T nie jest widoczny")
kryterium(
    "R.2.2",
    "obraz2.jpg odbito wzdłuż osi pionowej i przeskalowano do 350x285 px (± 5 px)",
    wszystkie(
        obraz("obraz2.jpg", szerokosc=350, format="JPG"),
        obraz("obraz2.jpg", wysokosc=285, tolerancja=5),
        obraz_z_oryginalu("obraz2.jpg", przeksztalcenie="odbicie_poziome"),
    ),
)
kryterium(
    "R.2.3",
    "wazenie.php: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(plik_istnieje("wazenie.php"), html5(strona)),
)
kryterium("R.2.4", "Tytuł strony 'Ważenie samochodów ciężarowych'", html_tytul(strona, "Ważenie samochodów ciężarowych"))
kryterium(
    "R.2.5",
    "Podział strony na bloki (2 banery, lewy, środkowy, prawy, stopka) ze znacznikami semantycznymi HTML5",
    wszystkie(
        html_semantyczne(strona, ["header", "footer"]),
        *(_blok_semantyczny(b) for b in (b_lewy, b_srodkowy, b_prawy)),
        html_element(b_baner1, "h1"),
        html_element(b_baner2, "img"),
        html_element(b_lewy, "ol"),
        html_element(b_srodkowy, "table"),
        html_element(b_prawy, "img"),
    ),
)
kryterium(
    "R.2.6",
    "Nagłówki h1/h2 oraz paragraf z numerem zdającego w stopce",
    wszystkie(
        html_tekst(b_baner1, "h1", "Ważenie pojazdów we Wrocławiu"),
        html_tekst(b_lewy, "h2", ["Lokalizacje wag", "Kontakt"]),
        html_tekst(b_srodkowy, "h2", "Alerty"),
        html_podpis(b_stopka, "p", "Stronę wykonał:"),
    ),
)
kryterium(
    "R.2.7",
    "W bloku lewym jedna lista numerowana <ol> z elementami <li>",
    wszystkie(
        html_element(b_lewy, "ol", dokladnie=1),
        html_element(b_lewy, "ol > li", min_ile=1),
    ),
)
kryterium(
    "R.2.8",
    "W bloku środkowym jedna tabela o pięciu kolumnach (<table>, <tr>, <td>)",
    wszystkie(
        html_element(b_srodkowy, "table", dokladnie=1),
        html_tabela(b_srodkowy, kolumn=5, wymagaj_th=True, wymagaj_td=True),
    ),
)


def _sprawdz_naglowki_tabeli():
    if b_srodkowy.tag is None:
        return False, "brak bloku środkowego"
    tab = b_srodkowy.tag.find("table")
    if not tab:
        return False, "brak tabeli w bloku środkowym"
    tr0 = tab.find("tr")
    if not tr0:
        return False, "brak pierwszego wiersza tabeli"
    ths = [normalizuj_tekst(th.get_text(" ", strip=True)) for th in tr0.find_all("th")]
    ocz = ["rejestracja", "ulica", "waga", "dzien", "czas"]
    if ths != ocz:
        return False, f"nagłówki <th> to {ths}, oczekiwano kolejno {ocz}"
    return True, ""


kryterium(
    "R.2.9",
    "Pierwszy wiersz tabeli zawiera <th> kolejno: rejestracja, ulica, waga, dzień, czas",
    _sprawdz_naglowki_tabeli(),
)
kryterium(
    "R.2.10",
    "W 2. banerze obraz1.png (alt='waga'), w prawym obraz2.jpg (alt='tir')",
    wszystkie(
        html_atrybut(b_baner2, "img", "src", "obraz1.png"),
        html_atrybut(b_baner2, "img[src='obraz1.png']", "alt", "waga", tolerancyjnie=True),
        html_atrybut(b_prawy, "img", "src", "obraz2.jpg"),
        html_atrybut(b_prawy, "img[src='obraz2.jpg']", "alt", "tir", tolerancyjnie=True),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "Odnośnik pocztowy mailto:wazenie@wroclaw.pl",
    html_link(strona, href="mailto:wazenie@wroclaw.pl"),
)
kryterium(
    "R.3.3",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(strona, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Tahoma", css("styl.css", "*", "font-family", "Tahoma"))
kryterium(
    "R.4.2",
    "Tło #519657 i kolor white (oba banery), tło #E1E1E1 (lewy, środkowy, prawy), #80C683 (stopka)",
    wszystkie(
        css_dla("styl.css", b_baner1, "background-color", "#519657"),
        css_dla("styl.css", b_baner2, "background-color", "#519657"),
        css_dla("styl.css", b_baner1, "color", "white"),
        css_dla("styl.css", b_baner2, "color", "white"),
        css_dla("styl.css", b_lewy, "background-color", "#E1E1E1"),
        css_dla("styl.css", b_srodkowy, "background-color", "#E1E1E1"),
        css_dla("styl.css", b_prawy, "background-color", "#E1E1E1"),
        css_dla("styl.css", b_stopka, "background-color", "#80C683"),
    ),
)
kryterium(
    "R.4.3",
    "Wysokość: oba banery 150px, bloki lewy, środkowy i prawy 450px",
    wszystkie(
        css_dla("styl.css", b_baner1, "height", "150px"),
        css_dla("styl.css", b_baner2, "height", "150px"),
        css_dla("styl.css", b_lewy, "height", "450px"),
        css_dla("styl.css", b_srodkowy, "height", "450px"),
        css_dla("styl.css", b_prawy, "height", "450px"),
    ),
)
kryterium(
    "R.4.4",
    "Szerokość: baner1 70%, baner2 30%, lewy i prawy 25%, środkowy 50%, jedynie obraz2.jpg 100%",
    wszystkie(
        css_dla("styl.css", b_baner1, "width", "70%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_baner2, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_lewy, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_srodkowy, "width", "50%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "width", "100%", selektor_html="img[src='obraz2.jpg']"),
        nie_(css_dla("styl.css", b_baner2, "width", "100%", selektor_html="img[src='obraz1.png']"), "width: 100% dotyczy też obraz1.png"),
    ),
)
kryterium(
    "R.4.5",
    "text-align center dla obu banerów i stopki",
    wszystkie(
        css_dla("styl.css", b_baner1, "text-align", "center"),
        css_dla("styl.css", b_baner2, "text-align", "center"),
        css_dla("styl.css", b_stopka, "text-align", "center"),
    ),
)
kryterium(
    "R.4.6",
    "padding 2px dla selektora td oraz 100px 0 jedynie dla obraz2.jpg",
    wszystkie(
        css("styl.css", "td", "padding", "2px"),
        css_dla("styl.css", b_prawy, "padding-top", "100px", selektor_html="img[src='obraz2.jpg']"),
        css_dla("styl.css", b_prawy, "padding-bottom", "100px", selektor_html="img[src='obraz2.jpg']"),
        css_dla("styl.css", b_prawy, "padding-left", "0", selektor_html="img[src='obraz2.jpg']"),
        css_dla("styl.css", b_prawy, "padding-right", "0", selektor_html="img[src='obraz2.jpg']"),
        nie_(css_dla("styl.css", b_baner2, "padding-top", "100px", selektor_html="img[src='obraz1.png']"), "padding 100px dotyczy też obraz1.png"),
    ),
)
kryterium(
    "R.4.7",
    "Blok środkowy: overflow auto lub scroll",
    css_dla("styl.css", b_srodkowy, "overflow", ("auto", "scroll")),
)
kryterium("R.4.8", "Selektor table: border 1px solid #80C683", css("styl.css", "table", "border", "1px solid #80C683"))
kryterium(
    "R.4.9",
    "tr:hover: background-color #80C683",
    css("styl.css", ["tr:hover", "table tr:hover", "tbody tr:hover"], "background-color", "#80C683"),
)
kryterium(
    "R.4.10",
    "Ostatni wiersz tabeli ma czerwone tło (np. tr:nth-last-child(1) / tr:last-child)",
    wszystkie(
        css(
            "styl.css",
            [
                "tr:nth-last-child(1)",
                "tr:last-child",
                "tr:last-of-type",
                "tr:nth-last-of-type(1)",
                "table tr:nth-last-child(1)",
                "table tr:last-child",
                "tbody tr:nth-last-child(1)",
                "tbody tr:last-child",
                "tbody tr:last-of-type",
            ],
            "background-color",
            "red",
        ),
        nie_(
            css_dla("styl.css", b_srodkowy, "background-color", "red", selektor_html="tr:has(th)"),
            "czerwone tło ma także wiersz nagłówkowy tabeli",
        ),
    ),
)

# R.5 Skrypt połączenia z bazą
kryterium(
    "R.5.1",
    "Skrypt PHP bez błędów wykonania, połączenie z bazą wazenietirow",
    wszystkie(php_ok(strona), php_polaczenie("wazenie.php", "wazenietirow")),
)
kryterium("R.5.2", "Zamknięcie połączenia z bazą", php_zamkniecie("wazenie.php"))
kryterium(
    "R.5.3",
    "Skrypt 1 (zap. 2) lub skrypt 2 (zap. 4) lub skrypt 3 (zap. 3)",
    ktorykolwiek(
        kod_php("wazenie.php", r"SELECT\s+`?ulica`?\s+FROM\s+`?lokalizacje`?"),
        kod_php("wazenie.php", r"waga\s*>\s*5"),
        kod_php("wazenie.php", r"INSERT\s+INTO\s+`?wagi`?"),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla nazwy ulic wg wzoru 'ulica <nazwa_ulicy>' (6 elementów)",
    wszystkie(
        html_wartosci(b_lewy, "ol li", [f"ulica {ulica}" for ulica in ULICE], kolejnosc=False),
        # po zmianie nazwy ulicy w bazie
        html_wartosci(b_lewy2, "ol li", [f"ulica {ulica}" for ulica in ["Opolska", *ULICE[1:]]], kolejnosc=False),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 2 wyświetla w tabeli wiersze zwrócone zapytaniem 4 (waga > 5, min. 9 wierszy danych)",
    # drugi raz po zmianie danych w bazie
    wszystkie(_wiersze_skryptu2(b_srodkowy, WAZENIA), _wiersze_skryptu2(b_srodkowy2, WAZENIA2)),
)
kryterium(
    "R.5.6",
    "Skrypt 3 odświeża aktualną stronę co 10 sekund (header refresh: 10)",
    ktorykolwiek(
        kod_php("wazenie.php", r"header\s*\(\s*['\"]refresh\s*:\s*10(?![\d.])"),
        html_znacznik(strona, "meta[http-equiv]", {"http-equiv": "refresh", "content": re.compile(r"^10(?![\d.])")}),
    ),
)
kryterium(
    "R.5.7",
    "Skrypt 3 wstawia nowy rekord do tabeli wagi (DW12345, lokalizacje_id=5, aktualna data i czas)",
    _sprawdz_wstawiony_rekord(wstawiony),
)
recznie("R.5.8", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
