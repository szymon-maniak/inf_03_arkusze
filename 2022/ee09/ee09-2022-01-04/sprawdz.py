import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("ee09-2022-01-04", baza="psy", import_sql=False, uruchom_kwerendy=False, bez_komentarzy=True)


def _uruchom_kwerende(nr):
    stan = sprawdzarka._stan
    if stan.conn is None or stan.blad_bazy or nr not in stan.surowe_zapytania:
        return
    sql_blok = stan.surowe_zapytania[nr]
    instrukcje = sprawdzarka._podziel_sql(sql_blok)
    if not instrukcje:
        stan.wyniki_zapytan[nr] = {
            "sql": sql_blok, "ok": False, "blad": "puste zapytanie",
            "wiersze": [], "kolumny": [], "zmieniono": 0,
        }
        return
    ostatnie_wiersze = []
    ostatnie_kolumny = []
    suma_zmian = 0
    blad = None
    with stan.conn.cursor() as cur:
        for stmt in instrukcje:
            try:
                cur.execute(stmt)
                if cur.description is not None:
                    ostatnie_kolumny = [d[0] for d in cur.description]
                    ostatnie_wiersze = list(cur.fetchall())
                else:
                    if cur.rowcount and cur.rowcount > 0:
                        suma_zmian += cur.rowcount
            except Exception as e:
                blad = str(e)
                break
    stan.conn.commit()
    stan.wyniki_zapytan[nr] = {
        "sql": sql_blok,
        "ok": blad is None,
        "blad": blad,
        "wiersze": ostatnie_wiersze,
        "kolumny": ostatnie_kolumny,
        "zmieniono": suma_zmian,
    }


# Kolejność z arkusza: Q1 (CREATE TABLE) -> Q2 (INSERT Grzegorz) -> import uzytkownicy.sql -> Q3 -> Q4
_uruchom_kwerende(1)
_uruchom_kwerende(2)
_plik_imp = sprawdzarka._stan.folder_materialow / "uzytkownicy.sql"
if _plik_imp.is_file():
    try:
        wykonaj_sql(_plik_imp.read_text(encoding="utf-8"))
    except Exception:
        pass
_uruchom_kwerende(3)
_uruchom_kwerende(4)

# ---------------------------------------------------------------------------
# R.1 Operacje na bazie danych
# ---------------------------------------------------------------------------

recznie("R.1.1", "Import danych z uzytkownicy.sql do tabeli psy.uzytkownicy udokumentowany plikiem egzamin.png")

kryterium(
    "R.1.2",
    "Plik kwerendy.txt z co najmniej jednym zapytaniem SQL",
    kwerendy_istnieja(1),
)

kryterium(
    "R.1.3",
    "Zapytanie 1: utworzenie tabeli uzytkownicy (id INT UNSIGNED NOT NULL AI PK, login/haslo VARCHAR(50))",
    wszystkie(
        zapytanie(1),
        sql_tabela_istnieje("uzytkownicy"),
        sql_sprawdz(
            "SHOW COLUMNS FROM uzytkownicy",
            wierszy=3,
            warunek_wierszy=lambda w: (
                any(
                    r[0].lower() == "id"
                    and "int" in str(r[1]).lower()
                    and "unsigned" in str(r[1]).lower()
                    and str(r[2]).upper() == "NO"
                    and str(r[3]).upper() == "PRI"
                    and "auto_increment" in str(r[5]).lower()
                    for r in w
                )
                and any(r[0].lower() == "login" and "char(50)" in str(r[1]).lower() for r in w)
                and any(r[0].lower() == "haslo" and "char(50)" in str(r[1]).lower() for r in w)
            ),
        ),
    ),
)

kryterium(
    "R.1.4",
    "Zapytanie 2: dodanie użytkownika Grzegorz z hasłem 'g' (bez szyfrowania)",
    wszystkie(
        zapytanie(2),
        sql_sprawdz(
            "SELECT login, haslo FROM uzytkownicy WHERE login='Grzegorz'",
            wszystkie_wiersze=[("Grzegorz", "g")],
            dokladnie=True,
        ),
    ),
)

