import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *
import sprawdzarka

start("inf03-2026-01-03", bez_komentarzy=True)


def _parametry_gif(nazwa):
    """Zwraca (czasy wszystkich klatek, liczba powtórzeń: 0 = bez końca, None = brak pętli)."""
    try:
        im = Image.open(sprawdzarka._sciezka_rozwiazania(nazwa))
        czasy = []
        for i in range(getattr(im, "n_frames", 1)):
            im.seek(i)
            czasy.append(im.info.get("duration"))
        return czasy, im.info.get("loop")
    except OSError:
        return [], None


czasy_klatek, petla_gif = _parametry_gif("kolo.gif")

# R.1 Animacja
kryterium("R.1.1", "Animacja kolo.gif ma wymiary 200x200 px (format GIF)", obraz("kolo.gif", 200, 200, format="GIF"))
recznie("R.1.2", "W animacji kolo.gif użyty przynajmniej jeden kwadrat z klatki.jpg")
kryterium(
    "R.1.3",
    "Animacja kolo.gif składa się z 5 klatek odtwarzanych w nieskończonej pętli",
    wszystkie(
        obraz("kolo.gif", klatki=5, format="GIF"),
        (petla_gif == 0, "kolo.gif: po ostatniej klatce animacja nie zaczyna się od nowa (brak nieskończonej pętli)"),
    ),
)
kryterium(
    "R.1.4",
    "Opóźnienie między wszystkimi klatkami w kolo.gif wynosi 1000 ms",
    (
        bool(czasy_klatek) and all(c is not None and abs(c - 1000) <= 50 for c in czasy_klatek),
        f"kolo.gif: czasy klatek to {czasy_klatek} ms, oczekiwano 1000 ms",
    ),
)
recznie("R.1.4", "Opóźnienie udokumentowane w pliku parametry.jpg (cały ekran z paskiem zadań)")

# Bloki stron
b_header = blok("index.html", selektor="header")
b_nav = blok("index.html", selektor="main nav")
b_section = blok("index.html", selektor="main section")
b_aside = blok("index.html", selektor="main aside")
b_footer = blok("index.html", selektor="footer")

