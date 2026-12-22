import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2025-06-11", baza="opony", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy opony udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: 10 najtańszych opon (wszystkie pola)",
    wszystkie(
        zapytanie(1, wierszy=10, kolumn=5),
        # ceny bez powtórzeń, żeby kolejność była jednoznaczna
        zapytanie_jak_wzor(1, "SELECT * FROM opony ORDER BY cena LIMIT 10", przed="UPDATE opony SET cena = 50 + (nr_kat * 37) % 101"),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: producent, model, sezon, cena opony o numerze katalogowym 9 (uLFA, AL135, zimowa)",
    wszystkie(
        zapytanie(2, wierszy=1, kolumn=4, warunek_wierszy=lambda w: ((w[0][0].lower(), w[0][1], w[0][2]) == ("ulfa", "AL135", "zimowa"), f"rekord: {w[0]}")),
        zapytanie_jak_wzor(
            2, "SELECT producent, model, sezon, cena FROM opony WHERE nr_kat = 9", przed="UPDATE opony SET model = 'XX1', cena = 999 WHERE nr_kat = 9"
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: id_zam, ilosc, model, cena (tabele połączone relacją po nr_kat) - jeden losowy rekord",
    wszystkie(
        zapytanie(
            3, wierszy=1, kolumn=4, sql_zawiera=[r"ORDER\s+BY\s+RAND\s*\(\s*\)\s*LIMIT\s+(0\s*,\s*)?1\b", r"\bnr_kat\b|NATURAL\s+(INNER\s+)?JOIN"]
        ),
        # gdy w bazie jest tylko jedno zamówienie, wynik losowania jest znany
        zapytanie_jak_wzor(
            3, "SELECT id_zam, ilosc, model, cena FROM zamowienie JOIN opony USING(nr_kat)", przed="DELETE FROM zamowienie WHERE id_zam <> 3", kolejnosc=False
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: obniżka ceny opon letnich o 25%",
    wszystkie(
        zapytanie(4),
        zapytanie_jak_wzor(
            4, "UPDATE opony SET cena = cena - cena * 0.25 WHERE sezon = 'letnia'", przed="UPDATE opony SET cena = 1000 WHERE nr_kat = 1"
        ),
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
kryterium("R.2.1", "Grafika opona.png: przezroczyste tło i widoczna opona", wszystkie(obraz("opona.png", przezroczyste=True), (obraz_z_oryginalu("opona.png", "opona.jpg")[0], "na grafice opona.png nie widać opony z opona.jpg")))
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
    wszystkie(html_tekst(b_sek1, "h2", "Opona dnia"), html_tekst(b_sek2, "h2", "Najnowsze zamówienie"), html_podpis(b_footer, "p", "Stronę wykonał:")),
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


def _cena(cena):
    """Wzorzec ceny z bazy: 101.50 pasuje do 101.50, 101,50 i 101.5, ale nie do 1101.50 ani 101.55."""
    calosc, grosze = f"{cena:.2f}".split(".")
    ulamek = {"00": "([.,]00?)?"}.get(grosze, rf"[.,]{grosze[0]}0?" if grosze[1] == "0" else rf"[.,]{grosze}")
    return rf"(?<![\d.,]){calosc}{ulamek}(?![.,]?\d)"


def _opona_z_cena(w):
    """Czy przynajmniej jeden blok ma oba teksty tej samej opony: 'Opona: <producent> <model>' i 'Cena: <cena>'?"""
    bloki = [normalizuj_tekst(b.get_text(" ")) for b in b_aside.tag.select(".opona")] if b_aside.tag is not None else []
    return any(
        normalizuj_tekst(f"Opona: {producent} {model}") in blok_opony and re.search(rf"cena:\s*{_cena(cena)}", blok_opony)
        for producent, model, cena in w for blok_opony in bloki
    ), "żaden blok nie zawiera tekstów 'Opona: <producent> <model>' i 'Cena: <cena>' z wartościami tej samej opony z bazy"


def _zamowienie(strona, wymagana_wartosc):
    """Czy teksty o losowym zamówieniu w drugiej sekcji zgadzają się z bazą (wartość = ilość * cena)?"""
    b = blok(strona, selektor="main section", indeks=1)
    tekst = re.sub(r"\s+", " ", b.tag.get_text(" ")) if b.tag is not None else ""
    zamowienie = re.search(r"(\d+) (\d+) sztuki modelu (\S+)", tekst, re.I)
    wartosc = re.search(r"Wartość zamówienia:? (\d[\d ]*(?:[.,]\d+)?) ?zł", tekst, re.I)
    if wartosc is None and (wymagana_wartosc or zamowienie is None):
        return False, "w drugiej sekcji brak tekstu 'Wartość zamówienia <wartość> zł'"
    baza = {
        str(nr): (str(ilosc), model, float(cena) * ilosc)
        for nr, ilosc, model, cena in sql_wiersze("SELECT id_zam, ilosc, model, cena FROM zamowienie JOIN opony USING(nr_kat)")
    }
    if zamowienie is not None:
        nr, ilosc, model = zamowienie.groups()
        if nr not in baza or (not wymagana_wartosc and baza[nr][:2] != (ilosc, model)):
            return False, f"tekst {zamowienie.group(0)!r} nie zgadza się z zamówieniem w bazie: {baza.get(nr)}"
        baza = {nr: baza[nr]}
    if wartosc is not None:
        kwota = float(wartosc.group(1).replace(" ", "").replace(",", "."))
        if not any(abs(kwota - poprawna) < 0.01 for _, _, poprawna in baza.values()):
            return False, f"wartość zamówienia {wartosc.group(1)} to nie iloczyn ceny i ilości opon"
    return True, ""


# Zamówienie jest losowe, więc sprawdzane są trzy odświeżenia strony
ODSWIEZENIA = (s_get, pobierz_php(S), pobierz_php(S))

kryterium("R.5.1", "Strona jest odświeżana co 10 sekund (nagłówek Refresh: 10 lub meta refresh)", ktorykolwiek(kod_php(S, r"header\s*\(\s*['\"]Refresh\s*:\s*10\s*[;'\"]"), html_znacznik(s_get, "meta[http-equiv='refresh' i]", {"content": re.compile(r"^10\s*(;|$)")})))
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
    "Skrypt 1 wyświetla przynajmniej dla jednego rekordu teksty 'Opona: <producent> <model>' i 'Cena: <cena>'",
    sql_sprawdz("SELECT producent, model, cena FROM opony ORDER BY cena LIMIT 10", warunek_wierszy=_opona_z_cena),
)
kryterium("R.5.6", "Skrypt 1: obraz lato.png (letnia), zima.png (zimowa), uniwer.png (uniwersalna)", sql_sprawdz("SELECT sezon FROM opony ORDER BY cena ASC LIMIT 10", warunek_wierszy=_obrazy_sezonowe))
kryterium(
    "R.5.7",
    "Skrypt 2: '<producent> model <model>', 'Sezon: <sezon>', 'Tylko <cena> zł!' dla opony nr 9",
    sql_sprawdz(
        "SELECT producent, model, sezon, cena FROM opony WHERE nr_kat = 9",
        warunek_wierszy=lambda w: (
            wszystkie(
                html_tekst(b_sek1, None, f"{w[0][0]} model {w[0][1]}"),
                html_tekst(b_sek1, None, f"Sezon: {w[0][2]}"),
                html_tekst(b_sek1, None, re.compile(rf"Tylko\s+{_cena(w[0][3])}\s*zł\s*!", re.I)),
            )
        ),
    ),
)
kryterium("R.5.8", "Skrypt 3 wylicza wartość zamówienia jako iloczyn ceny i ilości opon", wszystkie(*(_zamowienie(s, wymagana_wartosc=True) for s in ODSWIEZENIA)))
kryterium("R.5.9", "Skrypt 3 wyświetla '<id_zam> <ilosc> sztuki modelu <model>' lub 'Wartość zamówienia <wartość> zł' z wyliczoną wartością", wszystkie(*(_zamowienie(s, wymagana_wartosc=False) for s in ODSWIEZENIA)))
kryterium("R.5.10", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna(S))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
