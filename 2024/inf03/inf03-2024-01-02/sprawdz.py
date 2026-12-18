import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import sprawdzarka
from sprawdzarka import *

start("inf03-2024-01-02")


def _plik_graficzny(nazwa):
    for rozsz in ("png", "gif", "webp", "tiff", "bmp"):
        if plik_istnieje(f"{nazwa}.{rozsz}")[0]:
            return f"{nazwa}.{rozsz}"
    return f"{nazwa}.png"


FAVICON, BANER1, BANER2 = _plik_graficzny("favicon"), _plik_graficzny("baner1"), _plik_graficzny("baner2")
G, K = "index.html", "kontakt.html"
SEL_PRZYCISKI = ['input[type="button"]', "input[type=button]", "input[type='button']", "button", 'input[type="reset"]', "input[type=reset]", "input[type='reset']"]
SEL_PRZYCISKI_HOVER = [s + ":hover" for s in SEL_PRZYCISKI]

b_kontener = blok(G, selektor="body > div")
b_baner = blok(G, selektor="#kontener > header, body > div > header")
b_menu = blok(G, selektor="nav")
b_g = [blok(G, selektor="section", indeks=i) for i in range(3)]
b_stopka = blok(G, selektor="footer")
b_k = [blok(K, selektor="section", indeks=i) for i in range(3)]

# R.1 Grafika i animacja
kryterium(
    "R.1.1",
    "Przynajmniej jeden z obrazów (favicon, baner1, baner2) w formacie umożliwiającym przezroczystość, z przezroczystym tłem",
    ktorykolwiek(obraz(FAVICON, przezroczyste=True), obraz(BANER1, przezroczyste=True), obraz(BANER2, przezroczyste=True)),
)
recznie("R.1.2", "Favicon zawiera napis 'IT' w kolorze czerwonym, wypełniający całą przestrzeń grafiki")
kryterium("R.1.3", "Favicon: wysokość i szerokość 50 px (±2 px)", obraz(FAVICON, 50, 50, tolerancja=2))
recznie("R.1.4", "Baner zawiera dwukrotnie mysz.jpg: po lewej obrócona o 180 stopni, po prawej niezmieniona; obie w całości")
recznie("R.1.5", "Banery zawierają napis 'POGOTOWIE KOMPUTEROWE' (czcionka bezszeryfowa; czerwona w pierwszym, żółta w drugim banerze)")
kryterium("R.1.6", "Pliki banerów: wysokość 200 px (±2 px), szerokość 1000 px (±2 px)", wszystkie(obraz(BANER1, 1000, 200, tolerancja=2), obraz(BANER2, 1000, 200, tolerancja=2)))
kryterium("R.1.7", "Animacja zapisana jako animacja.gif", obraz("animacja.gif", format="GIF"))
kryterium("R.1.8", "Animacja zawiera obrazy dwóch banerów wyświetlane na zmianę (2 klatki)", obraz("animacja.gif", klatki=2, szerokosc=1000, wysokosc=200, tolerancja=2))
kryterium("R.1.9", "Opóźnienie między klatkami 4000 ms (zrzut klatki.jpg z oknem z wartością - sprawdzić ręcznie)", wszystkie(obraz("animacja.gif", czas_klatki=4000, czas_tolerancja=10), plik_istnieje("klatki.jpg")))

