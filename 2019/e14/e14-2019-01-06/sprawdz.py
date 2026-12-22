"""Sprawdzarka e14-2019-01-06."""

import sys
import time
from pathlib import Path

from PIL import Image as _Image, ImageStat as _ImageStat

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("e14-2019-01-06", bez_komentarzy=True)

S = "biuro.php"
CSS = "styl6.css"
_EGZ = Path(__file__).resolve().parent
_ROZ = _EGZ / (sys.argv[1] if len(sys.argv) > 1 else "rozwiazanie")
_MAT = _EGZ / "materialy"

# ---------------------------------------------------------------------------
# R.1 Grafika
# ---------------------------------------------------------------------------


def _jasnosc(sciezka):
    im = _Image.open(sciezka).convert("L")
    return _ImageStat.Stat(im).mean[0]


def _grecja_ciemniejsza():
    ok, pow_ = plik_istnieje("grecja.jpg")
    if not ok:
        return False, pow_
    nowa = _jasnosc(_ROZ / "grecja.jpg")
    orig = _jasnosc(_MAT / "grecja.jpg")
    if nowa > orig * 0.92:
        return False, f"grecja.jpg nie jest wyraźnie ciemniejsza od oryginału (jasność {nowa:.0f} vs {orig:.0f})"
    if nowa < 25:
        return False, f"grecja.jpg jest zbyt ciemna – elementy krajobrazu niewidoczne (jasność {nowa:.0f})"
    return True, ""


def _polska_przycieta():
    ok, pow_ = plik_istnieje("polska.jpg")
    if not ok:
        return False, pow_
    orig = _Image.open(_MAT / "polska.jpg")
    nowa = _Image.open(_ROZ / "polska.jpg")
    if nowa.width != orig.width:
        return False, f"polska.jpg: szerokość {nowa.width}px, oryginał {orig.width}px (przycięto tylko dół)"
    if nowa.height >= orig.height:
        return False, f"polska.jpg nie została przycięta (wysokość {nowa.height}px, oryginał {orig.height}px)"
    if nowa.height < orig.height * 0.5:
        return False, f"polska.jpg przycięta zbyt mocno (wysokość {nowa.height}px, oryginał {orig.height}px)"
    dol = nowa.convert("L").crop((0, nowa.height - 2, nowa.width, nowa.height))
    if _ImageStat.Stat(dol).mean[0] < 60:
        return False, "na dole polska.jpg nadal widoczna czarna linia"
    return True, ""


kryterium("R.1.1", "Zmniejszono jasność obrazu grecja.jpg (wyraźnie ciemniejszy od oryginału, krajobraz widoczny)", _grecja_ciemniejsza())
kryterium("R.1.2", "Obraz hiszpania.jpg przeskalowany do 500 x 310 px (±2px)", obraz("hiszpania.jpg", szerokosc=500, wysokosc=310, tolerancja=2))
kryterium("R.1.3", "Obraz polska.jpg przycięty od dołu do czarnej linii (linia niewidoczna)", _polska_przycieta())
kryterium("R.1.4", "Obraz wlochy.jpg zapisany w odcieniach szarości", obraz("wlochy.jpg", skala_szarosci=True))

# ---------------------------------------------------------------------------
# R.2 Wygląd witryny internetowej
# ---------------------------------------------------------------------------

strona = pobierz_php(S)

b_baner = blok(strona, zawiera_selektor="h1")
b_ciast = blok(strona, zawiera_tekst="Witaj")
b_lewy = blok(strona, zawiera_selektor="table")
b_prawy = blok(strona, zawiera_selektor="ul")
b_stopka = blok(strona, zawiera_tekst="Stronę przygotował")


def _rozne_bloki(*bloki):
    tagi = [b.tag for b in bloki]
    if any(t is None for t in tagi):
        return False, "nie znaleziono wszystkich 5 bloków strony"
    if len({id(t) for t in tagi}) != len(tagi):
        return False, "niektóre bloki strony się pokrywają"
    return True, ""


kryterium(
    "R.2.1",
    "Witryna w pliku biuro.php z kodowaniem polskich znaków",
    wszystkie(plik_istnieje(S), html5(strona, wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=False)),
)

kryterium("R.2.2", "Tytuł strony: 'Podróże dalekie i bliskie'", html_tytul(strona, "Podróże dalekie i bliskie"))

