import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-06-09", baza="wycieczki", uzytkownicy=["Ewa@localhost"])

# R.1 Operacje na bazie danych
recznie("R.1.1", "Import tabel do bazy wycieczki udokumentowany w pliku import.png (cały ekran z paskiem zadań)")
kryterium("R.1.2", "Zapisany plik kwerendy.txt z co najmniej jednym zapytaniem SQL", kwerendy_istnieja(1))
kryterium(
    "R.1.3",
    "Zapytanie 1: miejsce i liczbaDni dla wycieczek o cenie < 1000 (5 rekordów)",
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
)
kryterium(
    "R.1.4",
    "Zapytanie 2: liczbaDni i średnia cena (alias sredniaCena) pogrupowane wg liczby dni (5 rekordów)",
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
)
kryterium(
    "R.1.5",
    "Zapytanie 3: miejsce i nazwa zdjęcia dla wycieczek o cenie > 500 (3 rekordy)",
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
)
kryterium(
    "R.1.6",
    "Zapytanie 4: utworzenie użytkownika Ewa@localhost z hasłem Ewa!Ewa",
    wszystkie(
        zapytanie(4, sql_zawiera=r"Ewa!Ewa"),
        sql_uzytkownik("Ewa", "localhost"),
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

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "6.jpg przycięto do dokładnych wymiarów 640x427 px (format JPG)",
    obraz("6.jpg", 640, 427, format="JPG"),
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
        ktorykolwiek(
            html_semantyczne("galeria.html", ["main"]),
            html_semantyczne("galeria.html", ["section"]),
            html_semantyczne("galeria.html", ["aside"]),
            html_semantyczne("galeria.html", ["article"]),
        ),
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
        html_element(b_stopka, "p", min_ile=1),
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
    wszystkie(
        ktorykolwiek(
            html_link(b_stopka, href="http://pixabay.com", tekst="Więcej zdjęć"),
            html_link(b_stopka, href="http://pixabay.com/", tekst="Więcej zdjęć"),
            html_link(b_stopka, href="https://pixabay.com", tekst="Więcej zdjęć"),
            html_link(b_stopka, href="https://pixabay.com/", tekst="Więcej zdjęć"),
        ),
        html_atrybut(b_stopka, "a", "target", "_blank"),
    ),
)
kryterium(
    "R.3.3",
    "Wybranie przynajmniej jednego przycisku wywołuje funkcję skryptu",
    wszystkie(
        html_zdarzenie("galeria.html", SEL_PRZYCISK, "onclick"),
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
        css_dla("styl.css", b_miniatury, "height", "70px", selektor_html="img"),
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


def _dekl_elementu(blok_ref, selektor_html, pseudoklasa=None):
    if blok_ref.tag is None:
        return {}, {}
    reguly, keyframes, blad = sprawdzarka._parsuj_css("styl.css")
    if blad:
        return {}, {}
    soup = blok_ref.strona.soup
    tagi = blok_ref.tag.select(selektor_html)
    if not tagi:
        return {}, keyframes
    tag = tagi[0]
    pasujace = []
    for sel, dekl in reguly.items():
        if sprawdzarka._selektor_pasuje_do_tagu(soup, tag, sel, wymagana_pseudoklasa=pseudoklasa):
            pasujace.append((sprawdzarka._specyficznosc_selektora(sel), dekl))
    pasujace.sort(key=lambda x: x[0])
    out = {}
    for _, d in pasujace:
        out.update(d)
    return out, keyframes


def _sprawdz_animacje_miniatur():
    dekl, keyframes = _dekl_elementu(b_miniatury, "img")
    anim = dekl.get("animation", "")
    anim_name = dekl.get("animation-name", "")
    anim_dur = dekl.get("animation-duration", "")
    czas_ok = bool(re.search(r"\b4s\b|\b4000ms\b", anim_dur + " " + anim, re.I))
    if not czas_ok:
        return False, "dla obrazów miniatur brak czasu trwania animacji 4s"
    nazwa = anim_name.strip()
    if not nazwa and anim:
        for kf_n in keyframes:
            if re.search(rf"\b{re.escape(kf_n)}\b", anim):
                nazwa = kf_n
                break
    if not nazwa or nazwa not in keyframes:
        return False, f"brak reguły @keyframes dla animacji miniatur (znaleziono: {list(keyframes.keys())})"
    cialo = keyframes[nazwa]
    if not (re.search(r"padding-left\s*:\s*50px", cialo, re.I) and re.search(r"padding-left\s*:\s*0(?:px)?", cialo, re.I)):
        return False, f"@keyframes {nazwa} nie zmienia padding-left z 50px na 0px"
    return True, ""


kryterium(
    "R.4.9",
    "Animacja obrazów miniatur: 4s, @keyframes zmieniający padding-left z 50px na 0px",
    _sprawdz_animacje_miniatur(),
)


def _sprawdz_animacje_hover_srodkowy():
    dekl, keyframes = _dekl_elementu(b_srodkowy, "img", pseudoklasa="hover")
    skala_str = (dekl.get("transform") or "") + " " + (dekl.get("scale") or "")
    skala_ok = bool(re.search(r"scale\s*\(\s*(?:120%|1\.2)\s*\)|\b120%|\b1\.2\b", skala_str, re.I))
    if not skala_ok:
        return False, "dla :hover obrazu ze środkowego bloku brak skali 120% (scale(1.2) / scale(120%))"
    anim = dekl.get("animation", "")
    anim_name = dekl.get("animation-name", "")
    anim_dur = dekl.get("animation-duration", "")
    czas_ok = bool(re.search(r"\b5s\b|\b5000ms\b", anim_dur + " " + anim, re.I))
    if not czas_ok:
        return False, "dla :hover obrazu ze środkowego bloku brak czasu trwania animacji 5s"
    nazwa = anim_name.strip()
    if not nazwa and anim:
        for kf_n in keyframes:
            if re.search(rf"\b{re.escape(kf_n)}\b", anim):
                nazwa = kf_n
                break
    if not nazwa or nazwa not in keyframes:
        return False, f"brak reguły @keyframes dla animacji :hover (znaleziono: {list(keyframes.keys())})"
    cialo = keyframes[nazwa]
    ma_100 = bool(re.search(r"scale\s*\(\s*(?:100%|1(?:\.0)?)\s*\)|scale\s*:\s*(?:100%|1(?:\.0)?(?![\d.]))", cialo, re.I))
    ma_120 = bool(re.search(r"scale\s*\(\s*(?:120%|1\.2)\s*\)|scale\s*:\s*(?:120%|1\.2(?![\d.]))", cialo, re.I))
    if not (ma_100 and ma_120):
        return False, f"@keyframes {nazwa} nie zmienia skali ze 100% na 120%"
    return True, ""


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
recznie("R.5.2", "Po wybraniu '>' obraz w bloku środkowym zmienia się na następny (np. 1.jpg -> 2.jpg)")
recznie("R.5.3", "Gdy wyświetlany jest 7.jpg, wybranie '>' wyświetla 1.jpg")
recznie("R.5.4", "Po wybraniu '<' obraz w bloku środkowym zmienia się na poprzedni (np. 3.jpg -> 2.jpg)")
recznie("R.5.5", "Gdy wyświetlany jest 1.jpg, wybranie '<' wyświetla 7.jpg")
recznie("R.5.6", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