# Kopia bazy do porównania zapytań 3 i 4 ze wzorem: zapytania 1 i 2, import pliku i zmienione dane
_IMPORT = _plik_imp.read_text(encoding="utf-8").strip().rstrip(";") + "; "

kryterium(
    "R.1.5",
    "Zapytanie 3: wybór jedynie pola login z tabeli uzytkownicy (min. 11 rekordów)",
    wszystkie(
        zapytanie(3, min_wierszy=11, kolumn=1, nazwy_kolumn=["login"]),
        zapytanie_jak_wzor(
            3,
            "SELECT login FROM uzytkownicy",
            przed=_IMPORT + "INSERT INTO uzytkownicy (login, haslo) VALUES ('Zenon', 'z'), ('Alicja', 'a')",
            po=(1, 2),
        ),
    ),
)

kryterium(
    "R.1.6",
    "Zapytanie 4: id i login użytkowników z hasłem zaczynającym się od cyfry 4 (9 Heniek, 10 Ola)",
    wszystkie(
        zapytanie(
            4,
            wierszy=2,
            kolumn=2,
            nazwy_kolumn=["id", "login"],
            wszystkie_wiersze=[(9, "Heniek"), (10, "Ola")],
            kolejnosc=False,
        ),
        # inne hasła: samo „4”, cyfra 4 na początku oraz tylko w środku hasła
        zapytanie_jak_wzor(
            4,
            "SELECT id, login FROM uzytkownicy WHERE haslo LIKE '4%'",
            przed=_IMPORT + "UPDATE uzytkownicy SET haslo = '4' WHERE login = 'Ewa'; UPDATE uzytkownicy SET haslo = '4abc' WHERE login = 'Adam'; UPDATE uzytkownicy SET haslo = 'a4bc' WHERE login = 'Ola'",
            po=(1, 2),
        ),
    ),
)

# ---------------------------------------------------------------------------
# R.2 Zawartość witryny internetowej
# ---------------------------------------------------------------------------

s = pobierz_php("logowanie.php")
s_puste = wyslij_formularz("logowanie.php", ["", "abc", "abc"])
s_puste_haslo = wyslij_formularz("logowanie.php", ["PustyTest", "", "abc"])
s_puste_powtorz = wyslij_formularz("logowanie.php", ["PustyTest", "abc", ""])
s_istnieje = wyslij_formularz("logowanie.php", ["Ewa", "abc", "abc"])
s_rozne = wyslij_formularz("logowanie.php", ["RozneTest", "abc", "xyz"])
s_dodane = wyslij_formularz("logowanie.php", ["NowyTest", "tajne123", "tajne123"])
# drugi raz ten sam login: teraz występuje już w bazie danych
s_ponownie = wyslij_formularz("logowanie.php", ["NowyTest", "tajne123", "tajne123"])

b_baner = blok(s, zawiera_selektor="h1")
b_lewy = blok(s, zawiera_selektor="img[src='obraz.jpg']")
b_prawy1 = blok(s, zawiera_tekst="Zapisz się")
b_prawy2 = blok(s, zawiera_tekst="Zapraszamy wszystkich")
b_stopka = blok(s, selektor="footer")

b_prawy1_puste = blok(s_puste, zawiera_tekst="Zapisz się")
b_prawy1_puste_haslo = blok(s_puste_haslo, zawiera_tekst="Zapisz się")
b_prawy1_puste_powtorz = blok(s_puste_powtorz, zawiera_tekst="Zapisz się")
b_prawy1_ponownie = blok(s_ponownie, zawiera_tekst="Zapisz się")
b_prawy1_istnieje = blok(s_istnieje, zawiera_tekst="Zapisz się")
b_prawy1_rozne = blok(s_rozne, zawiera_tekst="Zapisz się")
b_prawy1_dodane = blok(s_dodane, zawiera_tekst="Zapisz się")

kryterium(
    "R.2.1",
    "Plik obraz.jpg odbity poziomo i przeskalowany: wysokość 500 px, szerokość 323 px (±5 px), JPEG",
    wszystkie(
        obraz("obraz.jpg", szerokosc=323, wysokosc=500, tolerancja_szer=5, format="JPEG"),
        obraz_z_oryginalu("obraz.jpg", przeksztalcenie="odbicie_poziome"),
    ),
)

