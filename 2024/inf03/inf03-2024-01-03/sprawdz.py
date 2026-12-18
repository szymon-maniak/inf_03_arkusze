import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-01-03")
# Brak zasad oceniania w repozytorium - kryteria A.1, A.2, ... wynikają z treści arkusza.


def _plik_graficzny(nazwa):
    for rozsz in ("png", "gif", "webp", "tiff", "bmp"):
        if plik_istnieje(f"{nazwa}.{rozsz}")[0]:
            return f"{nazwa}.{rozsz}"
    return f"{nazwa}.png"


LOGO, BANER1, BANER2 = _plik_graficzny("logo"), _plik_graficzny("baner1"), _plik_graficzny("baner2")
G, U, K = "index.html", "uslugi.html", "kontakt.html"
STRONY = [G, U, K]
SEL_PRZYCISKI = ["button", 'input[type="button"]', "input[type=button]", "input[type='button']", 'input[type="reset"]', "input[type=reset]", 'input[type="submit"]']

b_kontener = blok(G, selektor="body > div")
b_logo = blok(G, zawiera_selektor=f"img[src='{LOGO}']")
b_menu = blok(G, zawiera_selektor="a")
b_baner = blok(G, zawiera_selektor="img[src='animacja.gif']")
b_glowny = blok(G, zawiera_selektor="h2")
b_stopka = blok(G, zawiera_selektor="strong")
b_glowny_u = blok(U, zawiera_selektor="h2")
b_glowny_k = blok(K, zawiera_selektor="h2")

# Grafika i animacja
kryterium("A.1", "Logo: tło przezroczyste, wysokość i szerokość 100 px, format umożliwiający zapis przezroczystości", obraz(LOGO, 100, 100, przezroczyste=True))
recznie("A.2", "Logo: napis 'IT' koloru niebieskiego wypełnia całą przestrzeń grafiki")
kryterium("A.3", "Banery baner1 i baner2: tło przezroczyste, wysokość 200 px, szerokość 1000 px", wszystkie(obraz(BANER1, 1000, 200, przezroczyste=True), obraz(BANER2, 1000, 200, przezroczyste=True)))
recznie("A.4", "Banery: grafika.jpg przeskalowana do wysokości 200 px po lewej stronie; z prawej napisy ('Usługi informatyczne' / 'doświadczenie, niezawodność, konkurencyjne ceny'), czcionka szeryfowa, pochylona, niebieska")
kryterium("A.5", "Animacja animacja.gif: baner1 i baner2 na zmianę (2 klatki), opóźnienie 3000 ms", obraz("animacja.gif", 1000, 200, klatki=2, czas_klatki=3000, czas_tolerancja=10, format="GIF"))
kryterium("A.6", "Zrzut ekranu klatki.jpg z oknem z wprowadzoną wartością opóźnienia (zawartość zrzutu - sprawdzić ręcznie)", plik_istnieje("klatki.jpg"))

