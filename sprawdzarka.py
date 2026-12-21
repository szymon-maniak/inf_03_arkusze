"""Wspólny moduł sprawdzający rozwiązania egzaminów INF.03 / EE.09 / E.14."""

import atexit
import http.cookiejar
from decimal import Decimal
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from bs4 import BeautifulSoup, Doctype, Tag
from PIL import Image, ImageChops
import pymysql

# Ustawienia połączenia z bazą MySQL / MariaDB
DB_HOST = "localhost"
DB_PORT = 3306
DB_USER = "root"
DB_PASS = ""

# Kolory w terminalu
_KOLORY = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
_ZIELONY = "\033[32m" if _KOLORY else ""
_CZERWONY = "\033[31m" if _KOLORY else ""
_ZOLTY = "\033[33m" if _KOLORY else ""
_POGRUB = "\033[1m" if _KOLORY else ""
_RESET = "\033[0m" if _KOLORY else ""

# Pełna mapa standardowych nazw kolorów CSS (CSS Color 4)
_KOLORY_CSS = {
    "aliceblue": (240, 248, 255), "antiquewhite": (250, 235, 215), "aqua": (0, 255, 255),
    "aquamarine": (127, 255, 212), "azure": (240, 255, 255), "beige": (245, 245, 220),
    "bisque": (255, 228, 196), "black": (0, 0, 0), "blanchedalmond": (255, 235, 205),
    "blue": (0, 0, 255), "blueviolet": (138, 43, 226), "brown": (165, 42, 42),
    "burlywood": (222, 184, 135), "cadetblue": (95, 158, 160), "chartreuse": (127, 255, 0),
    "chocolate": (210, 105, 30), "coral": (255, 127, 80), "cornflowerblue": (100, 149, 237),
    "cornsilk": (255, 248, 220), "crimson": (220, 20, 60), "cyan": (0, 255, 255),
    "darkblue": (0, 0, 139), "darkcyan": (0, 139, 139), "darkgoldenrod": (184, 134, 11),
    "darkgray": (169, 169, 169), "darkgreen": (0, 100, 0), "darkgrey": (169, 169, 169),
    "darkkhaki": (189, 183, 107), "darkmagenta": (139, 0, 139), "darkolivegreen": (85, 107, 47),
    "darkorange": (255, 140, 0), "darkorchid": (153, 50, 204), "darkred": (139, 0, 0),
    "darksalmon": (233, 150, 122), "darkseagreen": (143, 188, 143), "darkslateblue": (72, 61, 139),
    "darkslategray": (47, 79, 79), "darkslategrey": (47, 79, 79), "darkturquoise": (0, 206, 209),
    "darkviolet": (148, 0, 211), "deeppink": (255, 20, 147), "deepskyblue": (0, 191, 255),
    "dimgray": (105, 105, 105), "dimgrey": (105, 105, 105), "dodgerblue": (30, 144, 255),
    "firebrick": (178, 34, 34), "floralwhite": (255, 250, 240), "forestgreen": (34, 139, 34),
    "fuchsia": (255, 0, 255), "gainsboro": (220, 220, 220), "ghostwhite": (248, 248, 255),
    "gold": (255, 215, 0), "goldenrod": (218, 165, 32), "gray": (128, 128, 128),
    "green": (0, 128, 0), "greenyellow": (173, 255, 47), "grey": (128, 128, 128),
    "honeydew": (240, 255, 240), "hotpink": (255, 105, 180), "indianred": (205, 92, 92),
    "indigo": (75, 0, 130), "ivory": (255, 255, 240), "khaki": (240, 230, 140),
    "lavender": (230, 230, 250), "lavenderblush": (255, 240, 245), "lawngreen": (124, 252, 0),
    "lemonchiffon": (255, 250, 205), "lightblue": (173, 216, 230), "lightcoral": (240, 128, 128),
    "lightcyan": (224, 255, 255), "lightgoldenrodyellow": (250, 250, 210), "lightgray": (211, 211, 211),
    "lightgreen": (144, 238, 144), "lightgrey": (211, 211, 211), "lightpink": (255, 182, 193),
    "lightsalmon": (255, 160, 122), "lightseagreen": (32, 178, 170), "lightskyblue": (135, 206, 250),
    "lightslategray": (119, 136, 153), "lightslategrey": (119, 136, 153), "lightsteelblue": (176, 196, 222),
    "lightyellow": (255, 255, 224), "lime": (0, 255, 0), "limegreen": (50, 205, 50),
    "linen": (250, 240, 230), "magenta": (255, 0, 255), "maroon": (128, 0, 0),
    "mediumaquamarine": (102, 205, 170), "mediumblue": (0, 0, 205), "mediumorchid": (186, 85, 211),
    "mediumpurple": (147, 112, 219), "mediumseagreen": (60, 179, 113), "mediumslateblue": (123, 104, 238),
    "mediumspringgreen": (0, 250, 154), "mediumturquoise": (72, 209, 204), "mediumvioletred": (199, 21, 133),
    "midnightblue": (25, 25, 112), "mintcream": (245, 255, 250), "mistyrose": (255, 228, 225),
    "moccasin": (255, 228, 181), "navajowhite": (255, 222, 173), "navy": (0, 0, 128),
    "oldlace": (253, 245, 230), "olive": (128, 128, 0), "olivedrab": (107, 142, 35),
    "orange": (255, 165, 0), "orangered": (255, 69, 0), "orchid": (218, 112, 214),
    "palegoldenrod": (238, 232, 170), "palegreen": (152, 251, 152), "paleturquoise": (175, 238, 238),
    "palevioletred": (219, 112, 147), "papayawhip": (255, 239, 213), "peachpuff": (255, 218, 185),
    "peru": (205, 133, 63), "pink": (255, 192, 203), "plum": (221, 160, 221),
    "powderblue": (176, 224, 230), "purple": (128, 0, 128), "rebeccapurple": (102, 51, 153),
    "red": (255, 0, 0), "rosybrown": (188, 143, 143), "royalblue": (65, 105, 225),
    "saddlebrown": (139, 69, 19), "salmon": (250, 128, 114), "sandybrown": (244, 164, 96),
    "seagreen": (46, 139, 87), "seashell": (255, 245, 238), "sienna": (160, 82, 45),
    "silver": (192, 192, 192), "skyblue": (135, 206, 235), "slateblue": (106, 90, 205),
    "slategray": (112, 128, 144), "slategrey": (112, 128, 144), "snow": (255, 250, 250),
    "springgreen": (0, 255, 127), "steelblue": (70, 130, 180), "tan": (210, 180, 140),
    "teal": (0, 128, 128), "thistle": (216, 191, 216), "tomato": (255, 99, 71),
    "turquoise": (64, 224, 208), "violet": (238, 130, 238), "wheat": (245, 222, 179),
    "white": (255, 255, 255), "whitesmoke": (245, 245, 245), "yellow": (255, 255, 0),
    "yellowgreen": (154, 205, 50),
}

_POLSKIE = str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ")
_STYLE_BORDER = {"none", "hidden", "dotted", "dashed", "solid", "double", "groove", "ridge", "inset", "outset"}
_TAGI_BLOKOWE = {"header", "nav", "main", "section", "article", "aside", "footer", "div"}


class Strona:
    """Wynik wczytania strony HTML lub odpowiedzi serwera PHP."""

    def __init__(self, nazwa, html, kod_http=200, bledy_php=None, surowy_kod=None):
        self.nazwa = nazwa
        self.html = html
        self.kod_http = kod_http
        self.bledy_php = bledy_php or []
        self.surowy_kod = surowy_kod if surowy_kod is not None else html
        self.soup = BeautifulSoup(html, "html.parser")


class ElementRef:
    """Wskaźnik na konkretny element (blok) w drzewie DOM danej strony."""

    def __init__(self, strona, tag, opis=""):
        self.strona = strona
        self.tag = tag
        self.opis = opis


class _Stan:
    def __init__(self):
        self.egzamin = ""
        self.folder_egzaminu = Path(".")
        self.folder_rozwiazania = Path(".")
        self.folder_materialow = Path(".")
        self.baza = None
        self.plik_kwerend = "kwerendy.txt"
        self.conn = None
        self.blad_bazy = None
        self.wyniki_zapytan = {}
        self.surowe_zapytania = {}
        self.php_proc = None
        self.php_port = None
        self.cache_stron = {}
        self.cache_css = {}
        self.cookies = None
        self.css_media = {}
        self.spelnione = 0
        self.niespelnione = 0
        self.reczne = 0
        self.strony_php = 0
        self.bledy_php_stron = {}
        self.php_ok_wywolane = False


_stan = _Stan()


def _posprzataj():
    if _stan.php_proc is not None:
        try:
            _stan.php_proc.terminate()
            _stan.php_proc.wait(timeout=3)
        except Exception:
            try:
                _stan.php_proc.kill()
            except Exception:
                pass
        _stan.php_proc = None
        _stan.php_port = None
    if _stan.conn is not None:
        try:
            _stan.conn.close()
        except Exception:
            pass
        _stan.conn = None


atexit.register(_posprzataj)


# ---------------------------------------------------------------------------
# Pomocniki ogólne i kombinatory
# ---------------------------------------------------------------------------

def _wynik_norm(w):
    if isinstance(w, tuple):
        return bool(w[0]), str(w[1]) if len(w) > 1 else ""
    return bool(w), ""


def wszystkie(*warunki):
    """Zwraca True, jeśli wszystkie przekazane warunki są spełnione."""
    bledy = []
    for w in warunki:
        ok, powod = _wynik_norm(w)
        if not ok:
            bledy.append(powod or "warunek niespełniony")
    if not bledy:
        return True, ""
    return False, "; ".join(bledy)


def ktorykolwiek(*warunki):
    """Zwraca True, jeśli przynajmniej jeden warunek jest spełniony."""
    bledy = []
    for w in warunki:
        ok, powod = _wynik_norm(w)
        if ok:
            return True, ""
        if powod:
            bledy.append(powod)
    if not bledy:
        return False, "żaden z wariantów nie został spełniony"
    return False, " lub ".join(bledy)


def nie_(warunek, powod="warunek nie powinien być spełniony"):
    ok, _ = _wynik_norm(warunek)
    return (not ok), ("" if not ok else powod)


def normalizuj_tekst(tekst, usun_cudzyslowy=True):
    """Normalizuje tekst zgodnie z tolerancją komisji (bez wielkości liter, diakrytyków, nadmiarowych spacji)."""
    if tekst is None:
        return ""
    s = str(tekst).replace("\xa0", " ").translate(_POLSKIE).lower()
    if usun_cudzyslowy:
        s = re.sub(r'["\'„”«»`]', "", s)
    return re.sub(r"\s+", " ", s).strip()


def _sciezka_rozwiazania(nazwa):
    return _stan.folder_rozwiazania / nazwa


def _istnieje_dokladnie(baza_dir, wzgledna):
    """Sprawdza istnienie pliku z zachowaniem wielkości liter (także na macOS)."""
    czesci = Path(wzgledna).parts
    aktualny = Path(baza_dir)
    for czesc in czesci:
        if not aktualny.is_dir():
            return False
        try:
            wpisy = os.listdir(aktualny)
        except OSError:
            return False
        wpisy_nfc = {unicodedata.normalize("NFC", w) for w in wpisy}
        if unicodedata.normalize("NFC", czesc) not in wpisy_nfc:
            return False
        aktualny = aktualny / czesc
    return aktualny.exists()


def _czytaj_tekst(sciezka):
    for enc in ("utf-8-sig", "utf-8", "cp1250", "iso-8859-2", "latin1"):
        try:
            return Path(sciezka).read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    return Path(sciezka).read_text(encoding="utf-8", errors="replace")


# ---------------------------------------------------------------------------
# Inicjalizacja sesji, raportowanie kryteriów i podsumowanie
# ---------------------------------------------------------------------------

def start(
    egzamin,
    baza=None,
    plik_kwerend="kwerendy.txt",
    import_sql=None,
    uzytkownicy=None,
    czysc_tabele=None,
    uruchom_kwerendy=True,
):
    """Inicjuje sprawdzanie egzaminu: znajduje folder rozwiązania, przygotowuje bazę i wykonuje kwerendy."""
    _posprzataj()
    _stan.__init__()
    _stan.egzamin = egzamin
    _stan.baza = baza
    _stan.plik_kwerend = plik_kwerend

    if sys.argv and sys.argv[0]:
        _stan.folder_egzaminu = Path(sys.argv[0]).resolve().parent
    else:
        _stan.folder_egzaminu = Path.cwd()

    wersja = sys.argv[1] if len(sys.argv) > 1 else "rozwiazanie"
    kandydat = Path(wersja)
    if kandydat.is_absolute():
        _stan.folder_rozwiazania = kandydat
    else:
        _stan.folder_rozwiazania = _stan.folder_egzaminu / wersja
    _stan.folder_materialow = _stan.folder_egzaminu / "materialy"

    if not _stan.folder_rozwiazania.is_dir():
        print(f"{_CZERWONY}Błąd: nie znaleziono folderu rozwiązania: {_stan.folder_rozwiazania}{_RESET}")
        sys.exit(1)

    print(f"{_POGRUB}=== {egzamin} ({_stan.folder_rozwiazania.name}) ==={_RESET}")

    if baza:
        _przygotuj_baze(baza, import_sql, uzytkownicy, czysc_tabele)
        _wczytaj_i_wykonaj_kwerendy(plik_kwerend, uruchom_kwerendy)


