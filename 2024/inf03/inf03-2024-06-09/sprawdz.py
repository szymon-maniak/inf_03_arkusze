import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageStat

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-06-09", baza="wycieczki", uzytkownicy=["Ewa@localhost"], bez_komentarzy=True)

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy wycieczki udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: miejsce i liczbaDni dla wycieczek o cenie < 1000 (5 rekordów)",
    wszystkie(
        zapytanie(
            1,
            wierszy=5,
            kolumn=2,
            nazwy_kolumn=["miejsce", "liczbaDni"],
            wszystkie_wiersze=[
                ("Gdańsk", 2),
                ("Kraków", 3),
                ("Niedzica", 1),
                ("Szklarska Poręba", 4),
                ("Wrocław", 2),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            1,
            "SELECT miejsce, liczbaDni FROM wycieczki WHERE cena < 1000",
            przed="UPDATE wycieczki SET cena = 1000 WHERE id = 4; UPDATE wycieczki SET cena = 999 WHERE id = 6",
        ),
    ),
)
kryterium(
    "R.1.4",
    "Zapytanie 2: liczbaDni i średnia cena (alias sredniaCena) pogrupowane wg liczby dni (5 rekordów)",
    wszystkie(
        zapytanie(
            2,
            wierszy=5,
            kolumn=2,
            nazwy_kolumn={1: "sredniaCena"},
            wszystkie_wiersze=[
                (1, 150),
                (2, 350),
                (3, 500),
                (4, 540),
                (7, 1350),
            ],
            kolejnosc=False,
        ),
        zapytanie_jak_wzor(
            2,
            "SELECT liczbaDni, AVG(cena) FROM wycieczki GROUP BY liczbaDni",
            przed="UPDATE wycieczki SET liczbaDni = 5 WHERE id = 1; UPDATE wycieczki SET cena = 1000 WHERE id = 4",
        ),
    ),
)
kryterium(
    "R.1.5",
    "Zapytanie 3: miejsce i nazwa zdjęcia dla wycieczek o cenie > 500 (3 rekordy)",
    wszystkie(
        zapytanie(
            3,
            wierszy=3,
            kolumn=2,
            nazwy_kolumn=["miejsce", "nazwa"],
            wszystkie_wiersze=[
                ("Pieniny", "4.jpg"),
                ("Szklarska Poręba", "5.jpg"),
                ("Tatry", "6.jpg"),
            ],
            kolejnosc=False,
        ),
        # zasady dopuszczają też porównanie kluczy głównych
        zapytanie_jak_wzor(
            3,
            [
                f"SELECT miejsce, nazwa FROM wycieczki JOIN zdjecia ON wycieczki.id = {klucz} WHERE cena > 500"
                for klucz in ("Wycieczki_id", "zdjecia.id")
            ],
            przed="UPDATE wycieczki SET cena = 501 WHERE id = 1; UPDATE zdjecia SET Wycieczki_id = 1 WHERE id = 2",
        ),
    ),
)
kryterium(
    "R.1.6",
    "Zapytanie 4: utworzenie użytkownika Ewa@localhost z hasłem Ewa!Ewa",
    wszystkie(
        zapytanie(4, sql_zawiera=r"Ewa!Ewa"),
        sql_haslo("Ewa", "Ewa!Ewa", "localhost"),
    ),
)

# Bloki strony
b_baner = blok("galeria.html", selektor="header")
b_stopka = blok("galeria.html", selektor="footer")
b_lewy = blok("galeria.html", zawiera_tekst="<")
b_prawy = blok("galeria.html", zawiera_tekst=">")
b_srodkowy = blok("galeria.html", zawiera_selektor="img[alt='Aktywne zdjęcie']")
if b_srodkowy.tag is None:
    b_srodkowy = blok("galeria.html", zawiera_selektor="img[src='1.jpg']")
b_miniatury = blok("galeria.html", zawiera_selektor="img[src='7.jpg']")
SEL_PRZYCISK = "button, input[type='button'], input[type='submit']"
SEMANTYCZNE = ["main", "section", "article", "aside", "nav"]


def _blok_semantyczny(b):
    """Czy blok jest semantycznym znacznikiem HTML5 albo blokiem div zagnieżdżonym w takim znaczniku?"""
    ok = b.tag is not None and (b.tag.name in SEMANTYCZNE or b.tag.find_parent(SEMANTYCZNE) is not None)
    return ok, f"blok nie jest semantycznym znacznikiem sekcji: {b.opis}"