# Witryna internetowa
kryterium("A.7", "index.html, uslugi.html, kontakt.html: HTML5, lang='pl', jawne kodowanie znaków", wszystkie(pliki_istnieja(*STRONY), *(html5(s) for s in STRONY)))
kryterium("A.8", "Tytuł strony 'Firma IT' na wszystkich stronach", wszystkie(*(html_tytul(s, "Firma IT") for s in STRONY)))
kryterium("A.9", "Ikona witryny z pliku logo na karcie przeglądarki", wszystkie(*(html_favicon(s, LOGO) for s in STRONY)))
kryterium(
    "A.10",
    "Podział na bloki: kontener, w nim obok siebie bloki logo i menu, poniżej baner, blok główny i stopka (znaczniki sekcji)",
    wszystkie(
        (b_kontener.tag is not None and all(b.tag is not None and b_kontener.tag in b.tag.parents for b in (b_logo, b_menu, b_baner, b_glowny, b_stopka)), "brak kontenera zawierającego bloki logo, menu, baner, główny i stopkę"),
        (len({id(b.tag) for b in (b_logo, b_menu, b_baner, b_glowny, b_stopka)}) == 5, "bloki logo, menu, baner, główny i stopka nie są osobnymi blokami"),
        html_semantyczne(G, ["footer"]),
    ),
)
kryterium("A.11", "Blok logo: obraz logo z alt='firma it'", html_atrybut(b_logo, f"img[src='{LOGO}']", "alt", "firma it"))
kryterium(
    "A.12",
    "Blok menu: 'Strona Główna' -> index.html, 'Usługi' -> uslugi.html, 'Kontakt' -> kontakt.html",
    wszystkie(html_link(b_menu, href="index.html", tekst="Strona Główna"), html_link(b_menu, href="uslugi.html", tekst="Usługi"), html_link(b_menu, href="kontakt.html", tekst="Kontakt")),
)
kryterium("A.13", "Baner: animacja.gif z alt='Usługi informatyczne'", html_atrybut(b_baner, "img[src='animacja.gif']", "alt", "Usługi informatyczne"))
kryterium("A.14", "Stopka: 'Autor strony: ' i numer zdającego w <strong>", wszystkie(html_tekst(b_stopka, None, "Autor strony:"), html_element(b_stopka, "strong")))
kryterium("A.15", "index.html: h2 'Firma IT', paragraf 'Jesteśmy firmą z wieloletnim doświadczeniem w zakresie IT.', linia pozioma", wszystkie(html_tekst(b_glowny, "h2", "Firma IT"), html_tekst(b_glowny, "p", "Jesteśmy firmą z wieloletnim doświadczeniem w zakresie IT."), html_element(b_glowny, "hr")))
kryterium(
    "A.16",
    "uslugi.html: h2 'Oferta', lista numerowana (Outsourcing IT, Konfiguracja komputerów, Sprzęt komputerowy, Strony internetowe), linia pozioma",
    wszystkie(html_tekst(b_glowny_u, "h2", "Oferta"), html_element(b_glowny_u, "ol li", dokladnie=4), html_tekst(b_glowny_u, "ol li", ["Outsourcing IT", "Konfiguracja komputerów", "Sprzęt komputerowy", "Strony internetowe"]), html_element(b_glowny_u, "hr")),
)
kryterium("A.17", "kontakt.html: h2 'Kontakt', tabela 2 kolumny x 6 wierszy, linia pozioma", wszystkie(html_tekst(b_glowny_k, "h2", "Kontakt"), html_tabela(b_glowny_k, wierszy=6, kolumn=2, wymagaj_td=True), html_element(b_glowny_k, "hr")))
kryterium(
    "A.18",
    "kontakt.html - zawartość tabeli: pola edycyjne (imię, nazwisko, e-mail typu email), textarea 10 wierszy x 40 kolumn, pole wyboru z napisem, przycisk resetujący i przycisk 'Prześlij'",
    wszystkie(
        html_tekst(b_glowny_k, "td", ["Imię", "Nazwisko", "E-mail", "Zgłoszenie", "Zapoznałam/em się z regulaminem"]),
        html_element(b_glowny_k, "input[type=text], input:not([type])", dokladnie=2),
        html_element(b_glowny_k, "input[type=email]", dokladnie=1),
        html_atrybut(b_glowny_k, "textarea", "rows", "10"),
        html_atrybut(b_glowny_k, "textarea", "cols", "40"),
        html_element(b_glowny_k, "input[type=checkbox]", dokladnie=1),
        html_element(b_glowny_k, "button[type=reset], input[type=reset]"),
        html_tekst(b_glowny_k, "button, input[type=button], input[type=submit]", "Prześlij") if b_glowny_k.tag is not None and b_glowny_k.tag.select("button") else html_przycisk_submit(b_glowny_k, tekst="Prześlij"),
    ),
)
recznie("A.19", "Układ bloków w przeglądarce zgodny z Obrazem 3 w arkuszu")
kryterium("A.20", "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza", wszystkie(*(html_arkusz_css(s, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True) for s in STRONY)))

