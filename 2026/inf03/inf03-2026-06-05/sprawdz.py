import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2026-06-05", baza="antyki", bez_komentarzy=True)


def _tylko_czerwony_fotel(nazwa):
    """Na grafice jest tylko czerwony fotel (bez zielonych foteli z oryginału), wyśrodkowany i nieściśnięty."""
    ok, powod = plik_istnieje(nazwa)
    if not ok:
        return False, powod
    im = Image.open(sprawdzarka._stan.folder_rozwiazania / nazwa).convert("RGBA")
    tlo = Image.new("RGBA", im.size, "white")
    im = Image.alpha_composite(tlo, im).convert("RGB")
    # widoczne piksele: wyraźnie ciemniejsze od białego tła
    ramka = im.convert("L").point(lambda p: 255 if p < 225 else 0).getbbox()
    if ramka is None:
        return False, f"{nazwa}: grafika jest pusta"
    piksele = [im.getpixel((x, y)) for x in range(0, im.width, 4) for y in range(0, im.height, 4)]
    widoczne = [p for p in piksele if sum(p) < 3 * 225] or [(0, 0, 0)]
    zielone = sum(g > r + 10 for r, g, b in widoczne) / len(widoczne)
    czerwone = sum(r > g + 50 for r, g, b in widoczne) / len(widoczne)
    if zielone > 0.02 or czerwone < 0.5:
        return False, f"{nazwa}: grafika nie zawiera jedynie czerwonego fotela"
    proporcja = (ramka[2] - ramka[0]) / (ramka[3] - ramka[1])
    if not 0.56 <= proporcja <= 0.68:
        return False, f"{nazwa}: fotel ma proporcje {proporcja:.2f}, w oryginale ok. 0.62 (ściśnięty lub ucięty)"
    if abs(ramka[0] + ramka[2] - im.width) > 0.1 * im.width:
        return False, f"{nazwa}: fotel nie jest na środku grafiki"
    return True, ""


# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy antyki udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: idMeble, nazwa, plik, styl, cena, opis z tabeli meble dla kategorii 1 (3 rekordy o id 1, 2, 3)",
    wszystkie(
        zapytanie(
            1,
            wierszy=3,
            kolumn=6,
            warunek_wierszy=lambda w: (
                sorted(int(r[0]) for r in w) == [1, 2, 3],
                f"oczekiwano idMeble 1, 2, 3, otrzymano {[r[0] for r in w]}",
            ),
        ),
        zapytanie_jak_wzor(1, "SELECT idMeble, nazwa, plik, styl, cena, opis FROM meble WHERE kategoria = 1"),
    ),
)
# Dodatkowe zakupy (także innego klienta) - w bazie z arkusza tabela zakupy jest pusta
_ZAKUPY = "INSERT INTO zakupy (idKlienci, idMeble, sztuk) VALUES (1, 6, 1), (2, 3, 1), (1, 9, 1), (3, 3, 2)"
kryterium(
    "R.1.4",
    "Zapytanie 2: wstawienie do zakupy (idKlienci=1, idMeble=6, sztuk=1) z automatycznym kluczem głównym",
    wszystkie(
        zapytanie(2),
        sql_sprawdz("SELECT idKlienci, idMeble, sztuk FROM zakupy", wszystkie_wiersze=[(1, 6, 1)]),
        zapytanie_jak_wzor(2, "INSERT INTO zakupy (idKlienci, idMeble, sztuk) VALUES (1, 6, 1)", przed=_ZAKUPY),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa i cena mebli kupionych przez klienta o idKlienci=1",
    wszystkie(
        zapytanie(3, wszystkie_wiersze=[("Barokowa komoda", 4000)]),
        zapytanie_jak_wzor(
            3,
            "SELECT nazwa, cena FROM zakupy JOIN meble ON zakupy.idMeble = meble.idMeble WHERE idKlienci = 1",
            przed=_ZAKUPY,
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: nazwa mebla oraz imię i nazwisko kupującego klienta",
    wszystkie(
        zapytanie(4, wszystkie_wiersze=[("Barokowa komoda", "Anna", "Kowalska")]),
        zapytanie_jak_wzor(
            4,
            "SELECT nazwa, imie, nazwisko FROM zakupy JOIN meble ON zakupy.idMeble = meble.idMeble "
            "JOIN klienci ON zakupy.idKlienci = klienci.idKlienci",
            przed=_ZAKUPY,
        ),
    ),
)

# Zgodnie z uwagą z zasad: przed sprawdzaniem strony usunąć wszystkie rekordy z tabeli zakupy
wykonaj_sql("DELETE FROM zakupy")

strona_pusta = pobierz_php("index.php")
b_header = blok(strona_pusta, selektor="header")
b_section = blok(strona_pusta, selektor="main section")
b_aside = blok(strona_pusta, selektor="main aside")
b_footer = blok(strona_pusta, selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "Grafika fotele/f3.png ma wymiary 524x640 px (format PNG) i zawiera jedynie czerwony fotel",
    wszystkie(obraz("fotele/f3.png", 524, 640, format="PNG"), _tylko_czerwony_fotel("fotele/f3.png")),
)
kryterium(
    "R.2.2",
    "index.php: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    wszystkie(plik_istnieje("index.php"), html5(strona_pusta, wymagaj_charset=False, wymagaj_head_body=False)),
)
kryterium(
    "R.2.3",
    "W sekcji head kodowanie znaków i tytuł 'Sprzedaż antyków'",
    wszystkie(
        html5(strona_pusta, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
        html_tytul(strona_pusta, "Sprzedaż antyków"),
    ),
)
kryterium(
    "R.2.4",
    "Podział na semantyczne bloki: header, main -> section + aside, footer",
    wszystkie(
        html_semantyczne(strona_pusta, ["header", "main", "section", "aside", "footer"]),
        html_element(strona_pusta, "main section"),
        html_element(strona_pusta, "main aside"),
    ),
)
kryterium(
    "R.2.5",
    "Nagłówki h1/h2, paragraf 'Zalogowano: Anna Kowalska' i paragraf w stopce",
    wszystkie(
        html_tekst(b_header, "h1", "Najlepsze antyki w mieście"),
        html_tekst(b_section, "h2", ["- Sofy -", "- Fotele -", "- Komody -"]),
        html_tekst(b_aside, "h2", "Koszyk"),
        html_tekst(b_aside, "p", "Zalogowano: Anna Kowalska"),
        html_podpis(b_footer, "p", "Stronę wykonał:"),
    ),
)


def _sprawdz_strukture_mebla():
    if b_section.tag is None:
        return False, "brak bloku section"
    meble = b_section.tag.select(".mebel")
    if not meble:
        return False, "brak bloku z klasą .mebel w section"
    dzieci = [d for d in meble[0].find_all(recursive=False) if d.name in ("div", "section", "article", "aside")]
    if len(dzieci) != 3:
        return False, f"blok .mebel zawiera {len(dzieci)} bloków, oczekiwano 3"
    if "obraz" not in (dzieci[0].get("class") or []):
        return False, "pierwszy blok wewnątrz .mebel nie ma klasy 'obraz'"
    if "opis" not in (dzieci[-1].get("class") or []):
        return False, "ostatni blok wewnątrz .mebel nie ma klasy 'opis'"
    return True, ""


kryterium(
    "R.2.6",
    "W section blok .mebel zawierający 3 bloki: pierwszy .obraz, ostatni .opis",
    _sprawdz_strukture_mebla(),
)
kryterium(
    "R.2.7",
    "W section formularz z przyciskiem 'KUP' zamknięty zaraz za przyciskiem",
    wszystkie(
        html_element(b_section, "form"),
        html_przycisk_submit(b_section, tekst="KUP"),
        plik_zawiera("index.php", r"</button>\s*</form>|type=['\"]submit['\"][^>]*>\s*</form>", regex=True),
    ),
)
kryterium("R.2.8", "W bloku bocznym jedna lista numerowana <ol>", html_element(b_aside, "ol", dokladnie=1))
kryterium("R.2.9", "W bloku bocznym pod listą napis 'Koszt całkowity:'", html_tekst_po(b_aside, "ol", "Koszt całkowity:"))
kryterium(
    "R.2.10",
    "Na stronie znajdują się znaczniki <h3> i <h4>",
    wszystkie(html_element(strona_pusta, "h3"), html_element(strona_pusta, "h4")),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 4 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(strona_pusta, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "Przynajmniej jeden formularz wysyła dane metodą POST do tego samego pliku",
    html_formularz(strona_pusta, metoda="post", ten_sam_plik=True),
)
kryterium(
    "R.3.4",
    "Przycisk wysyła dane (submit) i ma przypisany atrybut value",
    html_przycisk_submit(strona_pusta, tekst="KUP", wymagaj_value=True),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Georgia", css("styl.css", "*", "font-family", "Georgia"))
kryterium("R.4.2", "body: background-color MistyRose", css("styl.css", "body", "background-color", "MistyRose"))
kryterium(
    "R.4.3",
    "text-align center dla header, footer i selektora h2",
    wszystkie(
        css_dla("styl.css", b_header, "text-align", "center"),
        css_dla("styl.css", b_footer, "text-align", "center"),
        css("styl.css", "h2", "text-align", "center"),
    ),
)
kryterium(
    "R.4.4",
    "section: height 700px, width 70%; aside: width 30%; selektor img: width 90%",
    wszystkie(
        css_dla("styl.css", b_section, "height", "700px"),
        css_dla("styl.css", b_section, "width", "70%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_aside, "width", "30%", akceptuj_flex_grid=True),
        css("styl.css", "img", "width", "90%"),
    ),
)
kryterium(
    "R.4.5",
    "section: paski przewijania scroll",
    ktorykolwiek(
        css_dla("styl.css", b_section, "overflow", "scroll"),
        css_dla("styl.css", b_section, "overflow-y", "scroll"),
    ),
)
_przyciski = "section button, section input[type=submit]"
kryterium(
    "R.4.6",
    "Przycisk: jedynie margin-left 30px, padding 20px, tło LightCoral, border 2px dotted Maroon, border-radius 10px",
    wszystkie(
        css_jedynie("styl.css", strona_pusta, "margin", {"left": "30px"}, selektor_html=_przyciski, wszystkie=True),
        css_dla("styl.css", strona_pusta, "padding", "20px", selektor_html=_przyciski, wszystkie=True),
        css_dla("styl.css", strona_pusta, "background-color", "LightCoral", selektor_html=_przyciski, wszystkie=True),
        css_dla("styl.css", strona_pusta, "border", "2px dotted Maroon", selektor_html=_przyciski, wszystkie=True),
        css_dla("styl.css", strona_pusta, "border-radius", "10px", selektor_html=_przyciski, wszystkie=True),
    ),
)
kryterium(
    "R.4.7",
    "h2 i h4: font-style italic lub oblique",
    wszystkie(
        css("styl.css", "h2", "font-style", ("italic", "oblique")),
        css("styl.css", "h4", "font-style", ("italic", "oblique")),
    ),
)
kryterium(
    "R.4.8",
    ".mebel: margin 5px, padding 10px, tło LightCoral, border-radius 20px",
    wszystkie(
        css("styl.css", ".mebel", "margin", "5px"),
        css("styl.css", ".mebel", "padding", "10px"),
        css("styl.css", ".mebel", "background-color", "LightCoral"),
        css("styl.css", ".mebel", "border-radius", "20px"),
    ),
)
kryterium(
    "R.4.9",
    ".obraz: width 30%, float left; .opis: clear both lub width 100%",
    wszystkie(
        css("styl.css", ".obraz", "width", "30%"),
        css("styl.css", ".obraz", "float", "left"),
        ktorykolwiek(
            css("styl.css", ".opis", "clear", "both"),
            css("styl.css", ".opis", "width", "100%"),
        ),
    ),
)
kryterium(
    "R.4.10",
    ".mebel:hover: background-color Coral",
    css("styl.css", ".mebel:hover", "background-color", "Coral"),
)

# R.5 Skrypty PHP
kryterium(
    "R.5.1",
    "Połączenie z bazą antyki i zamknięcie połączenia",
    php_polaczenie("index.php", "antyki", wymagaj_zamkniecia=True),
)
recznie("R.5.2", "Zastosowana zmienna oraz znaczące nazewnictwo w języku polskim lub angielskim")
kryterium(
    "R.5.3",
    "Skrypt PHP wykonuje się bez błędów i wysyła zapytanie do bazy",
    wszystkie(
        php_ok(strona_pusta),
        ktorykolwiek(
            kod_php("index.php", r"FROM\s+`?meble`?"),
            kod_php("index.php", r"INSERT\s+INTO\s+`?zakupy`?"),
            kod_php("index.php", r"FROM\s+`?zakupy`?"),
        ),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla obrazy z podfolderów sofy/, fotele/, komody/ z alt='mebel'",
    wszystkie(
        html_atrybut(b_section, "img[src^='sofy/']", "alt", "mebel", tolerancyjnie=True),
        html_atrybut(b_section, "img[src^='fotele/']", "alt", "mebel", tolerancyjnie=True),
        html_atrybut(b_section, "img[src^='komody/']", "alt", "mebel", tolerancyjnie=True),
    ),
)
kryterium(
    "R.5.5",
    "Wyświetlany rekord: nazwa, 'styl <styl>', 'CENA: <cena> zł' i opis",
    wszystkie(
        html_tekst(b_section, ".mebel h3", "Brązowa sofa"),
        html_tekst(b_section, ".mebel h4", "styl glamour"),
        html_tekst(b_section, ".mebel h3", "CENA: 1000 zł"),
        html_tekst(b_section, ".mebel .opis", "Piękna kanapa obita brązową skórą"),
    ),
)
def _kategoria(naglowek, kategoria):
    """Sprawdza, czy pod nagłówkiem h2 są wszystkie meble danej kategorii (nazwa, styl, cena, opis) i żadne inne."""
    if b_section.tag is None:
        return False, "brak bloku section"
    grupy, biezaca = {}, None
    for el in b_section.tag.select("h2, .mebel"):
        if el.name == "h2":
            biezaca = grupy.setdefault(normalizuj_tekst(el.get_text()).strip("- "), [])
        elif biezaca is not None:
            biezaca.append(ElementRef(strona_pusta, el, f"mebel w kategorii {naglowek}"))
    bloki = grupy.get(normalizuj_tekst(naglowek), [])
    dane = sql_wiersze(f"SELECT nazwa, styl, cena, opis FROM meble WHERE kategoria = {kategoria}")
    if len(bloki) != len(dane):
        return False, f"pod nagłówkiem {naglowek} jest {len(bloki)} mebli, oczekiwano {len(dane)}"
    return wszystkie(
        *(
            ktorykolwiek(
                *(
                    (html_tekst(b, None, [nazwa, f"styl {styl}", f"CENA: {cena} zł", opis])[0], "")
                    for b in bloki
                )
            )[0]
            or (False, f"pod nagłówkiem {naglowek} brak danych mebla {nazwa!r}")
            for nazwa, styl, cena, opis in dane
        )
    )


kryterium(
    "R.5.6",
    "Wyświetlane wszystkie 11 rekordów tabeli meble podzielone na 3 kategorie (pod właściwymi nagłówkami h2)",
    wszystkie(
        html_element(b_section, ".mebel", dokladnie=11),
        _kategoria("Sofy", 1),
        _kategoria("Fotele", 2),
        _kategoria("Komody", 3),
    ),
)

# Test zakupu dwóch mebli z różnych kategorii (idMeble=1 sofa 1000 zł, idMeble=9 fotel 800 zł)
strona_zakup1 = wyslij_formularz("index.php", przycisk_value="1")
strona_zakup2 = wyslij_formularz("index.php", przycisk_value="9")
b_aside_po = blok(strona_zakup2, selektor="main aside")

kryterium(
    "R.5.7",
    "Skrypt 2 wstawia do tabeli zakupy rekordy dla wybranych mebli z różnych kategorii",
    wszystkie(
        php_ok(strona_zakup1),
        php_ok(strona_zakup2),
        sql_sprawdz(
            "SELECT idKlienci, idMeble, sztuk FROM zakupy",
            wierszy=2,
            zawiera_wiersz=[(1, 1, 1), (1, 9, 1)],
        ),
    ),
)
kryterium(
    "R.5.8",
    "Elementy listy w koszyku pobrane z bazy: '<nazwa>, cena: <cena>'",
    html_wartosci(
        b_aside_po,
        "ol li",
        [re.compile(r"Brązowa sofa\D+1000(?!\d)", re.I), re.compile(r"Fotel niebieski\D+800(?!\d)", re.I)],
        kolejnosc=False,
    ),
)
kryterium(
    "R.5.9",
    "Skrypt 3 zawiera instrukcje sumujące ceny z zapytania",
    kod_php("index.php", r"\+=|=\s*\$\w+\s*\+|SUM\s*\("),
)
kryterium(
    "R.5.10",
    "Obliczony koszt całkowity jest wyświetlony na stronie (0 przy pustym, 1800 po zakupach)",
    wszystkie(
        html_tekst(b_aside, None, re.compile(r"Koszt całkowity: ?0(?!\d)", re.I)),
        html_tekst(b_aside_po, None, re.compile(r"Koszt całkowity: ?1800(?!\d)", re.I)),
    ),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