# R.2 Zawartość witryny internetowej
kryterium(
    "R.2.1",
    "index.html lub kolo.html: deklaracja HTML5 <!DOCTYPE HTML> i lang='pl'",
    ktorykolwiek(
        html5("index.html", wymagaj_charset=False, wymagaj_head_body=False),
        html5("kolo.html", wymagaj_charset=False, wymagaj_head_body=False),
    ),
)
kryterium(
    "R.2.2",
    "W head kodowanie polskich znaków i tytuł 'Pola figur'",
    ktorykolwiek(
        wszystkie(
            html5("index.html", wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
            html_tytul("index.html", "Pola figur"),
        ),
        wszystkie(
            html5("kolo.html", wymagaj_lang=False, wymagaj_charset=True, wymagaj_head_body=True),
            html_tytul("kolo.html", "Pola figur"),
        ),
    ),
)
kryterium(
    "R.2.3",
    "Podział strony: header, main -> nav + section + aside, footer",
    ktorykolwiek(
        wszystkie(
            html_semantyczne("index.html", ["header", "main", "nav", "section", "aside", "footer"]),
            html_element("index.html", "main nav"),
            html_element("index.html", "main section"),
            html_element("index.html", "main aside"),
        ),
        wszystkie(
            html_semantyczne("kolo.html", ["header", "main", "nav", "section", "aside", "footer"]),
            html_element("kolo.html", "main nav"),
            html_element("kolo.html", "main section"),
            html_element("kolo.html", "main aside"),
        ),
    ),
)
kryterium(
    "R.2.4",
    "Nagłówki h2 'Pola figur płaskich', h3 'MENU' i 'Pole prostokąta / pole trójkąta', <p> 'Autor:' z numerem zdającego w stopce",
    wszystkie(
        ktorykolwiek(
            html_tekst("index.html", "header h2", "Pola figur płaskich"),
            html_tekst("kolo.html", "header h2", "Pola figur płaskich"),
        ),
        ktorykolwiek(
            html_tekst("index.html", "nav h3", "MENU"),
            html_tekst("kolo.html", "nav h3", "MENU"),
        ),
        html_tekst("index.html", "h3", "Pole prostokąta / pole trójkąta"),
        ktorykolwiek(html_podpis("index.html", "footer p", "Autor:"), html_podpis("kolo.html", "footer p", "Autor:")),
    ),
)
kryterium(
    "R.2.5",
    "W nav jedna lista punktowana <ul> z 2 elementami <li>",
    ktorykolwiek(
        wszystkie(html_element("index.html", "nav ul", dokladnie=1), html_element("index.html", "nav ul li", dokladnie=2)),
        wszystkie(html_element("kolo.html", "nav ul", dokladnie=1), html_element("kolo.html", "nav ul li", dokladnie=2)),
    ),
)
kryterium(
    "R.2.6",
    "W section na index.html grafiki 1d.bmp ('Figura'), 1m.bmp ('Wybierz trójkąt'), 2m.bmp ('Wybierz prostokąt')",
    wszystkie(
        html_atrybut(b_section, "img[src='1d.bmp']", "alt", "Figura", tolerancyjnie=True),
        html_atrybut(b_section, "img[src='1m.bmp']", "alt", "Wybierz trójkąt", tolerancyjnie=True),
        html_atrybut(b_section, "img[src='2m.bmp']", "alt", "Wybierz prostokąt", tolerancyjnie=True),
    ),
)
kryterium(
    "R.2.7",
    "Na index.html dwa pola edycyjne oraz przycisk 'Oblicz'",
    wszystkie(
        html_element("index.html", "input:not([type='button']):not([type='submit'])", min_ile=2),
        ktorykolwiek(
            html_tekst("index.html", "button", "Oblicz"),
            html_atrybut("index.html", "input[type='button'], input[type='submit']", "value", "Oblicz", tolerancyjnie=True),
        ),
    ),
)
kryterium(
    "R.2.8",
    "Na kolo.html animacja kolo.gif z tekstem alternatywnym 'koło'",
    wszystkie(
        html_atrybut("kolo.html", "img", "src", "kolo.gif"),
        html_atrybut("kolo.html", "img[src='kolo.gif']", "alt", "koło", tolerancyjnie=True),
    ),
)
kryterium(
    "R.2.9",
    "Na kolo.html paragraf 'Pole koła: P = Π * r²' (znak Π, potęga w indeksie górnym)",
    ktorykolwiek(
        html_tekst("kolo.html", "p:has(sup)", re.compile(r"Pole ko[łl]a:? ?P ?= ?[Ππ∏] ?\* ?r ?2", re.I)),
        html_tekst("kolo.html", "p", re.compile(r"Pole ko[łl]a:? ?P ?= ?[Ππ∏] ?\* ?r ?²", re.I)),
    ),
)

# R.3 Działanie witryny internetowej
recznie("R.3.1", "Układ bloków w przeglądarce zgodny z ilustracją 4 w arkuszu")
kryterium(
    "R.3.2",
    "Działające połączenie z styl.css, formatowanie jedynie z tego arkusza",
    ktorykolwiek(
        html_arkusz_css("index.html", "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
        html_arkusz_css("kolo.html", "styl.css", tylko_zewnetrzny=True, sprawdz_selektory=True),
    ),
)
kryterium(
    "R.3.3",
    "Odnośnik 'Prostokąt i trójkąt' -> index.html, 'Okrąg i koło' -> kolo.html",
    ktorykolwiek(
        wszystkie(
            html_link("index.html", href="index.html", tekst="Prostokąt i trójkąt"),
            html_link("index.html", href="kolo.html", tekst="Okrąg i koło"),
        ),
        wszystkie(
            html_link("kolo.html", href="index.html", tekst="Prostokąt i trójkąt"),
            html_link("kolo.html", href="kolo.html", tekst="Okrąg i koło"),
        ),
    ),
)
kryterium(
    "R.3.4",
    "Dla grafiki 1m.bmp / 2m.bmp zdefiniowane zdarzenie kliknięcia uruchamiające skrypt",
    wszystkie(
        html_zdarzenie("index.html", "img[src='1m.bmp'], img[src='2m.bmp']", "onclick"),
        js_funkcja("index.html"),
    ),
)
kryterium(
    "R.3.5",
    "Dla przycisku Oblicz zdefiniowane zdarzenie kliknięcia uruchamiające skrypt",
    wszystkie(
        html_zdarzenie("index.html", "button, input[type='button'], input[type='submit']", "onclick"),
        js_funkcja("index.html"),
    ),
)


def _wspolna_klasa():
    if b_section.tag is None:
        return False, "brak bloku sekcji"
    klasy = [
        {k for img in b_section.tag.select(f"img[src$='{plik}']") for k in img.get("class", [])}
        for plik in ("1m.bmp", "2m.bmp")
    ]
    return bool(klasy[0] & klasy[1]), f"grafiki 1m.bmp i 2m.bmp nie mają tej samej klasy ({klasy[0]} i {klasy[1]})"


kryterium("R.3.6", "Do grafik 1m.bmp i 2m.bmp przypisana jest ta sama klasa (atrybut class)", _wspolna_klasa())
kryterium(
    "R.3.7",
    "Przynajmniej jedna etykieta <label for=...> powiązana z polem edycyjnym",
    ktorykolwiek(
        html_atrybut("index.html", "label", "for"),
        html_element("index.html", "label input"),
    ),
)

# R.4 Styl CSS witryny internetowej
kryterium("R.4.1", "*: font-family Garamond, serif", css("styl.css", "*", "font-family", "Garamond, serif"))
kryterium(
    "R.4.2",
    "Tło: header/footer Navy, nav/aside DodgerBlue, section SkyBlue",
    wszystkie(
        css_dla("styl.css", b_header, "background-color", "Navy"),
        css_dla("styl.css", b_footer, "background-color", "Navy"),
        css_dla("styl.css", b_nav, "background-color", "DodgerBlue"),
        css_dla("styl.css", b_aside, "background-color", "DodgerBlue"),
        css_dla("styl.css", b_section, "background-color", "SkyBlue"),
    ),
)
kryterium(
    "R.4.3",
    "Kolor czcionki biały dla header i footer",
    wszystkie(
        css_dla("styl.css", b_header, "color", "white"),
        css_dla("styl.css", b_footer, "color", "white"),
    ),
)
kryterium(
    "R.4.4",
    "Szerokość: nav i aside 35%, section 30%; wysokość: nav, section i aside 500px",
    wszystkie(
        css_dla("styl.css", b_nav, "width", "35%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_aside, "width", "35%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_section, "width", "30%", akceptuj_flex_grid=True),
        css_dla("styl.css", b_nav, "height", "500px"),
        css_dla("styl.css", b_section, "height", "500px"),
        css_dla("styl.css", b_aside, "height", "500px"),
    ),
)
kryterium(
    "R.4.5",
    "text-align center dla header, footer, section i selektora h3",
    wszystkie(
        css_dla("styl.css", b_header, "text-align", "center"),
        css_dla("styl.css", b_footer, "text-align", "center"),
        css_dla("styl.css", b_section, "text-align", "center"),
        css("styl.css", "h3", "text-align", "center"),
    ),
)
kryterium(
    "R.4.6",
    "padding 5px dla header/footer, margin 10px dla pola edycyjnego i przycisku",
    wszystkie(
        css_dla("styl.css", b_header, "padding", "5px"),
        css_dla("styl.css", b_footer, "padding", "5px"),
        css_dla("styl.css", "index.html", "margin", "10px", selektor_html="aside input, aside button", wszystkie=True),
    ),
)
kryterium(
    "R.4.7",
    "letter-spacing 3px dla header i footer",
    wszystkie(
        css_dla("styl.css", b_header, "letter-spacing", "3px"),
        css_dla("styl.css", b_footer, "letter-spacing", "3px"),
    ),
)
kryterium("R.4.8", "Selektor p: font-size 150%", css("styl.css", "p", "font-size", "150%"))
kryterium(
    "R.4.9",
    "Pseudoelement h3::first-letter: font-size 200%",
    css("styl.css", ("h3::first-letter", "h3:first-letter"), "font-size", "200%"),
)
kryterium(
    "R.4.10",
    "Klasa grafik 1m.bmp/2m.bmp: box-shadow 5px 5px 10px DimGray, border-radius 10px, margin 5px, cursor pointer",
    wszystkie(
        css_dla("styl.css", "index.html", "box-shadow", "5px 5px 10px DimGray", selektor_html="img[src='1m.bmp']", zakaz_id=True),
        css_dla("styl.css", "index.html", "border-radius", "10px", selektor_html="img[src='1m.bmp']", zakaz_id=True),
        css_dla("styl.css", "index.html", "margin", "5px", selektor_html="img[src='1m.bmp']", zakaz_id=True),
        css_dla("styl.css", "index.html", "cursor", "pointer", selektor_html="img[src='1m.bmp']", zakaz_id=True),
        css_dla("styl.css", "index.html", "box-shadow", "5px 5px 10px DimGray", selektor_html="img[src='2m.bmp']", zakaz_id=True),
        css_dla("styl.css", "index.html", "border-radius", "10px", selektor_html="img[src='2m.bmp']", zakaz_id=True),
        css_dla("styl.css", "index.html", "margin", "5px", selektor_html="img[src='2m.bmp']", zakaz_id=True),
        css_dla("styl.css", "index.html", "cursor", "pointer", selektor_html="img[src='2m.bmp']", zakaz_id=True),
    ),
)

# R.5 Skrypt JavaScript
kryterium(
    "R.5.1",
    "Skrypt JS podpięty do index.html i zawiera instrukcje JavaScript",
    wszystkie(html_skrypt("index.html"), js_istnieje("index.html")),
)
recznie("R.5.2", "Po kliknięciu w obraz 1m.bmp duży obraz zmieniany jest na 1d.bmp (trójkąt)")
recznie("R.5.3", "Po kliknięciu w obraz 2m.bmp duży obraz zmieniany jest na 2d.bmp (prostokąt)")
kryterium(
    "R.5.4",
    "Skrypt 2 pobiera dane z dwóch pól edycyjnych (.value)",
    js_zawiera("index.html", r"\.value.*\.value", regex=True),
)
recznie("R.5.5", "Po wybraniu grafiki trójkąta skrypt liczy pole trójkąta (a * h / 2)")
recznie("R.5.6", "Po wybraniu grafiki prostokąta skrypt liczy pole prostokąta (a * b)")
recznie("R.5.7", "Wynik obliczeń jest wyświetlany pod przyciskiem Oblicz")
recznie("R.5.8", "Zastosowana zmienna/funkcja oraz znaczące nazewnictwo (PL lub EN)")

kryterium("Pliki", "Plik przeglądarka.txt istnieje i nie jest pusty", przegladarka_ok())

wynik()