kryterium("R.2.2", "Witrynę zapisano w pliku logowanie.php", plik_istnieje("logowanie.php"))

kryterium("R.2.3", "Standard kodowania polskich znaków w logowanie.php", html5(s, wymagaj_lang=False))

kryterium("R.2.4", "Tytuł strony: Forum o psach", html_tytul(s, "Forum o psach"))

kryterium(
    "R.2.5",
    "Podział strony na bloki: baner, lewy, dwa prawe i stopka",
    wszystkie(
        html_element(b_baner, "h1"),
        html_element(b_lewy, "img"),
        html_element(b_prawy1, "form"),
        html_element(b_prawy2, "ol"),
        html_tekst(b_stopka, None, "Stronę wykonał:"),
        (len({id(b.tag) for b in (b_baner, b_lewy, b_prawy1, b_prawy2, b_stopka)}) == 5, "treść nie jest podzielona na pięć osobnych bloków"),
    ),
)

kryterium(
    "R.2.6",
    "Nagłówki h1 'Forum wielbicieli psów' (baner) oraz h2 'Zapisz się' i 'Zapraszamy wszystkich' (prawe)",
    wszystkie(
        html_tekst(b_baner, "h1", "Forum wielbicieli psów"),
        html_tekst(b_prawy1, "h2", "Zapisz się"),
        html_tekst(b_prawy2, "h2", "Zapraszamy wszystkich"),
    ),
)

POLA = "form input:not([type='submit']):not([type='button']):not([type='reset'])"

kryterium(
    "R.2.7",
    "W pierwszym bloku prawym formularz z 3 polami edycyjnymi i przyciskiem",
    wszystkie(
        html_element(b_prawy1, "form"),
        html_element(b_prawy1, POLA, dokladnie=3),
        html_przycisk_submit(b_prawy1),
    ),
)

kryterium(
    "R.2.8",
    "W drugim bloku prawym lista numerowana <ol> z 4 elementami <li>",
    html_wartosci(b_prawy2, "ol > li", ["właścicieli psów", "weterynarzy", "tych, co chcą kupić psa", "tych, co lubią psy"]),
)

kryterium(
    "R.2.9",
    "W bloku lewym obraz obraz.jpg z alt='foksterier'",
    html_znacznik(b_lewy, "img", {"src": "obraz.jpg", "alt": "foksterier"}),
)

kryterium("R.2.10", "W stopce napis 'Stronę wykonał:' z numerem zdającego", html_podpis(b_stopka, None, "Stronę wykonał:"))

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 1 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'Przeczytaj regulamin forum' prowadzący do regulamin.html",
    wszystkie(
        plik_istnieje("regulamin.html"),
        html_link(s, tekst="Przeczytaj regulamin forum", href="regulamin.html"),
    ),
)

kryterium(
    "R.3.3",
    "Formularz wysyła dane metodą POST do tego samego pliku",
    html_formularz(b_prawy1, metoda="post", ten_sam_plik=True),
)

kryterium(
    "R.3.4",
    "Co najmniej jedno pole hasła jest typu password oraz przycisk wysyła formularz (submit)",
    wszystkie(
        html_element(b_prawy1, "form input[type='password']", min_ile=1),
        html_przycisk_submit(b_prawy1),
    ),
)

