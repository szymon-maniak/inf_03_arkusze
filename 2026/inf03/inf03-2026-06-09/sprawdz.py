import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-06-09", baza="restauracja", uzytkownicy=["administrator"], bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy restauracja udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: imię i nazwisko kelnera, malejąco po nazwisku (3 rekordy: Piotr, Anna, Jan)",
    wszystkie(
        zapytanie(1, wszystkie_wiersze=[("Piotr", "Wiśniewski"), ("Anna", "Nowak"), ("Jan", "Kowalski")]),
        zapytanie_jak_wzor(
            1,
            "SELECT imie, nazwisko FROM Kelnerzy ORDER BY nazwisko DESC",
            # w danych z arkusza kolejność według id jest taka sama jak według nazwiska
            przed="INSERT INTO Kelnerzy (imie, nazwisko) VALUES ('Adam', 'Lis')",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: liczba zamówień dla stolika 3 w sali 1 (wartość 2)",
    wszystkie(
        zapytanie(2, wartosc=2),
        zapytanie_jak_wzor(
            2,
            "SELECT COUNT(*) FROM Zamowienia JOIN Stoliki ON Stoliki.id = idStolika WHERE numerStolika = 3 AND sala = 1",
            # stolik nr 3 w sali 2 (id 8) - sprawdza warunek na sali i użycie numeru stolika zamiast id
            przed="INSERT INTO Stoliki (id, sala, numerStolika) VALUES (8, 2, 3), (9, 1, 3);"
                  "INSERT INTO Zamowienia (idKelnera, idStolika) VALUES (1, 8), (1, 9)",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwy potraw zamówionych 9 czerwca 2024 (1 rekord: Spaghetti bolognese)",
    wszystkie(
        zapytanie(3, wierszy=1, kolumn=1, wartosc="Spaghetti bolognese"),
        zapytanie_jak_wzor(
            3,
            "SELECT nazwa FROM Potrawy JOIN ZamowieniaPotrawy ON idPotrawy = Potrawy.id "
            "JOIN Zamowienia ON idZamowienia = Zamowienia.id WHERE DATE(dataZlozenia) = '2024-06-09'",
            # zamówienie z tego samego dnia o innej godzinie i ze starszego dnia
            przed="UPDATE Zamowienia SET dataZlozenia = '2024-06-09 23:30:00' WHERE id = 4;"
                  "UPDATE Zamowienia SET dataZlozenia = '2024-06-08 23:30:00' WHERE id = 3",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: użytkownik administrator@localhost z hasłem boss123!",
    wszystkie(zapytanie(4), sql_haslo("administrator", "boss123!", host="localhost")),
)
kryterium(
    "R.1.7",
    "Zapytanie 5: kolumna cena w Potrawy typu DECIMAL(6,2) NOT NULL",
    wszystkie(
        zapytanie(5, sql_zawiera=r"ALTER\s+TABLE\s+`?Potrawy`?"),
        sql_sprawdz(
            "SELECT COLUMN_TYPE, IS_NULLABLE FROM INFORMATION_SCHEMA.COLUMNS "
            "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'Potrawy' AND COLUMN_NAME = 'cena'",
            warunek_wierszy=lambda w: (
                len(w) == 1 and w[0][0].lower().replace(" ", "") == "decimal(6,2)" and w[0][1] == "NO",
                f"kolumna cena: {w[0] if w else None}, oczekiwano decimal(6,2) NOT NULL",
            ),
        ),
    ),
)

# Strona index.html
S = "index.html"
b_header = blok(S, selektor="header")
b_hl = blok(S, selektor="header section", indeks=0)
b_hp = blok(S, selektor="header section", indeks=1)
b_main = blok(S, selektor="main")
b_ml = blok(S, selektor="main section", indeks=0)
b_mp = blok(S, selektor="main section", indeks=1)
b_footer = blok(S, selektor="footer")


def _bloki_potraw():
    """Najmniejsze bloki w prawej sekcji głównej, które zawierają obraz i paragraf."""
    if b_mp.tag is None:
        return []
    bloki = [b for b in b_mp.tag.find_all(["div", "article", "figure", "section"]) if b.find("img") and b.find("p")]
    bloki = [b for b in bloki if not any(b is not d and b in d.parents for d in bloki)]
    return [ElementRef(b_mp.strona, b, "blok z potrawą") for b in bloki]


b_potrawy = _bloki_potraw()


def css_potraw(wlasciwosc, wartosc, **parametry):
    """Sprawdza styl CSS każdego bloku z potrawą."""
    if not b_potrawy:
        return False, "w prawej sekcji głównej nie ma bloków z potrawami"
    return wszystkie(*(css_dla("styl.css", b, wlasciwosc, wartosc, **parametry) for b in b_potrawy))


# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "index.html: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    wszystkie(plik_istnieje(S), html5(S, wymagaj_charset=False, wymagaj_head_body=False)),
)
kryterium(
    "R.2.2",
    "W head kodowanie znaków i tytuł 'Restauracja Marchewka'",
    wszystkie(html5(S, wymagaj_lang=False), html_tytul(S, "Restauracja Marchewka")),
)
kryterium(
    "R.2.3",
    "Semantyczny podział: header -> section + section, main -> section + section, footer",
    wszystkie(
        html_semantyczne(S, ["header", "main", "section", "footer"]),
        html_element(b_header, "section", dokladnie=2),
        html_element(b_main, "section", dokladnie=2),
    ),
)
kryterium(
    "R.2.4",
    "Lewy nagłówek: h1 'Restauracja Marchewka' i h3 'Twoje wegetariańskie miejsce na mapie miasta'; lewa główna: h4 'Twoje zamówienie'; p w stopce",
    wszystkie(
        html_tekst(b_hl, "h1", "Restauracja Marchewka"),
        html_tekst(b_hl, "h3", "Twoje wegetariańskie miejsce na mapie miasta"),
        html_tekst(b_ml, "h4", "Twoje zamówienie"),
        html_podpis(b_footer, "p", "Wykonał:"),
    ),
)
kryterium("R.2.5", "W prawej sekcji nagłówkowej obraz logo.png z alt='logo'", html_atrybut(b_hp, "img[src='logo.png']", "alt", "logo"))
kryterium(
    "R.2.6",
    "W lewej sekcji głównej lista punktowana <ul>, początkowo bez elementów",
    wszystkie(
        html_element(b_ml, "ul", dokladnie=1),
        (b_ml.tag is not None and not b_ml.tag.select("ul li"), "lista <ul> w stanie początkowym zawiera elementy"),
    ),
)
kryterium(
    "R.2.7",
    "W lewej sekcji głównej dwa przyciski 'Wyczyść' i 'Zatwierdź'",
    ktorykolwiek(
        html_wartosci(b_ml, "button", ["Wyczyść", "Zatwierdź"]),
        html_wartosci(b_ml, "input", ["Wyczyść", "Zatwierdź"], atrybut="value"),
    ),
)
_POTRAWY = {
    "nalesniki.webp": "Naleśniki",
    "lasagne.webp": "Lasagne szpinakowa",
    "marchewka.webp": "Pieczona marchewka",
    "rosol.webp": "Wege rosół",
    "tarta.webp": "Tarta szparagowa",
    "kompot.webp": "Kompot",
}
kryterium(
    "R.2.8",
    "Prawa sekcja główna: 6 bloków z potrawami, każdy ze zdjęciem (z alt) i akapitem z podpisem",
    wszystkie(
        (len(b_potrawy) == 6, f"jest {len(b_potrawy)} bloków zawierających obraz i akapit, oczekiwano 6"),
        *(html_znacznik(b_mp, "img", {"src": plik, "alt": nazwa}) for plik, nazwa in _POTRAWY.items()),
        html_wartosci(b_mp, "p", list(_POTRAWY.values()), kolejnosc=False),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(S, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "Dla minimum jednego przycisku zdarzenie wciśnięcia uruchamia funkcję skryptu",
    html_zdarzenie(S, selektor="button", zdarzenie="onclick", plik_js="skrypt.js", istnieje_funkcja=True),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "*: font-family Verdana, border-radius 5px",
    wszystkie(css("styl.css", "*", "font-family", "Verdana"), css("styl.css", "*", "border-radius", "5px")),
)
kryterium("R.4.2", "body: tło #D1E2C4", css("styl.css", "body", "background-color", "#D1E2C4"))
kryterium(
    "R.4.3",
    "Tło #778A35: sekcje nagłówkowe, bloki z potrawami, stopka, przyciski; lewa sekcja główna #EBEBE8",
    wszystkie(
        css_dla("styl.css", b_hl, "background-color", "#778A35"),
        css_dla("styl.css", b_hp, "background-color", "#778A35"),
        css_potraw("background-color", "#778A35"),
        css_dla("styl.css", b_footer, "background-color", "#778A35"),
        css_dla("styl.css", b_ml, "background-color", "#EBEBE8"),
        css_dla("styl.css", S, "background-color", "#778A35", selektor_html="button", wszystkie=True),
    ),
)
kryterium(
    "R.4.4",
    "Rozmiar czcionki: h1 50px, h3 30px; h3 pochylony",
    wszystkie(
        css("styl.css", "h1", "font-size", "50px"),
        css("styl.css", "h3", "font-size", "30px"),
        css("styl.css", "h3", "font-style", ["italic", "oblique"]),
    ),
)
kryterium(
    "R.4.5",
    "Wysokość: obie sekcje nagłówkowe 200px; obraz w bloku z potrawą 150px",
    wszystkie(
        css_dla("styl.css", b_hl, "height", "200px"),
        css_dla("styl.css", b_hp, "height", "200px"),
        css_potraw("height", "150px", selektor_html="img"),
    ),
)
kryterium(
    "R.4.6",
    "Szerokość: nagłówek lewa 80%, prawa 20%; sekcje główne lewa 25%, prawa 75%",
    wszystkie(
        css_dla("styl.css", b_hl, "width", "80%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_hp, "width", "20%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_ml, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_mp, "width", "75%", akceptuj_flex_grid=True),
    ),
)
kryterium(
    "R.4.7",
    "text-align: bloki z potrawami center, stopka right",
    wszystkie(
        css_potraw("text-align", "center"),
        css_dla("styl.css", b_footer, "text-align", "right"),
    ),
)
kryterium(
    "R.4.8",
    "Padding: stopka 10px, przyciski 5px, h1 i h3 jedynie lewy 200px; margin: potrawy 20px, obraz w potrawie 15px, stopka jedynie górny 10px",
    wszystkie(
        css_dla("styl.css", b_footer, "padding", "10px"),
        css_dla("styl.css", S, "padding", "5px", selektor_html="button", wszystkie=True),
        css_jedynie("styl.css", S, "padding", {"left": "200px"}, selektor_html="h1"),
        css_jedynie("styl.css", S, "padding", {"left": "200px"}, selektor_html="h3"),
        css_potraw("margin", "20px"),
        css_potraw("margin", "15px", selektor_html="img"),
        css_jedynie("styl.css", b_footer, "margin", {"top": "10px"}),
    ),
)
kryterium(
    "R.4.9",
    "Bloki z potrawami wyświetlane obok siebie",
    ktorykolwiek(
        css_potraw("display", ["inline-block", "inline", "inline-flex"]),
        css_potraw("float", "left"),
        css_dla("styl.css", b_mp, "display", ["flex", "grid"]),
    ),
)
kryterium(
    "R.4.10",
    "Blok z potrawą po najechaniu: outline 2px solid white",
    css_potraw("outline", ["2px solid white", "2px solid #fff", "2px solid #ffffff", "solid 2px white"], pseudoklasa="hover"),
)

# R.5 Skrypt JavaScript
kryterium("R.5.1", "Skrypt JavaScript istnieje, jest podpięty i zawiera instrukcje", wszystkie(js_istnieje("skrypt.js"), html_skrypt(S, "skrypt.js")))
kryterium("R.5.2", "Zastosowana zmienna lub funkcja o znaczącej nazwie", js_funkcja("skrypt.js"))

# Działanie skryptów w przeglądarce; po każdym etapie zapisywana jest zawartość listy
_ZAPISZ = (
    "js",
    "(() => { const b = document.body.dataset, ul = document.querySelector('main section ul');"
    " const etapy = JSON.parse(b.etapy || '[]');"
    " etapy.push(ul ? [...ul.querySelectorAll('li')].map(li => li.textContent.trim()) : null);"
    " b.etapy = JSON.stringify(etapy); })()",
)
_PRZYCISK = "main section button, main section input"


def _potrawa(nr):
    return ("klik", ("main section:nth-of-type(2) p", nr))


def _uruchom(*kroki):
    """Zwraca (stronę po działaniu skryptu, listę zawartości <ul> z kolejnych etapów)."""
    s = uruchom_js(S, kroki)
    return s, [] if s.blad else json.loads(s.soup.body.get("data-etapy", "[]"))


def _etap(s, etapy, nr, warunek, powod):
    if s.blad:
        return False, s.blad
    return warunek(etapy[nr]), f"{powod} (na liście: {etapy[nr]})"


def _nazwy_potraw(lista):
    """Każdy element listy zawiera nazwę innej klikniętej potrawy (skrypt działa dla więcej niż jednego bloku)."""
    nazwy = [{n for n in _POTRAWY.values() if normalizuj_tekst(n) in normalizuj_tekst(li)} for li in lista or []]
    return len(nazwy) >= 2 and all(len(n) == 1 for n in nazwy) and len(set.union(*nazwy)) == len(nazwy)


s_dodaj, e_dodaj = _uruchom(*(_potrawa(nr) for nr in range(6)), _ZAPISZ)
s_wyczysc, e_wyczysc = _uruchom(
    _potrawa(0), _potrawa(1), _ZAPISZ, ("klik", _PRZYCISK, "Wyczyść"), _ZAPISZ, _potrawa(2), _ZAPISZ
)
s_zatwierdz, e_zatwierdz = _uruchom(
    _potrawa(0), _potrawa(1), _ZAPISZ, ("klik", _PRZYCISK, "Zatwierdź"), _ZAPISZ, _potrawa(2), _ZAPISZ
)
kryterium(
    "R.5.3",
    "Kliknięcie bloku z potrawą dodaje <li> z nazwą potrawy do listy (działa dla więcej niż jednego bloku)",
    _etap(s_dodaj, e_dodaj, 0, _nazwy_potraw, "po kliknięciu wszystkich bloków lista nie zawiera ich nazw"),
)
kryterium(
    "R.5.4",
    "Przycisk Wyczyść czyści zawartość listy",
    wszystkie(
        _etap(s_wyczysc, e_wyczysc, 0, bool, "przed kliknięciem Wyczyść lista jest pusta"),
        _etap(s_wyczysc, e_wyczysc, 1, lambda li: not li, "po kliknięciu Wyczyść lista nie jest pusta"),
    ),
)
kryterium(
    "R.5.5",
    "Przycisk Zatwierdź wyświetla alert 'Zamówienie zostało przekazane do realizacji'",
    js_komunikat(s_zatwierdz, "Zamówienie zostało przekazane do realizacji"),
)
kryterium(
    "R.5.6",
    "Po Zatwierdź zawartość listy jest czyszczona",
    wszystkie(
        _etap(s_zatwierdz, e_zatwierdz, 0, bool, "przed kliknięciem Zatwierdź lista jest pusta"),
        _etap(s_zatwierdz, e_zatwierdz, 1, lambda li: not li, "po kliknięciu Zatwierdź lista nie jest pusta"),
    ),
)
kryterium(
    "R.5.7",
    "Po wyczyszczeniu możliwe jest ponowne dodanie elementu (lista nie jest usuwana, tylko czyszczona)",
    wszystkie(
        _etap(s_wyczysc, e_wyczysc, 1, lambda li: li == [], "po kliknięciu Wyczyść nie ma pustej listy <ul>"),
        _etap(s_wyczysc, e_wyczysc, 2, lambda li: li and len(li) == 1, "po wyczyszczeniu nie dodano nowego elementu"),
    ),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
