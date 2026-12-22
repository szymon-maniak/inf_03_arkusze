# ✅ Sprawdzarka – opis dla piszących `sprawdz.py`

Każdy egzamin ma własny `sprawdz.py` z listą kryteriów z zasad oceniania. Kryteria korzystają ze wspólnego modułu `sprawdzarka.py`.
Jak uruchomić sprawdzarkę – zobacz [README](README.md) (sekcja „Sprawdzarka”).

Podstawowy schemat pliku `sprawdz.py`:

```python
from sprawdzarka import *

start("inf03-2025-06-01")
kryterium("R.2.3", "Tytuł strony: Wędkujemy", html_tytul("index.php", "Wędkujemy"))
recznie("R.1.1", "Zrzut ekranu z importu bazy")   # kryterium do sprawdzenia ręcznie
wynik()
```

## Funkcje do dokładniejszego sprawdzania

Opis parametrów jest przy każdej funkcji w `sprawdzarka.py`. Nowe parametry są domyślnie wyłączone.

| Co sprawdzić | Funkcja |
|---|---|
| Styl ma **każdy** pasujący element, a nie jeden z kilku | `css_dla(..., wszystkie=True)`, tak samo `html_atrybut`, `html_tekst`, `html_zdarzenie` |
| „Jedynie górny” margines, „tylko prawe i dolne” obramowanie | `css_jedynie("styl.css", b, "padding", {"top": "20px"})` |
| Styl „jedynie w menu”, a nie dla wszystkich `<a>` | `css_tylko_dla("styl.css", b_menu, "color", "navy", "a")` |
| Ramka bez koloru albo czarna; styl z `@media` | `css_dla(..., scisle=True)`; `css_dla(..., media="max-width")` |
| Kolejne opcje listy, nagłówki tabeli, `src` obrazów | `html_wartosci(b, "select option", ["Opel", "Fiat"])`, `html_wartosci(b, "img", [...], atrybut="src")` |
| Jeden znacznik z kilkoma atrybutami i treścią naraz | `html_znacznik(b, "img", {"src": "1.jpg", "alt": "Kot"})` |
| Dane we właściwych kolumnach tabeli | `html_wiersze_tabeli(b, [("Lublin", "lubelskie")])` |
| Numer zdającego po „Autor:” (także w `<i>` / `<b>`) | `html_podpis(b_stopka, "p", "Autor:", "i")` |
| Odnośnik z `http://` / `https://` | `html_link_zewnetrzny(b, "https://pixabay.com")` |
| Wynik pod przyciskiem | `html_tekst_po(s, "button", "40 zł")` |
| Zapytanie działa jak wzorcowe, także na zmienionych danych | `zapytanie_jak_wzor(2, "SELECT ... WHERE typy_id = 1", przed="INSERT INTO ...")` |
| Dokładne wartości w bazie, `NULL`, hasło użytkownika | `sql_sprawdz(..., wszystkie_wiersze=[("Ewa", SQL_NULL)], dokladnie=True)`, `sql_haslo("anna", "anna123")` |
| Zakomentowany kod się nie liczy | `start(..., bez_komentarzy=True)` |
| Obraz wykadrowany (nie ściśnięty), odbity w dobrą stronę | `obraz_z_oryginalu("1.jpg", przeksztalcenie="odbicie_pionowe")` |
| Skrypt JS naprawdę liczy poprawnie | `uruchom_js(...)` – przykład niżej |

`uruchom_js` otwiera stronę w przeglądarce bez okna, wykonuje podane kroki i zwraca stronę po działaniu skryptu:

```python
s = uruchom_js("index.html", [("wpisz", "#litry", 10), ("klik", "button")])
kryterium("R.5.3", "10 litrów benzyny kosztuje 40 zł", html_tekst(s, "#wynik", "40"))
```

Wynik sprawdzają też `js_styl` (kolor, rozmiar, widoczność), `js_komunikat` (`alert`, konsola) i `js_bez_bledow`.