def kryterium(kod, opis, wynik_sprawdzenia):
    """Zapisuje i wypisuje wynik automatycznego sprawdzenia jednego kryterium."""
    ok, powod = _wynik_norm(wynik_sprawdzenia)
    if ok:
        _stan.spelnione += 1
        print(f"{_ZIELONY}✓{_RESET} {kod:<7} {opis}")
    else:
        _stan.niespelnione += 1
        szczegol = f" — {powod}" if powod else ""
        print(f"{_CZERWONY}✗{_RESET} {kod:<7} {opis}{_CZERWONY}{szczegol}{_RESET}")


def recznie(kod, opis):
    """Oznacza kryterium do sprawdzenia ręcznego."""
    _stan.reczne += 1
    print(f"{_ZOLTY}?{_RESET} {kod:<7} {opis} {_ZOLTY}(do sprawdzenia ręcznie){_RESET}")


def wynik():
    """Zamyka serwer PHP oraz połączenie z bazą, wypisuje podsumowanie i kończy program kodem 0 lub 1."""
    if _stan.strony_php and not _stan.php_ok_wywolane:
        if _stan.bledy_php_stron:
            lista = "; ".join(f"{n}: {', '.join(b[:3])}" for n, b in _stan.bledy_php_stron.items())
            kryterium("PHP", "PHP: brak błędów i ostrzeżeń na stronach", (False, lista))
        else:
            kryterium("PHP", "PHP: brak błędów i ostrzeżeń na stronach", True)
    _posprzataj()
    print("-" * 60)
    print(
        f"Podsumowanie: "
        f"{_ZIELONY}{_stan.spelnione} spełnionych{_RESET}, "
        f"{_CZERWONY}{_stan.niespelnione} niespełnionych{_RESET}, "
        f"{_ZOLTY}{_stan.reczne} do sprawdzenia ręcznie{_RESET}"
    )
    sys.exit(0 if _stan.niespelnione == 0 else 1)


# ---------------------------------------------------------------------------
# Pliki
# ---------------------------------------------------------------------------

def plik_istnieje(nazwa, niepusty=False):
    if not _istnieje_dokladnie(_stan.folder_rozwiazania, nazwa):
        return False, f"brak pliku {nazwa}"
    sciezka = _sciezka_rozwiazania(nazwa)
    if not sciezka.is_file():
        return False, f"{nazwa} nie jest plikiem"
    if niepusty:
        try:
            if sciezka.stat().st_size == 0 or not _czytaj_tekst(sciezka).strip():
                return False, f"plik {nazwa} jest pusty"
        except OSError as e:
            return False, f"nie można odczytać pliku {nazwa}: {e}"
    return True, ""


def pliki_istnieja(*nazwy):
    return wszystkie(*(plik_istnieje(n) for n in nazwy))


def przegladarka_ok(nazwa="przeglądarka.txt"):
    return plik_istnieje(nazwa, niepusty=True)


def plik_zawiera(nazwa, wzorzec, regex=False, bez_wielkosci=True):
    ok, powod = plik_istnieje(nazwa)
    if not ok:
        return False, powod
    tresc = _czytaj_tekst(_sciezka_rozwiazania(nazwa))
    if regex:
        flagi = re.IGNORECASE | re.DOTALL if bez_wielkosci else re.DOTALL
        if re.search(wzorzec, tresc, flagi):
            return True, ""
        return False, f"w pliku {nazwa} brak dopasowania wzorca {wzorzec!r}"
    if bez_wielkosci:
        if wzorzec.lower() in tresc.lower():
            return True, ""
    elif wzorzec in tresc:
        return True, ""
    return False, f"w pliku {nazwa} brak tekstu {wzorzec!r}"


def eksport_sql(nazwa, tabele=None):
    ok, powod = plik_istnieje(nazwa, niepusty=True)
    if not ok:
        return False, powod
    tresc = _czytaj_tekst(_sciezka_rozwiazania(nazwa))
    if tabele:
        brak = []
        for tab in tabele:
            if not re.search(rf"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?`?{re.escape(tab)}`?\b", tresc, re.I):
                brak.append(tab)
        if brak:
            return False, f"w pliku {nazwa} brak definicji tabel: {', '.join(brak)}"
    return True, ""


# ---------------------------------------------------------------------------
# SQL (MySQL / MariaDB)
# ---------------------------------------------------------------------------

def _podziel_sql(tekst):
    """Dzieli skrypt SQL na osobne instrukcje z uwzględnieniem stringów, komentarzy i DELIMITER."""
    instrukcje = []
    bufor = []
    delimiter = ";"
    i = 0
    n = len(tekst)
    w_apostrofie = False
    w_cudzyslowie = False
    w_backticku = False

    while i < n:
        ch = tekst[i]
        nast = tekst[i + 1] if i + 1 < n else ""

        if not (w_apostrofie or w_cudzyslowie or w_backticku):
            # Dyrektywa DELIMITER na początku linii
            if (i == 0 or tekst[i - 1] == "\n") and tekst[i:i + 9].upper() == "DELIMITER":
                koniec_linii = tekst.find("\n", i)
                if koniec_linii == -1:
                    koniec_linii = n
                linia = tekst[i:koniec_linii].strip()
                czesci = linia.split(None, 1)
                if len(czesci) == 2 and czesci[1].strip():
                    delimiter = czesci[1].strip()
                i = koniec_linii + 1
                continue

            # Komentarze jednoliniowe -- lub #
            if (ch == "-" and nast == "-" and (i + 2 >= n or tekst[i + 2] in " \t\r\n")) or ch == "#":
                koniec = tekst.find("\n", i)
                i = n if koniec == -1 else koniec + 1
                continue

            # Komentarze blokowe /* ... */ (zachowujemy /*! ... */ z phpMyAdmin, pomijamy /*M!999999...*/)
            if ch == "/" and nast == "*":
                koniec = tekst.find("*/", i + 2)
                if koniec == -1:
                    break
                komentarz = tekst[i:koniec + 2]
                if komentarz.startswith("/*!") and not komentarz.startswith("/*M!999999"):
                    bufor.append(komentarz)
                i = koniec + 2
                continue

            # Koniec instrukcji (delimiter)
            if tekst.startswith(delimiter, i):
                sql = "".join(bufor).strip()
                if sql:
                    instrukcje.append(sql)
                bufor = []
                i += len(delimiter)
                continue

        if ch == "\\" and (w_apostrofie or w_cudzyslowie) and i + 1 < n:
            bufor.append(ch)
            bufor.append(nast)
            i += 2
            continue
        if ch == "'" and not (w_cudzyslowie or w_backticku):
            w_apostrofie = not w_apostrofie
        elif ch == '"' and not (w_apostrofie or w_backticku):
            w_cudzyslowie = not w_cudzyslowie
        elif ch == "`" and not (w_apostrofie or w_cudzyslowie):
            w_backticku = not w_backticku

        bufor.append(ch)
        i += 1

    reszta = "".join(bufor).strip()
    if reszta:
        instrukcje.append(reszta)
    return instrukcje