_ok_b, _pow_b = _rozne_bloki(b_baner, b_ciast, b_lewy, b_prawy, b_stopka)
_opis_23 = "Podział na bloki: baner, blok ciasteczek, lewy i prawy, stopka (znaczniki sekcji)"
if _ok_b:
    recznie("R.2.3", _opis_23)
else:
    kryterium("R.2.3", _opis_23, (False, _pow_b))

kryterium(
    "R.2.4",
    "Baner: h1 'Biuro podróży: WESOŁA WYPRAWA'; blok prawy: h3 ('Proponujemy wycieczki' / 'Pobierz dokumenty') i przynajmniej jeden paragraf",
    wszystkie(
        html_tekst(b_baner, "h1", "Biuro podróży: WESOŁA WYPRAWA"),
        ktorykolwiek(html_tekst(b_prawy, "h3", "Proponujemy wycieczki"), html_tekst(b_prawy, "h3", "Pobierz dokumenty")),
        html_element(b_prawy, "p", min_ile=1),
    ),
)


def _tabela_2x2():
    if b_lewy.tag is None:
        return False, "nie znaleziono lewego bloku"
    t = b_lewy.tag.find("table")
    if t is None:
        return False, "brak tabeli w lewym bloku"
    wiersze = t.find_all("tr")
    if len(wiersze) != 2 or any(len(w.find_all("td")) != 2 for w in wiersze):
        return False, "tabela nie ma wymiaru 2 x 2 (td)"
    return True, ""


kryterium("R.2.5", "Blok lewy: tabela 2 x 2 (table, tr, td)", _tabela_2x2())


def _rozmieszczenie():
    if b_lewy.tag is None:
        return False, "nie znaleziono lewego bloku"
    wiersze = b_lewy.tag.select("table tr")
    oczek = [["polska.jpg", "wlochy.jpg"], ["grecja.jpg", "hiszpania.jpg"]]
    for w, o in zip(wiersze, oczek):
        akt = []
        for td in w.find_all("td"):
            im = td.find("img")
            akt.append(str(im.get("src", "")).split("/")[-1] if im else None)
        if akt != o:
            return False, f"obrazy w tabeli: {akt}, oczekiwano {o}"
    return True, ""


kryterium("R.2.6", "W komórkach tabeli obrazy: polska, wlochy / grecja, hiszpania (zgodnie z obrazem 2)", _rozmieszczenie())

kryterium(
    "R.2.7",
    "Przynajmniej jeden obraz z tekstem alternatywnym: 'zwiedzanie Krakowa' / 'Wenecja i nie tylko' / 'gorące Greckie wyspy' / 'Słoneczna Barcelona'",
    ktorykolwiek(
        html_atrybut(b_lewy, "img[src='polska.jpg']", "alt", "zwiedzanie Krakowa"),
        html_atrybut(b_lewy, "img[src='wlochy.jpg']", "alt", "Wenecja i nie tylko"),
        html_atrybut(b_lewy, "img[src='grecja.jpg']", "alt", "gorące Greckie wyspy"),
        html_atrybut(b_lewy, "img[src='hiszpania.jpg']", "alt", "Słoneczna Barcelona"),
    ),
)


def _listy():
    if b_prawy.tag is None:
        return False, "nie znaleziono prawego bloku"
    ul = b_prawy.tag.find("ul")
    if ul is None:
        return False, "brak listy punktowanej ul"
    elem = ul.find_all("li", recursive=False)
    if len(elem) != 2:
        return False, f"lista punktowana ma {len(elem)} elementów, oczekiwano 2"
    liczby = []
    for li in elem:
        ol = li.find("ol")
        if ol is None:
            return False, "w elemencie listy punktowanej brak zagnieżdżonej listy numerowanej ol"
        liczby.append(len(ol.find_all("li", recursive=False)))
    if liczby != [2, 3]:
        return False, f"zagnieżdżone listy numerowane mają {liczby} elementów, oczekiwano [2, 3]"
    return True, ""


