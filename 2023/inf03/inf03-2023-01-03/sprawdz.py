import re
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2023-01-03", baza="kwiaciarnia", bez_komentarzy=True)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import bazy kwiaciarnia udokumentowany plikiem import.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: nazwa i ulica kwiaciarni z miasta Malbork",
    wszystkie(
        zapytanie(
            1,
            wierszy=1,
            kolumn=2,
            nazwy_kolumn=["nazwa", "ulica"],
            zawiera_wiersz=("Melisa", "Konopnickiej"),
        ),
        # druga kwiaciarnia w Malborku i Melisa w innym mieście
        zapytanie_jak_wzor(
            1,
            "SELECT nazwa, ulica FROM kwiaciarnie WHERE miasto = 'Malbork'",
            przed="INSERT INTO kwiaciarnie VALUES (3, 'Lilia', 'Malbork', 'Polna'), (4, 'Melisa', 'Gdynia', 'Konopnickiej')",
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: id_kwiaciarni i liczba zamówień dla poszczególnych kwiaciarni",
    wszystkie(
        zapytanie(
            2,
            wierszy=2,
            kolumn=2,
            wszystkie_wiersze=[(1, 4), (2, 2)],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT id_kwiaciarni, COUNT(*) FROM zamowienia GROUP BY id_kwiaciarni",
            przed="INSERT INTO zamowienia VALUES (7, 3, '2017-01-06', 'róża', 200), (8, 2, '2017-01-06', 'róża', 200)",
        ),
    ),
)

kryterium(
    "R.1.5",
    "Zapytanie 3: nazwa, miasto i kwiaty dla zamówień z dnia 2017-01-07",
    wszystkie(
        zapytanie(
            3,
            wierszy=1,
            kolumn=3,
            nazwy_kolumn=["nazwa", "miasto", "kwiaty"],
            zawiera_wiersz=("Astra", "Warszawa", "róża"),
        ),
        # zamówienie z tego dnia w drugiej kwiaciarni oraz zamówienia z 7 stycznia innego roku i 7 lutego 2017
        zapytanie_jak_wzor(
            3,
            "SELECT nazwa, miasto, kwiaty FROM zamowienia JOIN kwiaciarnie ON zamowienia.id_kwiaciarni = kwiaciarnie.id_kwiaciarni "
            "WHERE data = '2017-01-07'",
            przed="UPDATE zamowienia SET data = '2017-01-07' WHERE id_zam = 4; UPDATE zamowienia SET data = '2018-01-07' WHERE id_zam = 3; "
            "UPDATE zamowienia SET data = '2017-02-07' WHERE id_zam = 6",
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: utworzenie tabeli klienci (id PK NOT NULL AI, imie/nazwisko varchar(15), rabat int UNSIGNED)",
    wszystkie(
        sql_tabela_istnieje("klienci"),
        sql_sprawdz(
            "SHOW COLUMNS FROM klienci",
            wierszy=4,
            warunek_wierszy=lambda w: (
                any(
                    r[0].lower() == "id"
                    and "int" in str(r[1]).lower()
                    and str(r[2]).upper() == "NO"
                    and str(r[3]).upper() == "PRI"
                    and "auto_increment" in str(r[5]).lower()
                    for r in w
                )
                and any(r[0].lower() == "imie" and "char(15)" in str(r[1]).lower() for r in w)
                and any(r[0].lower() == "nazwisko" and "char(15)" in str(r[1]).lower() for r in w)
                and any(
                    r[0].lower() == "rabat"
                    and "int" in str(r[1]).lower()
                    and "unsigned" in str(r[1]).lower()
                    for r in w
                )
            ),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s_index = "index.html"
s_znajdz = pobierz_php("znajdz.php")
s_post_malbork = wyslij_formularz("znajdz.php", "Malbork")
s_post_warszawa = wyslij_formularz("znajdz.php", "Warszawa")

SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"
SEL_PRZYCISK_FORM = ", ".join(f"form {sel}" for sel in SEL_PRZYCISK.split(", "))

# Druga kwiaciarnia w Malborku: dane na stronie mają pochodzić z bazy
wykonaj_sql("INSERT INTO kwiaciarnie VALUES (3, 'Lilia', 'Malbork', 'Polna')")
s_post_malbork2 = wyslij_formularz("znajdz.php", "Malbork")
wykonaj_sql("DELETE FROM kwiaciarnie WHERE id_kwiaciarni = 3")

b_baner_i = blok(s_index, zawiera_selektor="h1")
b_lewy_i = blok(s_index, zawiera_tekst="Menu")
b_prawy_i = blok(s_index, zawiera_tekst="Strona dla miłośników kwiatów")
b_stopka_i = blok(s_index, selektor="footer") if blok(s_index, selektor="footer") else blok(s_index, zawiera_tekst="Stronę opracował")

b_baner_z = blok(s_znajdz, zawiera_selektor="h1")
b_lewy_z = blok(s_znajdz, zawiera_tekst="Menu")
b_prawy_z = blok(s_znajdz, zawiera_selektor="form")
b_stopka_z = blok(s_znajdz, selektor="footer")

b_prawy_malbork = blok(s_post_malbork, zawiera_selektor="form")
b_prawy_warszawa = blok(s_post_warszawa, zawiera_selektor="form")
b_prawy_malbork2 = blok(s_post_malbork2, zawiera_selektor="form")


def _roznica_od_wycinka(im, wzor):
    """Różnica (0-255) między kwadratowym obrazem a najbardziej podobnym kwadratowym wycinkiem oryginału (dowolnej wielkości)."""
    n = 24  # porównanie na miniaturach 24x24 px
    mini = im.resize((n, n), Image.Resampling.BOX)
    caly = min(wzor.size)

    def roznica(bok, x, y):
        if not (0.4 * caly <= bok <= caly and 0 <= x <= wzor.width - bok and 0 <= y <= wzor.height - bok):
            return 255
        return sprawdzarka._roznica_obrazow(mini, wzor.resize((n, n), Image.Resampling.BOX, box=(x, y, x + bok, y + bok)))

    # najpierw siatka wycinków, potem poprawianie najlepszego coraz mniejszymi krokami
    najlepszy = min(
        (roznica(bok, x, y), bok, x, y)
        for bok in range(caly, int(0.4 * caly), -caly // 12)
        for x in range(0, wzor.width - bok + 1, max(1, bok // 16)) for y in range(0, wzor.height - bok + 1, max(1, bok // 16))
    )
    for krok in (16, 8, 4, 2):
        _, bok, x, y = najlepszy
        zmiany = [(db, dx, dy) for db in (-krok, 0, krok) for dx in (-krok, 0, krok) for dy in (-krok, 0, krok)]
        najlepszy = min(najlepszy, *((roznica(bok + db, x + dx, y + dy), bok + db, x + dx, y + dy) for db, dx, dy in zmiany))
    return najlepszy[0]


def _wykadrowany_kwiat():
    """Czy przynajmniej jeden obraz JPEG 250x250 px jest wycinkiem oryginału, a nie obrazem rozciągniętym?"""
    powody = []
    for kwiat in ("roza", "gerbera", "gozdzik"):
        ok, powod = obraz(f"{kwiat}.jpg", szerokosc=250, wysokosc=250, format="JPEG")
        if ok:
            im, wzor = (
                sprawdzarka._szary_na_bialym(Image.open(plik))
                for plik in (sprawdzarka._sciezka_rozwiazania(f"{kwiat}.jpg"), sprawdzarka._stan.folder_materialow / f"{kwiat}.png")
            )
            roznica = _roznica_od_wycinka(im, wzor)
            if roznica <= 7:
                return True, ""
            powod = f"{kwiat}.jpg: obraz jest rozciągnięty, a nie wykadrowany z oryginału (różnica {roznica:.0f})"
        powody.append(powod)
    return False, " lub ".join(powody)


def _osobne_bloki(*bloki):
    return len({id(b.tag) for b in bloki}) == len(bloki), "treść nie jest podzielona na osobne bloki: baner, lewy, prawy i stopka"


def _pliki_obrazow():
    """Czy istnieją pliki wszystkich obrazów z bloku prawego strony głównej?"""
    obrazy = b_prawy_i.tag.select("img") if b_prawy_i.tag is not None else []
    return wszystkie(*(plik_istnieje(img.get("src", "").removeprefix("./")) for img in obrazy))


def _znalezione(b, *kwiaciarnie):
    """Czy pod przyciskiem są nagłówki h3 z nazwą i ulicą tych kwiaciarni (i żadnych innych)?"""
    wzorce = [re.compile(rf"^{nazwa}\W+{ulica}\W*$", re.I) for nazwa, ulica in kwiaciarnie]
    return wszystkie(
        html_wartosci(b, "h3", wzorce, kolejnosc=False),
        *(html_tekst_po(b, SEL_PRZYCISK, nazwa) for nazwa, _ in kwiaciarnie),
    )


MELISA, LILIA, ASTRA = ("Melisa", "Konopnickiej"), ("Lilia", "Polna"), ("Astra", "Sobieskiego")

kryterium(
    "R.2.1",
    "Przynajmniej jeden obraz z roza, gerbera, gozdzik: 250×250 px, format JPEG, wykadrowany (nierozciągnięty)",
    _wykadrowany_kwiat(),
)

kryterium(
    "R.2.2",
    "Pliki index.html i znajdz.php, HTML5, kodowanie polskich znaków, język polski",
    wszystkie(
        pliki_istnieja("index.html", "znajdz.php"),
        ktorykolwiek(html5(s_index), html5(s_znajdz)),
    ),
)

kryterium(
    "R.2.3",
    "Tytuł strony: Kwiaty",
    ktorykolwiek(html_tytul(s_index, "Kwiaty"), html_tytul(s_znajdz, "Kwiaty")),
)

kryterium(
    "R.2.4",
    "Podział na bloki: baner, lewy, prawy, stopka ze znacznikami sekcji",
    ktorykolwiek(
        wszystkie(
            html_element(b_baner_i, "h1"),
            html_element(b_lewy_i, "h2"),
            html_element(b_prawy_i, "h2"),
            html_element(b_stopka_i, "p"),
            _osobne_bloki(b_baner_i, b_lewy_i, b_prawy_i, b_stopka_i),
        ),
        wszystkie(
            html_element(b_baner_z, "h1"),
            html_element(b_lewy_z, "h2"),
            html_element(b_prawy_z, "h2"),
            html_element(b_stopka_z, "p"),
            _osobne_bloki(b_baner_z, b_lewy_z, b_prawy_z, b_stopka_z),
        ),
    ),
)

kryterium(
    "R.2.5",
    "Nagłówki h1/h2 w banerze, bloku lewym i prawym oraz paragraf w stopce",
    ktorykolwiek(
        wszystkie(
            html_tekst(b_baner_i, "h1", "Grupa Polskich Kwiaciarni"),
            html_tekst(b_lewy_i, "h2", "Menu"),
            html_tekst(b_prawy_i, "h2", "Strona dla miłośników kwiatów"),
            html_tekst(b_stopka_i, "p", re.compile(r"\w")),
        ),
        wszystkie(
            html_tekst(b_baner_z, "h1", "Grupa Polskich Kwiaciarni"),
            html_tekst(b_lewy_z, "h2", "Menu"),
            html_tekst(b_prawy_z, "h2", "Znajdź kwiaciarnię"),
            html_tekst(b_stopka_z, "p", re.compile(r"\w")),
        ),
    ),
)

kryterium(
    "R.2.6",
    "Blok lewy: lista numerowana <ol> z 3 <li>, trzeci <li> zawiera <ul> z <li>",
    ktorykolwiek(
        wszystkie(
            html_element(b_lewy_i, "ol > li", dokladnie=3),
            html_element(b_lewy_i, "ol > li:nth-of-type(3) ul > li", min_ile=1),
        ),
        wszystkie(
            html_element(b_lewy_z, "ol > li", dokladnie=3),
            html_element(b_lewy_z, "ol > li:nth-of-type(3) ul > li", min_ile=1),
        ),
    ),
)

kryterium(
    "R.2.7",
    "Blok prawy index.html: trzy obrazy gerbera, gozdzik, roza z alt (nazwa kwiatu)",
    wszystkie(
        html_element(b_prawy_i, "img", dokladnie=3),
        html_atrybut(b_prawy_i, "img[src*='gerbera']", "alt", "gerbera", zawiera=True),
        html_atrybut(b_prawy_i, "img[src*='gozdzik']", "alt", "goździk", zawiera=True),
        html_atrybut(b_prawy_i, "img[src*='roza']", "alt", "róża", zawiera=True),
        _pliki_obrazow(),
    ),
)

kryterium(
    "R.2.8",
    "Blok prawy znajdz.php: formularz z polem edycyjnym i przyciskiem",
    wszystkie(
        html_element(b_prawy_z, "form"),
        html_element(b_prawy_z, "form input[type='text'], form input:not([type])"),
        html_element(b_prawy_z, SEL_PRZYCISK_FORM),
    ),
)

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośniki 'Strona główna' (index.html) i 'Znajdź kwiaciarnię' (znajdz.php)",
    ktorykolwiek(
        wszystkie(
            html_link(s_index, tekst="Strona główna", href="index.html"),
            html_link(s_index, tekst="Znajdź kwiaciarnię", href="znajdz.php"),
        ),
        wszystkie(
            html_link(s_znajdz, tekst="Strona główna", href="index.html"),
            html_link(s_znajdz, tekst="Znajdź kwiaciarnię", href="znajdz.php"),
        ),
    ),
)

kryterium(
    "R.3.3",
    "Odnośnik 'Rozpoznaj kwiaty' do https://www.kwiaty.pl/ w nowym oknie/karcie",
    ktorykolwiek(*(
        html_link_zewnetrzny(s, "https://www.kwiaty.pl/", tekst="Rozpoznaj kwiaty", nowa_karta=True) for s in (s_index, s_znajdz)
    )),
)

kryterium(
    "R.3.4",
    "Przycisk w formularzu ma funkcję wysyłania danych (submit)",
    html_przycisk_submit(b_prawy_z),
)

kryterium(
    "R.3.5",
    "Formularz wysyła dane metodą POST do tego samego pliku",
    html_formularz(b_prawy_z, metoda="post", ten_sam_plik=True),
)

kryterium(
    "R.3.6",
    "Zewnętrzny arkusz styl3.css jako jedyne źródło stylów, poprawne selektory",
    wszystkie(
        html_arkusz_css(s_index, "styl3.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(s_znajdz, "styl3.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślne formatowanie (*): krój czcionki Georgia",
    css("styl3.css", "*", "font-family", "Georgia"),
)

kryterium(
    "R.4.2",
    "Tło: #C75B39 (baner, stopka), #FF8A65 (lewy), Snow (prawy)",
    wszystkie(
        css_dla("styl3.css", b_baner_i, "background-color", "#C75B39"),
        css_dla("styl3.css", b_stopka_i, "background-color", "#C75B39"),
        css_dla("styl3.css", b_lewy_i, "background-color", "#FF8A65"),
        css_dla("styl3.css", b_prawy_i, "background-color", "Snow"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera i stopki",
    wszystkie(
        css_dla("styl3.css", b_baner_i, "color", "white"),
        css_dla("styl3.css", b_stopka_i, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Szerokość: 25% (lewy), 75% (prawy), 25% dla selektora elementu img",
    wszystkie(
        css_dla("styl3.css", b_lewy_i, "width", "25%", akceptuj_flex_grid=True),
        css_dla("styl3.css", b_prawy_i, "width", "75%", akceptuj_flex_grid=True),
        css("styl3.css", "img", "width", "25%"),
    ),
)

kryterium(
    "R.4.5",
    "Wysokość 500px dla bloków lewego i prawego",
    wszystkie(
        css_dla("styl3.css", b_lewy_i, "height", "500px"),
        css_dla("styl3.css", b_prawy_i, "height", "500px"),
    ),
)

kryterium(
    "R.4.6",
    "Padding: 10px (baner, stopka), padding-top: 50px (lewy, prawy)",
    wszystkie(
        css_dla("styl3.css", b_baner_i, "padding", "10px"),
        css_dla("styl3.css", b_stopka_i, "padding", "10px"),
        css_jedynie("styl3.css", b_lewy_i, "padding", {"top": "50px"}),
        css_jedynie("styl3.css", b_prawy_i, "padding", {"top": "50px"}),
    ),
)

kryterium(
    "R.4.7",
    "Margin: 10px (img), 5px (li), 50px 0 (h3) – selektory elementu",
    wszystkie(
        css("styl3.css", "img", "margin", "10px"),
        css("styl3.css", "li", "margin", "5px"),
        ktorykolwiek(
            css("styl3.css", "h3", "margin", ["50px 0", "50px 0px", "50px 0 50px 0", "50px 0px 50px 0px"]),
            wszystkie(
                css("styl3.css", "h3", "margin-top", "50px"),
                css("styl3.css", "h3", "margin-bottom", "50px"),
                css("styl3.css", "h3", "margin-left", ["0", "0px"]),
                css("styl3.css", "h3", "margin-right", ["0", "0px"]),
            ),
        ),
    ),
)

kryterium(
    "R.4.8",
    "Wyrównanie tekstu do środka dla banera, stopki i bloku prawego",
    wszystkie(
        css_dla("styl3.css", b_baner_i, "text-align", "center"),
        css_dla("styl3.css", b_stopka_i, "text-align", "center"),
        css_dla("styl3.css", b_prawy_i, "text-align", "center"),
    ),
)

kryterium(
    "R.4.9",
    "Cień dla obrazu: box-shadow: 15px 15px 10px DimGray",
    css(
        "styl3.css",
        "img",
        "box-shadow",
        ["15px 15px 10px DimGray", "15px 15px 10px 0 DimGray", "15px 15px 10px 0px DimGray", "15px 15px 10px #696969"],
    ),
)

kryterium(
    "R.4.10",
    "Pseudoelement ::marker jedynie dla elementu listy (li): kolor czcionki Snow",
    wszystkie(
        css("styl3.css", "li::marker", "color", "Snow"),
        nie_(css("styl3.css", ["::marker", "*::marker"], "color", "Snow"), "styl ::marker ustawiono dla wszystkich elementów, a nie jedynie dla li"),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt połączenia z bazą
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Działające połączenie z bazą kwiaciarnia i brak błędów PHP",
    wszystkie(
        php_ok(s_znajdz),
        php_ok(s_post_malbork),
        php_ok(s_post_warszawa),
        php_polaczenie("znajdz.php", "kwiaciarnia"),
    ),
)

kryterium(
    "R.5.2",
    "Ostatnią operacją na bazie jest zamknięcie połączenia",
    wszystkie(
        php_zamkniecie("znajdz.php"),
        # po ostatnim zamknięciu połączenia nie ma już zapytań ani odczytu wyników
        kod_php("znajdz.php", r"(mysqli_close\s*\(|->\s*close\s*\(|=\s*null\s*;)(?!.*(mysqli_(query|fetch\w*)|->\s*(query|fetch\w*|execute))\s*\()"),
    ),
)

kryterium(
    "R.5.3",
    "Skrypt wysyła zmodyfikowane zapytanie 1 z miastem z pola edycyjnego",
    wszystkie(
        kod_php(
            "znajdz.php",
            r"SELECT\s+`?nazwa`?\s*,\s*`?ulica`?\s+FROM\s+`?kwiaciarnie`?\s+WHERE\s+`?miasto`?\s*(?:=|LIKE)",
        ),
        ktorykolwiek(
            # w miejscu miasta jest zmienna (lub parametr), a nie nazwa miasta wpisana na stałe
            kod_php("znajdz.php", r"WHERE\s+`?miasto`?\s*(?:=|LIKE)[\s'\"%{.\\]*(?:\$|\?|:\w|\w+\s*\()"),
            wszystkie(_znalezione(b_prawy_malbork, MELISA), _znalezione(b_prawy_warszawa, ASTRA)),
        ),
    ),
)

kryterium(
    "R.5.4",
    "Skrypt pobiera dane z tablicy $_POST",
    kod_php("znajdz.php", r"\$_POST\s*\["),
)

kryterium(
    "R.5.5",
    "Skrypt wyświetla pod przyciskiem zwrócone zapytaniem nazwę i ulicę w nagłówku h3",
    wszystkie(
        _znalezione(b_prawy_malbork, MELISA),
        _znalezione(b_prawy_warszawa, ASTRA),
        # po dodaniu do bazy drugiej kwiaciarni w Malborku
        _znalezione(b_prawy_malbork2, MELISA, LILIA),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