def _przygotuj_baze(baza, import_sql, uzytkownicy, czysc_tabele):
    try:
        conn = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASS,
            charset="utf8mb4",
            autocommit=True,
        )
    except Exception as e:
        _stan.blad_bazy = f"brak połączenia z MySQL ({DB_USER}@{DB_HOST}:{DB_PORT}): {e}"
        return

    _stan.conn = conn
    with conn.cursor() as cur:
        # Zgodność kolacji MariaDB 11+/13 z XAMPP (MariaDB 10.4): uca1400_ai_ci traktuje Ł == L
        try:
            cur.execute("SET SESSION character_set_collations = 'utf8mb3=utf8mb3_unicode_ci,utf8mb4=utf8mb4_unicode_ci'")
        except Exception:
            pass

        # Usuwanie użytkowników tworzonych przez kwerendy, aby CREATE USER działał powtarzalnie
        if uzytkownicy:
            lista_u = [uzytkownicy] if isinstance(uzytkownicy, str) else list(uzytkownicy)
            for u in lista_u:
                if "@" in u:
                    nazwa_u, host_u = u.split("@", 1)
                    cur.execute(f"DROP USER IF EXISTS %s@%s", (nazwa_u, host_u))
                else:
                    cur.execute("DROP USER IF EXISTS %s@'localhost'", (u,))
                    cur.execute("DROP USER IF EXISTS %s@'%%'", (u,))

        cur.execute(f"DROP DATABASE IF EXISTS `{baza}`")
        cur.execute(f"CREATE DATABASE `{baza}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        cur.execute(f"USE `{baza}`")

        # Wybór plików SQL do zaimportowania
        pliki_do_importu = []
        if import_sql is None:
            if _stan.folder_materialow.is_dir():
                pliki_do_importu = sorted(_stan.folder_materialow.glob("*.sql"))
        elif import_sql is False or import_sql == []:
            pliki_do_importu = []
        else:
            lista_imp = [import_sql] if isinstance(import_sql, (str, Path)) else list(import_sql)
            for p in lista_imp:
                p_path = Path(p)
                if p_path.is_absolute():
                    pliki_do_importu.append(p_path)
                elif (_stan.folder_egzaminu / p_path).is_file():
                    pliki_do_importu.append(_stan.folder_egzaminu / p_path)
                elif (_stan.folder_materialow / p_path).is_file():
                    pliki_do_importu.append(_stan.folder_materialow / p_path)
                elif (_stan.folder_rozwiazania / p_path).is_file():
                    pliki_do_importu.append(_stan.folder_rozwiazania / p_path)

        for plik_sql in pliki_do_importu:
            tresc = _czytaj_tekst(plik_sql)
            for stmt in _podziel_sql(tresc):
                if stmt.strip():
                    try:
                        cur.execute(stmt)
                    except Exception as e:
                        _stan.blad_bazy = f"błąd importu {plik_sql.name}: {e}"
                        return
            conn.commit()
            cur.execute("SET AUTOCOMMIT = 1")
            cur.execute(f"USE `{baza}`")

        if czysc_tabele:
            lista_tab = [czysc_tabele] if isinstance(czysc_tabele, str) else list(czysc_tabele)
            for tab in lista_tab:
                cur.execute(f"DELETE FROM `{tab}`")
            conn.commit()


def _parsuj_plik_kwerend(tresc):
    """Parsuje plik kwerendy.txt / baza.txt / zapytania.txt na słownik {nr: sql}."""
    naglowek_re = re.compile(
        r"^\s*(?:--\s*)?(?:zapytanie|kwerenda|zadanie|kw\.?)\s*(\d+)\s*[:.)-]\s*(.*)$",
        re.IGNORECASE,
    )
    numer_re = re.compile(r"^\s*(\d+)\s*[.):-]\s*(.+)$")

    zapytania = {}
    biezacy_nr = None
    linie_biezace = []

    def zapisz():
        if biezacy_nr is not None:
            sql = "\n".join(linie_biezace).strip()
            if sql:
                zapytania[biezacy_nr] = sql

    for linia in tresc.splitlines():
        m = naglowek_re.match(linia)
        if not m and biezacy_nr is None:
            m = numer_re.match(linia)
        elif not m:
            m_num = numer_re.match(linia)
            if m_num and re.match(
                r"^(SELECT|INSERT|UPDATE|DELETE|CREATE|ALTER|DROP|GRANT|REVOKE|SHOW|USE)\b",
                m_num.group(2).strip(),
                re.I,
            ):
                m = m_num
        if m:
            zapisz()
            biezacy_nr = int(m.group(1))
            reszta = m.group(2).strip()
            linie_biezace = [reszta] if reszta else []
        else:
            if biezacy_nr is not None and linia.strip():
                linie_biezace.append(linia)

    zapisz()
    return zapytania


def _wczytaj_i_wykonaj_kwerendy(plik_kwerend, uruchom_kwerendy):
    nazwy = [plik_kwerend] if isinstance(plik_kwerend, str) else list(plik_kwerend)
    znaleziony = None
    for n in nazwy:
        if _istnieje_dokladnie(_stan.folder_rozwiazania, n):
            znaleziony = _sciezka_rozwiazania(n)
            _stan.plik_kwerend = n
            break
    if znaleziony is None:
        return

    tresc = _czytaj_tekst(znaleziony)
    zapytania = _parsuj_plik_kwerend(tresc)
    _stan.surowe_zapytania = zapytania

    if not uruchom_kwerendy or _stan.conn is None or _stan.blad_bazy:
        return

    for nr in sorted(zapytania.keys()):
        sql_blok = zapytania[nr]
        instrukcje = _podziel_sql(sql_blok)
        if not instrukcje:
            _stan.wyniki_zapytan[nr] = {
                "sql": sql_blok, "ok": False, "blad": "puste zapytanie",
                "wiersze": [], "kolumny": [], "zmieniono": 0,
            }
            continue

        ostatnie_wiersze = []
        ostatnie_kolumny = []
        suma_zmian = 0
        blad = None
        with _stan.conn.cursor() as cur:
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
        _stan.conn.commit()
        _stan.wyniki_zapytan[nr] = {
            "sql": sql_blok,
            "ok": blad is None,
            "blad": blad,
            "wiersze": ostatnie_wiersze,
            "kolumny": ostatnie_kolumny,
            "zmieniono": suma_zmian,
        }


def wykonaj_sql(sql):
    """Wykonuje pomocniczą instrukcję SQL na bieżącej bazie (np. czyszczenie tabeli przed testem PHP)."""
    if _stan.conn is None or _stan.blad_bazy:
        return False
    with _stan.conn.cursor() as cur:
        for stmt in _podziel_sql(sql):
            cur.execute(stmt)
    _stan.conn.commit()
    return True


def _porownaj_wartosc_sql(aktualna, oczekiwana):
    if oczekiwana is None:
        return True
    if isinstance(oczekiwana, (int, float, Decimal)):
        try:
            a = float(aktualna)
            o = float(oczekiwana)
            return abs(a - o) < 1e-6
        except (TypeError, ValueError):
            return False
    return normalizuj_tekst(aktualna, usun_cudzyslowy=False) == normalizuj_tekst(oczekiwana, usun_cudzyslowy=False)


def _porownaj_wiersz_sql(wiersz, oczekiwany):
    if len(wiersz) != len(oczekiwany):
        return False
    return all(_porownaj_wartosc_sql(a, o) for a, o in zip(wiersz, oczekiwany))


def kwerendy_istnieja(min_zapytan=1, nazwa=None):
    plik = nazwa or _stan.plik_kwerend
    ok, powod = plik_istnieje(plik, niepusty=True)
    if not ok:
        return False, powod
    if nazwa and nazwa != _stan.plik_kwerend:
        zap = _parsuj_plik_kwerend(_czytaj_tekst(_sciezka_rozwiazania(nazwa)))
    else:
        zap = _stan.surowe_zapytania
    if len(zap) < min_zapytan:
        return False, f"w pliku {plik} znaleziono {len(zap)} zapytań, oczekiwano min. {min_zapytan}"
    return True, ""


def zapytanie(
    nr,
    wierszy=None,
    min_wierszy=None,
    kolumn=None,
    nazwy_kolumn=None,
    wartosc=None,
    pierwszy_wiersz=None,
    zawiera_wiersz=None,
    wszystkie_wiersze=None,
    kolejnosc=True,
    tylko_male=None,
    warunek_wierszy=None,
    sql_zawiera=None,
):
    """Sprawdza wynik zapytania o numerze `nr` z pliku z kwerendami."""
    if _stan.blad_bazy:
        return False, _stan.blad_bazy
    if nr not in _stan.wyniki_zapytan:
        return False, f"brak zapytania {nr} w pliku {_stan.plik_kwerend}"

    w = _stan.wyniki_zapytan[nr]
    if not w["ok"]:
        return False, f"zapytanie {nr} zakończyło się błędem SQL: {w['blad']}"

    wiersze = w["wiersze"]
    kolumny_out = w["kolumny"]

    if sql_zawiera is not None:
        wzorce = [sql_zawiera] if isinstance(sql_zawiera, str) else list(sql_zawiera)
        for wz in wzorce:
            if not re.search(wz, w["sql"], re.IGNORECASE | re.DOTALL):
                return False, f"zapytanie {nr} nie zawiera wymaganego fragmentu {wz!r}"

    if wierszy is not None and len(wiersze) != wierszy:
        return False, f"zapytanie {nr} zwróciło {len(wiersze)} wierszy, oczekiwano {wierszy}"

    if min_wierszy is not None and len(wiersze) < min_wierszy:
        return False, f"zapytanie {nr} zwróciło {len(wiersze)} wierszy, oczekiwano min. {min_wierszy}"

    if kolumn is not None and len(kolumny_out) != kolumn:
        return False, f"zapytanie {nr} zwróciło {len(kolumny_out)} kolumn, oczekiwano {kolumn}"

    if nazwy_kolumn is not None:
        if isinstance(nazwy_kolumn, dict):
            for idx, ocz in nazwy_kolumn.items():
                if idx >= len(kolumny_out):
                    return False, f"zapytanie {nr} nie ma kolumny o indeksie {idx}"
                if normalizuj_tekst(kolumny_out[idx]) != normalizuj_tekst(ocz):
                    return False, f"zapytanie {nr}: kolumna {idx} ma nazwę {kolumny_out[idx]!r}, oczekiwano {ocz!r}"
        else:
            if len(kolumny_out) != len(nazwy_kolumn):
                return False, f"zapytanie {nr} ma {len(kolumny_out)} kolumn, oczekiwano {len(nazwy_kolumn)}"
            for idx, ocz in enumerate(nazwy_kolumn):
                if ocz is not None and normalizuj_tekst(kolumny_out[idx]) != normalizuj_tekst(ocz):
                    return False, f"zapytanie {nr}: kolumna {idx} ma nazwę {kolumny_out[idx]!r}, oczekiwano {ocz!r}"

    if wartosc is not None:
        if len(wiersze) != 1 or len(wiersze[0]) != 1:
            return False, f"zapytanie {nr} powinno zwrócić 1 wartość, zwróciło {len(wiersze)}x{len(wiersze[0]) if wiersze else 0}"
        if not _porownaj_wartosc_sql(wiersze[0][0], wartosc):
            return False, f"zapytanie {nr} zwróciło {wiersze[0][0]!r}, oczekiwano {wartosc!r}"

    if pierwszy_wiersz is not None:
        if not wiersze:
            return False, f"zapytanie {nr} nie zwróciło żadnego wiersza"
        if not _porownaj_wiersz_sql(wiersze[0], pierwszy_wiersz):
            return False, f"zapytanie {nr}: pierwszy wiersz to {wiersze[0]}, oczekiwano {pierwszy_wiersz}"

    if zawiera_wiersz is not None:
        lista_ocz = [zawiera_wiersz] if not isinstance(zawiera_wiersz, list) else zawiera_wiersz
        for ocz in lista_ocz:
            if not any(_porownaj_wiersz_sql(row, ocz) for row in wiersze):
                return False, f"zapytanie {nr}: w wyniku brak wiersza {ocz}"

    if wszystkie_wiersze is not None:
        if len(wiersze) != len(wszystkie_wiersze):
            return False, f"zapytanie {nr} zwróciło {len(wiersze)} wierszy, oczekiwano {len(wszystkie_wiersze)}"
        if kolejnosc:
            for i, (r, o) in enumerate(zip(wiersze, wszystkie_wiersze), start=1):
                if not _porownaj_wiersz_sql(r, o):
                    return False, f"zapytanie {nr}: wiersz {i} to {r}, oczekiwano {o}"
        else:
            pozostale = list(wiersze)
            for o in wszystkie_wiersze:
                dopasowany = next((j for j, r in enumerate(pozostale) if _porownaj_wiersz_sql(r, o)), None)
                if dopasowany is None:
                    return False, f"zapytanie {nr}: w wyniku brak wiersza {o}"
                pozostale.pop(dopasowany)

    if tylko_male is not None and tylko_male is not False:
        kol_idx = 0 if tylko_male is True else int(tylko_male)
        for r in wiersze:
            val = str(r[kol_idx])
            if val != val.lower():
                return False, f"zapytanie {nr}: wartość {val!r} nie jest zapisana małymi literami"

    if warunek_wierszy is not None:
        ok_w, powod_w = _wynik_norm(warunek_wierszy(wiersze))
        if not ok_w:
            return False, f"zapytanie {nr}: {powod_w or 'wynik nie spełnia warunku'}"

    return True, ""


def sql_sprawdz(
    zapytanie_sql,
    wierszy=None,
    min_wierszy=None,
    wartosc=None,
    zawiera_wiersz=None,
    warunek_wierszy=None,
):
    """Wykonuje zapytanie sprawdzające na bieżącym stanie bazy danych."""
    if _stan.blad_bazy:
        return False, _stan.blad_bazy
    if _stan.conn is None:
        return False, "brak aktywnego połączenia z bazą danych"

    try:
        with _stan.conn.cursor() as cur:
            cur.execute(zapytanie_sql)
            wiersze = list(cur.fetchall()) if cur.description else []
    except Exception as e:
        return False, f"błąd zapytania kontrolnego SQL: {e}"

    if wierszy is not None and len(wiersze) != wierszy:
        return False, f"oczekiwano {wierszy} wierszy w bazie, znaleziono {len(wiersze)}"
    if min_wierszy is not None and len(wiersze) < min_wierszy:
        return False, f"oczekiwano min. {min_wierszy} wierszy w bazie, znaleziono {len(wiersze)}"
    if wartosc is not None:
        if not wiersze or not _porownaj_wartosc_sql(wiersze[0][0], wartosc):
            akt = wiersze[0][0] if wiersze else None
            return False, f"wartość w bazie to {akt!r}, oczekiwano {wartosc!r}"
    if zawiera_wiersz is not None:
        lista_ocz = [zawiera_wiersz] if not isinstance(zawiera_wiersz, list) else zawiera_wiersz
        for ocz in lista_ocz:
            if not any(_porownaj_wiersz_sql(r, ocz) for r in wiersze):
                return False, f"w bazie brak oczekiwanego wiersza {ocz}"
    if warunek_wierszy is not None:
        return _wynik_norm(warunek_wierszy(wiersze))
    return True, ""


def sql_tabela_istnieje(tabela, kolumny=None, klucz_glowny=None, klucz_obcy=None):
    """Sprawdza strukturę tabeli: istnienie, typy kolumn, klucz główny i klucz obcy."""
    if _stan.blad_bazy:
        return False, _stan.blad_bazy
    if _stan.conn is None:
        return False, "brak połączenia z bazą danych"

    with _stan.conn.cursor() as cur:
        cur.execute("SHOW TABLES LIKE %s", (tabela,))
        if not cur.fetchone():
            return False, f"tabela {tabela!r} nie istnieje"

        cur.execute(f"SHOW COLUMNS FROM `{tabela}`")
        cols = {row[0].lower(): {"typ": row[1].lower(), "key": (row[3] or "").upper()} for row in cur.fetchall()}

        if kolumny:
            for nazwa_k, ocz_typ in kolumny.items():
                klucz = nazwa_k.lower()
                if klucz not in cols:
                    return False, f"w tabeli {tabela} brak kolumny {nazwa_k!r}"
                if ocz_typ:
                    typ = cols[klucz]["typ"]
                    if ocz_typ == "int" and not re.search(r"\b(tinyint|smallint|mediumint|int|bigint|integer)\b", typ):
                        return False, f"kolumna {tabela}.{nazwa_k} ma typ {typ!r}, oczekiwano typu całkowitego"
                    elif ocz_typ == "tekst" and not re.search(r"\b(varchar|char|text|tinytext|mediumtext|longtext)\b", typ):
                        return False, f"kolumna {tabela}.{nazwa_k} ma typ {typ!r}, oczekiwano typu tekstowego"
                    elif ocz_typ == "float" and not re.search(r"\b(float|double|decimal|numeric|real)\b", typ):
                        return False, f"kolumna {tabela}.{nazwa_k} ma typ {typ!r}, oczekiwano typu zmiennoprzecinkowego"
                    elif ocz_typ not in ("int", "tekst", "float") and ocz_typ.lower() not in typ:
                        return False, f"kolumna {tabela}.{nazwa_k} ma typ {typ!r}, oczekiwano {ocz_typ!r}"

        if klucz_glowny:
            kg = klucz_glowny.lower()
            if kg not in cols or cols[kg]["key"] != "PRI":
                return False, f"kolumna {tabela}.{klucz_glowny} nie jest kluczem głównym (PRIMARY KEY)"

        if klucz_obcy:
            # klucz_obcy: (kolumna, tabela_docelowa, kolumna_docelowa)
            kol_fk, ref_tab, ref_kol = klucz_obcy
            cur.execute(
                """
                SELECT COLUMN_NAME, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME
                FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME = %s
                  AND COLUMN_NAME = %s
                  AND REFERENCED_TABLE_NAME IS NOT NULL
                """,
                (tabela, kol_fk),
            )
            fks = cur.fetchall()
            if not any(
                r[1].lower() == ref_tab.lower() and r[2].lower() == ref_kol.lower()
                for r in fks
            ):
                return False, f"brak klucza obcego {tabela}.{kol_fk} -> {ref_tab}.{ref_kol}"

    return True, ""


def sql_uzytkownik(nazwa, host=None):
    """Sprawdza, czy użytkownik MySQL istnieje w mysql.user."""
    if _stan.blad_bazy:
        return False, _stan.blad_bazy
    if _stan.conn is None:
        return False, "brak połączenia z bazą danych"

    with _stan.conn.cursor() as cur:
        if host is not None:
            cur.execute("SELECT User, Host FROM mysql.user WHERE User = %s AND Host = %s", (nazwa, host))
        else:
            cur.execute("SELECT User, Host FROM mysql.user WHERE User = %s", (nazwa,))
        if not cur.fetchone():
            h_txt = f"@{host}" if host else ""
            return False, f"użytkownik {nazwa}{h_txt} nie istnieje w bazie"
    return True, ""


def sql_uprawnienia(nazwa, uprawnienia, tabela=None, baza=None, host="localhost", tylko_te=True):
    """Sprawdza uprawnienia użytkownika przez SHOW GRANTS."""
    if _stan.blad_bazy:
        return False, _stan.blad_bazy
    if _stan.conn is None:
        return False, "brak połączenia z bazą danych"

    oczekiwane = {u.upper().strip() for u in uprawnienia}
    baza_ocz = (baza or _stan.baza or "").lower()
    tabela_ocz = tabela.lower() if tabela else None

    try:
        with _stan.conn.cursor() as cur:
            cur.execute("SHOW GRANTS FOR %s@%s", (nazwa, host))
            granty = [row[0] for row in cur.fetchall()]
    except Exception as e:
        return False, f"nie można odczytać uprawnień dla {nazwa}@{host}: {e}"

    znalezione_dla_celu = set()
    inne_obiekty = []
    for g in granty:
        m = re.match(r"GRANT\s+(.+?)\s+ON\s+(.+?)\s+TO\s+", g, re.I)
        if not m:
            continue
        privs = {p.strip().upper() for p in m.group(1).split(",")}
        if privs == {"USAGE"}:
            continue
        obiekt = m.group(2).replace("`", "").strip().lower()
        cel = f"{baza_ocz}.{tabela_ocz}" if tabela_ocz else f"{baza_ocz}.*"
        if obiekt == cel:
            znalezione_dla_celu.update(privs)
        else:
            inne_obiekty.append(f"{','.join(sorted(privs))} ON {obiekt}")

    brak = oczekiwane - znalezione_dla_celu
    if brak:
        return False, f"użytkownik {nazwa}@{host} nie ma uprawnień {', '.join(sorted(brak))} dla {tabela or baza_ocz}"
    if tylko_te:
        nadmiar = znalezione_dla_celu - oczekiwane
        if nadmiar:
            return False, f"użytkownik {nazwa}@{host} ma nadmiarowe uprawnienia: {', '.join(sorted(nadmiar))}"
        if inne_obiekty:
            return False, f"użytkownik {nazwa}@{host} ma uprawnienia do innych obiektów: {'; '.join(inne_obiekty)}"
    return True, ""


# ---------------------------------------------------------------------------
# Serwer PHP i pobieranie stron
# ---------------------------------------------------------------------------

def _znajdz_php():
    sciezka = shutil.which("php")
    if sciezka:
        return sciezka
    for kandydat in ("/opt/homebrew/bin/php", "/usr/local/bin/php", "/Applications/XAMPP/xamppfiles/bin/php"):
        if os.path.isfile(kandydat) and os.access(kandydat, os.X_OK):
            return kandydat
    return None


def _uruchom_serwer_php():
    if _stan.php_proc is not None and _stan.php_proc.poll() is None:
        return _stan.php_port, None

    php_bin = _znajdz_php()
    if not php_bin:
        return None, "nie znaleziono interpretera php w PATH"

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
    except OSError as e:
        return None, f"nie udało się zarezerwować portu dla PHP: {e}"

    try:
        proc = subprocess.Popen(
            [
                php_bin,
                "-d", "display_errors=1",
                "-d", "error_reporting=E_ALL",
                "-S", f"127.0.0.1:{port}",
                "-t", str(_stan.folder_rozwiazania),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except OSError as e:
        return None, f"nie udało się uruchomić serwera PHP: {e}"

    # Czekamy aż port zacznie przyjmować połączenia
    start_t = time.time()
    while time.time() - start_t < 5.0:
        if proc.poll() is not None:
            return None, "serwer PHP zakończył pracę zaraz po starcie"
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                _stan.php_proc = proc
                _stan.php_port = port
                return port, None
        except OSError:
            time.sleep(0.05)

    proc.terminate()
    return None, "przekroczono czas oczekiwania na uruchomienie serwera PHP"


def _wykryj_bledy_php(html):
    wzorce = [
        r"(?:<b>)?(Fatal error|Parse error|Warning|Notice|Deprecated)(?:</b>)?\s*:\s*([^\n<]+?)(?:\s+in\s+<b>[^<]+</b>|\s+in\s+\S+)",
        r"Uncaught\s+\w+Exception:\s*[^\n<]+",
    ]
    bledy = []
    for wz in wzorce:
        for m in re.finditer(wz, html, re.I):
            fragment = re.sub(r"<[^>]+>", "", m.group(0)).strip()
            if fragment not in bledy:
                bledy.append(fragment)
    return bledy


def pobierz_php(plik, get=None, post=None):
    """Pobiera wyrenderowaną stronę z tymczasowego serwera PHP (GET lub POST) i zwraca obiekt Strona."""
    sciezka = _sciezka_rozwiazania(plik)
    surowy = _czytaj_tekst(sciezka) if _istnieje_dokladnie(_stan.folder_rozwiazania, plik) else ""
    if not _istnieje_dokladnie(_stan.folder_rozwiazania, plik):
        return Strona(plik, "", kod_http=404, bledy_php=[f"brak pliku {plik}"], surowy_kod="")

    port, blad = _uruchom_serwer_php()
    if blad:
        return Strona(plik, surowy, kod_http=0, bledy_php=[blad], surowy_kod=surowy)

    url = f"http://127.0.0.1:{port}/{urllib.parse.quote(plik)}"
    if get:
        url += "?" + urllib.parse.urlencode(get)

    dane = urllib.parse.urlencode(post).encode("utf-8") if post is not None else None
    req = urllib.request.Request(url, data=dane)
    if post is not None:
        req.add_header("Content-Type", "application/x-www-form-urlencoded")

    otworz = urllib.request.urlopen
    if _stan.cookies is not None:
        otworz = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(_stan.cookies)).open

    try:
        with otworz(req, timeout=10) as resp:
            kod = resp.status
            body = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        kod = e.code
        body = e.read().decode("utf-8", errors="replace")
    except Exception as e:
        return Strona(plik, surowy, kod_http=0, bledy_php=[f"błąd połączenia z PHP: {e}"], surowy_kod=surowy)

    bledy = _wykryj_bledy_php(body)
    _stan.strony_php += 1
    if bledy:
        opis = plik + ("?" + urllib.parse.urlencode(get) if get else "") + (" (POST)" if post is not None else "")
        zapisane = _stan.bledy_php_stron.setdefault(opis, [])
        zapisane.extend(b for b in bledy if b not in zapisane)
    return Strona(plik, body, kod_http=kod, bledy_php=bledy, surowy_kod=surowy)


def wlacz_sesje():
    """Włącza obsługę ciasteczek (sesji PHP) w kolejnych pobraniach stron; wywołanie ponowne zaczyna nową, pustą sesję."""
    _stan.cookies = http.cookiejar.CookieJar()


def wyslij_formularz(plik, wartosci=None, selektor_form="form", indeks_form=0, przycisk_value=None):
    """Pobiera stronę PHP, odczytuje nazwy pól formularza i wysyła go metodą z formularza (domyślnie POST)."""
    strona = pobierz_php(plik)
    if strona.kod_http != 200:
        return strona

    formularze = strona.soup.select(selektor_form)
    if przycisk_value is not None:
        pasujacy = None
        for f in formularze:
            for btn in f.select("button, input[type=submit]"):
                if str(btn.get("value", "")) == str(przycisk_value):
                    pasujacy = f
                    break
            if pasujacy is not None:
                break
        if pasujacy is None:
            return Strona(plik, "", kod_http=0, bledy_php=[f"nie znaleziono formularza z przyciskiem value={przycisk_value!r}"])
        form = pasujacy
    else:
        if indeks_form >= len(formularze):
            return Strona(plik, "", kod_http=0, bledy_php=[f"brak formularza {selektor_form!r} (indeks {indeks_form})"])
        form = formularze[indeks_form]

    metoda = (form.get("method") or "get").strip().lower()
    dane = {}

    # Zbieranie pól wejściowych z formularza
    pola_wej = [
        el for el in form.select("input, select, textarea")
        if el.get("name") and (el.name != "input" or (el.get("type") or "text").lower() not in ("submit", "button", "reset", "image"))
    ]

    if isinstance(wartosci, dict):
        dane.update(wartosci)
    elif isinstance(wartosci, (list, tuple)):
        for el, val in zip(pola_wej, wartosci):
            dane[el["name"]] = val
    elif wartosci is not None and pola_wej:
        dane[pola_wej[0]["name"]] = wartosci

    # Dołączenie przycisku submit, jeśli ma name
    przycisk = None
    if przycisk_value is not None:
        for btn in form.select("button, input[type=submit]"):
            if str(btn.get("value", "")) == str(przycisk_value):
                przycisk = btn
                break
    else:
        for btn in form.select("button, input[type=submit]"):
            typ = (btn.get("type") or ("submit" if btn.name == "button" else "")).lower()
            if typ == "submit":
                przycisk = btn
                break

    if przycisk is not None and przycisk.get("name"):
        dane[przycisk["name"]] = przycisk.get("value", "")

    action = (form.get("action") or "").strip()
    cel = plik if (not action or action == "#") else action.lstrip("./")
    if metoda == "post":
        return pobierz_php(cel, post=dane)
    return pobierz_php(cel, get=dane)


def php_ok(strona_lub_plik):
    """Sprawdza czy strona PHP zwróciła HTTP 200 oraz brak błędów/ostrzeżeń PHP."""
    _stan.php_ok_wywolane = True
    s = pobierz_php(strona_lub_plik) if isinstance(strona_lub_plik, str) else strona_lub_plik
    if s.kod_http != 200:
        szcz = f" ({s.bledy_php[0]})" if s.bledy_php else ""
        return False, f"strona {s.nazwa} zwróciła kod HTTP {s.kod_http}{szcz}"
    if s.bledy_php:
        return False, f"błędy PHP na stronie {s.nazwa}: {'; '.join(s.bledy_php[:3])}"
    return True, ""


def _wyciagnij_kod_php(plik):
    if not _istnieje_dokladnie(_stan.folder_rozwiazania, plik):
        return None
    tresc = _czytaj_tekst(_sciezka_rozwiazania(plik))
    bloki = re.findall(r"<\?(?:php|=)?(.*?)(?:\?>|$)", tresc, re.S | re.I)
    return "\n".join(bloki)


def kod_php(plik, wzorzec, regex=True, bez_wielkosci=True, tylko_php=True):
    """Sprawdza surowy kod PHP w pliku (domyślnie tylko wewnątrz znaczników <?php ... ?>)."""
    ok, powod = plik_istnieje(plik)
    if not ok:
        return False, powod
    tresc = _wyciagnij_kod_php(plik) if tylko_php else _czytaj_tekst(_sciezka_rozwiazania(plik))
    if tylko_php and not tresc.strip():
        return False, f"w pliku {plik} brak kodu PHP (<?php ... ?>)"
    if regex:
        flagi = re.IGNORECASE | re.DOTALL if bez_wielkosci else re.DOTALL
        if re.search(wzorzec, tresc, flagi):
            return True, ""
        return False, f"w kodzie PHP pliku {plik} brak wzorca {wzorzec!r}"
    if bez_wielkosci:
        if wzorzec.lower() in tresc.lower():
            return True, ""
    elif wzorzec in tresc:
        return True, ""
    return False, f"w kodzie PHP pliku {plik} brak fragmentu {wzorzec!r}"


def php_polaczenie(plik, baza, wymagaj_zamkniecia=False, wymagaj_localhost_root=False):
    """Sprawdza połączenie z bazą przez MySQLi lub PDO oraz wybór wskazanej bazy."""
    ok, powod = plik_istnieje(plik)
    if not ok:
        return False, powod
    kod = _wyciagnij_kod_php(plik)
    if not kod.strip():
        return False, f"w pliku {plik} brak kodu PHP"

    ma_mysqli = bool(re.search(r"(mysqli_connect|new\s+mysqli)\s*\(", kod, re.I))
    ma_pdo = bool(re.search(r"new\s+PDO\s*\(", kod, re.I))
    if not (ma_mysqli or ma_pdo):
        return False, f"w pliku {plik} brak połączenia MySQLi lub PDO"

    if not re.search(rf"""['"]{re.escape(baza)}['"]|dbname\s*=\s*{re.escape(baza)}\b""", kod, re.I):
        return False, f"w kodzie PHP pliku {plik} nie znaleziono nazwy bazy {baza!r}"

    if wymagaj_localhost_root:
        if not re.search(r"""['"]localhost['"]|['"]127\.0\.0\.1['"]|host\s*=\s*localhost""", kod, re.I):
            return False, f"w kodzie PHP pliku {plik} brak hosta localhost"
        if not re.search(r"""['"]root['"]""", kod):
            return False, f"w kodzie PHP pliku {plik} brak użytkownika root"

    if wymagaj_zamkniecia:
        ok_z, pow_z = php_zamkniecie(plik)
        if not ok_z:
            return False, pow_z

    return True, ""


def php_zamkniecie(plik):
    """Sprawdza czy w kodzie PHP zastosowano zamknięcie połączenia z bazą."""
    ok, powod = plik_istnieje(plik)
    if not ok:
        return False, powod
    kod = _wyciagnij_kod_php(plik)
    if re.search(r"mysqli_close\s*\(|->\s*close\s*\(|\$\w+\s*=\s*null\s*;", kod, re.I):
        return True, ""
    return False, f"w kodzie PHP pliku {plik} brak zamknięcia połączenia z bazą"


def php_zmienna(plik):
    """Sprawdza czy w kodzie PHP zdefiniowano przynajmniej jedną zmienną (poza superglobalnymi)."""
    ok, powod = plik_istnieje(plik)
    if not ok:
        return False, powod
    kod = _wyciagnij_kod_php(plik)
    superglobalne = {"_POST", "_GET", "_REQUEST", "_SERVER", "_SESSION", "_COOKIE", "_FILES", "_ENV", "GLOBALS"}
    zmienne = [z for z in re.findall(r"\$([a-zA-Z_]\w*)", kod) if z not in superglobalne]
    if not zmienne:
        return False, f"w kodzie PHP pliku {plik} nie użyto żadnej zmiennej"
    return True, ""


# ---------------------------------------------------------------------------
# HTML (BeautifulSoup4)
# ---------------------------------------------------------------------------

def _wczytaj_strone(cel, uzyj_php=True):
    """Zwraca obiekt Strona dla nazwy pliku, obiektu Strona lub ElementRef."""
    if isinstance(cel, Strona):
        return cel, None
    if isinstance(cel, ElementRef):
        return cel.strona, None
    if not isinstance(cel, str):
        return None, f"nieprawidłowy cel HTML: {cel!r}"

    klucz = (cel, uzyj_php)
    if klucz in _stan.cache_stron:
        return _stan.cache_stron[klucz], None

    if not _istnieje_dokladnie(_stan.folder_rozwiazania, cel):
        return None, f"brak pliku {cel}"

    if cel.lower().endswith(".php") and uzyj_php:
        s = pobierz_php(cel)
        if s.kod_http != 200 or not s.html.strip():
            # Fallback na surowy kod (zgodnie z uwagą CKE, gdy PHP ma błąd)
            surowy = _czytaj_tekst(_sciezka_rozwiazania(cel))
            s = Strona(cel, surowy, kod_http=s.kod_http, bledy_php=s.bledy_php, surowy_kod=surowy)
    else:
        tresc = _czytaj_tekst(_sciezka_rozwiazania(cel))
        s = Strona(cel, tresc, kod_http=200, surowy_kod=tresc)

    _stan.cache_stron[klucz] = s
    return s, None


def _korzen_dom(cel):
    """Zwraca (obiekt_Strona, obiekt_BeautifulSoup_lub_Tag, blad)."""
    if isinstance(cel, ElementRef):
        if cel.tag is None:
            return cel.strona, None, f"nie znaleziono bloku: {cel.opis}"
        return cel.strona, cel.tag, None
    s, blad = _wczytaj_strone(cel)
    if blad:
        return None, None, blad
    return s, s.soup, None


def blok(cel, selektor=None, zawiera_selektor=None, zawiera_tekst=None, indeks=0):
    """Znajduje blok (element sekcji/div) na stronie, niezależnie od nazwy id/klasy."""
    s, blad = _wczytaj_strone(cel)
    if blad:
        return ElementRef(None, None, blad)

    opis_cz = []
    if selektor:
        opis_cz.append(f"selektor={selektor}")
    if zawiera_selektor:
        opis_cz.append(f"zawiera_selektor={zawiera_selektor}")
    if zawiera_tekst:
        opis_cz.append(f"zawiera_tekst={zawiera_tekst!r}")
    opis = ", ".join(opis_cz) or "blok"

    if selektor:
        kandydaci = s.soup.select(selektor)
    else:
        body = s.soup.body or s.soup
        kandydaci = [el for el in body.find_all(_TAGI_BLOKOWE)]

    pasujace = []
    for el in kandydaci:
        if zawiera_selektor and not el.select(zawiera_selektor):
            continue
        if zawiera_tekst:
            cel_txt = normalizuj_tekst(zawiera_tekst)
            if cel_txt not in normalizuj_tekst(el.get_text(" ", strip=True)):
                continue
        pasujace.append(el)

    if not pasujace:
        return ElementRef(s, None, opis)

    # Gdy szukamy po zawartości bez jawnego selektora, bierzemy najbardziej zagnieżdżony (najmniejszy) blok
    if not selektor and (zawiera_selektor or zawiera_tekst):
        pasujace = [
            el for el in pasujace
            if not any(inny is not el and el in inny.parents for inny in pasujace)
        ]

    if indeks >= len(pasujace):
        return ElementRef(s, None, f"{opis} (indeks {indeks})")
    return ElementRef(s, pasujace[indeks], opis)


def rodzic(el_ref, opis=None):
    """Zwraca bezpośredniego rodzica wskazanego bloku ElementRef."""
    if not isinstance(el_ref, ElementRef) or el_ref.tag is None:
        return ElementRef(None, None, opis or "rodzic")
    parent = el_ref.tag.parent
    if not isinstance(parent, Tag) or parent.name in ("[document]", "html", "body"):
        return ElementRef(el_ref.strona, None, opis or f"rodzic({el_ref.opis})")
    return ElementRef(el_ref.strona, parent, opis or f"rodzic({el_ref.opis})")


def html5(cel, wymagaj_lang=True, wymagaj_charset=True, wymagaj_head_body=True):
    """Sprawdza plik, deklarację DOCTYPE HTML5, lang='pl', charset oraz sekcje head i body."""
    s, blad = _wczytaj_strone(cel)
    if blad:
        return False, blad

    braki = []
    # DOCTYPE HTML5
    ma_doctype = any(
        isinstance(item, Doctype) and item.strip().lower() == "html"
        for item in s.soup.contents
    )
    if not ma_doctype:
        if not re.search(r"<!DOCTYPE\s+html\s*>", s.html, re.I):
            braki.append("brak <!DOCTYPE html>")

    html_tag = s.soup.find("html")
    if wymagaj_lang:
        lang = (html_tag.get("lang") or "").strip().lower() if html_tag else ""
        if not (lang == "pl" or lang.startswith("pl-")):
            braki.append("brak atrybutu lang=\"pl\" w <html>")

    if wymagaj_charset:
        ma_charset = False
        for meta in s.soup.find_all("meta"):
            if meta.get("charset"):
                ma_charset = True
                break
            http_eq = (meta.get("http-equiv") or "").lower()
            content = (meta.get("content") or "").lower()
            if http_eq == "content-type" and "charset=" in content:
                ma_charset = True
                break
        if not ma_charset:
            braki.append("brak deklaracji kodowania znaków (<meta charset=...>)")

    if wymagaj_head_body:
        if not s.soup.find("head"):
            braki.append("brak sekcji <head>")
        if not s.soup.find("body"):
            braki.append("brak sekcji <body>")

    if braki:
        return False, f"{s.nazwa}: " + ", ".join(braki)
    return True, ""


def html_tytul(cel, oczekiwany):
    s, blad = _wczytaj_strone(cel)
    if blad:
        return False, blad
    title = s.soup.find("title")
    if not title:
        return False, f"{s.nazwa}: brak znacznika <title>"
    akt = title.get_text(" ", strip=True)
    if normalizuj_tekst(akt) != normalizuj_tekst(oczekiwany):
        return False, f"{s.nazwa}: tytuł to {akt!r}, oczekiwano {oczekiwany!r}"
    return True, ""


def html_favicon(cel, plik=None):
    s, blad = _wczytaj_strone(cel)
    if blad:
        return False, blad
    for link in s.soup.find_all("link"):
        rel = link.get("rel") or []
        rel_str = " ".join(rel).lower() if isinstance(rel, list) else str(rel).lower()
        if "icon" in rel_str:
            href = (link.get("href") or "").strip()
            if plik is None or Path(href).name == plik or href == plik:
                return True, ""
            return False, f"{s.nazwa}: favicon wskazuje na {href!r}, oczekiwano {plik!r}"
    return False, f"{s.nazwa}: brak podpiętego faviconu (<link rel=\"icon\" ...>)"


def html_brak_inline_css(cel):
    s, blad = _wczytaj_strone(cel)
    if blad:
        return False, blad
    if s.soup.find("style"):
        return False, f"{s.nazwa}: znaleziono znacznik <style> (formatowanie ma pochodzić z zewnętrznego arkusza)"
    z_style = s.soup.find(attrs={"style": True})
    if z_style:
        return False, f"{s.nazwa}: znaleziono styl inline na znaczniku <{z_style.name}>"
    return True, ""


def _sprawdz_zgodnosc_selektorow_html_css(strona, plik_css):
    """Wykrywa typową pomyłkę egzaminacyjną: w CSS jest .nazwa, a w HTML id='nazwa' (lub odwrotnie)."""
    reguly, _, blad = _parsuj_css(plik_css)
    if blad:
        return True, ""
    ids = {el.get("id") for el in strona.soup.find_all(id=True)}
    klasy = set()
    for el in strona.soup.find_all(class_=True):
        klasy.update(el.get("class") or [])

    bledne = []
    for selektor in reguly:
        baza = re.sub(r"::[a-zA-Z-]+|:[a-zA-Z-]+(?:\([^)]*\))?", "", selektor).strip()
        for m in re.finditer(r"([#.])([a-zA-Z_-][\w-]*)", baza):
            znak, nazwa = m.group(1), m.group(2)
            if znak == "." and nazwa not in klasy and nazwa in ids:
                bledne.append(f".{nazwa} (w HTML jest id=\"{nazwa}\")")
            elif znak == "#" and nazwa not in ids and nazwa in klasy:
                bledne.append(f"#{nazwa} (w HTML jest class=\"{nazwa}\")")
    if bledne:
        return False, f"pomyłka selektora w {plik_css}: {', '.join(sorted(set(bledne)))}"
    return True, ""


def html_arkusz_css(cel, nazwa_css, tylko_zewnetrzny=True, sprawdz_selektory=True):
    s, blad = _wczytaj_strone(cel)
    if blad:
        return False, blad
    ok_p, pow_p = plik_istnieje(nazwa_css)
    if not ok_p:
        return False, pow_p

    podpiety = False
    for link in s.soup.find_all("link"):
        rel = link.get("rel") or []
        rel_str = " ".join(rel).lower() if isinstance(rel, list) else str(rel).lower()
        href = (link.get("href") or "").strip().lstrip("./")
        if "stylesheet" in rel_str and href == nazwa_css:
            podpiety = True
            break
    if not podpiety:
        return False, f"{s.nazwa}: brak podpięcia arkusza stylów {nazwa_css}"

    if tylko_zewnetrzny:
        ok_in, pow_in = html_brak_inline_css(s)
        if not ok_in:
            return False, pow_in

    if sprawdz_selektory:
        ok_sel, pow_sel = _sprawdz_zgodnosc_selektorow_html_css(s, nazwa_css)
        if not ok_sel:
            return False, pow_sel

    return True, ""


def html_element(cel, selektor, min_ile=None, max_ile=None, dokladnie=None):
    s, korzen, blad = _korzen_dom(cel)
    if blad:
        return False, blad
    if dokladnie is None and min_ile is None and max_ile is None:
        min_ile = 1
    znalezione = korzen.select(selektor)
    ile = len(znalezione)
    if dokladnie is not None and ile != dokladnie:
        return False, f"{s.nazwa}: dla {selektor!r} znaleziono {ile}, oczekiwano dokładnie {dokladnie}"
    if min_ile is not None and ile < min_ile:
        return False, f"{s.nazwa}: brak wymaganego elementu {selektor!r} (znaleziono {ile}, min. {min_ile})"
    if max_ile is not None and ile > max_ile:
        return False, f"{s.nazwa}: dla {selektor!r} znaleziono {ile}, max. {max_ile}"
    return True, ""


def html_tekst(cel, selektor, tekst, dokladnie=False):
    """Sprawdza czy (przynajmniej jeden) element pasujący do selektora zawiera podany tekst."""
    s, korzen, blad = _korzen_dom(cel)
    if blad:
        return False, blad
    elementy = korzen.select(selektor) if selektor else [korzen]
    if not elementy:
        return False, f"{s.nazwa}: brak elementu {selektor!r}"

    teksty = [tekst] if isinstance(tekst, str) else list(tekst)
    for ocz in teksty:
        ocz_norm = normalizuj_tekst(ocz)
        pasuje = False
        for el in elementy:
            akt_sp = normalizuj_tekst(el.get_text(" ", strip=True))
            akt_bez = normalizuj_tekst(el.get_text("", strip=True))
            if dokladnie:
                if akt_sp == ocz_norm or akt_bez == ocz_norm:
                    pasuje = True
                    break
            else:
                if ocz_norm in akt_sp or ocz_norm in akt_bez:
                    pasuje = True
                    break
        if not pasuje:
            return False, f"{s.nazwa}: w {selektor or 'bloku'} brak tekstu {ocz!r}"
    return True, ""


def html_atrybut(cel, selektor, atrybut, wartosc=None, zawiera=False, tolerancyjnie=False):
    s, korzen, blad = _korzen_dom(cel)
    if blad:
        return False, blad
    elementy = korzen.select(selektor)
    if not elementy:
        return False, f"{s.nazwa}: brak elementu {selektor!r}"

    atrybut_l = atrybut.lower()
    wartosci = wartosc if isinstance(wartosc, (list, tuple, set)) else [wartosc]
    for el in elementy:
        if atrybut_l not in el.attrs:
            continue
        if wartosc is None:
            return True, ""
        akt = el.get(atrybut_l)
        if isinstance(akt, list):
            akt = " ".join(akt)
        akt_str = str(akt).strip()
        for w in wartosci:
            w_str = str(w).strip()
            if tolerancyjnie or atrybut_l == "alt":
                a_n, w_n = normalizuj_tekst(akt_str), normalizuj_tekst(w_str)
                if (w_n in a_n) if zawiera else (a_n == w_n):
                    return True, ""
            else:
                if (w_str.lower() in akt_str.lower()) if zawiera else (akt_str.lower() == w_str.lower()):
                    return True, ""

    if wartosc is None:
        return False, f"{s.nazwa}: element {selektor!r} nie ma atrybutu {atrybut!r}"
    return False, f"{s.nazwa}: element {selektor!r} nie ma {atrybut}={wartosc!r}"


def html_kolejnosc(cel, selektory):
    """Sprawdza czy elementy pasujące do listy selektorów pojawiają się w drzewie DOM w tej kolejności."""
    s, korzen, blad = _korzen_dom(cel)
    if blad:
        return False, blad
    wszystkie_tagi = list(korzen.descendants)
    indeks_tagu = {id(el): idx for idx, el in enumerate(wszystkie_tagi) if isinstance(el, Tag)}

    ostatnia_poz = -1
    for sel in selektory:
        kandydaci = [el for el in korzen.select(sel) if id(el) in indeks_tagu]
        if not kandydaci:
            return False, f"{s.nazwa}: brak elementu {sel!r} przy sprawdzaniu kolejności"
        poz = next((indeks_tagu[id(el)] for el in kandydaci if indeks_tagu[id(el)] > ostatnia_poz), None)
        if poz is None:
            return False, f"{s.nazwa}: element {sel!r} nie występuje w oczekiwanej kolejności"
        ostatnia_poz = poz
    return True, ""


def html_semantyczne(cel, wymagane_tagi, zakazane_tagi=None):
    s, korzen, blad = _korzen_dom(cel)
    if blad:
        return False, blad
    braki = [t for t in wymagane_tagi if not korzen.find(t)]
    if braki:
        return False, f"{s.nazwa}: brak znaczników semantycznych: {', '.join(braki)}"
    if zakazane_tagi:
        znalezione_zak = [t for t in zakazane_tagi if korzen.find(t)]
        if znalezione_zak:
            return False, f"{s.nazwa}: użyto zakazanych znaczników: {', '.join(znalezione_zak)}"
    return True, ""


def html_tabela(cel, selektor="table", wierszy=None, min_wierszy=None, kolumn=None, wymagaj_th=False, wymagaj_td=True):
    s, korzen, blad = _korzen_dom(cel)
    if blad:
        return False, blad
    tabele = korzen.select(selektor)
    if not tabele:
        return False, f"{s.nazwa}: brak tabeli ({selektor})"

    for tab in tabele:
        tr_list = tab.find_all("tr")
        if wierszy is not None and len(tr_list) != wierszy:
            continue
        if min_wierszy is not None and len(tr_list) < min_wierszy:
            continue
        if wymagaj_th and not tab.find("th"):
            continue
        if wymagaj_td and not tab.find("td"):
            continue
        if kolumn is not None:
            ok_kol = all(
                len(tr.find_all(["td", "th"], recursive=False)) == kolumn
                for tr in tr_list
                if tr.find_all(["td", "th"], recursive=False)
            )
            if not ok_kol or not tr_list:
                continue
        return True, ""

    # Zbuduj czytelny powód na podstawie pierwszej tabeli
    tab = tabele[0]
    tr_list = tab.find_all("tr")
    if wierszy is not None and len(tr_list) != wierszy:
        return False, f"{s.nazwa}: tabela ma {len(tr_list)} wierszy, oczekiwano {wierszy}"
    if min_wierszy is not None and len(tr_list) < min_wierszy:
        return False, f"{s.nazwa}: tabela ma {len(tr_list)} wierszy, oczekiwano min. {min_wierszy}"
    if wymagaj_th and not tab.find("th"):
        return False, f"{s.nazwa}: tabela nie zawiera komórek nagłówkowych <th>"
    if wymagaj_td and not tab.find("td"):
        return False, f"{s.nazwa}: tabela nie zawiera komórek <td>"
    if kolumn is not None:
        return False, f"{s.nazwa}: tabela nie ma dokładnie {kolumn} kolumn w każdym wierszu"
    return False, f"{s.nazwa}: tabela nie spełnia wymagań"


def html_formularz(cel, selektor="form", metoda=None, ten_sam_plik=False, plik_strony=None):
    s, korzen, blad = _korzen_dom(cel)
    if blad:
        return False, blad
    formularze = korzen.select(selektor)
    if not formularze:
        return False, f"{s.nazwa}: brak formularza <form>"

    nazwa_pliku = plik_strony or s.nazwa
    for form in formularze:
        if metoda is not None:
            m = (form.get("method") or "get").strip().lower()
            if m != metoda.lower():
                continue
        if ten_sam_plik:
            action = (form.get("action") or "").strip()
            czysty = action.lstrip("./")
            if action not in ("", "#") and czysty != nazwa_pliku:
                continue
        return True, ""

    if metoda:
        return False, f"{s.nazwa}: żaden formularz nie wysyła danych metodą {metoda.upper()} do tego samego pliku"
    return False, f"{s.nazwa}: formularz nie spełnia wymagań"


def html_przycisk_submit(cel, selektor_rodzica="form", tekst=None, wymagaj_value=False):
    s, korzen, blad = _korzen_dom(cel)
    if blad:
        return False, blad
    rodzice = korzen.select(selektor_rodzica) if selektor_rodzica else [korzen]
    if not rodzice:
        return False, f"{s.nazwa}: brak elementu {selektor_rodzica!r}"

    for rodzic in rodzice:
        for el in rodzic.select("input, button"):
            if el.name == "input":
                if (el.get("type") or "").strip().lower() != "submit":
                    continue
                etykieta = el.get("value") or ""
            else:
                typ = (el.get("type") or "submit").strip().lower()
                if typ != "submit":
                    continue
                etykieta = el.get_text(" ", strip=True)

            if wymagaj_value and "value" not in el.attrs:
                continue
            if tekst is not None and normalizuj_tekst(etykieta) != normalizuj_tekst(tekst):
                continue
            return True, ""

    opis = f"z tekstem {tekst!r}" if tekst else "typu submit"
    if wymagaj_value:
        opis += " z atrybutem value"
    return False, f"{s.nazwa}: brak przycisku {opis}"


def html_link(cel, href=None, tekst=None, wzgledna=False, zawiera_img=None):
    s, korzen, blad = _korzen_dom(cel)
    if blad:
        return False, blad
    linki = korzen.find_all("a")
    for a in linki:
        a_href = (a.get("href") or "").strip()
        if wzgledna:
            if not a_href or re.match(r"^(https?://|file://|/|\\\\|[a-zA-Z]:)", a_href, re.I):
                continue
        if href is not None:
            if a_href.lstrip("./").lower() != href.lstrip("./").lower():
                continue
        if tekst is not None:
            if normalizuj_tekst(tekst) not in normalizuj_tekst(a.get_text(" ", strip=True)):
                continue
        if zawiera_img is not None:
            imgs = a.find_all("img")
            if not any((img.get("src") or "").strip().lstrip("./").lower() == zawiera_img.lstrip("./").lower() for img in imgs):
                continue
        return True, ""

    szcz = []
    if tekst:
        szcz.append(f"tekst={tekst!r}")
    if zawiera_img:
        szcz.append(f"img={zawiera_img!r}")
    if href:
        szcz.append(f"href={href!r}")
    return False, f"{s.nazwa}: brak odnośnika ({', '.join(szcz)})"


def html_skrypt(cel, nazwa_pliku=None):
    s, blad = _wczytaj_strone(cel)
    if blad:
        return False, blad
    if nazwa_pliku is not None:
        ok_p, pow_p = plik_istnieje(nazwa_pliku, niepusty=True)
        if not ok_p:
            return False, pow_p
        for sc in s.soup.find_all("script"):
            src = (sc.get("src") or "").strip().lstrip("./")
            if src == nazwa_pliku:
                return True, ""
        return False, f"{s.nazwa}: brak podpięcia skryptu {nazwa_pliku}"

    for sc in s.soup.find_all("script"):
        if sc.get("src") or sc.get_text(strip=True):
            return True, ""
    return False, f"{s.nazwa}: brak znacznika <script>"


def html_zdarzenie(cel, selektor="button, input", zdarzenie="onclick", plik_js=None):
    """Sprawdza zdarzenie w HTML (np. onclick) lub w skrypcie (addEventListener / .onclick)."""
    s, korzen, blad = _korzen_dom(cel)
    if blad:
        return False, blad
    zd = zdarzenie.lower()
    zd_bez_on = zd[2:] if zd.startswith("on") else zd

    for el in korzen.select(selektor):
        for attr_name, attr_val in el.attrs.items():
            if attr_name.lower() == zd and str(attr_val).strip():
                return True, ""

    # Sprawdzenie w skryptach (inline lub wskazany plik JS)
    zrodla_js = [sc.get_text() for sc in s.soup.find_all("script") if not sc.get("src")]
    if plik_js and _istnieje_dokladnie(_stan.folder_rozwiazania, plik_js):
        zrodla_js.append(_czytaj_tekst(_sciezka_rozwiazania(plik_js)))
    else:
        for sc in s.soup.find_all("script"):
            src = (sc.get("src") or "").strip().lstrip("./")
            if src and _istnieje_dokladnie(_stan.folder_rozwiazania, src):
                zrodla_js.append(_czytaj_tekst(_sciezka_rozwiazania(src)))

    caly_js = "\n".join(zrodla_js)
    if re.search(rf"addEventListener\s*\(\s*['\"]{re.escape(zd_bez_on)}['\"]|\.{re.escape(zd)}\s*=", caly_js, re.I):
        return True, ""
    return False, f"{s.nazwa}: brak obsługi zdarzenia {zdarzenie} dla {selektor}"


# ---------------------------------------------------------------------------
# CSS (parser reguł, kolory, shorthandy, dopasowanie do HTML)
# ---------------------------------------------------------------------------

def _normalizuj_selektor(sel):
    sel = re.sub(r"\s+", " ", sel.strip())
    sel = re.sub(r"\s*([>+~])\s*", r" \1 ", sel)
    sel = re.sub(r"\s*:\s*", ":", sel)
    return sel


def _parsuj_kolor(wartosc):
    """Zamienia kolor CSS (nazwa, #rgb, #rrggbb, rgb(...)) na krotkę (r, g, b) lub None."""
    v = wartosc.strip().lower()
    if v in _KOLORY_CSS:
        return _KOLORY_CSS[v]
    m_hex = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6})", v)
    if m_hex:
        h = m_hex.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    m_rgb = re.fullmatch(r"rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)", v)
    if m_rgb:
        return (int(m_rgb.group(1)), int(m_rgb.group(2)), int(m_rgb.group(3)))
    m_rgba = re.fullmatch(r"rgba\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d*\.?\d+)\s*\)", v)
    if m_rgba:
        return (int(m_rgba.group(1)), int(m_rgba.group(2)), int(m_rgba.group(3)), round(float(m_rgba.group(4)), 3))
    return None


