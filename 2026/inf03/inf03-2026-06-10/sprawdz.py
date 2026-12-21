import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2026-06-10", baza="laboratorium", bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy laboratorium udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: imię i nazwisko diagnosty, malejąco po nazwisku (10 rekordów)",
    wszystkie(
        zapytanie(1, wierszy=10, kolumn=2),
        zapytanie_jak_wzor(1, "SELECT imie, nazwisko FROM Diagnosta ORDER BY nazwisko DESC"),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: liczba zleceń pogrupowanych po datach bez godziny (6 rekordów)",
    wszystkie(
        zapytanie(2, wierszy=6, kolumn=2, sql_zawiera=r"GROUP\s+BY"),
        zapytanie_jak_wzor(2, "SELECT DATE(data), COUNT(*) FROM Zlecenie GROUP BY DATE(data)"),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: daty zleceń pacjenta Nowicki (2 rekordy)",
    wszystkie(
        zapytanie(3, wierszy=2, kolumn=1),
        zapytanie_jak_wzor(
            3, "SELECT data FROM Zlecenie JOIN Pacjent ON Pacjent.id = idPacjenta WHERE nazwisko = 'Nowicki'"
        ),
    ),
)
_ZAPYTANIE_4 = (
    "SELECT imie, nazwisko, pesel, Zlecenie.data, Wynik.data, plik FROM Pacjent "
    "JOIN Zlecenie ON idPacjenta = Pacjent.id LEFT JOIN Wynik ON Zlecenie.id = idZlecenia"
)
kryterium(
    "R.1.6",
    "Zapytanie 4: imię, nazwisko, pesel, data zlecenia, data wyniku, plik; wszystkie zlecenia (12 rekordów, LEFT JOIN)",
    wszystkie(zapytanie(4, wierszy=12, kolumn=6), zapytanie_jak_wzor(4, _ZAPYTANIE_4)),
)

# Strony (logowanie sesją PHP)
wlacz_sesje()
s_login = pobierz_php("login.php")
s_bez_sesji = pobierz_php("wyniki.php")  # bez zalogowania: oczekiwane przekierowanie do logowania
# Dane logowania w kolejności pól formularza (atrybuty name nie są narzucone)
s_zle_haslo = wyslij_formularz("login.php", wartosci=["admin", "zleHaslo"])
s_zly_login = wyslij_formularz("login.php", wartosci=["gosc", "TajneHaslo321*"])
s_po_zlym = pobierz_php("wyniki.php")  # po błędnych próbach nadal bez dostępu
wlacz_sesje()
s_wyniki = wyslij_formularz("login.php", wartosci=["admin", "TajneHaslo321*"])
b_header_l = blok(s_login, selektor="header")
b_main_l = blok(s_login, selektor="main")
b_footer_l = blok(s_login, selektor="footer")
b_header_w = blok(s_wyniki, selektor="header")
b_main_w = blok(s_wyniki, selektor="main")
b_tabela = blok(s_wyniki, selektor="table")
b_blok_tabeli = rodzic(b_tabela)

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "login.php lub wyniki.php: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    ktorykolwiek(
        html5(s_login, wymagaj_charset=False, wymagaj_head_body=False),
        html5(s_wyniki, wymagaj_charset=False, wymagaj_head_body=False),
    ),
)
kryterium(
    "R.2.2",
    "W head kodowanie znaków i tytuł 'Zaloguj się' (login.php) lub 'Przeglądaj wyniki' (wyniki.php)",
    ktorykolwiek(
        wszystkie(html5(s_login, wymagaj_lang=False), html_tytul(s_login, "Zaloguj się")),
        wszystkie(html5(s_wyniki, wymagaj_lang=False), html_tytul(s_wyniki, "Przeglądaj wyniki")),
    ),
)
kryterium(
    "R.2.3",
    "Semantyczny podział: header, main, footer",
    ktorykolwiek(
        html_semantyczne(s_login, ["header", "main", "footer"]),
        html_semantyczne(s_wyniki, ["header", "main", "footer"]),
    ),
)
kryterium(
    "R.2.4",
    "h1 'Portal laboratorium' w nagłówku, p w stopce, h2 'Zaloguj się do systemu' (logowanie) i 'Wyniki pacjentów' (wyniki)",
    wszystkie(
        html_tekst(b_header_l, "h1", "Portal laboratorium"),
        html_podpis(b_footer_l, "p", "Wykonał:"),
        html_tekst(b_main_l, "h2", "Zaloguj się do systemu"),
        html_tekst(b_main_w, "h2", "Wyniki pacjentów"),
    ),
)
kryterium(
    "R.2.5",
    "Strona logowania: formularz z dwoma polami edycyjnymi i przyciskiem; przynajmniej jedno pole z etykietą",
    wszystkie(
        html_element(s_login, "form input:not([type=submit]):not([type=button])", dokladnie=2),
        html_element(s_login, "form button, form input[type=submit]"),
        (
            s_login.soup.select_one("form") is not None
            and any(
                (l.get("for") and s_login.soup.find(id=l["for"]) is not None) or l.find(["input"])
                for l in s_login.soup.select("form label")
            ),
            "żadne pole nie ma powiązanej etykiety (for + id lub zagnieżdżenie)",
        ),
    ),
)
kryterium("R.2.6", "Strona z wynikami: tabela o 6 kolumnach (table, tr, td)", html_tabela(s_wyniki, kolumn=6, wymagaj_td=True))
kryterium(
    "R.2.7",
    "Pierwszy wiersz tabeli: th 'Imię pacjenta', 'Nazwisko pacjenta', 'PESEL', 'Data zlecenia', 'Data wykonania', 'Wynik'",
    (
        b_tabela.tag is not None
        and b_tabela.tag.find("tr") is not None
        and [normalizuj_tekst(th.get_text()) for th in b_tabela.tag.find("tr").find_all("th")]
        == [normalizuj_tekst(t) for t in ["Imię pacjenta", "Nazwisko pacjenta", "PESEL", "Data zlecenia", "Data wykonania", "Wynik"]],
        "pierwszy wiersz tabeli nie zawiera wymaganych komórek nagłówkowych th",
    ),
)
kryterium(
    "R.2.8",
    "Na stronie z wynikami nazwa użytkownika w znaczniku <strong>",
    html_tekst(s_wyniki, "strong", "admin"),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 4 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    wszystkie(
        html_arkusz_css(s_login, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css(s_wyniki, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)
kryterium("R.3.3", "Formularz wysyła dane metodą POST do tego samego pliku", html_formularz(s_login, metoda="post", ten_sam_plik=True, plik_strony="login.php"))
kryterium("R.3.4", "Przycisk realizuje funkcję wysłania danych (submit)", html_przycisk_submit(s_login))
kryterium("R.3.5", "Pole z hasłem jest typu password", html_element(s_login, "form input[type=password]"))
kryterium("R.3.6", "Odnośnik 'Wyloguj' otwiera stronę wylogowania (wyloguj.php)", html_link(s_wyniki, href="wyloguj.php", tekst="Wyloguj"))
kryterium(
    "R.3.7",
    "Tabela zawiera odnośnik do pliku PDF otwierany w nowej karcie",
    html_atrybut(b_tabela, "a[href$='.pdf']", "target", "_blank"),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "body: font-family Verdana, sans-serif; tło #D4F1F4; kolor #05445E",
    wszystkie(
        css("styl.css", "body", "font-family", "Verdana, sans-serif"),
        css("styl.css", "body", "background-color", "#D4F1F4"),
        css("styl.css", "body", "color", "#05445E"),
    ),
)
kryterium(
    "R.4.2",
    "Tło #75E6DA: blok główny (logowanie), nagłówek, blok z tabelą",
    wszystkie(
        css_dla("styl.css", b_main_l, "background-color", "#75E6DA"),
        css_dla("styl.css", b_header_l, "background-color", "#75E6DA"),
        css_dla("styl.css", b_blok_tabeli, "background-color", "#75E6DA"),
    ),
)
kryterium(
    "R.4.3",
    "Szerokość: blok główny logowania 50em, przycisk 'Zaloguj' 14em",
    wszystkie(
        css_dla("styl.css", b_main_l, "width", "50em"),
        css_dla("styl.css", s_login, "width", "14em", selektor_html="form button, form input[type=submit]"),
    ),
)
kryterium(
    "R.4.4",
    "text-align: stopka right; h1, h2, form center",
    wszystkie(
        css_dla("styl.css", b_footer_l, "text-align", "right"),
        css("styl.css", "h1", "text-align", "center"),
        css("styl.css", "h2", "text-align", "center"),
        css("styl.css", "form", "text-align", "center"),
    ),
)
kryterium(
    "R.4.5",
    "Padding: blok główny logowania i blok z tabelą 20px, th i td 10px; margin: blok główny logowania i tabela auto, nagłówek i blok z tabelą 40px, formularz 10px",
    wszystkie(
        css_dla("styl.css", b_main_l, "padding", "20px"),
        css_dla("styl.css", b_blok_tabeli, "padding", "20px"),
        css("styl.css", "th", "padding", "10px"),
        css("styl.css", "td", "padding", "10px"),
        css_dla("styl.css", b_main_l, "margin", "auto"),
        css("styl.css", "table", "margin", "auto"),
        css_dla("styl.css", b_header_l, "margin", "40px"),
        css_dla("styl.css", b_blok_tabeli, "margin", "40px"),
        css("styl.css", "form", "margin", "10px"),
    ),
)
kryterium(
    "R.4.6",
    "Obramowanie 1px solid #189AB4 dla table i tr; table: border-collapse collapse",
    wszystkie(
        css("styl.css", "table", "border", "1px solid #189AB4"),
        css("styl.css", "tr", "border", "1px solid #189AB4"),
        css("styl.css", "table", "border-collapse", "collapse"),
    ),
)
kryterium(
    "R.4.7",
    "border-radius 5px: blok główny logowania, nagłówek, blok z tabelą",
    wszystkie(
        css_dla("styl.css", b_main_l, "border-radius", "5px"),
        css_dla("styl.css", b_header_l, "border-radius", "5px"),
        css_dla("styl.css", b_blok_tabeli, "border-radius", "5px"),
    ),
)
kryterium(
    "R.4.8",
    "box-shadow 10px 10px 5px LightBlue: blok główny logowania, nagłówek, blok z tabelą",
    wszystkie(
        css_dla("styl.css", b_main_l, "box-shadow", "10px 10px 5px LightBlue"),
        css_dla("styl.css", b_header_l, "box-shadow", "10px 10px 5px LightBlue"),
        css_dla("styl.css", b_blok_tabeli, "box-shadow", "10px 10px 5px LightBlue"),
    ),
)
kryterium("R.4.9", "Odnośnik bez podkreślenia", css("styl.css", "a", "text-decoration", ["none", "underline none"]))
kryterium(
    "R.4.10",
    "tr:hover: tło białe o przezroczystości 0.8",
    ktorykolwiek(
        css("styl.css", "tr:hover", "background-color", ["rgba(255,255,255,0.8)", "rgba(255, 255, 255, .8)", "rgba(255,255,255,.8)"]),
        wszystkie(css("styl.css", "tr:hover", "background-color", "white"), css("styl.css", "tr:hover", "opacity", "0.8")),
    ),
)

# R.5 Skrypty PHP
kryterium(
    "R.5.1",
    "Obsługa sesji: session_start() na początku pliku PHP",
    ktorykolwiek(
        plik_zawiera("login.php", r"^\s*<\?php\s*(//[^\n]*\n\s*)*session_start\s*\(\s*\)", regex=True),
        plik_zawiera("wyniki.php", r"^\s*<\?php\s*(//[^\n]*\n\s*)*session_start\s*\(\s*\)", regex=True),
    ),
)
kryterium("R.5.2", "wyniki.php: połączenie z bazą laboratorium i zamknięcie połączenia", php_polaczenie("wyniki.php", "laboratorium", wymagaj_zamkniecia=True))
kryterium(
    "R.5.3",
    "login.php: dla loginu admin i hasła TajneHaslo321* ustawiana zmienna $_SESSION z nazwą użytkownika",
    wszystkie(
        php_ok(s_login),
        kod_php("login.php", r"\$_SESSION\s*\[[^\]]+\]\s*=(?!=)"),
        kod_php("login.php", r"admin"),
        kod_php("login.php", r"TajneHaslo321\*"),
        kod_php("login.php", r"\$_POST|\$_REQUEST"),
    ),
)
kryterium(
    "R.5.4",
    "login.php po poprawnym logowaniu ładuje wyniki.php; błędne dane nie logują",
    wszystkie(
        kod_php("login.php", r"header\s*\(\s*['\"]\s*location\s*:\s*wyniki\.php", bez_wielkosci=True),
        (
            "Wyniki pacjentów" in s_wyniki.soup.get_text() or "wyniki pacjentow" in normalizuj_tekst(s_wyniki.soup.get_text()),
            "po zalogowaniu (admin / TajneHaslo321*) nie wyświetlono strony z wynikami",
        ),
        *(
            ("wyniki pacjentow" not in normalizuj_tekst(s.soup.get_text()), f"{kiedy} wyświetlono stronę z wynikami")
            for s, kiedy in (
                (s_zle_haslo, "przy błędnym haśle"),
                (s_zly_login, "przy błędnym loginie"),
                (s_po_zlym, "po błędnym logowaniu"),
            )
        ),
    ),
)
kryterium(
    "R.5.5",
    "wyniki.php: bez sesji przekierowanie do logowania; w nagłówku 'Witaj <użytkownik>' z nazwą z sesji",
    wszystkie(
        kod_php("wyniki.php", r"isset\s*\(\s*\$_SESSION|empty\s*\(\s*\$_SESSION|!\s*\$_SESSION"),
        ("zaloguj sie do systemu" in normalizuj_tekst(s_bez_sesji.soup.get_text()), "bez sesji wyniki.php nie przekierowuje do strony logowania"),
        html_tekst(b_header_w, None, re.compile(r"Witaj\W*admin", re.I)),
    ),
)
kryterium(
    "R.5.6",
    "wyniki.php wysyła do bazy zapytanie 4 (Pacjent, Zlecenie, LEFT JOIN Wynik)",
    wszystkie(
        php_ok(s_wyniki),
        *(kod_php("wyniki.php", rf"SELECT\b[^;]*\bFROM\b[^;]*\b{tabela}\b") for tabela in ("Pacjent", "Zlecenie", "Wynik")),
        kod_php("wyniki.php", r"SELECT\b[^;]*\b(LEFT|RIGHT)\s+(OUTER\s+)?JOIN\b"),
    ),
)
_zlecenia = sql_wiersze(_ZAPYTANIE_4)
kryterium(
    "R.5.7",
    "Dla każdego rekordu nowy wiersz tabeli z danymi z bazy w odpowiednich kolumnach (12 wierszy danych)",
    wszystkie(
        html_element(b_tabela, "tr", dokladnie=13),
        html_wiersze_tabeli(s_wyniki, [(*zlecenie[:5], None) for zlecenie in _zlecenia], kolejnosc=False),
    ),
)
kryterium(
    "R.5.8",
    "W ostatniej kolumnie odnośnik 'wynik' do pliku o nazwie z bazy, tylko gdy nazwa pliku niepusta",
    wszystkie(
        html_wartosci(b_tabela, "td a", [z[5] for z in _zlecenia if z[5]], atrybut="href", kolejnosc=False),
        html_wiersze_tabeli(s_wyniki, [(*z[:4], None, "wynik" if z[5] else "") for z in _zlecenia], kolejnosc=False),
    ),
)
_po_wylogowaniu = pobierz_php("wyloguj.php")
_wyniki_po = pobierz_php("wyniki.php")
kryterium(
    "R.5.9",
    "wyloguj.php usuwa zmienną sesji i przekierowuje do login.php",
    wszystkie(
        kod_php("wyloguj.php", r"unset\s*\(\s*\$_SESSION|session_destroy\s*\(|\$_SESSION\s*=\s*(\[\s*\]|array\s*\(\s*\))"),
        kod_php("wyloguj.php", r"header\s*\(\s*['\"]\s*location\s*:\s*login\.php", bez_wielkosci=True),
        ("zaloguj sie do systemu" in normalizuj_tekst(_po_wylogowaniu.soup.get_text()), "wyloguj.php nie przekierowuje do login.php"),
        ("zaloguj sie do systemu" in normalizuj_tekst(_wyniki_po.soup.get_text()), "po wylogowaniu wyniki.php nadal dostępne"),
    ),
)
kryterium("R.5.10", "Zastosowana zmienna oraz znaczące nazewnictwo", php_zmienna("wyniki.php"))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