def _bez_kresek():
    """Czy na brzegach zdjęcia nie ma czarnych kresek (dopuszczalny 1 px niedokładnego przycięcia)?"""
    ok, powod = obraz("6.jpg", 640, 427, format="JPG")
    if not ok:
        return False, powod
    im = Image.open(sprawdzarka._sciezka_rozwiazania("6.jpg")).convert("L")
    czarne = [x for x in range(im.width) if ImageStat.Stat(im.crop((x, 0, x + 1, im.height))).mean[0] < 30]
    return len(czarne) <= 1, f"6.jpg: widoczna jest czarna kreska ({len(czarne)} px)"


def _sciezka(b):
    """Selektor CSS prowadzący do tego jednego elementu (dla kroków "js" w uruchom_js)."""
    czesci, el = [], b.tag
    while el is not None and el.name not in ("body", "html", "[document]"):
        czesci.append(f"{el.name}:nth-of-type({len(el.find_previous_siblings(el.name)) + 1})")
        el = el.parent
    return " > ".join(["body", *reversed(czesci)])


def _klikaj(przyciski):
    """Klika kolejno "<" i ">", a po każdym kliknięciu zapisuje nazwę zdjęcia z bloku środkowego."""
    zapisz = f"console.log('@zdjecie ' + document.querySelector({json.dumps(_sciezka(b_srodkowy) + ' img')}).src.split('/').pop())"
    strona = uruchom_js("galeria.html", [
        krok for znak in przyciski for krok in (("klik", (SEL_PRZYCISK, "<>".index(znak))), ("js", zapisz))
    ])
    return strona.blad, [k.split(" ", 1)[1] for k in strona.konsola if k.startswith("@zdjecie ")]


def _zdjecia(wynik_klikania, oczekiwane, od=0):
    """Czy po kliknięciach (licząc od numeru `od`) w bloku środkowym były kolejno zdjęcia o podanych numerach?"""
    blad, zdjecia = wynik_klikania
    if blad:
        return False, blad
    ocz = [f"{nr}.jpg" for nr in oczekiwane]
    return zdjecia[od:od + len(ocz)] == ocz, f"kolejne zdjęcia to {', '.join(zdjecia[od:od + len(ocz)])}, oczekiwano {', '.join(ocz)}"


w_prawo, w_lewo, w_prawo_i_lewo = _klikaj(">>>>>>>"), _klikaj("<<<"), _klikaj(">><")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "6.jpg przycięto do czarnych kresek (nie są widoczne), dokładne wymiary 640x427 px (format JPG)",
    wszystkie(_bez_kresek(), obraz_z_oryginalu("6.jpg", kadr=(239, 0, 879, 427))),
)
kryterium(
    "R.2.2",
    "galeria.html: DOCTYPE HTML5, lang='pl', charset, head i body",
    wszystkie(plik_istnieje("galeria.html"), html5("galeria.html")),
)
kryterium("R.2.3", "Tytuł strony 'Biuro turystyczne'", html_tytul("galeria.html", "Biuro turystyczne"))
kryterium(
    "R.2.4",
    "Podział strony na bloki (baner, lewy, środkowy, prawy, miniatur, stopka) ze znacznikami semantycznymi",
    wszystkie(
        html_semantyczne("galeria.html", ["header", "footer"]),
        *(_blok_semantyczny(b) for b in (b_lewy, b_srodkowy, b_prawy, b_miniatury)),
        html_element(b_lewy, SEL_PRZYCISK),
        html_element(b_prawy, SEL_PRZYCISK),
        html_element(b_srodkowy, "img"),
        html_element(b_miniatury, "img", dokladnie=7),
    ),
)
kryterium(
    "R.2.5",
    "Baner h1 ('Zwiedzamy Polskę'), stopka h3 ('Autorem galerii jest:') i paragraf z numerem zdającego",
    wszystkie(
        html_tekst(b_baner, "h1", "Zwiedzamy Polskę"),
        html_tekst(b_stopka, "h3", "Autorem galerii jest:"),
        html_podpis(b_stopka, "p:not(:has(a))"),
    ),
)
kryterium(
    "R.2.6",
    "W bloku lewym przycisk '<', w bloku prawym przycisk '>'",
    wszystkie(
        ktorykolwiek(
            html_tekst(b_lewy, "button", "<"),
            html_atrybut(b_lewy, "input[type='button'], input[type='submit']", "value", "<"),
        ),
        ktorykolwiek(
            html_tekst(b_prawy, "button", ">"),
            html_atrybut(b_prawy, "input[type='button'], input[type='submit']", "value", ">"),
        ),
    ),
)
kryterium(
    "R.2.7",
    "W bloku środkowym obraz 1.jpg z alt='Aktywne zdjęcie'",
    wszystkie(
        html_atrybut(b_srodkowy, "img", "src", "1.jpg"),
        html_atrybut(b_srodkowy, "img[src='1.jpg']", "alt", "Aktywne zdjęcie", tolerancyjnie=True),
    ),
)