def _norm_dlugosc(val):
    v = val.strip().lower()
    if re.fullmatch(r"0(?:\.0+)?(?:px|%|em|rem|pt|vh|vw)?", v):
        return "0"
    return re.sub(r"\s+", "", v)


def _rozwin_wlasciwosci(dekl_dict):
    """Rozwija podstawowe shorthandy CSS (padding, margin, background, border) do składowych."""
    wynik = dict(dekl_dict)

    for prop in ("padding", "margin"):
        if prop in dekl_dict:
            czesci = dekl_dict[prop].split()
            if len(czesci) == 1:
                t = r = b = l = czesci[0]
            elif len(czesci) == 2:
                t = b = czesci[0]
                r = l = czesci[1]
            elif len(czesci) == 3:
                t, r, b, l = czesci[0], czesci[1], czesci[2], czesci[1]
            elif len(czesci) == 4:
                t, r, b, l = czesci
            else:
                continue
            wynik.setdefault(f"{prop}-top", t)
            wynik.setdefault(f"{prop}-right", r)
            wynik.setdefault(f"{prop}-bottom", b)
            wynik.setdefault(f"{prop}-left", l)

    if "background" in dekl_dict and "background-color" not in dekl_dict:
        # Szukamy koloru w shorthandzie background
        bg = dekl_dict["background"]
        for tok in re.findall(r"rgb\([^)]+\)|[^\s]+", bg):
            if _parsuj_kolor(tok) is not None:
                wynik["background-color"] = tok
                break

    return wynik


