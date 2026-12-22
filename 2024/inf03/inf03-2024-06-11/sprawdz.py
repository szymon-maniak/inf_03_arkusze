import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2024-06-11", baza="hodowla", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy hodowla udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: imie i miot dla świnek urodzonych w lipcu (Ed C4, Tikka C4, Frania C4)",
    wszystkie(
        zapytanie(
            1,
            wierszy=3,
            kolumn=2,
            nazwy_kolumn=["imie", "miot"],
            wszystkie_wiersze=[
                ("Ed", "C4"),
                ("Tikka", "C4"),
                ("Frania", "C4"),
            ],
            kolejnosc=False,
        ),
        # lipiec dowolnego roku, ale nie 7. dzień miesiąca ani rok 2007
        zapytanie_jak_wzor(
            1,
            "SELECT imie, miot FROM swinki WHERE MONTH(data_ur) = 7",
            przed="UPDATE swinki SET data_ur = '2022-08-07' WHERE id = 1; UPDATE swinki SET data_ur = '2021-07-15' WHERE id = 2; "
            "UPDATE swinki SET data_ur = '2007-05-29' WHERE id = 3",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: unikalne data_ur, miot, rasa dla id rasy = 1 (2022-06-02, I5, peruwianka)",
    wszystkie(
        zapytanie(
            2,
            wierszy=1,
            kolumn=3,
            nazwy_kolumn=["data_ur", "miot", "rasa"],
            wszystkie_wiersze=[("2022-06-02", "I5", "peruwianka")],
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT DISTINCT data_ur, miot, rasa FROM swinki JOIN rasy ON rasy_id = rasy.id WHERE rasy.id = 1",
            przed="UPDATE swinki SET data_ur = '2022-07-10', miot = 'J6' WHERE id IN (6, 7); UPDATE rasy SET rasa = 'peru' WHERE id = 1",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: imie, cena, opis świnek dla rasy_id = 1 (4 wiersze: Cindy, Wendy, Mała, Lola)",
    wszystkie(
        zapytanie(
            3,
            wierszy=4,
            kolumn=3,
            nazwy_kolumn=["imie", "cena", "opis"],
            zawiera_wiersz=[
                ("Cindy", 200, None),
                ("Wendy", 200, None),
                ("Mała", 250, None),
                ("Lola", 200, None),
            ],
        ),
        zapytanie_jak_wzor(
            3,
            "SELECT imie, cena, opis FROM swinki WHERE rasy_id = 1",
            przed="UPDATE swinki SET rasy_id = 2 WHERE id = 6; UPDATE swinki SET rasy_id = 1 WHERE id = 12",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: wszystkie 13 nazw ras z tabeli rasy",
    wszystkie(
        zapytanie(
            4,
            wierszy=13,
            kolumn=1,
            nazwy_kolumn=["rasa"],
            zawiera_wiersz=[("peruwianka",), ("american",), ("crested",), ("skinny",)],
        ),
        zapytanie_jak_wzor(4, "SELECT rasa FROM rasy", przed="INSERT INTO rasy (rasa) VALUES ('baldwin')"),
    ),
)


def _dane_z_bazy():
    """Dane, które powinny wyświetlić skrypty: lista ras oraz dla ras 1, 6 i 7 (nazwa, data urodzenia, miot, świnki)."""
    rasy = [r[0] for r in sql_wiersze("SELECT rasa FROM rasy")]
    dane = {}
    for nr in (1, 6, 7):
        rasa_i_miot = sql_wiersze(
            f"SELECT DISTINCT rasa, CAST(data_ur AS CHAR), miot FROM swinki JOIN rasy ON rasy_id = rasy.id WHERE rasy.id = {nr}"
        )
        dane[nr] = (*(rasa_i_miot[0] if rasa_i_miot else ("?", "?", "?")), sql_wiersze(f"SELECT imie, cena, opis FROM swinki WHERE rasy_id = {nr}"))
    return rasy, dane


# Pobranie trzech podstron PHP
s_per = pobierz_php("peruwianka.php")
s_ame = pobierz_php("american.php")
s_cre = pobierz_php("crested.php")
RASY, DANE = _dane_z_bazy()

# To samo po zmianie danych rasy 1: treść strony ma pochodzić z bazy, a nie z kodu HTML
wykonaj_sql(
    "UPDATE rasy SET rasa = 'peru' WHERE id = 1; "
    "INSERT INTO swinki (id, rasy_id, opis, imie, cena) VALUES (13, 1, 'Nowa świnka testowa', 'Perełka', 333); "
    "UPDATE swinki SET data_ur = '2022-05-11', miot = 'J6' WHERE rasy_id = 1"
)
s_per2 = pobierz_php("peruwianka.php")
RASY2, DANE2 = _dane_z_bazy()
wykonaj_sql(
    "UPDATE rasy SET rasa = 'peruwianka' WHERE id = 1; DELETE FROM swinki WHERE id = 13; "
    "UPDATE swinki SET data_ur = '2022-06-02', miot = 'I5' WHERE rasy_id = 1"
)

# Bloki strony peruwianka.php
b_baner = blok(s_per, selektor="header")
b_stopka = blok(s_per, selektor="footer")
b_menu = blok(s_per, zawiera_tekst="Rasa Peruwianka")
b_glowny = blok(s_per, zawiera_tekst="Świnki w tym miocie")
b_prawy = blok(s_per, zawiera_tekst="Poznaj wszystkie rasy")
b_glowny2 = blok(s_per2, zawiera_tekst="Świnki w tym miocie")
b_prawy2 = blok(s_per2, zawiera_tekst="Poznaj wszystkie rasy")
SEMANTYCZNE = ["main", "section", "article", "aside", "nav"]


def _blok_semantyczny(b):
    """Czy blok jest semantycznym znacznikiem HTML5 albo blokiem div zagnieżdżonym w takim znaczniku?"""
    ok = b.tag is not None and (b.tag.name in SEMANTYCZNE or b.tag.find_parent(SEMANTYCZNE) is not None)
    return ok, f"blok nie jest semantycznym znacznikiem sekcji: {b.opis}"


def _skrypt2(b, dane, rasa=True, miot=True):
    """Czy w bloku są rasa oraz data urodzenia i oznaczenie miotu z bazy?"""
    return wszystkie(
        not rasa or html_tekst(b, "h2", f"Rasa: {dane[0]}", dokladnie=True),
        not miot or html_tekst(b, "p", [f"Data urodzenia: {dane[1]}", f"Oznaczenie miotu: {dane[2]}"], dokladnie=True),
    )


def _imiona_i_ceny(b, dane):
    """Czy w bloku są nagłówki '<imie> - <cena> zł' wszystkich świnek tej rasy i żadnych innych?"""
    return html_wartosci(b, "h3", [f"{imie} - {cena} zł" for imie, cena, _ in dane[3]], kolejnosc=False)


def _podstrona(strona, plik, rasa, nr):
    """Czy na podstronie jest obraz rasy z tekstem alternatywnym oraz dane tylko tej rasy?"""
    b = blok(strona, zawiera_tekst="Świnki w tym miocie")
    return wszystkie(
        plik_istnieje(plik),
        html_znacznik(b, "img", {"src": f"{rasa}.jpg", "alt": f"Świnka morska rasy {rasa}"}),
        _skrypt2(b, DANE[nr]),
        _imiona_i_ceny(b, DANE[nr]),
    )

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "crested.jpg skadrowano (nie ściśnięto) do dokładnych wymiarów 500x330 px, widoczny pysk zwierzęcia",
    wszystkie(
        obraz("crested.jpg", 500, 330, format="JPG"),
        # fragmenty oryginału o tych proporcjach z tego zakresu zawierają cały pysk (oczy, nos, usta)
        obraz_z_oryginalu("crested.jpg", kadr=(0, 15, 515, 530)),
    ),
)
kryterium(
    "R.2.2",
    "peruwianka.php: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(plik_istnieje("peruwianka.php"), html5(s_per)),
)
kryterium("R.2.3", "Tytuł strony 'Hodowla świnek morskich'", html_tytul(s_per, "Hodowla świnek morskich"))
kryterium(
    "R.2.4",
    "Podział strony na baner, menu, główny, prawy i stopkę ze znacznikami semantycznymi HTML5",
    wszystkie(
        html_semantyczne(s_per, ["header", "footer"]),
        *(_blok_semantyczny(b) for b in (b_menu, b_glowny, b_prawy)),
        html_element(b_menu, "a", min_ile=3),
        html_element(b_glowny, "img"),
        html_element(b_prawy, "ol"),
    ),
)
kryterium(
    "R.2.5",
    "Nagłówki h1/h2/h3 oraz paragraf z numerem zdającego w stopce",
    wszystkie(
        html_tekst(b_baner, "h1", "Hodowla świnek morskich - zamów świnkowe maluszki"),
        html_tekst(b_glowny, "h2", "Świnki w tym miocie"),
        html_tekst(b_prawy, "h3", "Poznaj wszystkie rasy świnek morskich"),
        html_podpis(b_stopka, "p", "Stronę wykonał:"),
    ),
)
kryterium(
    "R.2.6",
    "W prawym bloku jedna lista numerowana <ol> z elementami <li>",
    wszystkie(
        html_element(b_prawy, "ol", dokladnie=1),
        html_element(b_prawy, "ol > li", min_ile=1),
    ),
)
kryterium(
    "R.2.7",
    "W bloku głównym obraz peruwianka.jpg z alt='Świnka morska rasy peruwianka'",
    wszystkie(
        html_atrybut(b_glowny, "img", "src", "peruwianka.jpg"),
        html_atrybut(b_glowny, "img[src='peruwianka.jpg']", "alt", "Świnka morska rasy peruwianka", tolerancyjnie=True),
    ),
)
kryterium("R.2.8", "W bloku głównym umieszczono linię poziomą <hr>", html_element(b_glowny, "hr", min_ile=1))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "Odnośnik 'Rasa Peruwianka' prowadzi do peruwianka.php",
    html_link(s_per, href="peruwianka.php", tekst="Rasa Peruwianka"),
)
kryterium(
    "R.3.3",
    "Odnośnik 'Rasa American' -> american.php lub 'Rasa Crested' -> crested.php",
    ktorykolwiek(
        html_link(s_per, href="american.php", tekst="Rasa American"),
        html_link(s_per, href="crested.php", tekst="Rasa Crested"),
    ),
)
kryterium(
    "R.3.4",
    "Na american.php obraz american.jpg (alt='Świnka morska rasy american') i dane rasy american",
    _podstrona(s_ame, "american.php", "american", 6),
)
kryterium(
    "R.3.5",
    "Na crested.php obraz crested.jpg (alt='Świnka morska rasy crested') i dane rasy crested",
    _podstrona(s_cre, "crested.php", "crested", 7),
)
kryterium(
    "R.3.6",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_per, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Helvetica", css("styl.css", "*", "font-family", "Helvetica"))
kryterium(
    "R.4.2",
    "Tło SaddleBrown (baner, stopka) oraz Peru (menu, blok prawy)",
    wszystkie(
        css_dla("styl.css", b_baner, "background-color", "SaddleBrown"),
        css_dla("styl.css", b_stopka, "background-color", "SaddleBrown"),
        css_dla("styl.css", b_menu, "background-color", "Peru"),
        css_dla("styl.css", b_prawy, "background-color", "Peru"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki white (baner, stopka, blok prawy) oraz #DDD dla selektora a",
    wszystkie(
        css_dla("styl.css", b_baner, "color", "white"),
        css_dla("styl.css", b_stopka, "color", "white"),
        css_dla("styl.css", b_prawy, "color", "white"),
        css("styl.css", "a", "color", "#DDD"),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość: menu 40px, główny 700px, prawy 760px",
    wszystkie(
        css_dla("styl.css", b_menu, "height", "40px"),
        css_dla("styl.css", b_glowny, "height", "700px"),
        css_dla("styl.css", b_prawy, "height", "760px"),
    ),
)
kryterium(
    "R.4.5",
    "Szerokość: główny i menu 80%, prawy 20%",
    wszystkie(
        css_dla("styl.css", b_glowny, "width", "80%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_menu, "width", "80%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "width", "20%", akceptuj_flex_grid=True),
    ),
)
kryterium(
    "R.4.6",
    "text-align center (baner, stopka), font-size 120% (główny), 140% i text-decoration none (a)",
    wszystkie(
        css_dla("styl.css", b_baner, "text-align", "center"),
        css_dla("styl.css", b_stopka, "text-align", "center"),
        css_dla("styl.css", b_glowny, "font-size", "120%"),
        css("styl.css", "a", "font-size", "140%"),
        css("styl.css", "a", "text-decoration", "none"),
    ),
)
kryterium(
    "R.4.7",
    "padding 7px (baner, stopka), padding-top 20px (menu), padding-left 90px (a), margin 30px (img)",
    wszystkie(
        css_dla("styl.css", b_baner, "padding", "7px"),
        css_dla("styl.css", b_stopka, "padding", "7px"),
        css_dla("styl.css", b_menu, "padding-top", "20px"),
        css("styl.css", "a", "padding-left", "90px"),
        css("styl.css", "img", "margin", "30px"),
    ),
)
kryterium(
    "R.4.8",
    "Blok główny: overflow auto lub scroll",
    css_dla("styl.css", b_glowny, "overflow", ("auto", "scroll")),
)
kryterium("R.4.9", "Selektor img: float left", css("styl.css", "img", "float", "left"))
kryterium(
    "R.4.10",
    "a:hover: color white",
    css("styl.css", ["a:hover", "nav a:hover"], "color", "white"),
)

# R.5 Skrypt połączenia z bazą
kryterium(
    "R.5.1",
    "Skrypty PHP bez błędów wykonania, połączenie z bazą hodowla",
    wszystkie(
        php_ok(s_per),
        php_ok(s_ame),
        php_ok(s_cre),
        php_polaczenie("peruwianka.php", "hodowla"),
    ),
)
kryterium("R.5.2", "Zamknięcie połączenia z bazą", php_zamkniecie("peruwianka.php"))
kryterium(
    "R.5.3",
    "Skrypt 1 (zap. 4) lub skrypt 2 (zap. 2) lub skrypt 3 (zap. 3)",
    ktorykolwiek(
        kod_php("peruwianka.php", r"SELECT\s+`?rasa`?\s+FROM\s+`?rasy`?"),
        kod_php("peruwianka.php", r"DISTINCT.+data_ur.+miot.+rasa"),
        kod_php("peruwianka.php", r"SELECT.+imie.+cena.+opis.+FROM\s+`?swinki`?"),
    ),
)
kryterium(
    "R.5.4",
    "Skrypt 1 wyświetla w bloku prawym 13 ras świnek morskich",
    wszystkie(
        html_wartosci(b_prawy, "ol li", RASY, kolejnosc=False),
        # po zmianie nazwy rasy w bazie
        html_wartosci(b_prawy2, "ol li", RASY2, kolejnosc=False),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 2 wyświetla w bloku głównym rasę świnki ('Rasa: peruwianka')",
    wszystkie(_skrypt2(b_glowny, DANE[1], miot=False), _skrypt2(b_glowny2, DANE2[1], miot=False)),
)
kryterium(
    "R.5.6",
    "Skrypt 2 wyświetla datę urodzenia i oznaczenie miotu (2022-06-02, I5)",
    wszystkie(_skrypt2(b_glowny, DANE[1], rasa=False), _skrypt2(b_glowny2, DANE2[1], rasa=False)),
)
kryterium(
    "R.5.7",
    "Skrypt 3 wyświetla w bloku głównym imię i cenę 4 świnek (Cindy, Wendy, Mała, Lola)",
    # drugi raz po dodaniu piątej świnki do bazy
    wszystkie(_imiona_i_ceny(b_glowny, DANE[1]), _imiona_i_ceny(b_glowny2, DANE2[1])),
)
kryterium(
    "R.5.8",
    "Skrypt 3 wyświetla opis każdej świnki z bazy",
    wszystkie(*(
        html_tekst(b, "p", [opis for _, _, opis in dane[1][3]], dokladnie=True) for b, dane in ((b_glowny, DANE), (b_glowny2, DANE2))
    )),
)
kryterium(
    "R.5.9",
    "Skrypt 1 lub 3 zapisano w oparciu o pętlę (while/for/foreach)",
    kod_php("peruwianka.php", r"\b(while|for|foreach)\s*\("),
)
recznie("R.5.10", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