# Styl CSS witryny internetowej
kryterium("A.21", "Cała strona: tło #EEEEEE, font-family Helvetica", wszystkie(css("styl.css", "body", "background-color", "#EEEEEE"), css("styl.css", "body", "font-family", "Helvetica")))
kryterium("A.22", "Kontener: szerokość 90%, marginesy zewnętrzne wyliczone przez przeglądarkę (auto)", wszystkie(css_dla("styl.css", b_kontener, "width", "90%", akceptuj_flex_grid=True), css_dla("styl.css", b_kontener, "margin", ["auto", "0 auto"])))
kryterium(
    "A.23",
    "Bloki logo i menu: tło LightBlue, wysokość 100px, szerokość 50%, padding górny i dolny 10px",
    wszystkie(
        *(css_dla("styl.css", b, "background-color", "LightBlue") for b in (b_logo, b_menu)),
        *(css_dla("styl.css", b, "height", "100px") for b in (b_logo, b_menu)),
        *(css_dla("styl.css", b, "width", "50%", akceptuj_flex_grid=True) for b in (b_logo, b_menu)),
        *(css_dla("styl.css", b, "padding-top", "10px") for b in (b_logo, b_menu)),
        *(css_dla("styl.css", b, "padding-bottom", "10px") for b in (b_logo, b_menu)),
    ),
)
kryterium("A.24", "Baner: tło #DDDDDD, wysokość 200px", wszystkie(css_dla("styl.css", b_baner, "background-color", "#DDDDDD"), css_dla("styl.css", b_baner, "height", "200px")))
kryterium("A.25", "Blok główny: kolor czcionki Navy, margin 50px, wysokość 400px", wszystkie(css_dla("styl.css", b_glowny, "color", "Navy"), css_dla("styl.css", b_glowny, "margin", "50px"), css_dla("styl.css", b_glowny, "height", "400px")))
kryterium("A.26", "Stopka: text-align right, tło LightBlue, padding 10px", wszystkie(css_dla("styl.css", b_stopka, "text-align", "right"), css_dla("styl.css", b_stopka, "background-color", "LightBlue"), css_dla("styl.css", b_stopka, "padding", "10px")))
kryterium("A.27", "Selektor przycisków (button / input[type=button]): tło LightBlue, kolor czcionki Navy", wszystkie(css("styl.css", SEL_PRZYCISKI, "background-color", "LightBlue"), css("styl.css", SEL_PRZYCISKI, "color", "Navy")))
kryterium(
    "A.28",
    "Odnośniki z bloku menu: kolor Navy, font-size 150%, pogrubione, bez podkreślenia, margin 10px, padding 5px",
    wszystkie(
        css_dla("styl.css", b_menu, "color", "Navy", selektor_html="a"),
        css_dla("styl.css", b_menu, "font-size", "150%", selektor_html="a"),
        css_dla("styl.css", b_menu, "font-weight", "bold", selektor_html="a"),
        css_dla("styl.css", b_menu, "text-decoration", "none", selektor_html="a"),
        css_dla("styl.css", b_menu, "margin", "10px", selektor_html="a"),
        css_dla("styl.css", b_menu, "padding", "5px", selektor_html="a"),
    ),
)
kryterium("A.29", "Odnośnik menu po najechaniu: obramowanie 1px solid Navy", css_dla("styl.css", b_menu, "border", "1px solid Navy", selektor_html="a", pseudoklasa="hover"))

# Skrypt
kryterium("A.30", "Skrypt po stronie przeglądarki na stronie kontakt.html, wywoływany przyciskiem 'Prześlij'", wszystkie(js_istnieje("skrypt.js"), html_skrypt(K, "skrypt.js"), js_funkcja("skrypt.js"), html_zdarzenie(K, selektor="button, input[type=button]", zdarzenie="onclick", plik_js="skrypt.js")))
kryterium("A.31", "Skrypt pobiera wartości wprowadzone do kontrolek", js_zawiera("skrypt.js", r"\.value\b", regex=True))
kryterium(
    "A.32",
    "Bez zaznaczonego pola wyboru komunikat 'Musisz zapoznać się z regulaminem' w kolorze czerwonym, w paragrafie pod linią poziomą",
    wszystkie(
        js_zawiera("skrypt.js", "Musisz zapoznać się z regulaminem", bez_wielkosci=True),
        js_zawiera("skrypt.js", r"color\s*=\s*['\"]red['\"]", regex=True, bez_wielkosci=True),
        html_kolejnosc(b_glowny_k, ["hr", "p"]),
    ),
)
kryterium(
    "A.33",
    "Z zaznaczonym polem: '<IMIĘ> <NAZWISKO>' wielkimi literami, łamanie linii, 'Treść Twojej sprawy: <zgłoszenie>', kolor Navy",
    wszystkie(
        js_zawiera("skrypt.js", r"toUpperCase\s*\(|toLocaleUpperCase\s*\(", regex=True),
        js_zawiera("skrypt.js", "Treść Twojej sprawy:", bez_wielkosci=True),
        js_zawiera("skrypt.js", r"<br\s*/?>|\\n", regex=True),
        js_zawiera("skrypt.js", r"color\s*=\s*['\"]navy['\"]", regex=True, bez_wielkosci=True),
    ),
)
kryterium("A.34", "Znaczące nazewnictwo zmiennych i funkcji w języku polskim lub angielskim", js_funkcja("skrypt.js"))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
