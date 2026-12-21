import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-01-10", baza="przepisy", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy przepisy udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa, trudnosc, kalorie dla idPotrawy = 7 (Jagnięcina, 3, 225)",
    zapytanie(1, wierszy=1, kolumn=3, wszystkie_wiersze=[("Jagnięcina", 3, 225)]),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa i rodzaj dla idPotrawy = 7 (Jagnięcina, dania mięsne)",
    zapytanie(2, wierszy=1, kolumn=2, wszystkie_wiersze=[("Jagnięcina", "dania mięsne")]),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa potrawy i alergeny dla idPotrawy = 7 (Jagnięcina, seler)",
    zapytanie(3, wierszy=1, kolumn=2, wszystkie_wiersze=[("Jagnięcina", "seler")]),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: przepis i plik dla idPotrawy = 7 ('Mięso oczyść...', jagniecina.jpg)",
    zapytanie(
        4,
        wierszy=1,
        kolumn=2,
        warunek_wierszy=lambda w: (
            normalizuj_tekst(w[0][0]).startswith("mieso oczysc")
            and normalizuj_tekst(w[0][1]) == "jagniecina.jpg",
            f"otrzymano {w[0]}, oczekiwano 'Mięso oczyść...' i 'jagniecina.jpg'",
        ),
    ),
)

strona_domyslna = pobierz_php("przepisy.php")
strona_1 = pobierz_php("przepisy.php", get={"id": "1"})
strona_2 = pobierz_php("przepisy.php", get={"id": "2"})
strona_5 = pobierz_php("przepisy.php", get={"id": "5"})

b_aside = blok(strona_domyslna, selektor="aside")
b_main = blok(strona_domyslna, selektor="main")
b_section = blok(strona_domyslna, selektor="section")