kryterium(
    "R.2.8",
    "Blok prawy: lista punktowana z dwiema zagnieżdżonymi listami numerowanymi zgodnie z obrazem 3",
    wszystkie(
        _listy(),
        html_wartosci(
            b_prawy,
            "ul li",
            ["autokarowe", "po Polsce z przewodnikiem", "do Niemiec i Czech", "samolotem", "wczasy w Grecji", "zwiedzanie Barcelony", "zwiedzanie Wenecji"],
            dokladnie=False,
        ),
    ),
)

kryterium("R.2.9", "Stopka: 'Stronę przygotował:' + numer PESEL", html_podpis(b_stopka, None, "Stronę przygotował:"))

# ---------------------------------------------------------------------------
# R.3 Działanie witryny internetowej
# ---------------------------------------------------------------------------

recznie("R.3.1", "Układ bloków po uruchomieniu w przeglądarce w pełni zgodny z obrazem 2 w arkuszu")

kryterium(
    "R.3.2",
    "Odnośnik 'Regulamin korzystania z usług biura podróży' do regulamin.txt",
    wszystkie(
        html_link(strona, href="regulamin.txt", tekst="Regulamin korzystania z usług biura podróży", wzgledna=True),
        plik_istnieje("regulamin.txt"),
    ),
)

kryterium(
    "R.3.3",
    "Odnośnik 'Tu znajdziesz zdjęcia z naszych wycieczek' do http://galeria.pl",
    html_link_zewnetrzny(strona, "galeria.pl", "Tu znajdziesz zdjęcia z naszych wycieczek"),
)

kryterium("R.3.4", "Odnośnik do galeria.pl otwierany w osobnym oknie (target=_blank)", html_atrybut(strona, "a[href*='galeria.pl']", "target", "_blank"))

