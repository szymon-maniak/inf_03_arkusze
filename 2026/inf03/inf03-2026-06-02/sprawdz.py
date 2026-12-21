import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-06-02", baza="wodospady", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy wodospady udokumentowany w pliku import.jpg (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: identyfikatory i nazwy wszystkich kontynentów (id 1-7)",
    wszystkie(zapytanie(1, wierszy=7), zapytanie_jak_wzor(1, "SELECT idKontynent, nazwa FROM kontynenty")),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa, wartoscCechy, plik dla wodospadów z Polski (4 rekordy)",
    wszystkie(
        zapytanie(
            2,
            wierszy=4,
            kolumn=3,
            warunek_wierszy=lambda w: (
                {r[0] for r in w} == {"Kamieńczyk", "Mała Siklawa", "Wielka Siklawa", "Wilczki"},
                f"oczekiwano Kamieńczyk, Mała Siklawa, Wielka Siklawa, Wilczki; otrzymano {[r[0] for r in w]}",
            ),
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT nazwa, wartoscCechy, plik FROM obiekty WHERE idRodzaj = 10 AND panstwo = 'Polska'",
            # szczyt w Polsce - sprawdza warunek, że obiekt jest wodospadem
            przed="UPDATE obiekty SET panstwo = 'Polska', plik = 'szczyt.jpg' WHERE idObiekt = 30",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: idObiekt, panstwo, nazwa, wartoscCechy dla idRodzaj=10 i idKontynent=6 (8 rekordów: 42-45, 47, 48, 53, 54)",
    wszystkie(
        zapytanie(
            3,
            wierszy=8,
            kolumn=4,
            warunek_wierszy=lambda w: (
                sorted(int(r[0]) for r in w) == [42, 43, 44, 45, 47, 48, 53, 54],
                f"oczekiwano id 42, 43, 44, 45, 47, 48, 53, 54, otrzymano {sorted(r[0] for r in w)}",
            ),
        ),
        zapytanie_jak_wzor(
            3, "SELECT idObiekt, panstwo, nazwa, wartoscCechy FROM obiekty WHERE idRodzaj = 10 AND idKontynent = 6"
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: INSERT do osiagniecia (idObiekt=34, idTurysta=2) z automatycznym kluczem głównym",
    wszystkie(
        zapytanie(4, sql_zawiera=r"INSERT\s+INTO\s+`?osiagniecia`?"),
        sql_sprawdz("SELECT idObiekt, idTurysta FROM osiagniecia", zawiera_wiersz=(34, 2)),
        zapytanie_jak_wzor(
            4,
            "INSERT INTO osiagniecia (idObiekt, idTurysta) VALUES (34, 2)",
            # w tabeli są już rekordy - klucz wpisany na stałe da błąd albo inny numer niż automatyczny
            przed="INSERT INTO osiagniecia (idObiekt, idTurysta) VALUES (28, 1), (29, 1)",
        ),
    ),
)
kryterium(
    "R.1.7",
    "Zapytanie 5: idTurysta i nick z tabeli turysci (13 rekordów)",
    wszystkie(zapytanie(5, wierszy=13), zapytanie_jak_wzor(5, "SELECT idTurysta, nick FROM turysci")),
)

# Strony
s_idx = pobierz_php("index.php")
b_header = blok(s_idx, selektor="header")
b_main = blok(s_idx, selektor="main")
b_aside = blok(s_idx, selektor="main aside")
b_section = blok(s_idx, selektor="main section")
b_article = blok(s_idx, selektor="article")
b_footer = blok(s_idx, selektor="footer")

# Odnośniki do index.php w bloku bocznym: {nazwa kontynentu: parametry GET} (nazwa parametru nie jest narzucona)
_kontynenty = {
    a.get_text(" ", strip=True): dict(urllib.parse.parse_qsl(urllib.parse.urlparse(a["href"]).query))
    for a in s_idx.soup.select("main aside a[href]")
    if urllib.parse.urlparse(a["href"]).path.removeprefix("./") in ("index.php", "")
}
s_azja = pobierz_php("index.php", get=_kontynenty.get("Azja"))
s_afryka = pobierz_php("index.php", get=_kontynenty.get("Afryka"))

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Grafika siklawica.jpg ma wymiary 133x200 px (±5 px)", obraz("siklawica.jpg", 133, 200, tolerancja=5))
kryterium(
    "R.2.2",
    "index.php: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    wszystkie(plik_istnieje("index.php"), html5(s_idx, wymagaj_charset=False, wymagaj_head_body=False)),
)
kryterium(
    "R.2.3",
    "W sekcji head kodowanie znaków i tytuł 'Wodospady'",
    wszystkie(html5(s_idx, wymagaj_lang=False), html_tytul(s_idx, "Wodospady")),
)
kryterium(
    "R.2.4",
    "Semantyczny podział: header, main -> aside + section, article, footer",
    wszystkie(
        html_semantyczne(s_idx, ["header", "main", "aside", "section", "article", "footer"]),
        html_element(b_main, "aside"),
        html_element(b_main, "section"),
    ),
)
kryterium(
    "R.2.5",
    "h2 'Łowcy wodospadów' w nagłówku, h4 'Wpisz osiągnięcie do bazy' w sekcji, h3 'Wodospady w Polsce' w artykule, p w stopce",
    wszystkie(
        html_tekst(b_header, "h2", "Łowcy wodospadów"),
        html_tekst(b_section, "h4", "Wpisz osiągnięcie do bazy"),
        html_tekst(b_article, "h3", "Wodospady w Polsce"),
        html_podpis(b_footer, "p", "Autor:"),
    ),
)
kryterium("R.2.6", "W bloku sekcji tabela o czterech kolumnach", html_tabela(b_section, kolumn=4, wymagaj_td=True))
kryterium(
    "R.2.7",
    "Pierwszy wiersz tabeli zawiera cztery komórki nagłówkowe",
    (
        b_section.tag is not None
        and b_section.tag.find("tr") is not None
        and len(b_section.tag.find("tr").find_all("th")) == 4,
        "pierwszy wiersz tabeli nie zawiera czterech komórek <th>",
    ),
)
kryterium(
    "R.2.8",
    "Formularz z 2 etykietami, polem edycyjnym, listą rozwijaną i przyciskiem 'Wpisz'; etykieta powiązana z polem",
    wszystkie(
        html_element(b_section, "form label", min_ile=2),
        html_element(b_section, "form input"),
        html_element(b_section, "form select"),
        html_przycisk_submit(b_section, tekst="Wpisz"),
        ktorykolwiek(
            (
                b_section.tag is not None
                and any(
                    l.get("for") and b_section.tag.find(id=l["for"]) is not None for l in b_section.tag.select("form label")
                ),
                "żadna etykieta nie jest powiązana (for + id) z polem",
            ),
            html_element(b_section, "form label input, form label select"),
        ),
    ),
)
kryterium(
    "R.2.9",
    "W bloku artykułu grafiki kamienczyk.jpg, siklawica.jpg, siklawa.jpg, wilczki.jpg z alt='wodospad'",
    wszystkie(
        *(
            html_atrybut(b_article, f"img[src='{p}']", "alt", "wodospad", tolerancyjnie=True)
            for p in ("kamienczyk.jpg", "siklawica.jpg", "siklawa.jpg", "wilczki.jpg")
        )
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 3 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css(s_idx, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)
kryterium(
    "R.3.3",
    "Przynajmniej jeden odnośnik z nazwą kontynentu prowadzi do index.php",
    (
        any(r[0] in _kontynenty for r in sql_wiersze("SELECT nazwa FROM kontynenty")),
        "w bloku bocznym brak odnośnika do index.php, którego treścią jest nazwa kontynentu",
    ),
)
kryterium(
    "R.3.4",
    "Formularz wysyła dane metodą POST do tego samego pliku",
    html_formularz(b_section, metoda="post", ten_sam_plik=True, plik_strony="index.php"),
)
kryterium(
    "R.3.5",
    "Przycisk realizuje funkcję wysłania danych (submit)",
    html_przycisk_submit(b_section, tekst="Wpisz"),
)
kryterium(
    "R.3.6",
    "Pole edycyjne typu number; lista rozwijana zawiera co najmniej jedną opcję",
    wszystkie(
        html_element(b_section, "form input[type='number']"),
        html_element(b_section, "form select option"),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "*: font-family Garamond, serif; text-align center",
    wszystkie(
        css("styl.css", "*", "font-family", "Garamond, serif"),
        css("styl.css", "*", "text-align", "center"),
    ),
)
kryterium(
    "R.4.2",
    "Tło: nagłówek i stopka SkyBlue, artykuł AliceBlue, a DodgerBlue; kolor czcionki odnośnika biały",
    wszystkie(
        css_dla("styl.css", b_header, "background-color", "SkyBlue"),
        css_dla("styl.css", b_footer, "background-color", "SkyBlue"),
        css_dla("styl.css", b_article, "background-color", "AliceBlue"),
        css("styl.css", "a", "background-color", "DodgerBlue"),
        css("styl.css", "a", "color", "white"),
    ),
)
kryterium("R.4.3", "Selektor img: margin 4px", css("styl.css", "img", "margin", "4px"))
kryterium(
    "R.4.4",
    "Wysokość: sekcja 300px, artykuł 280px; szerokość: boczny 30%, sekcja 70%, table 90%, a 65%",
    wszystkie(
        css_dla("styl.css", b_section, "height", "300px"),
        css_dla("styl.css", b_article, "height", "280px"),
        css_dla("styl.css", b_aside, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_section, "width", "70%", akceptuj_flex_grid=True),
        css("styl.css", "table", "width", "90%"),
        css("styl.css", "a", "width", "65%"),
    ),
)
kryterium(
    "R.4.5",
    "Blok sekcji: overflow auto",
    ktorykolwiek(
        css_dla("styl.css", b_section, "overflow", "auto"),
        css_dla("styl.css", b_section, "overflow-y", "auto"),
    ),
)
kryterium(
    "R.4.6",
    "Padding 8px: nagłówek, stopka, artykuł; margin 10px: nagłówek, stopka, artykuł, odnośnik",
    wszystkie(
        css_dla("styl.css", b_header, "padding", "8px"),
        css_dla("styl.css", b_footer, "padding", "8px"),
        css_dla("styl.css", b_article, "padding", "8px"),
        css_dla("styl.css", b_header, "margin", "10px"),
        css_dla("styl.css", b_footer, "margin", "10px"),
        css_dla("styl.css", b_article, "margin", "10px"),
        css("styl.css", "a", "margin", "10px"),
    ),
)
kryterium(
    "R.4.7",
    "border-radius 20px: nagłówek, stopka, artykuł",
    wszystkie(
        css_dla("styl.css", b_header, "border-radius", "20px"),
        css_dla("styl.css", b_footer, "border-radius", "20px"),
        css_dla("styl.css", b_article, "border-radius", "20px"),
    ),
)
kryterium("R.4.8", "Tabela: border 1px dotted black", css("styl.css", "table", "border", "1px dotted black"))
kryterium(
    "R.4.9",
    "Odnośnik: display block, font-size 130%, text-decoration none",
    wszystkie(
        css("styl.css", "a", "display", "block"),
        css("styl.css", "a", "font-size", "130%"),
        css("styl.css", "a", "text-decoration", "none"),
    ),
)
kryterium("R.4.10", "a:hover: tło RoyalBlue", css("styl.css", "a:hover", "background-color", "RoyalBlue"))

# R.5 Skrypty PHP
kryterium("R.5.1", "Połączenie z bazą wodospady i jego zamknięcie", php_polaczenie("index.php", "wodospady", wymagaj_zamkniecia=True))
kryterium("R.5.2", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna("index.php"))
kryterium(
    "R.5.3",
    "Skrypt 1 wysyła zapytanie 1 (kontynenty) lub skrypt 3 zapytanie 5 (turysci)",
    wszystkie(
        php_ok(s_idx),
        ktorykolwiek(
            kod_php("index.php", r"SELECT\s+.+\s+FROM\s+`?kontynenty`?"),
            kod_php("index.php", r"SELECT\s+.+\s+FROM\s+`?turysci`?"),
        ),
    ),
)


def _tabela_kontynentu(podstrona, id_kontynentu):
    """Sprawdza, czy tabela zawiera wiersz nagłówkowy i dokładnie wodospady wybranego kontynentu."""
    dane = sql_wiersze(
        f"SELECT idObiekt, panstwo, nazwa, wartoscCechy FROM obiekty WHERE idRodzaj = 10 AND idKontynent = {id_kontynentu}"
    )
    return wszystkie(
        php_ok(podstrona),
        html_tabela(podstrona, "section table", wierszy=len(dane) + 1),
        html_wiersze_tabeli(podstrona, dane, "section table", kolejnosc=False),
    )


kryterium(
    "R.5.4",
    "Skrypt 1: odnośniki do index.php z id kontynentu (GET) i nazwą jako treścią (7 odnośników); zmiana tabeli po kliknięciu",
    wszystkie(
        html_element(b_aside, "a", dokladnie=7),
        *(
            (
                list(_kontynenty.get(nazwa, {}).values()) == [str(id_kontynentu)],
                f"brak odnośnika {nazwa!r} przesyłającego id {id_kontynentu}",
            )
            for id_kontynentu, nazwa in sql_wiersze("SELECT idKontynent, nazwa FROM kontynenty")
        ),
        _tabela_kontynentu(s_azja, 1),
        _tabela_kontynentu(s_afryka, 2),
    ),
)
kryterium(
    "R.5.5",
    "Skrypt 2: zapytanie 3 z identyfikatorem kontynentu z $_GET (gdy istnieje)",
    wszystkie(
        kod_php("index.php", r"\$_GET\s*\[.+?\]"),
        kod_php("index.php", r"SELECT\b[^;]*\bobiekty\b[^;]*\bidKontynent`?\s*=[\s'\"{.(]*[$?:]"),
        php_ok(s_idx),
        php_ok(s_azja),
    ),
)
kryterium(
    "R.5.6",
    "Skrypt 2: wszystkie rekordy zapytania 3 jako wiersze tabeli, pola w odpowiednich komórkach (8 wierszy dla kontynentu 6)",
    _tabela_kontynentu(s_idx, 6),
)
_turysci = sql_wiersze("SELECT idTurysta, nick FROM turysci")
kryterium(
    "R.5.7",
    "Skrypt 3: nicki turystów jako opcje listy rozwijanej (13), id w atrybucie value",
    wszystkie(
        html_element(b_section, "select option", dokladnie=13),
        *(html_znacznik(b_section, f"select option[value='{id_turysty}']", tekst=nick) for id_turysty, nick in _turysci),
    ),
)
_el_id = s_idx.soup.select_one("section form input[type='number']")
_el_tur = s_idx.soup.select_one("section form select")
_pole_id = _el_id.get("name") if _el_id else "idWodospadu"
_pole_tur = _el_tur.get("name") if _el_tur else "turysta"
wykonaj_sql("DELETE FROM osiagniecia")
_bez_formularza = pobierz_php("index.php")
kryterium(
    "R.5.8",
    "Skrypt 4 działa tylko po wysłaniu danych z formularza (isset / !empty / $_POST)",
    wszystkie(
        kod_php("index.php", r"(isset|empty)\s*\(\s*\$_POST|\$_SERVER\s*\[\s*['\"]REQUEST_METHOD['\"]\s*\]"),
        php_ok(_bez_formularza),
        sql_sprawdz("SELECT * FROM osiagniecia", wierszy=0),
    ),
)
_p1 = wyslij_formularz("index.php", wartosci={_pole_id: 42, _pole_tur: 3})
_p2 = wyslij_formularz("index.php", wartosci={_pole_id: 45, _pole_tur: 5})
kryterium(
    "R.5.9",
    "Skrypt 4: zapytanie INSERT wstawia identyfikatory obiektu i turysty (dwa wstawienia)",
    wszystkie(
        php_ok(_p1),
        php_ok(_p2),
        sql_sprawdz("SELECT idObiekt, idTurysta FROM osiagniecia", wierszy=2, zawiera_wiersz=[(42, 3), (45, 5)]),
    ),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
