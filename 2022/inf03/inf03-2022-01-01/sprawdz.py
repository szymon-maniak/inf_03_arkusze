import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("inf03-2022-01-01", baza="baza", bez_komentarzy=True)

R, P = "restauracja.html", "rezerwacja.php"

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy baza udokumentowany w pliku zad1.jpg (cały ekran)")
kryterium("R.1.2", "W pliku kwerendy.txt zapisane co najmniej jedno zapytanie SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: wstawienie do rezerwacje rekordu (stolik 1, 2017-07-04, 4 osoby, telefon 111222333; id automatycznie)",
    wszystkie(
        zapytanie(1, sql_zawiera=r"INSERT\s+INTO\s+`?rezerwacje`?"),
        sql_sprawdz("SELECT nr_stolika, data_rez, liczba_osob, telefon FROM rezerwacje WHERE telefon = '111222333'", wierszy=1, zawiera_wiersz=(1, "2017-07-04", 4, "111222333")),
        # następny wolny klucz główny to 77: nie może być wpisany na stałe w zapytaniu
        zapytanie_jak_wzor(
            1,
            "INSERT INTO rezerwacje (nr_stolika, data_rez, liczba_osob, telefon) VALUES (1, '2017-07-04', 4, '111222333')",
            przed="ALTER TABLE rezerwacje AUTO_INCREMENT = 77",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: nazwa i cena dań mięsnych (5 rekordów: Kaczka i owoc 30, Kurczak pieczony 40, wieprzowy przysmak 35, Mintaj w panierce 30, Alle kotlet 30)",
    wszystkie(
        zapytanie(
            2,
            wierszy=5,
            kolumn=2,
            wszystkie_wiersze=[("Kaczka i owoc", 30), ("Kurczak pieczony", 40), ("wieprzowy przysmak", 35), ("Mintaj w panierce", 30), ("Alle kotlet", 30)],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(2, "SELECT nazwa, cena FROM dania WHERE typ = 2", przed="UPDATE dania SET typ = 1 WHERE id = 6; INSERT INTO dania VALUES (17, 2, 'Schab', 33)"),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: nazwy przekąsek o cenie < 15 zł (Orzechy i chipsy, Bukiet warzyw)",
    wszystkie(
        zapytanie(3, wierszy=2, kolumn=1, wszystkie_wiersze=[("Orzechy i chipsy",), ("Bukiet warzyw",)], kolejnosc=False),
        zapytanie_jak_wzor(3, "SELECT nazwa FROM dania WHERE typ = 3 AND cena < 15", przed="UPDATE dania SET cena = 14 WHERE id = 9; UPDATE dania SET typ = 1 WHERE id = 13"),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: zmiana stanowiska kelner (3) na barman (4) - brak pracowników ze stanowiskiem 3",
    wszystkie(
        zapytanie(4, sql_zawiera=r"UPDATE\s+`?pracownicy`?"),
        sql_sprawdz("SELECT id, stanowisko FROM pracownicy ORDER BY id", wszystkie_wiersze=[(1, 1), (2, 2), (3, 2), (4, 4), (5, 4), (6, 4)]),
        zapytanie_jak_wzor(4, "UPDATE pracownicy SET stanowisko = 4 WHERE stanowisko = 3", przed="INSERT INTO pracownicy VALUES (9, 'Jan', 'Kos', 3); UPDATE pracownicy SET stanowisko = 1 WHERE id = 5"),
    ),
)

# Strony i bloki
b_baner = blok(R, selektor="header")
b_lewy = blok(R, selektor="body > section", indeks=0)
b_prawy = blok(R, selektor="body > section", indeks=1)
b_dolny = blok(R, selektor="body > section", indeks=2)
b_stopka = blok(R, selektor="footer")
_form = blok(R, selektor="form")
_pola = [e.get("name") for e in _form.tag.select("input:not([type=checkbox]):not([type=submit]):not([type=reset]):not([type=button])")] if _form.tag is not None else []
_zgoda = [e.get("name") for e in _form.tag.select("input[type=checkbox]")] if _form.tag is not None else []
_dane = dict(zip(_pola, ["2030-01-02", "3", "999888777"])) if len(_pola) == 3 and all(_pola) else {}
_dane.update({n: "on" for n in _zgoda if n})  # zgoda na przetwarzanie danych zaznaczona
s_post = wyslij_formularz(R, wartosci=_dane)

PRZYCISKI = "form button, form input[type=reset], form input[type=submit]"


def _napisy_przyciskow():
    """Czy w formularzu są dwa przyciski z napisami WYCZYŚĆ i REZERWUJ?"""
    przyciski = b_dolny.tag.select("form button, form input[type=reset], form input[type=submit], form input[type=button]") if b_dolny.tag is not None else []
    napisy = [p.get_text(" ", strip=True) if p.name == "button" else p.get("value") or "" for p in przyciski]
    return sorted(map(normalizuj_tekst, napisy)) == ["rezerwuj", "wyczysc"], f"przyciski w formularzu: {napisy}"


def _czyszczenie():
    """Czy przycisk typu reset ma napis WYCZYŚĆ?"""
    przyciski = b_dolny.tag.select("form button[type=reset], form input[type=reset]") if b_dolny.tag is not None else []
    napisy = [p.get_text(" ", strip=True) if p.name == "button" else p.get("value") or "" for p in przyciski]
    return "wyczysc" in map(normalizuj_tekst, napisy), f"przyciski typu reset: {napisy}"


def _kolejnosc_pol():
    """Czy pola formularza są w kolejności: data (tekstowe), liczba osób (numeryczne), telefon (tekstowe), zgoda (pole wyboru)?"""
    pola = b_dolny.tag.select("form input:not([type=submit]):not([type=reset]):not([type=button])") if b_dolny.tag is not None else []
    typy = [(pole.get("type") or "text").lower() for pole in pola]
    return typy == ["text", "number", "text", "checkbox"], f"typy kolejnych pól formularza: {', '.join(typy)}"


def _dane_z_post():
    """Czy skrypt odczytuje z $_POST trzy pola edycyjne formularza?"""
    if len(_pola) != 3 or not all(_pola):
        return False, "pola formularza nie mają atrybutu name"
    return wszystkie(*(kod_php(P, rf"\$_POST\s*\[\s*['\"]?{re.escape(nazwa)}['\"]?\s*\]|INPUT_POST\s*,\s*['\"]{re.escape(nazwa)}['\"]", bez_wielkosci=False) for nazwa in _pola))

# R.2 Zawartość witryny internetowej
kryterium("R.2.1", "Witryna w pliku restauracja.html; prawidłowe kodowanie polskich znaków lub prolog HTML5", wszystkie(plik_istnieje(R), html5(R, wymagaj_lang=False, wymagaj_head_body=False)))
kryterium("R.2.2", "Tytuł strony 'Restauracja Wszystkie Smaki'", html_tytul(R, "Restauracja Wszystkie Smaki"))
kryterium("R.2.3", "Układ: baner, panele lewy i prawy, dolny, stopka (znaczniki sekcji)", wszystkie(*((b.tag is not None, "brak jednego z bloków (baner, lewy, prawy, dolny, stopka)") for b in (b_baner, b_lewy, b_prawy, b_dolny, b_stopka))))
kryterium(
    "R.2.4",
    "h1 'Witamy w restauracji \"Wszystkie Smaki\"' w banerze; h4 'U nas dobrze zjesz!' w panelu prawym; h2 'Zarezerwuj stolik on-line' w panelu dolnym",
    wszystkie(html_tekst(b_baner, "h1", "Witamy w restauracji Wszystkie Smaki"), html_tekst(b_prawy, "h4", "U nas dobrze zjesz!"), html_tekst(b_dolny, "h2", "Zarezerwuj stolik on-line")),
)
kryterium("R.2.5", "W panelu lewym obraz menu.jpg", html_element(b_lewy, "img[src='menu.jpg']"))
kryterium("R.2.6", "Obraz ma alt='Nasze danie'", html_atrybut(b_lewy, "img[src='menu.jpg']", "alt", "Nasze danie"))
kryterium("R.2.7", "W panelu prawym lista numerowana z trzema elementami: Obiady od 40 zł; Przekąski od 10 zł; Kolacje od 20 zł", wszystkie(html_element(b_prawy, "ol li", dokladnie=3), html_wartosci(b_prawy, "ol li", ["Obiady od 40 zł", "Przekąski od 10 zł", "Kolacje od 20 zł"], dokladnie=False)))
kryterium("R.2.8", "W panelu dolnym formularz z dwoma przyciskami: WYCZYŚĆ i REZERWUJ", wszystkie(html_element(b_dolny, "form"), _napisy_przyciskow()))
kryterium(
    "R.2.9",
    "Cztery pola z podpisami: 'Data (format rrrr-mm-dd):' i pole edycyjne, 'Ile osób?' i pole numeryczne, 'Twój numer telefonu:' i pole edycyjne, pole wyboru 'Zgadzam się na przetwarzanie moich danych osobowych'",
    wszystkie(
        html_tekst(b_dolny, "form", ["Data (format rrrr-mm-dd):", "Ile osób?", "Twój numer telefonu:", "Zgadzam się na przetwarzanie moich danych osobowych"]),
        html_element(b_dolny, "form input[type=text], form input:not([type])", dokladnie=2),
        html_element(b_dolny, "form input[type=number]", dokladnie=1),
        html_element(b_dolny, "form input[type=checkbox]", dokladnie=1),
        _kolejnosc_pol(),
    ),
)
kryterium("R.2.10", "W stopce 'Stronę internetową opracował: ' i numer zdającego pochylony (em/i)", html_podpis(b_stopka, None, "Stronę internetową opracował:", "em, i, [style*='italic']"))

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium("R.3.2", "Przycisk WYCZYŚĆ czyści dane w formularzu (type=reset)", _czyszczenie())
kryterium("R.3.3", "Przycisk REZERWUJ wysyła dane do rezerwacja.php metodą POST", wszystkie(html_formularz(b_dolny, metoda="post"), (b_dolny.tag is not None and b_dolny.tag.select_one("form") is not None and (b_dolny.tag.select_one("form").get("action") or "").lstrip("./") == "rezerwacja.php", "action formularza nie wskazuje na rezerwacja.php"), html_przycisk_submit(b_dolny, tekst="REZERWUJ")))
kryterium("R.3.4", "Działające połączenie z styl_1.css, formatowanie jedynie z tego arkusza (poza pochyleniem numeru)", html_arkusz_css(R, "styl_1.css", tylko_zewnetrzny=False, sprawdz_selektory=True))

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "Cała strona: font-family Verdana", ktorykolwiek(*(css("styl_1.css", s, "font-family", "Verdana") for s in ("*", "body", "html"))))
kryterium(
    "R.4.2",
    "Tło: cała strona #F6E5DC; baner i stopka #2F180C; panel dolny #D0B6A8",
    wszystkie(
        ktorykolwiek(*(css("styl_1.css", s, "background-color", "#F6E5DC") for s in ("*", "body", "html"))),
        css_dla("styl_1.css", b_baner, "background-color", "#2F180C"),
        css_dla("styl_1.css", b_stopka, "background-color", "#2F180C"),
        css_dla("styl_1.css", b_dolny, "background-color", "#D0B6A8"),
    ),
)
kryterium("R.4.3", "text-align center: baner i panel dolny", wszystkie(css_dla("styl_1.css", b_baner, "text-align", "center"), css_dla("styl_1.css", b_dolny, "text-align", "center")))
kryterium("R.4.4", "Kolor czcionki khaki: baner i stopka", wszystkie(css_dla("styl_1.css", b_baner, "color", "khaki"), css_dla("styl_1.css", b_stopka, "color", "khaki")))
kryterium("R.4.5", "Wysokość: baner i stopka 60px, obraz 350px", wszystkie(css_dla("styl_1.css", b_baner, "height", "60px"), css_dla("styl_1.css", b_stopka, "height", "60px"), css("styl_1.css", "img", "height", "350px")))
kryterium("R.4.6", "Panel lewy: szerokość 60%", css_dla("styl_1.css", b_lewy, "width", "60%", akceptuj_flex_grid=True))
kryterium("R.4.7", "Padding: panel prawy 70px, panel dolny 30px", wszystkie(css_dla("styl_1.css", b_prawy, "padding", "70px"), css_dla("styl_1.css", b_dolny, "padding", "30px")))
kryterium("R.4.8", "Panel prawy: font-size 150%", css_dla("styl_1.css", b_prawy, "font-size", "150%"))
kryterium("R.4.9", "Oba przyciski: margin 10px, padding 5px", wszystkie(css_dla("styl_1.css", b_dolny, "margin", "10px", selektor_html=PRZYCISKI, wszystkie=True), css_dla("styl_1.css", b_dolny, "padding", "5px", selektor_html=PRZYCISKI, wszystkie=True)))
kryterium("R.4.10", "Oba przyciski: tło #2F180C, kolor czcionki khaki", wszystkie(css_dla("styl_1.css", b_dolny, "background-color", "#2F180C", selektor_html=PRZYCISKI, wszystkie=True), css_dla("styl_1.css", b_dolny, "color", "khaki", selektor_html=PRZYCISKI, wszystkie=True)))

# R.5 Skrypt PHP
kryterium("R.5.1", "Skrypt PHP w rezerwacja.php zawiera poprawną instrukcję języka", wszystkie(plik_istnieje(P), php_ok(s_post), kod_php(P, r"mysqli_query|->query\(|->prepare\(")))
kryterium("R.5.2", "Połączenie z serwerem bazy danych i wybór bazy baza", php_polaczenie(P, "baza", wymagaj_localhost_root=True))
kryterium(
    "R.5.3",
    "Ostatnią operacją na bazie jest zamknięcie połączenia",
    wszystkie(
        php_zamkniecie(P),
        # po ostatnim zamknięciu połączenia nie ma już zapytań
        kod_php(P, r"(mysqli_close\s*\(|->\s*close\s*\(|=\s*null\s*;)(?!.*(mysqli_(query|fetch\w*)|->\s*(query|fetch\w*|execute))\s*\()"),
    ),
)
kryterium("R.5.4", "Skrypt wyświetla tekst 'Dodano rezerwację do bazy'", html_tekst(s_post, None, "Dodano rezerwację do bazy"))
kryterium("R.5.5", "Skrypt pobiera dane z tablicy $_POST", _dane_z_post())
kryterium(
    "R.5.6",
    "Skrypt wstawia do tabeli rezerwacje rekord z danymi z formularza (bez numeru stolika)",
    sql_sprawdz("SELECT nr_stolika, data_rez, liczba_osob, telefon FROM rezerwacje WHERE telefon = '999888777'", wszystkie_wiersze=[(SQL_NULL, "2030-01-02", 3, "999888777")]),
)

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