kryterium(
    "R.3.5",
    "Połączenie z arkuszem styl6.css, formatowanie jedynie z CSS",
    html_arkusz_css(strona, CSS, tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# ---------------------------------------------------------------------------
# R.4 Styl CSS witryny internetowej
# ---------------------------------------------------------------------------

_SZARE = ("gray", "grey", "darkgray", "darkgrey", "lightgray", "lightgrey", "dimgray", "dimgrey", "silver", "gainsboro", "slategray", "lightslategray")

kryterium("R.4.1", "Domyślny (*) krój czcionki Tahoma", css(CSS, "*", "font-family", "Tahoma"))

kryterium(
    "R.4.2",
    "Tło: baner i stopka rgb(72, 209, 204), ciasteczka rgb(139, 69, 19), lewy i prawy rgb(175, 238, 238)",
    wszystkie(
        css_dla(CSS, b_baner, "background-color", "rgb(72, 209, 204)"),
        css_dla(CSS, b_stopka, "background-color", "rgb(72, 209, 204)"),
        css_dla(CSS, b_ciast, "background-color", "rgb(139, 69, 19)"),
        css_dla(CSS, b_lewy, "background-color", "rgb(175, 238, 238)"),
        css_dla(CSS, b_prawy, "background-color", "rgb(175, 238, 238)"),
    ),
)

kryterium(
    "R.4.3",
    "Biały kolor czcionki: baner, ciasteczka, stopka",
    wszystkie(*[css_dla(CSS, b, "color", "white") for b in (b_baner, b_ciast, b_stopka)]),
)

kryterium("R.4.4", "Wysokość bloku lewego i prawego 600px", wszystkie(css_dla(CSS, b_lewy, "height", "600px"), css_dla(CSS, b_prawy, "height", "600px")))

kryterium(
    "R.4.5",
    "Szerokość: blok lewy 70%, prawy 30%",
    wszystkie(css_dla(CSS, b_lewy, "width", "70%", akceptuj_flex_grid=True), css_dla(CSS, b_prawy, "width", "30%", akceptuj_flex_grid=True)),
)

kryterium(
    "R.4.6",
    "Wyrównanie tekstu do środka: baner i stopka",
    wszystkie(css_dla(CSS, b_baner, "text-align", "center"), css_dla(CSS, b_stopka, "text-align", "center")),
)

kryterium("R.4.7", "Rozmiar czcionki 150% dla selektora akapitu", css(CSS, "p", "font-size", "150%"))

kryterium(
    "R.4.8",
    "Selektor obrazu: obramowanie 1px linią ciągłą koloru szarego, padding 5px",
    wszystkie(
        ktorykolwiek(
            css(CSS, "img", "border", [f"1px solid {k}" for k in _SZARE]),
            wszystkie(css(CSS, "img", "border-width", "1px"), css(CSS, "img", "border-style", "solid"), css(CSS, "img", "border-color", _SZARE)),
        ),
        css(CSS, "img", "padding", "5px"),
    ),
)

kryterium("R.4.9", "Selektor obrazu: wysokość 250px", css(CSS, "img", "height", "250px"))

kryterium(
    "R.4.10",
    "Po najechaniu na obraz: wysokość 300px, czarne obramowanie (:hover lub skrypt)",
    ktorykolwiek(
        wszystkie(
            css(CSS, "img:hover", "height", "300px"),
            ktorykolwiek(css(CSS, "img:hover", "border-color", "black"), css(CSS, "img:hover", "border", "1px solid black")),
        ),
        wszystkie(html_zdarzenie(strona, "img", "onmouseover"), js_zawiera(S, r"300", regex=True), js_zawiera(S, r"black", regex=True, bez_wielkosci=True)),
    ),
)

# ---------------------------------------------------------------------------
# R.5 Skrypt (PHP, ciasteczka)
# ---------------------------------------------------------------------------

wlacz_sesje()
_czas = time.time()
pierwsze = pobierz_php(S)
# ciasteczko odebrane od serwera przy pierwszym wyświetleniu strony
_ciastko = next((c for c in sprawdzarka._stan.cookies if c.name == "ciastko"), None)
kolejne = pobierz_php(S)


def _ciasteczko():
    """Czy ustawione ciasteczko ma nazwę 'ciastko', zawartość '1' i wygasa po jednej godzinie?"""
    if _ciastko is None:
        return False, "przy pierwszym wyświetleniu strona nie tworzy ciasteczka 'ciastko'"
    if _ciastko.value != "1":
        return False, f"zawartość ciasteczka to {_ciastko.value!r}, oczekiwano '1'"
    if _ciastko.expires is None:
        return False, "ciasteczko nie ma daty wygaśnięcia (znika po zamknięciu przeglądarki)"
    if abs(_ciastko.expires - _czas - 3600) > 30:
        return False, f"ciasteczko wygasa po {round(_ciastko.expires - _czas)} s, oczekiwano 3600 s"
    return True, ""


kryterium("R.5.1", "Skrypt napisano w języku PHP (działa bez błędów PHP)", wszystkie(plik_istnieje(S), php_ok(pierwsze), php_ok(kolejne), kod_php(S, r";")))

kryterium(
    "R.5.2",
    "Funkcja ustawiająca ciasteczko 'ciastko' o zawartości '1' i wygaśnięciu po godzinie (np. setcookie('ciastko', '1', time()+3600))",
    wszystkie(kod_php(S, r"\bset(raw)?cookie\s*\("), _ciasteczko()),
)

kryterium(
    "R.5.3",
    "Pierwsze wyświetlenie: komunikat 'Witaj! Nasza strona używa ciasteczek' i utworzenie ciasteczka",
    wszystkie(
        html_tekst(pierwsze, None, "Witaj! Nasza strona używa ciasteczek"),
        (_ciastko is not None, "strona nie tworzy ciasteczka 'ciastko'"),
    ),
)

kryterium(
    "R.5.4",
    "Kolejne wyświetlenie: komunikat 'Witaj ponownie na naszej stronie' (ciasteczko trwałe, z datą wygaśnięcia)",
    wszystkie(
        html_tekst(kolejne, None, "Witaj ponownie na naszej stronie"),
        nie_(html_tekst(kolejne, None, "Nasza strona używa ciasteczek"), "przy kolejnym wyświetleniu nadal wyświetlany jest komunikat pierwszej wizyty"),
        (
            _ciastko is not None and _ciastko.expires is not None,
            "ciasteczko bez daty wygaśnięcia znika po zamknięciu przeglądarki",
        ),
    ),
)

kryterium(
    "R.5.5",
    "Komunikaty zapisane w paragrafie w bloku ciasteczek",
    wszystkie(
        html_tekst(blok(pierwsze, zawiera_tekst="Witaj"), "p", "Witaj! Nasza strona używa ciasteczek"),
        html_tekst(blok(kolejne, zawiera_tekst="Witaj"), "p", "Witaj ponownie na naszej stronie"),
    ),
)

# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