# R.2 Wygląd witryny internetowej
kryterium("R.2.1", "index.html i kontakt.html: HTML5, lang='pl', kodowanie znaków", ktorykolwiek(wszystkie(pliki_istnieja(G, K), html5(G)), wszystkie(pliki_istnieja(G, K), html5(K))))
kryterium("R.2.2", "Tytuł strony 'Komputery'", ktorykolwiek(html_tytul(G, "Komputery"), html_tytul(K, "Komputery")))
kryterium("R.2.3", "Na karcie przeglądarki ikona z obrazem favicon", ktorykolwiek(html_favicon(G, FAVICON), html_favicon(K, FAVICON)))
kryterium(
    "R.2.4",
    "Podział na bloki: kontener, w nim baner, menu, trzy bloki główne, stopka (znaczniki sekcji)",
    wszystkie(
        (b_kontener.tag is not None and all(b.tag is not None and b_kontener.tag in b.tag.parents for b in [b_baner, b_menu, b_stopka] + b_g), "brak kontenera zawierającego baner, menu, trzy bloki główne i stopkę"),
        html_element(b_kontener, "section", dokladnie=3),
    ),
)
kryterium(
    "R.2.5",
    "W banerze animacja.gif z alt='Pogotowie komputerowe' lub w prawym bloku głównym favicon.png z alt='Doświadczenie i niezawodność'",
    ktorykolwiek(
        html_atrybut(b_baner, "img[src='animacja.gif']", "alt", "Pogotowie komputerowe"),
        html_atrybut(b_g[2], f"img[src='{FAVICON}']", "alt", "Doświadczenie i niezawodność"),
    ),
)
kryterium(
    "R.2.6",
    "Strona główna: przynajmniej jeden h3 ('Kim jesteśmy?' / 'Co robimy?' / 'Jaki jest nasz znak?'); podstrona: h2 'Kontakt'",
    wszystkie(
        ktorykolwiek(*(html_tekst(b, "h3", t) for b in b_g for t in ("Kim jesteśmy?", "Co robimy?", "Jaki jest nasz znak?"))),
        html_tekst(b_k[1], "h2", "Kontakt"),
    ),
)
kryterium(
    "R.2.7",
    "W stopce numer zdającego w <em>; strona główna: paragraf 'Jesteśmy firmą z wieloletnim doświadczeniem w zakresie IT.'; podstrona: linia pozioma <hr>",
    wszystkie(html_element(b_stopka, "em"), html_tekst(G, "p", "Jesteśmy firmą z wieloletnim doświadczeniem w zakresie IT."), html_element(K, "hr")),
)
kryterium(
    "R.2.8",
    "Strona główna, środkowy blok: jedna lista punktowana: naprawa komputerów, odzyskiwanie danych, wirusy, konfiguracja LAN",
    wszystkie(html_element(b_g[1], "ul", dokladnie=1), html_element(b_g[1], "ul li", dokladnie=4), html_tekst(b_g[1], "ul li", ["naprawa komputerów", "odzyskiwanie danych", "wirusy", "konfiguracja LAN"])),
)
kryterium("R.2.9", "Podstrona, środkowy blok: tabela o 2 kolumnach i 6 wierszach", html_tabela(b_k[1], wierszy=6, kolumn=2, wymagaj_td=True))
kryterium(
    "R.2.10",
    "Podstrona: trzy pola edycyjne, jedna lista rozwijalna, jedno pole wyboru, dwa przyciski",
    wszystkie(
        html_element(K, "input[type=text], input[type=email], input:not([type])", dokladnie=3),
        html_element(K, "select", dokladnie=1),
        html_element(K, "input[type=checkbox]", dokladnie=1),
        html_element(K, "input[type=button], input[type=reset], input[type=submit], button", dokladnie=2),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z Obrazem 3 w arkuszu")
kryterium(
    "R.3.2",
    "Odnośniki w bloku menu: 'Strona Główna' -> index.html, 'Kontakt' -> kontakt.html",
    wszystkie(html_link(b_menu, href="index.html", tekst="Strona Główna"), html_link(b_menu, href="kontakt.html", tekst="Kontakt")),
)
kryterium("R.3.3", "Podstrona: jedno pole edycyjne typu email; pole wyboru zaznaczone", wszystkie(html_element(K, "input[type=email]"), html_atrybut(K, "input[type=checkbox]", "checked")))
kryterium(
    "R.3.4",
    "Jeden przycisk czyści dane z pól (reset), drugi uruchamia skrypt (onclick)",
    wszystkie(html_element(K, "input[type=reset]"), html_zdarzenie(K, selektor="button, input[type=button], input[type=submit]", zdarzenie="onclick", plik_js="skrypt.js")),
)
kryterium(
    "R.3.5",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    ktorykolwiek(html_arkusz_css(G, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True), html_arkusz_css(K, "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True)),
)

# R.4 Styl CSS witryny internetowej
kryterium(
    "R.4.1",
    "Cała strona (body/html): font-family Arial, text-align center, tło #E0F7FA",
    ktorykolwiek(
        wszystkie(css("styl.css", "body", "font-family", "Arial"), css("styl.css", "body", "text-align", "center"), css("styl.css", "body", "background-color", "#E0F7FA")),
        wszystkie(css("styl.css", "html", "font-family", "Arial"), css("styl.css", "html", "text-align", "center"), css("styl.css", "html", "background-color", "#E0F7FA")),
    ),
)
kryterium(
    "R.4.2",
    "Tło: baner #00838F; menu i stopka #006064",
    wszystkie(css_dla("styl.css", b_baner, "background-color", "#00838F"), css_dla("styl.css", b_menu, "background-color", "#006064"), css_dla("styl.css", b_stopka, "background-color", "#006064")),
)
kryterium(
    "R.4.3",
    "Biały kolor czcionki: odsyłacze w bloku menu i stopka",
    wszystkie(css_dla("styl.css", b_menu, "color", "white", selektor_html="a"), css_dla("styl.css", b_stopka, "color", "white")),
)
kryterium(
    "R.4.4",
    "Szerokość: kontener 95%, trzy bloki główne 33%",
    wszystkie(css_dla("styl.css", b_kontener, "width", "95%", akceptuj_flex_grid=True), *(css_dla("styl.css", b, "width", "33%", akceptuj_flex_grid=True) for b in b_g)),
)
kryterium(
    "R.4.5",
    "Wysokość: baner 200px, trzy bloki główne 350px",
    wszystkie(css_dla("styl.css", b_baner, "height", "200px"), *(css_dla("styl.css", b, "height", "350px") for b in b_g)),
)
kryterium("R.4.6", "text-align: stopka right; selektor ul left", wszystkie(css_dla("styl.css", b_stopka, "text-align", "right"), css("styl.css", "ul", "text-align", "left")))
kryterium(
    "R.4.7",
    "Kontener: margin auto; padding: menu 15px, stopka 10px",
    wszystkie(css_dla("styl.css", b_kontener, "margin", ["auto", "0 auto"]), css_dla("styl.css", b_menu, "padding", "15px"), css_dla("styl.css", b_stopka, "padding", "10px")),
)
kryterium(
    "R.4.8",
    "Odsyłacze: bez podkreślenia, font-size 150%",
    wszystkie(css_dla("styl.css", b_menu, "text-decoration", "none", selektor_html="a"), css_dla("styl.css", b_menu, "font-size", "150%", selektor_html="a")),
)
kryterium("R.4.9", "Selektory przycisków: tło #00838F, biały kolor czcionki", wszystkie(css("styl.css", SEL_PRZYCISKI, "background-color", "#00838F"), css("styl.css", SEL_PRZYCISKI, "color", "white")))
kryterium("R.4.10", "Przycisk po najechaniu: kolor czcionki #80DEEA", css("styl.css", SEL_PRZYCISKI_HOVER, "color", "#80DEEA"))

# R.5 Skrypt JavaScript
kryterium("R.5.1", "Skrypt w języku uruchamianym w przeglądarce; funkcja wywoływana po wciśnięciu przycisku 'Wyślij'", wszystkie(js_istnieje("skrypt.js"), html_skrypt(K, "skrypt.js"), js_funkcja("skrypt.js"), html_zdarzenie(K, selektor="input[type=button], button", zdarzenie="onclick", plik_js="skrypt.js")))
kryterium("R.5.2", "Skrypt pobiera wartość z przynajmniej jednej kontrolki", js_zawiera("skrypt.js", r"\.value\b", regex=True))
kryterium("R.5.3", "Skrypt wyświetla w pierwszej linii imię i nazwisko, poniżej email", wszystkie(js_zawiera("skrypt.js", r"(innerHTML|innerText|textContent)\s*=", regex=True), js_zawiera("skrypt.js", r"<br>|\\n|<p>", regex=True)))
kryterium("R.5.4", "Skrypt w trzeciej linii wyświetla 'Usługa: ' i wartość wybranego pola listy rozwijalnej", js_zawiera("skrypt.js", r"Usługa:\s*['\"]?", regex=True, bez_wielkosci=True))
kryterium("R.5.5", "Komunikat wyświetlany w paragrafie", html_element(K, "p"))
kryterium("R.5.6", "Dla pola email zastosowano funkcję zmiany na małe litery (toLowerCase)", js_zawiera("skrypt.js", r"toLowerCase\s*\(|toLocaleLowerCase\s*\(", regex=True))
kryterium("R.5.7", "Znaczące nazewnictwo wszystkich zmiennych i funkcji", js_funkcja("skrypt.js"))

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