def _parsuj_deklaracje(blok_tresc):
    dekl = {}
    for linia in blok_tresc.split(";"):
        linia = linia.strip()
        if ":" not in linia:
            continue
        k, v = linia.split(":", 1)
        k = k.strip().lower()
        v = re.sub(r"\s*!important\s*$", "", v.strip(), flags=re.I)
        v = re.sub(r"\s+", " ", v)
        if k and v:
            dekl[k] = v
    return _rozwin_wlasciwosci(dekl)


def _parsuj_reguly_blokowe(kod):
    """Prosty parser płaskich reguł CSS ('selektor { deklaracje }') -> {selektor: {właściwość: wartość}}."""
    reguly = {}
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", kod):
        dekl = _parsuj_deklaracje(m.group(2))
        for sel in m.group(1).split(","):
            sel_norm = _normalizuj_selektor(sel)
            if sel_norm:
                reguly.setdefault(sel_norm, {}).update(dekl)
    return reguly


def _parsuj_css(plik_css):
    """Parsuje plik CSS na ({selektor: {prop: val}}, {nazwa_keyframes: tresc}, blad)."""
    if plik_css in _stan.cache_css:
        return _stan.cache_css[plik_css]

    ok, powod = plik_istnieje(plik_css)
    if not ok:
        return {}, {}, powod

    tresc = _czytaj_tekst(_sciezka_rozwiazania(plik_css))
    # Usuwamy komentarze /* ... */
    tresc = re.sub(r"/\*.*?\*/", "", tresc, flags=re.S)

    reguly = {}
    keyframes = {}
    media_reguly = []

    def dodaj_regule(sel_tekst, blok_tresc):
        dekl = _parsuj_deklaracje(blok_tresc)
        for s in sel_tekst.split(","):
            s_norm = _normalizuj_selektor(s)
            if not s_norm:
                continue
            reguly.setdefault(s_norm, {}).update(dekl)

    def przetworz(kod):
        i = 0
        n = len(kod)
        while i < n:
            otw = kod.find("{", i)
            if otw == -1:
                break
            naglowek = kod[i:otw].strip()
            # Znajdź pasujący zamykający nawias }
            gleb = 1
            j = otw + 1
            while j < n and gleb > 0:
                if kod[j] == "{":
                    gleb += 1
                elif kod[j] == "}":
                    gleb -= 1
                j += 1
            cialo = kod[otw + 1:j - 1]
            i = j

            if not naglowek:
                continue
            # Pomijamy ewentualne średniki z dyrektyw @import / @charset przed selektorem
            if ";" in naglowek and not naglowek.startswith("@"):
                naglowek = naglowek.rsplit(";", 1)[-1].strip()

            m_kf = re.match(r"@(?:-\w+-)?keyframes\s+([\w-]+)", naglowek, re.I)
            if m_kf:
                keyframes[m_kf.group(1)] = cialo.strip()
            elif naglowek.startswith("@media"):
                # Reguły z @media zapisujemy osobno (css_media) - nie nadpisują stylu podstawowego
                media_reguly.append((naglowek, _parsuj_reguly_blokowe(cialo)))
            elif naglowek.startswith("@supports"):
                przetworz(cialo)
            elif not naglowek.startswith("@"):
                dodaj_regule(naglowek, cialo)

    przetworz(tresc)
    wynik_pars = (reguly, keyframes, None)
    _stan.cache_css[plik_css] = wynik_pars
    _stan.css_media[plik_css] = media_reguly
    return wynik_pars