# R.2 Zawartość witryny internetowej
recznie("R.2.1", "Grafika separator.png skadrowana do krawędzi separatora zgodnie z ilustracją 3")
kryterium(
    "R.2.2",
    "przepisy.php: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    wszystkie(plik_istnieje("przepisy.php"), html5(strona_domyslna, wymagaj_charset=False, wymagaj_head_body=False)),
)
kryterium(
    "R.2.3",
    "W head kodowanie polskich znaków i tytuł 'Blog kulinarny'",
    wszystkie(
        html5(strona_domyslna, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
        html_tytul(strona_domyslna, "Blog kulinarny"),
    ),
)
kryterium(
    "R.2.4",
    "Podział strony: aside + main + section",
    html_semantyczne(strona_domyslna, ["aside", "main", "section"]),
)
kryterium(
    "R.2.5",
    "<p> z numerem zdającego w aside, <h1>, <p> i <h2> 'Składniki' w main, <h1> 'Blog Kulinarny' w section",
    wszystkie(
        html_podpis(b_aside, "p", "Autor:"),
        html_element(b_main, "h1"),
        html_element(b_main, "p"),
        html_tekst(b_main, "h2", "Składniki"),
        html_tekst(b_section, "h1", "Blog Kulinarny"),
    ),
)
kryterium(
    "R.2.6",
    "W aside 10 odnośników do potraw (Sernik..Churros)",
    html_wartosci(
        b_aside,
        "a",
        [
            "Sernik", "Sałatka", "Pankejki", "Nugetsy", "Łosoś",
            "Kociołek", "Jagnięcina", "Hamburgery", "Eklerki", "Churros",
        ],
    ),
)
kryterium(
    "R.2.7",
    "W main obraz separator.png z alt='przepis'",
    wszystkie(
        html_atrybut(b_main, "img", "src", "separator.png"),
        html_atrybut(b_main, "img[src='separator.png']", "alt", "przepis", tolerancyjnie=True),
    ),
)
kryterium(
    "R.2.8",
    "W main jedna lista punktowana <ul> z 4 elementami <li> z pliku lista.txt",
    wszystkie(
        html_element(b_main, "ul", dokladnie=1),
        html_wartosci(b_main, "ul li", ["Lorem 1 kg", "Ipsum 2 szt.", "Dolor 200 g", "Sit amet (szczypta)"]),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 4 w arkuszu")


def _sprawdz_tylko_css_poza_section():
    ok, powod = html_arkusz_css(strona_domyslna, "styl.css", tylko_zewnetrzny=False, sprawdz_selektory=True)
    if not ok:
        return False, powod
    if strona_domyslna.soup.find("style"):
        return False, "znaleziono znacznik <style>"
    for el in strona_domyslna.soup.find_all(attrs={"style": True}):
        if el.name != "section":
            return False, f"znaleziono styl inline na znaczniku <{el.name}> (dozwolony tylko na <section>)"
    return True, ""


kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza (poza inline w section)",
    _sprawdz_tylko_css_poza_section(),
)
kryterium(
    "R.3.3",
    "Do bloku section przypisane formatowanie inline tła w postaci obrazu (background-image: url(...))",
    html_atrybut(strona_domyslna, "section", "style", "url(", zawiera=True),
)
kryterium(
    "R.3.4",
    "Odnośniki odświeżają przepisy.php?id=<nr> (sprawdzone dla 3 potraw)",
    wszystkie(
        html_link(b_aside, href="przepisy.php?id=1", tekst="Sernik"),
        html_link(b_aside, href="przepisy.php?id=2", tekst="Sałatka"),
        html_link(b_aside, href="przepisy.php?id=7", tekst="Jagnięcina"),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "*: font-family Garamond, text-align center",
    wszystkie(
        css("styl.css", "*", "font-family", "Garamond"),
        css("styl.css", "*", "text-align", "center"),
    ),
)
kryterium(
    "R.4.2",
    "Tło: aside #3A3C3E, selektor h1 rgba(211, 211, 211, 0.3)",
    wszystkie(
        css_dla("styl.css", b_aside, "background-color", "#3A3C3E"),
        ktorykolwiek(
            css("styl.css", "h1", "background-color", "rgba(211, 211, 211, 0.3)"),
            wszystkie(css("styl.css", "h1", "background-color", "rgb(211, 211, 211)"), css("styl.css", "h1", "opacity", "0.3")),
        ),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki: aside i section biały, selektor a Gainsboro",
    wszystkie(
        css_dla("styl.css", b_aside, "color", "white"),
        css_dla("styl.css", b_section, "color", "white"),
        css("styl.css", "a", "color", "Gainsboro"),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość: aside/main/section 600px; szerokość: aside 10%, main i section 45%",
    wszystkie(
        css_dla("styl.css", b_aside, "height", "600px"),
        css_dla("styl.css", b_main, "height", "600px"),
        css_dla("styl.css", b_section, "height", "600px"),
        css_dla("styl.css", b_aside, "width", "10%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_main, "width", "45%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_section, "width", "45%", akceptuj_flex_grid=True),
    ),
)
kryterium(
    "R.4.5",
    "main: overflow auto; section: background-size cover",
    wszystkie(
        css_dla("styl.css", b_main, "overflow", "auto"),
        css_dla("styl.css", b_section, "background-size", "cover"),
    ),
)
kryterium(
    "R.4.6",
    "h1: padding góra/dół 20px, margin 0",
    wszystkie(
        css("styl.css", "h1", "padding-top", "20px"),
        css("styl.css", "h1", "padding-bottom", "20px"),
        css("styl.css", "h1", "margin", "0"),
    ),
)
kryterium(
    "R.4.7",
    "h2: font-variant small-caps; selektor a: font-style italic/oblique",
    wszystkie(
        ktorykolwiek(
            css("styl.css", "h2", "font-variant", "small-caps"),
            css("styl.css", "h2", "font-variant-caps", "small-caps"),
        ),
        css("styl.css", "a", "font-style", ("italic", "oblique")),
    ),
)
kryterium(
    "R.4.8",
    "font-size: h1 i h2 2em, selektor a 120%",
    wszystkie(
        css("styl.css", "h1", "font-size", "2em"),
        css("styl.css", "h2", "font-size", "2em"),
        css("styl.css", "a", "font-size", "120%"),
    ),
)
kryterium("R.4.9", "Selektor li: text-align left", css("styl.css", "li", "text-align", "left"))
kryterium("R.4.10", "a:hover: color white", css("styl.css", "a:hover", "color", "white"))

# R.5 Skrypt połączenia z bazą
# Strony potraw o różnych rodzajach, trudnościach i alergenach razem z ich danymi z bazy
POTRAWY = [
    (podstrona, *sql_wiersze(
        "SELECT nazwa, rodzaj, trudnosc, kalorie, przepis, plik FROM potrawy "
        f"JOIN rodzaje ON potrawy.idRodzaje = rodzaje.idRodzaje WHERE idPotrawy = {id_potrawy}"
    ), [r[0] for r in sql_wiersze(
        "SELECT alergen FROM alergeny JOIN lista_alergenow ON alergeny.idAlergeny = lista_alergenow.idAlergeny "
        f"WHERE idPotrawy = {id_potrawy}"
    )])
    for id_potrawy, podstrona in ((7, strona_domyslna), (1, strona_1), (2, strona_2), (5, strona_5))
]
TRUDNOSCI = {1: "łatwe", 2: "średnie", 3: "trudne"}


def _alergeny(podstrona, oczekiwane):
    """W paragrafie po napisie 'Alergeny:' mają być wszystkie alergeny potrawy (i żadne inne)."""
    for p in podstrona.soup.select("main p"):
        tekst = normalizuj_tekst(p.get_text(" ", strip=True))
        if tekst.startswith("alergeny"):
            nazwy = re.findall(r"\w+", tekst)[1:]
            return (
                sorted(nazwy) == sorted(normalizuj_tekst(a) for a in oczekiwane),
                f"alergeny na stronie: {', '.join(nazwy) or 'brak'}, oczekiwano: {', '.join(oczekiwane)}",
            )
    return False, "w bloku głównym brak paragrafu 'Alergeny: ...'"


kryterium(
    "R.5.1",
    "Połączenie z bazą przepisy, zamknięcie połączenia oraz brak błędów PHP",
    wszystkie(
        php_ok(strona_domyslna),
        php_ok(strona_1),
        php_ok(strona_2),
        php_ok(strona_5),
        php_polaczenie("przepisy.php", "przepisy", wymagaj_zamkniecia=True),
    ),
)
kryterium(
    "R.5.2",
    "Domyślna potrawa id=7 (Jagnięcina), zmiana po GET dla 3 odnośników (id=1, 2, 5)",
    wszystkie(
        html_tekst(b_main, None, "Jagnięcina"),
        html_atrybut(strona_domyslna, "section", "style", "jagniecina.jpg", zawiera=True),
        html_tekst(strona_1, "main", "Sernik"),
        html_atrybut(strona_1, "section", "style", "sernik.jpg", zawiera=True),
        html_tekst(strona_2, "main", "Sałatka"),
        html_atrybut(strona_2, "section", "style", "salatka.jpg", zawiera=True),
        html_tekst(strona_5, "main", "Łosoś"),
        html_atrybut(strona_5, "section", "style", "losos.jpg", zawiera=True),
    ),
)
kryterium(
    "R.5.3",
    "Skrypt wysyła zapytanie używając zmiennej z identyfikatorem potrawy",
    wszystkie(
        kod_php("przepisy.php", r"\$_GET"),
        kod_php("przepisy.php", r"WHERE\b[^;]*\bidPotrawy`?\s*=[\s'\".{(]*[$?:]"),
    ),
)
kryterium(
    "R.5.4",
    "W <h1> bloku głównego wyświetlany rodzaj potrawy z bazy ('dania mięsne' dla Jagnięciny)",
    wszystkie(*(html_tekst(podstrona, "main h1", dane[1], dokladnie=True) for podstrona, dane, _ in POTRAWY)),
)
kryterium(
    "R.5.5",
    "W paragrafie wyświetlana trudność słownie (Jagnięcina: trudne, Sernik: średnie, Sałatka: łatwe)",
    wszystkie(
        *(html_tekst(podstrona, "main p", f"Trudność: {TRUDNOSCI[dane[2]]}") for podstrona, dane, _ in POTRAWY)
    ),
)
kryterium(
    "R.5.6",
    "Wyświetlana nazwa potrawy w <h2> i kalorie w paragrafie ('Jagnięcina', 'Kalorie: 225')",
    wszystkie(
        *(
            wszystkie(html_tekst(podstrona, "main h2", dane[0]), html_tekst(podstrona, "main p", f"Kalorie: {dane[3]}"))
            for podstrona, dane, _ in POTRAWY
        )
    ),
)
kryterium(
    "R.5.7",
    "Wyświetlane w pętli wszystkie alergeny (Jagnięcina: seler, Sernik: gluten i laktoza)",
    wszystkie(
        kod_php("przepisy.php", r"\b(while|foreach|for)\s*\("),
        *(_alergeny(podstrona, alergeny) for podstrona, _, alergeny in POTRAWY),
    ),
)
kryterium(
    "R.5.8",
    "W paragrafie wyświetlana cała treść przepisu ('Mięso oczyść...' dla Jagnięciny)",
    wszystkie(*(html_tekst(podstrona, "main p", dane[4]) for podstrona, dane, _ in POTRAWY)),
)
kryterium(
    "R.5.9",
    "Tło sekcji pobierane z pola plik z bazy ('jagniecina.jpg' / 'sernik.jpg')",
    wszystkie(
        html_atrybut(strona_domyslna, "section", "style", "jagniecina.jpg", zawiera=True),
        html_atrybut(strona_1, "section", "style", "sernik.jpg", zawiera=True),
    ),
)
recznie("R.5.10", "Zastosowana zmienna oraz nazwy wszystkich zmiennych znaczące (PL lub EN)")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