def _sprawdz_miniatury():
    if b_miniatury.tag is None:
        return False, "nie znaleziono bloku miniatur"
    imgs = b_miniatury.tag.find_all("img")
    if len(imgs) != 7:
        return False, f"w bloku miniatur znaleziono {len(imgs)} obrazów, oczekiwano 7"
    ocz_src = [f"{i}.jpg" for i in range(1, 8)]
    ocz_alt = ["Gdańsk", "Kraków", "Niedzica", "Pieniny", "Szklarska Poręba", "Tatry", "Wrocław"]
    for i, (img, s_ocz, a_ocz) in enumerate(zip(imgs, ocz_src, ocz_alt), start=1):
        s_akt = (img.get("src") or "").strip().lstrip("./")
        a_akt = img.get("alt") or ""
        if s_akt.lower() != s_ocz.lower():
            return False, f"miniatura {i}: src={s_akt!r}, oczekiwano {s_ocz!r}"
        if normalizuj_tekst(a_akt) != normalizuj_tekst(a_ocz):
            return False, f"miniatura {i}: alt={a_akt!r}, oczekiwano {a_ocz!r}"
    return True, ""


kryterium(
    "R.2.8",
    "W bloku miniatur 7 obrazów 1.jpg..7.jpg z alt kolejno: Gdańsk, Kraków, Niedzica, Pieniny, Szklarska Poręba, Tatry, Wrocław",
    _sprawdz_miniatury(),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z obrazem 2 w arkuszu")
kryterium(
    "R.3.2",
    "Odnośnik 'Więcej zdjęć' do http://pixabay.com otwierany w nowej karcie (target='_blank')",
    html_link_zewnetrzny(b_stopka, "pixabay.com", tekst="Więcej zdjęć", nowa_karta=True),
)
kryterium(
    "R.3.3",
    "Wybranie przynajmniej jednego przycisku wywołuje funkcję skryptu",
    wszystkie(
        html_zdarzenie("galeria.html", SEL_PRZYCISK, "onclick", istnieje_funkcja=True),
        js_funkcja("galeria.html"),
    ),
)
kryterium(
    "R.3.4",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    html_arkusz_css("galeria.html", "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "*: font-family Georgia, color white",
    wszystkie(
        css("styl.css", "*", "font-family", "Georgia"),
        css("styl.css", "*", "color", "white"),
    ),
)
kryterium(
    "R.4.2",
    "Tło Maroon (baner, miniatury, stopka) oraz LightSalmon (lewy, środkowy, prawy, przyciski)",
    wszystkie(
        css_dla("styl.css", b_baner, "background-color", "Maroon"),
        css_dla("styl.css", b_miniatury, "background-color", "Maroon"),
        css_dla("styl.css", b_stopka, "background-color", "Maroon"),
        css_dla("styl.css", b_lewy, "background-color", "LightSalmon"),
        css_dla("styl.css", b_srodkowy, "background-color", "LightSalmon"),
        css_dla("styl.css", b_prawy, "background-color", "LightSalmon"),
        css_dla("styl.css", b_lewy, "background-color", "LightSalmon", selektor_html=SEL_PRZYCISK),
        css_dla("styl.css", b_prawy, "background-color", "LightSalmon", selektor_html=SEL_PRZYCISK),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki Maroon dla przycisków",
    wszystkie(
        css_dla("styl.css", b_lewy, "color", "Maroon", selektor_html=SEL_PRZYCISK),
        css_dla("styl.css", b_prawy, "color", "Maroon", selektor_html=SEL_PRZYCISK),
    ),
)
kryterium(
    "R.4.4",
    "Wysokość: lewy, środkowy, prawy 527px; blok miniatur i obrazy miniatur 70px",
    wszystkie(
        css_dla("styl.css", b_lewy, "height", "527px"),
        css_dla("styl.css", b_srodkowy, "height", "527px"),
        css_dla("styl.css", b_prawy, "height", "527px"),
        css_dla("styl.css", b_miniatury, "height", "70px"),
        css_dla("styl.css", b_miniatury, "height", "70px", selektor_html="img", wszystkie=True),
    ),
)
kryterium(
    "R.4.5",
    "Szerokość: lewy i prawy 15%, środkowy 70%",
    wszystkie(
        css_dla("styl.css", b_lewy, "width", "15%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_prawy, "width", "15%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_srodkowy, "width", "70%", akceptuj_flex_grid=True),
    ),
)
kryterium(
    "R.4.6",
    "text-align center dla banera i stopki",
    wszystkie(
        css_dla("styl.css", b_baner, "text-align", "center"),
        css_dla("styl.css", b_stopka, "text-align", "center"),
    ),
)
kryterium(
    "R.4.7",
    "padding 2px (baner, stopka), padding-top 210px (przyciski), padding-top 45px (obraz środkowy), margin auto (przyciski i obraz środkowy)",
    wszystkie(
        css_dla("styl.css", b_baner, "padding", "2px"),
        css_dla("styl.css", b_stopka, "padding", "2px"),
        css_dla("styl.css", b_lewy, "padding-top", "210px", selektor_html=SEL_PRZYCISK),
        css_dla("styl.css", b_prawy, "padding-top", "210px", selektor_html=SEL_PRZYCISK),
        css_dla("styl.css", b_srodkowy, "padding-top", "45px", selektor_html="img"),
        css_dla("styl.css", b_lewy, "margin", "auto", selektor_html=SEL_PRZYCISK),
        css_dla("styl.css", b_prawy, "margin", "auto", selektor_html=SEL_PRZYCISK),
        css_dla("styl.css", b_srodkowy, "margin", "auto", selektor_html="img"),
    ),
)
kryterium(
    "R.4.8",
    "display block (obraz środkowy i przyciski), font-size 400% i brak obramowania (przyciski)",
    wszystkie(
        css_dla("styl.css", b_srodkowy, "display", "block", selektor_html="img"),
        css_dla("styl.css", b_lewy, "display", "block", selektor_html=SEL_PRZYCISK),
        css_dla("styl.css", b_prawy, "display", "block", selektor_html=SEL_PRZYCISK),
        css_dla("styl.css", b_lewy, "font-size", "400%", selektor_html=SEL_PRZYCISK),
        css_dla("styl.css", b_prawy, "font-size", "400%", selektor_html=SEL_PRZYCISK),
        ktorykolwiek(
            css_dla("styl.css", b_lewy, "border", "none", selektor_html=SEL_PRZYCISK),
            css_dla("styl.css", b_lewy, "border", "0", selektor_html=SEL_PRZYCISK),
            css_dla("styl.css", b_lewy, "border-style", "none", selektor_html=SEL_PRZYCISK),
        ),
        ktorykolwiek(
            css_dla("styl.css", b_prawy, "border", "none", selektor_html=SEL_PRZYCISK),
            css_dla("styl.css", b_prawy, "border", "0", selektor_html=SEL_PRZYCISK),
            css_dla("styl.css", b_prawy, "border-style", "none", selektor_html=SEL_PRZYCISK),
        ),
    ),
)


def _dekl_elementu(tag, soup, pseudoklasa=None):
    """Deklaracje CSS dotyczące elementu (z uwzględnieniem ważności selektorów)."""
    out = {}
    for d in sprawdzarka._deklaracje_tagu(list(sprawdzarka._parsuj_css("styl.css")[0].items()), soup, tag, pseudoklasa):
        out.update(d)
    return out


def _animacja(dekl):
    """Zwraca (nazwa, czas trwania w sekundach, {"0%": deklaracje, "100%": deklaracje}, powód błędu) animacji elementu."""
    keyframes = sprawdzarka._parsuj_css("styl.css")[1]
    slowa = f"{dekl.get('animation-name', '')} {dekl.get('animation-duration', '')} {dekl.get('animation', '')}".split()
    # pierwszy czas w skrócie animation to czas trwania, a drugi - opóźnienie
    czasy = [float(m.group(1)) / (1000 if m.group(2) == "ms" else 1) for s in slowa if (m := re.fullmatch(r"(\d*\.?\d+)(m?s)", s, re.I))]
    nazwa = next((s for s in slowa if s in keyframes), None)
    if nazwa is None:
        return None, None, {}, f"brak animacji z regułą @keyframes (znaleziono: {list(keyframes)})"
    klatki = {}
    for sel, d in sprawdzarka._parsuj_reguly_blokowe(keyframes[nazwa]).items():
        klatki.setdefault({"from": "0%", "to": "100%"}.get(sel.lower(), sel), {}).update(d)
    return nazwa, czasy[0] if czasy else None, klatki, None


def _sprawdz_animacje_miniatur():
    if b_miniatury.tag is None:
        return False, "nie znaleziono bloku miniatur"
    for img in b_miniatury.tag.select("img"):
        nazwa, czas, klatki, blad = _animacja(_dekl_elementu(img, b_miniatury.strona.soup))
        if blad:
            return False, f"dla obrazów miniatur {blad}"
        if czas != 4:
            return False, f"animacja miniatur trwa {czas} s, oczekiwano 4 s"
        for klatka, wartosc in (("0%", "50px"), ("100%", "0")):
            if not sprawdzarka._sprawdz_dekl(klatki.get(klatka, {}), "padding-left", wartosc):
                return False, f"@keyframes {nazwa}: w klatce {klatka} brak padding-left: {wartosc}"
    return True, ""


kryterium(
    "R.4.9",
    "Animacja obrazów miniatur: 4s, @keyframes zmieniający padding-left z 50px na 0px",
    _sprawdz_animacje_miniatur(),
)


def _skala(dekl):
    """Skala elementu jako liczba (120% = 1.2) z właściwości transform: scale(...) albo scale."""
    m = re.search(r"\bscale\(\s*([\d.]+)(%?)", dekl.get("transform", ""), re.I) or re.match(r"([\d.]+)(%?)", dekl.get("scale", ""))
    return round(float(m.group(1)) / (100 if m.group(2) else 1), 3) if m else None


def _sprawdz_animacje_hover_srodkowy():
    if b_srodkowy.tag is None:
        return False, "nie znaleziono bloku środkowego"
    dekl = _dekl_elementu(b_srodkowy.tag.select_one("img"), b_srodkowy.strona.soup, "hover")
    if _skala(dekl) != 1.2:
        return False, "dla :hover obrazu ze środkowego bloku brak skali 120% (scale(1.2) / scale(120%))"
    nazwa, czas, klatki, blad = _animacja(dekl)
    if blad:
        return False, f"dla :hover obrazu ze środkowego bloku {blad}"
    if czas != 5:
        return False, f"animacja :hover trwa {czas} s, oczekiwano 5 s"
    skale = _skala(klatki.get("0%", {})), _skala(klatki.get("100%", {}))
    return skale == (1, 1.2), f"@keyframes {nazwa} zmienia skalę z {skale[0]} na {skale[1]}, oczekiwano z 1 (100%) na 1.2 (120%)"


kryterium(
    "R.4.10",
    "Hover obrazu w bloku środkowym: skala 120%, animacja 5s (@keyframes ze 100% do 120%)",
    _sprawdz_animacje_hover_srodkowy(),
)

# R.5 Skrypt
kryterium(
    "R.5.1",
    "Skrypt JavaScript podpięty i zawiera instrukcje JS",
    wszystkie(html_skrypt("galeria.html"), js_istnieje("galeria.html")),
)
kryterium(
    "R.5.2",
    "Po wybraniu '>' obraz w bloku środkowym zmienia się na następny (np. 1.jpg -> 2.jpg)",
    _zdjecia(w_prawo, [2, 3, 4, 5, 6, 7]),
)
kryterium("R.5.3", "Gdy wyświetlany jest 7.jpg, wybranie '>' wyświetla 1.jpg", _zdjecia(w_prawo, [7, 1], od=5))
kryterium(
    "R.5.4",
    "Po wybraniu '<' obraz w bloku środkowym zmienia się na poprzedni (np. 3.jpg -> 2.jpg)",
    ktorykolwiek(_zdjecia(w_prawo_i_lewo, [3, 2], od=1), _zdjecia(w_lewo, [7, 6, 5])),
)
kryterium("R.5.5", "Gdy wyświetlany jest 1.jpg, wybranie '<' wyświetla 7.jpg", _zdjecia(w_lewo, [7]))
recznie("R.5.6", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