def _parsuj_border(val):
    """Rozkłada wartość border (np. '1px dotted Maroon') na (grubosc, styl, kolor)."""
    tokeny = re.findall(r"rgb\([^)]+\)|[^\s]+", val.strip())
    grubosc = None
    styl = None
    kolor = None
    for t in tokeny:
        tl = t.lower()
        if tl in _STYLE_BORDER:
            styl = tl
        elif _parsuj_kolor(tl) is not None:
            kolor = _parsuj_kolor(tl)
        elif re.fullmatch(r"[\d.]+(?:px|em|rem|pt|%)|0|thin|medium|thick", tl):
            grubosc = _norm_dlugosc(tl)
    return grubosc, styl, kolor


def _wartosc_css_pasuje(wlasciwosc, aktualna, oczekiwana, wszystkie_dekl=None):
    prop = wlasciwosc.lower().strip()
    akt = (aktualna or "").strip()
    ocz = str(oczekiwana).strip()

    # Kolory
    if prop in ("color", "background-color", "border-color", "outline-color"):
        k_akt = _parsuj_kolor(akt)
        k_ocz = _parsuj_kolor(ocz)
        if k_akt is not None and k_ocz is not None:
            return k_akt == k_ocz
        return akt.lower() == ocz.lower()

    # Czcionka: pojedyncza czcionka -> sprawdza pierwszą; lista z przecinkami -> sprawdza kolejność wszystkich wymienionych
    if prop == "font-family":
        lista_akt = [c.strip().strip("\"'").lower() for c in akt.split(",") if c.strip()]
        lista_ocz = [c.strip().strip("\"'").lower() for c in ocz.split(",") if c.strip()]
        if not lista_akt or not lista_ocz:
            return False
        if len(lista_ocz) > 1:
            return lista_akt[:len(lista_ocz)] == lista_ocz
        return lista_akt[0] == lista_ocz[0]

    # Grubość czcionki (bold == 700/800/900)
    if prop == "font-weight":
        al, ol = akt.lower(), ocz.lower()
        if ol == "bold" and al in ("bold", "bolder", "700", "800", "900"):
            return True
        return al == ol

    # Obramowanie (kolejność tokenów dowolna, kolory znormalizowane, wspiera też border-width/style/color)
    if prop in ("border", "border-top", "border-bottom", "border-left", "border-right"):
        g_o, s_o, k_o = _parsuj_border(ocz)
        g_a, s_a, k_a = _parsuj_border(akt)
        if wszystkie_dekl:
            if g_a is None and f"{prop}-width" in wszystkie_dekl:
                g_a = _norm_dlugosc(wszystkie_dekl[f"{prop}-width"])
            if s_a is None and f"{prop}-style" in wszystkie_dekl:
                s_a = wszystkie_dekl[f"{prop}-style"].lower()
            if k_a is None and f"{prop}-color" in wszystkie_dekl:
                k_a = _parsuj_kolor(wszystkie_dekl[f"{prop}-color"])
        if g_o is not None and g_a != g_o:
            return False
        if s_o is not None and s_a != s_o:
            return False
        if k_o is not None and k_a != k_o:
            return False
        return True

    # Padding / margin (w tym wartości wieloczłonowe, np. '0 50px' == '0px 50px')
    if prop in ("padding", "margin") or prop.startswith(("padding-", "margin-")):
        cz_a = [_norm_dlugosc(x) for x in akt.split()]
        cz_o = [_norm_dlugosc(x) for x in ocz.split()]
        if cz_a == cz_o:
            return True
        if prop == "margin" and ocz.lower() == "auto" and wszystkie_dekl:
            ml = (wszystkie_dekl.get("margin-left") or "").lower()
            mr = (wszystkie_dekl.get("margin-right") or "").lower()
            if ml == "auto" and mr == "auto":
                return True
        return False

    # Cienie (box-shadow, text-shadow) z normalizacją kolorów i zer
    if prop in ("box-shadow", "text-shadow"):
        def _norm_cien(s):
            out = []
            for tok in re.findall(r"rgb\([^)]+\)|[^\s]+", s.strip()):
                k = _parsuj_kolor(tok)
                out.append(f"rgb{k}" if k is not None else _norm_dlugosc(tok))
            return out
        return _norm_cien(akt) == _norm_cien(ocz)

    # Zwykłe długości i słowa kluczowe
    return _norm_dlugosc(akt) == _norm_dlugosc(ocz)