kryterium(
    "R.3.5",
    "Zewnętrzny arkusz styl4.css jako jedyne źródło stylów, poprawne selektory",
    html_arkusz_css(s, "styl4.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

kryterium(
    "R.4.1",
    "Domyślny krój czcionki dla całej strony: Garamond",
    css("styl4.css", ["*", "body", "html"], "font-family", "Garamond"),
)

kryterium(
    "R.4.2",
    "Tło SaddleBrown (baner, stopka) oraz Tan (lewy i oba prawe)",
    wszystkie(
        css_dla("styl4.css", b_baner, "background-color", "SaddleBrown"),
        css_dla("styl4.css", b_stopka, "background-color", "SaddleBrown"),
        css_dla("styl4.css", b_lewy, "background-color", "Tan"),
        css_dla("styl4.css", b_prawy1, "background-color", "Tan"),
        css_dla("styl4.css", b_prawy2, "background-color", "Tan"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki dla banera i stopki",
    wszystkie(
        css_dla("styl4.css", b_baner, "color", "white"),
        css_dla("styl4.css", b_stopka, "color", "white"),
    ),
)

kryterium(
    "R.4.4",
    "Wysokość bloków: 50px (baner), 500px (lewy), 250px (oba prawe)",
    wszystkie(
        css_dla("styl4.css", b_baner, "height", "50px"),
        css_dla("styl4.css", b_lewy, "height", "500px"),
        css_dla("styl4.css", b_prawy1, "height", "250px"),
        css_dla("styl4.css", b_prawy2, "height", "250px"),
    ),
)

kryterium(
    "R.4.5",
    "Szerokość: blok lewy 40%, oba prawe 60%",
    wszystkie(
        css_dla("styl4.css", b_lewy, "width", "40%", akceptuj_flex_grid=True),
        ktorykolwiek(
            wszystkie(
                css_dla("styl4.css", b_prawy1, "width", "60%", akceptuj_flex_grid=True),
                css_dla("styl4.css", b_prawy2, "width", "60%", akceptuj_flex_grid=True),
            ),
            css_dla("styl4.css", rodzic(b_prawy1), "width", "60%", akceptuj_flex_grid=True),
        ),
    ),
)

kryterium("R.4.6", "Wyrównanie tekstu do środka dla banera", css_dla("styl4.css", b_baner, "text-align", "center"))

kryterium(
    "R.4.7",
    "Padding formularza 10px 30px oraz margin 5px dla pól edycyjnych",
    wszystkie(
        ktorykolwiek(
            css_dla("styl4.css", b_prawy1, "padding", ["10px 30px", "10px 30px 10px 30px"], selektor_html="form"),
            wszystkie(
                css_dla("styl4.css", b_prawy1, "padding-top", "10px", selektor_html="form"),
                css_dla("styl4.css", b_prawy1, "padding-bottom", "10px", selektor_html="form"),
                css_dla("styl4.css", b_prawy1, "padding-left", "30px", selektor_html="form"),
                css_dla("styl4.css", b_prawy1, "padding-right", "30px", selektor_html="form"),
            ),
        ),
        css_dla("styl4.css", b_prawy1, "margin", "5px", selektor_html=POLA, wszystkie=True),
    ),
)

kryterium(
    "R.4.8",
    "Formularz: tło SaddleBrown, kolor biały, szerokość 300px",
    wszystkie(
        css_dla("styl4.css", b_prawy1, "background-color", "SaddleBrown", selektor_html="form"),
        css_dla("styl4.css", b_prawy1, "color", "white", selektor_html="form"),
        css_dla("styl4.css", b_prawy1, "width", "300px", selektor_html="form"),
    ),
)

kryterium(
    "R.4.9",
    "Pseudoelement p::before z treścią 'STATUS: '",
    css("styl4.css", ["p::before", "p:before"], "content", ['"STATUS: "', "'STATUS: '", '"STATUS:"', "'STATUS:'"]),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt
# ---------------------------------------------------------------------------

kryterium(
    "R.5.1",
    "Połączenie z bazą psy i brak błędów PHP",
    wszystkie(
        php_ok(s),
        php_ok(s_puste),
        php_ok(s_puste_haslo),
        php_ok(s_puste_powtorz),
        php_ok(s_istnieje),
        php_ok(s_rozne),
        php_ok(s_dodane),
        php_ok(s_ponownie),
        php_polaczenie("logowanie.php", "psy", wymagaj_localhost_root=True),
    ),
)

kryterium(
    "R.5.2",
    "Ostatnią operacją na bazie jest zamknięcie połączenia",
    wszystkie(
        php_zamkniecie("logowanie.php"),
        # po ostatnim zamknięciu połączenia nie ma już zapytań ani odczytu wyników
        kod_php("logowanie.php", r"(mysqli_close\s*\(|->\s*close\s*\(|=\s*null\s*;)(?!.*(mysqli_(query|fetch\w*)|->\s*(query|fetch\w*|execute))\s*\()"),
    ),
)

kryterium(
    "R.5.3",
    "Skrypt wysyła zmodyfikowane zapytanie 2 (INSERT) lub zapytanie 3 (SELECT login)",
    ktorykolwiek(
        kod_php("logowanie.php", r"INSERT\s+INTO\s+`?uzytkownicy`?"),
        kod_php("logowanie.php", r"SELECT\s+`?login`?\s+FROM\s+`?uzytkownicy`?"),
    ),
)

kryterium(
    "R.5.4",
    "Komunikat 'wypełnij wszystkie pola', gdy puste jest którekolwiek pole formularza",
    wszystkie(
        html_tekst(b_prawy1_puste, None, "wypełnij wszystkie pola"),
        html_tekst(b_prawy1_puste_haslo, None, "wypełnij wszystkie pola"),
        html_tekst(b_prawy1_puste_powtorz, None, "wypełnij wszystkie pola"),
        nie_(html_tekst(b_prawy1_dodane, None, "wypełnij wszystkie pola"), "komunikat 'wypełnij wszystkie pola' mimo wypełnienia wszystkich pól"),
    ),
)

kryterium(
    "R.5.5",
    "Komunikat 'login występuje w bazie danych, konto nie zostało dodane' dla istniejącego loginu",
    wszystkie(
        html_tekst(b_prawy1_istnieje, None, "login występuje w bazie danych, konto nie zostało dodane"),
        html_tekst(b_prawy1_ponownie, None, "login występuje w bazie danych, konto nie zostało dodane"),
        nie_(html_tekst(b_prawy1_dodane, None, "login występuje w bazie danych"), "komunikat o zajętym loginie także dla nowego loginu"),
        # konto rzeczywiście nie zostało dodane drugi raz
        sql_sprawdz("SELECT COUNT(*) FROM uzytkownicy WHERE login = 'Ewa'", wartosc=1),
    ),
)

kryterium(
    "R.5.6",
    "Komunikat 'hasła nie są takie same, konto nie zostało dodane' dla różnych haseł",
    wszystkie(
        html_tekst(b_prawy1_rozne, None, "hasła nie są takie same, konto nie zostało dodane"),
        nie_(html_tekst(b_prawy1_dodane, None, "hasła nie są takie same"), "komunikat o różnych hasłach także dla takich samych haseł"),
        sql_sprawdz("SELECT COUNT(*) FROM uzytkownicy WHERE login = 'RozneTest'", wartosc=0),
    ),
)

kryterium(
    "R.5.7",
    "Wstawienie nowego rekordu (NowyTest) do bazy danych przy poprawnych danych",
    sql_sprawdz(
        "SELECT login FROM uzytkownicy WHERE login='NowyTest'",
        wartosc="NowyTest",
    ),
)

_OCZEKIWANY_SHA1 = hashlib.sha1(b"tajne123").hexdigest()

kryterium(
    "R.5.8",
    "Hasło w bazie zaszyfrowane funkcją sha1()",
    wszystkie(
        kod_php("logowanie.php", r"\bsha1\s*\("),
        sql_sprawdz(
            "SELECT haslo FROM uzytkownicy WHERE login='NowyTest'",
            wartosc=_OCZEKIWANY_SHA1,
        ),
    ),
)

kryterium(
    "R.5.9",
    "Komunikat 'Konto zostało dodane' po pomyślnej rejestracji",
    wszystkie(
        html_tekst(b_prawy1_dodane, None, "Konto zostało dodane"),
        *(nie_(html_tekst(b, None, "Konto zostało dodane"), "komunikat 'Konto zostało dodane' mimo błędnych danych") for b in (b_prawy1_puste, b_prawy1_istnieje, b_prawy1_rozne)),
    ),
)

kryterium(
    "R.5.10",
    "Przynajmniej jeden komunikat wyświetlany jest w paragrafie (<p>)",
    ktorykolwiek(
        html_tekst(b_prawy1_puste, "p", "wypełnij wszystkie pola"),
        html_tekst(b_prawy1_istnieje, "p", "login występuje w bazie danych"),
        html_tekst(b_prawy1_rozne, "p", "hasła nie są takie same"),
        html_tekst(b_prawy1_dodane, "p", "Konto zostało dodane"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt poprawny", przegladarka_ok())

wynik()