def _sprawdz_dekl(dekl, wlasciwosc, wartosc):
    prop = wlasciwosc.lower().strip()
    akt = dekl.get(prop)
    if akt is None and prop.startswith("border"):
        # Może być rozbite na border-width/style/color
        if any(f"{prop}-{suf}" in dekl for suf in ("width", "style", "color")):
            akt = ""
    if akt is None:
        return False
    if wartosc is None:
        return True
    wartosci = wartosc if isinstance(wartosc, (list, tuple, set)) else [wartosc]
    return any(_wartosc_css_pasuje(prop, akt, w, dekl) for w in wartosci)


def css(plik_css, selektor, wlasciwosc, wartosc):
    """Sprawdza właściwość CSS dla DOKŁADNEGO selektora (np. '*', 'body', 'img', 'table', 'td', '.mebel:hover')."""
    reguly, _, blad = _parsuj_css(plik_css)
    if blad:
        return False, blad

    selektory = [selektor] if isinstance(selektor, str) else list(selektor)
    for sel in selektory:
        s_norm = _normalizuj_selektor(sel)
        dekl = reguly.get(s_norm)
        if dekl is None:
            # Dopasowanie bez wielkości liter dla selektorów znaczników (np. BODY vs body)
            for k, v in reguly.items():
                if k.lower() == s_norm.lower():
                    dekl = v
                    break
        if dekl and _sprawdz_dekl(dekl, wlasciwosc, wartosc):
            return True, ""

    sel_opis = selektor if isinstance(selektor, str) else " / ".join(selektory)
    return False, f"w {plik_css} w selektorze {sel_opis!r} brak {wlasciwosc}: {wartosc}"


def css_media(plik_css, zapytanie, selektor, wlasciwosc, wartosc):
    """Sprawdza właściwość CSS dla DOKŁADNEGO selektora wewnątrz reguły @media, której zapytanie pasuje do wyrażenia regularnego."""
    _, _, blad = _parsuj_css(plik_css)
    if blad:
        return False, blad
    s_norm = _normalizuj_selektor(selektor)
    for naglowek, reguly in _stan.css_media.get(plik_css, []):
        if not re.search(zapytanie, naglowek, re.I):
            continue
        dekl = reguly.get(s_norm)
        if dekl and _sprawdz_dekl(dekl, wlasciwosc, wartosc):
            return True, ""
    return False, f"w {plik_css} w @media ({zapytanie}) dla selektora {selektor!r} brak {wlasciwosc}: {wartosc}"


def css_keyframes(plik_css, nazwa=None):
    """Sprawdza obecność reguły @keyframes w pliku CSS."""
    _, keyframes, blad = _parsuj_css(plik_css)
    if blad:
        return False, blad
    if nazwa is None:
        if keyframes:
            return True, ""
        return False, f"w {plik_css} brak reguły @keyframes"
    if nazwa in keyframes:
        return True, ""
    return False, f"w {plik_css} brak @keyframes {nazwa}"


def _selektor_pasuje_do_tagu(soup, tag, selektor_css, wymagana_pseudoklasa=None):
    """Sprawdza czy selektor CSS (opcjonalnie z pseudoklasą, np. :hover) pasuje do podanego elementu DOM."""
    m_pseudo = re.search(r":([a-zA-Z-]+)(?:\([^)]*\))?$", selektor_css)
    pseudo = m_pseudo.group(1).lower() if m_pseudo else None

    if wymagana_pseudoklasa is not None:
        if pseudo != wymagana_pseudoklasa.lower().lstrip(":"):
            return False
        baza = selektor_css[:m_pseudo.start()].strip()
    else:
        if pseudo in ("hover", "active", "focus", "visited", "before", "after"):
            return False
        baza = selektor_css

    if not baza:
        return False
    try:
        dopasowane = soup.select(baza)
    except Exception:
        return False
    # porównanie po tożsamości (a nie po treści): identyczne znaczniki w różnych blokach to różne elementy
    return any(tag is d for d in dopasowane)


def _ma_szerokosc_flex_lub_grid(reguly, soup, tag, wartosc):
    """Sprawdza czy szerokość elementu jest ustawiona przez flex-basis / flex lub grid-template-columns rodzica."""
    wart_norm = _norm_dlugosc(str(wartosc))
    # flex / flex-basis na samym elemencie
    for sel, dekl in reguly.items():
        if not _selektor_pasuje_do_tagu(soup, tag, sel):
            continue
        if "flex-basis" in dekl and _norm_dlugosc(dekl["flex-basis"]) == wart_norm:
            return True
        if "flex" in dekl and wart_norm in [_norm_dlugosc(x) for x in dekl["flex"].split()]:
            return True
    # grid-template-columns na rodzicu
    rodzic = tag.parent
    if rodzic and isinstance(rodzic, Tag):
        for sel, dekl in reguly.items():
            if not _selektor_pasuje_do_tagu(soup, rodzic, sel):
                continue
            gtc = dekl.get("grid-template-columns", "")
            if gtc and wart_norm in [_norm_dlugosc(x) for x in gtc.split()]:
                return True
    return False


def _specyficznosc_selektora(sel):
    """Oblicza specyficzność selektora CSS jako krotkę (id, klasy/atrybuty/pseudoklasy, znaczniki)."""
    bez_pseudoel = re.sub(r"::[a-zA-Z-]+", "", sel)
    n_id = len(re.findall(r"#[a-zA-Z_-][\w-]*", bez_pseudoel))
    bez_id = re.sub(r"#[a-zA-Z_-][\w-]*", "", bez_pseudoel)
    n_klasy = len(re.findall(r"\.[a-zA-Z_-][\w-]*|\[[^\]]+\]|:[a-zA-Z-]+(?:\([^)]*\))?", bez_id))
    bez_klas = re.sub(r"\.[a-zA-Z_-][\w-]*|\[[^\]]+\]|:[a-zA-Z-]+(?:\([^)]*\))?", "", bez_id)
    n_tagi = len(re.findall(r"\b[a-zA-Z][\w-]*\b", bez_klas))
    return (n_id, n_klasy, n_tagi)


def css_dla(
    plik_css,
    cel,
    wlasciwosc,
    wartosc,
    selektor_html=None,
    pseudoklasa=None,
    akceptuj_flex_grid=False,
    zakaz_id=False,
):
    """Sprawdza czy dany element (blok lub selektor w HTML) otrzymuje właściwość z pliku CSS."""
    reguly, _, blad_css = _parsuj_css(plik_css)
    if blad_css:
        return False, blad_css

    if isinstance(cel, ElementRef):
        if cel.tag is None:
            return False, f"nie znaleziono elementu w HTML ({cel.opis})"
        soup = cel.strona.soup
        if selektor_html:
            tagi = cel.tag.select(selektor_html)
            if not tagi:
                return False, f"{cel.strona.nazwa}: w {cel.opis} brak elementu {selektor_html!r}"
            opis_el = f"{cel.opis} {selektor_html}"
        else:
            tagi = [cel.tag]
            opis_el = cel.opis
    else:
        strona, blad_html = _wczytaj_strone(cel)
        if blad_html:
            return False, blad_html
        soup = strona.soup
        if not selektor_html:
            return False, "nie podano selektora HTML dla css_dla"
        tagi = soup.select(selektor_html)
        if not tagi:
            return False, f"{strona.nazwa}: brak elementu {selektor_html!r}"
        opis_el = selektor_html

    for tag in tagi:
        pasujace = []
        uzyto_id = False
        for sel, dekl in reguly.items():
            if _selektor_pasuje_do_tagu(soup, tag, sel, wymagana_pseudoklasa=pseudoklasa):
                if zakaz_id and "#" in sel and _sprawdz_dekl(dekl, wlasciwosc, wartosc):
                    uzyto_id = True
                    continue
                pasujace.append((_specyficznosc_selektora(sel), dekl))
        pasujace.sort(key=lambda x: x[0])
        pasujace_dekl = {}
        for _, dekl in pasujace:
            pasujace_dekl.update(dekl)
        if _sprawdz_dekl(pasujace_dekl, wlasciwosc, wartosc):
            return True, ""
        if akceptuj_flex_grid and wlasciwosc.lower() == "width" and _ma_szerokosc_flex_lub_grid(reguly, soup, tag, wartosc):
            return True, ""
        if zakaz_id and uzyto_id:
            return False, f"w {plik_css} właściwość {wlasciwosc}: {wartosc} dla {opis_el} ustawiono przez #id (wymagana klasa)"

    pseudo_txt = f":{pseudoklasa}" if pseudoklasa else ""
    return False, f"w {plik_css} dla {opis_el}{pseudo_txt} brak {wlasciwosc}: {wartosc}"


# ---------------------------------------------------------------------------
# Grafiki (Pillow)
# ---------------------------------------------------------------------------

def obraz(
    sciezka,
    szerokosc=None,
    wysokosc=None,
    tolerancja=0,
    przezroczyste=None,
    skala_szarosci=None,
    format=None,
    klatki=None,
    czas_klatki=None,
    czas_tolerancja=0,
):
    """Sprawdza właściwości pliku graficznego (wymiary, przezroczystość, skalę szarości, format, GIF)."""
    ok, powod = plik_istnieje(sciezka)
    if not ok:
        return False, powod

    pelna = _sciezka_rozwiazania(sciezka)
    try:
        im = Image.open(pelna)
        im.load()
    except Exception as e:
        return False, f"nie można otworzyć obrazu {sciezka}: {e}"

    if format is not None:
        dozwolone = [format] if isinstance(format, str) else list(format)
        dozwolone_norm = {("JPEG" if f.upper() == "JPG" else f.upper()) for f in dozwolone}
        akt_fmt = (im.format or "").upper()
        if akt_fmt not in dozwolone_norm:
            return False, f"{sciezka}: format to {akt_fmt}, oczekiwano {'/'.join(sorted(dozwolone_norm))}"

    w, h = im.size
    if szerokosc is not None and abs(w - szerokosc) > tolerancja:
        tol = f" (±{tolerancja})" if tolerancja else ""
        return False, f"{sciezka}: szerokość to {w}px, oczekiwano {szerokosc}px{tol}"
    if wysokosc is not None and abs(h - wysokosc) > tolerancja:
        tol = f" (±{tolerancja})" if tolerancja else ""
        return False, f"{sciezka}: wysokość to {h}px, oczekiwano {wysokosc}px{tol}"

    if przezroczyste is True:
        ma_przezroczyste = False
        if "A" in im.getbands():
            min_a, _ = im.getchannel("A").getextrema()
            ma_przezroczyste = min_a == 0
        elif "transparency" in im.info:
            rgba = im.convert("RGBA")
            min_a, _ = rgba.getchannel("A").getextrema()
            ma_przezroczyste = min_a == 0
        if not ma_przezroczyste:
            return False, f"{sciezka}: brak przezroczystego tła (brak pikseli z alfa=0)"

    if skala_szarosci is True:
        jest_szary = False
        if im.mode in ("L", "LA", "1"):
            jest_szary = True
        else:
            rgb = im.convert("RGB")
            r, g, b = rgb.split()
            d1 = ImageChops.difference(r, g).getextrema()[1]
            d2 = ImageChops.difference(g, b).getextrema()[1]
            jest_szary = max(d1, d2) <= 5
        if not jest_szary:
            return False, f"{sciezka}: obraz nie jest w skali szarości"

    if klatki is not None:
        n_frames = getattr(im, "n_frames", 1)
        if n_frames != klatki:
            return False, f"{sciezka}: liczba klatek to {n_frames}, oczekiwano {klatki}"

    if czas_klatki is not None:
        dur = im.info.get("duration")
        if dur is None or abs(dur - czas_klatki) > czas_tolerancja:
            return False, f"{sciezka}: czas klatki to {dur}ms, oczekiwano {czas_klatki}ms"

    return True, ""


# ---------------------------------------------------------------------------
# JavaScript (sprawdzanie statyczne bez przeglądarki)
# ---------------------------------------------------------------------------

def _wczytaj_js(cel):
    """Wczytuje kod JS z pliku .js albo ze znaczników <script> w pliku HTML."""
    ok, powod = plik_istnieje(cel)
    if not ok:
        return None, powod
    tresc = _czytaj_tekst(_sciezka_rozwiazania(cel))
    if cel.lower().endswith((".html", ".htm", ".php")):
        soup = BeautifulSoup(tresc, "html.parser")
        czesci = [sc.get_text() for sc in soup.find_all("script") if not sc.get("src")]
        for sc in soup.find_all("script"):
            src = (sc.get("src") or "").strip().lstrip("./")
            if src and _istnieje_dokladnie(_stan.folder_rozwiazania, src):
                czesci.append(_czytaj_tekst(_sciezka_rozwiazania(src)))
        kod = "\n".join(czesci)
        if not kod.strip():
            return None, f"brak kodu JavaScript w {cel} i podpiętych plikach"
        return kod, None
    return tresc, None


def js_istnieje(cel):
    kod, blad = _wczytaj_js(cel)
    if blad:
        return False, blad
    if not kod.strip():
        return False, f"kod JavaScript w {cel} jest pusty"
    return True, ""


def js_zawiera(cel, wzorzec, regex=False, bez_wielkosci=False):
    kod, blad = _wczytaj_js(cel)
    if blad:
        return False, blad
    if regex:
        flagi = re.IGNORECASE | re.DOTALL if bez_wielkosci else re.DOTALL
        if re.search(wzorzec, kod, flagi):
            return True, ""
        return False, f"w JS ({cel}) brak dopasowania {wzorzec!r}"
    if bez_wielkosci:
        if wzorzec.lower() in kod.lower():
            return True, ""
    elif wzorzec in kod:
        return True, ""
    return False, f"w JS ({cel}) brak fragmentu {wzorzec!r}"


def js_funkcja(cel, nazwa=None):
    kod, blad = _wczytaj_js(cel)
    if blad:
        return False, blad
    if nazwa is None:
        if re.search(r"\bfunction\s+\w+\s*\(|\b(?:const|let|var)\s+\w+\s*=\s*(?:\([^)]*\)|\w+)\s*=>", kod):
            return True, ""
        return False, f"w JS ({cel}) nie znaleziono definicji funkcji"
    wzorzec = rf"\bfunction\s+{re.escape(nazwa)}\s*\(|\b(?:const|let|var)\s+{re.escape(nazwa)}\s*=\s*(?:function|\([^)]*\)\s*=>|\w+\s*=>)"
    if re.search(wzorzec, kod):
        return True, ""
    return False, f"w JS ({cel}) nie znaleziono funkcji {nazwa!r}"


def js_tablica(cel, dokladnie=None, min_elementow=None):
    """Sprawdza czy w kodzie JS zdefiniowano tablicę o wymaganej liczbie elementów (literał [...])."""
    kod, blad = _wczytaj_js(cel)
    if blad:
        return False, blad
    # Usuwamy komentarze JS
    bez_kom = re.sub(r"//[^\n]*|/\*.*?\*/", "", kod, flags=re.S)
    for m in re.finditer(r"=\s*\[(.*?)\]", bez_kom, re.S):
        wnetrze = m.group(1).strip()
        if not wnetrze:
            ile = 0
        else:
            # Liczymy elementy rozdzielone przecinkami poza stringami
            elementy = re.findall(r"""(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`|[^,\s][^,]*)""", wnetrze)
            ile = len([e for e in elementy if e.strip()])
        if dokladnie is not None and ile == dokladnie:
            return True, ""
        if min_elementow is not None and dokladnie is None and ile >= min_elementow:
            return True, ""
    ocz = f"dokładnie {dokladnie}" if dokladnie is not None else f"min. {min_elementow}"
    return False, f"w JS ({cel}) nie znaleziono tablicy o liczbie elementów: {ocz}"
