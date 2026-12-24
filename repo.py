"""Zarzadzanie repo z arkuszami. Uruchom:  python3 repo.py pomoc"""
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import zipfile
import zlib

WINDOWS = os.name == "nt"
PYTHON = "python" if WINDOWS else "python3"

POMOC = """Zarządzanie repo z arkuszami:

  python3 repo.py stan [rok]            co jest, a czego brakuje przy każdym egzaminie
  python3 repo.py readme                odświeża w README.md postęp i spis arkuszy
  python3 repo.py sprawdz [rok | id]    uruchamia sprawdz.py na wszystkich wersjach rozwiązań
  python3 repo.py nowy <id>             przygotowuje folder nowego egzaminu, np. inf03-2027-01-01
  python3 repo.py pomoc                 ta lista""".replace("python3", PYTHON)

LIMIT_CZASU = 180  # sekundy na jeden egzamin (wszystkie wersje rozwiązania razem) w poleceniu „sprawdz”
LIMIT_PRZYWRACANIA = 120  # tyle po przerwaniu testu sprawdzarka ma na przywrócenie bazy użytkownika


# ---------------------------------------------------------------------------
# readme
# ---------------------------------------------------------------------------

NAZWY = {"inf03": "INF.03", "ee09": "EE.09", "e14": "E.14"}
START = "<!-- postep:start -->"
KONIEC = "<!-- postep:koniec -->"
SPIS_START = "<!-- spis:start -->"
SPIS_KONIEC = "<!-- spis:koniec -->"


def foldery(sciezka):
    """Nazwy podfolderow bez ukrytych."""
    return sorted(n for n in os.listdir(sciezka)
                  if not n.startswith(".") and os.path.isdir(os.path.join(sciezka, n)))


def ma_rozwiazanie(folder):
    for nazwa in foldery(folder):
        if nazwa.startswith("rozwiazanie"):
            for _, _, pliki in os.walk(os.path.join(folder, nazwa)):
                if any(not p.startswith(".") for p in pliki):
                    return True
    return False


def pliki(folder):
    """Nazwy plikow (bez ukrytych) w folderze."""
    return sorted(n for n in os.listdir(folder)
                  if not n.startswith(".") and os.path.isfile(os.path.join(folder, n)))


def technologie(folder):
    """Technologie uzyte w rozwiazaniach: PHP, JS, SQL."""
    tech = set()
    for nazwa in foldery(folder):
        if not nazwa.startswith("rozwiazanie"):
            continue
        for sciezka, _, nazwy in os.walk(os.path.join(folder, nazwa)):
            for p in nazwy:
                niska = p.lower()
                if niska.endswith(".php"):
                    tech.add("PHP")
                elif niska.endswith(".js"):
                    tech.add("JS")
                elif niska.endswith(".sql") or niska in ("kwerendy.txt", "zapytania.txt", "baza.txt"):
                    tech.add("SQL")
                elif niska.endswith((".html", ".htm")):
                    try:
                        with open(os.path.join(sciezka, p), encoding="utf-8", errors="ignore") as f:
                            if "<script" in f.read().lower():
                                tech.add("JS")
                    except OSError:
                        pass
    return [t for t in ("PHP", "JS", "SQL") if t in tech]


def zbuduj_spis(egzaminy):
    linie = ['<a id="spis-arkuszy"></a>', "", "## 🗂️ Spis arkuszy", "",
             "Kliknij rok, żeby rozwinąć listę. 📄 – treść zadania, 📋 – zasady oceniania.", ""]
    for rok in sorted({e[0] for e in egzaminy}, reverse=True):
        z_roku = [e for e in egzaminy if e[0] == rok]
        linie += [f"<details>", f"<summary><b>{rok}</b> ({len(z_roku)})</summary>", "",
                  "| Arkusz | Treść | Zasady | Rozwiązanie | Technologie |",
                  "|---|---|---|---|---|"]
        for kw in NAZWY:
            for r, k, egz, _, _ in z_roku:
                if k != kw:
                    continue
                folder = f"{r}/{k}/{egz}"
                nazwy_plikow = pliki(folder)
                tresc = f"[📄]({folder}/{egz}-arkusz.pdf)" if f"{egz}-arkusz.pdf" in nazwy_plikow else "—"
                zasady = next((p for p in nazwy_plikow if p == f"{egz}-zasady.pdf"), None) \
                    or next((p for p in nazwy_plikow if p.startswith(f"{egz}-zasady.")), None)
                zasady = f"[📋]({folder}/{zasady})" if zasady else "—"
                wersje = [n for n in foldery(folder) if n.startswith("rozwiazanie")]
                rozw = ", ".join(
                    f"[{'rozwiązanie' if n == 'rozwiazanie' else n[len('rozwiazanie-'):]}]({folder}/{n})"
                    for n in wersje) or "—"
                tech = " ".join(f"`{t}`" for t in ["HTML", "CSS"] + technologie(folder))
                linie.append(f"| [{egz}]({folder}) | {tresc} | {zasady} | {rozw} | {tech} |")
        linie += ["", "</details>", ""]

    if os.path.isdir("TEORIA"):
        linie += ["### 📝 Testy pisemne (TEORIA)", "", "| Kwalifikacja | Sesje |", "|---|---|"]
        for kw in NAZWY:
            sesje = []
            for rok in foldery("TEORIA"):
                if os.path.isdir(os.path.join("TEORIA", rok, kw)):
                    for t in foldery(os.path.join("TEORIA", rok, kw)):
                        sesje.append(f"[{t[len(kw) + 1:]}](TEORIA/{rok}/{kw}/{t})")
            if sesje:
                linie.append(f"| {NAZWY[kw]} | {', '.join(sesje)} |")
        linie.append("")
    return "\n".join(linie)


def podmien(tekst, start, koniec, tresc):
    if start not in tekst or koniec not in tekst:
        print(f"Brak znacznikow {start} i {koniec} w README.md – pomijam tę sekcję")
        return tekst
    przed = tekst.split(start)[0]
    po = tekst.split(koniec)[1]
    return przed + start + "\n" + tresc + "\n" + koniec + po


def zbierz_egzaminy():
    egzaminy = []
    for rok in sorted(os.listdir(".")):
        if not re.fullmatch(r"\d{4}", rok):
            continue
        for kw in sorted(os.listdir(rok)):
            if kw not in NAZWY:
                continue
            for egz in sorted(os.listdir(os.path.join(rok, kw))):
                folder = os.path.join(rok, kw, egz)
                if not os.path.isdir(folder):
                    continue
                zasady = any("-zasady." in p for p in os.listdir(folder))
                egzaminy.append((rok, kw, egz, ma_rozwiazanie(folder), zasady))
    return egzaminy


def policz_teorie():
    licznik = {kw: 0 for kw in NAZWY}
    if os.path.isdir("TEORIA"):
        for rok in foldery("TEORIA"):
            for kw in foldery(os.path.join("TEORIA", rok)):
                if kw in licznik:
                    licznik[kw] += len(foldery(os.path.join("TEORIA", rok, kw)))
    return licznik


def zbuduj_sekcje(egzaminy, teoria):
    linie = ["## 📊 Postęp", "",
             "| Kwalifikacja | Arkusze praktyczne | Rozwiązane | Nierozwiązane | Testy pisemne |",
             "|---|---|---|---|---|"]
    suma = [0, 0, 0]
    for kw in NAZWY:
        wszystkie = [e for e in egzaminy if e[1] == kw]
        rozw = sum(1 for e in wszystkie if e[3])
        linie.append(f"| {NAZWY[kw]} | {len(wszystkie)} | {rozw} | {len(wszystkie) - rozw} | {teoria[kw]} |")
        suma[0] += len(wszystkie)
        suma[1] += rozw
        suma[2] += teoria[kw]
    linie.append(f"| **Razem** | **{suma[0]}** | **{suma[1]}** | **{suma[0] - suma[1]}** | **{suma[2]}** |")

    if suma[0] == suma[1]:
        linie += ["", "Wszystkie arkusze są rozwiązane ✅", ""]
    else:
        linie += ["", "## ❌ Arkusze bez rozwiązania", ""]
        for kw in NAZWY:
            lata = {}
            for rok, k, egz, rozw, _ in egzaminy:
                if k == kw and not rozw:
                    lata.setdefault(rok, []).append(egz)
            if not lata:
                continue
            linie += [f"### {NAZWY[kw]}", ""]
            for rok in sorted(lata):
                linki = ", ".join(f"[{e[len(kw) + 6:]}]({rok}/{kw}/{e})" for e in lata[rok])
                linie.append(f"- **{rok}:** {linki}")
            linie.append("")
        linie += ["Przy każdym arkuszu podany jest miesiąc i numer, np. `06-01` = czerwiec, arkusz 01.", ""]

    bez_zasad = [e for e in egzaminy if not e[4]]
    if bez_zasad:
        linie += ["### Arkusze bez zasad oceniania", "",
                  ", ".join(f"[{egz}]({rok}/{kw}/{egz})" for rok, kw, egz, _, _ in bez_zasad), ""]
    return "\n".join(linie)


def polecenie_readme():
    with open("README.md", encoding="utf-8") as f:
        tekst = f.read()
        konce_linii = f.newlines if isinstance(f.newlines, str) else "\n"  # LF albo CRLF – zostają bez zmian
    egzaminy = zbierz_egzaminy()
    tekst = podmien(tekst, START, KONIEC, zbuduj_sekcje(egzaminy, policz_teorie()))
    tekst = podmien(tekst, SPIS_START, SPIS_KONIEC, zbuduj_spis(egzaminy))
    with open("README.md", "w", encoding="utf-8", newline=konce_linii) as f:
        f.write(tekst)
    rozw = sum(1 for e in egzaminy if e[3])
    print(f"README zaktualizowane: {rozw}/{len(egzaminy)} arkuszy rozwiązanych.")


# ---------------------------------------------------------------------------
# Wspólne
# ---------------------------------------------------------------------------

def koniec_z_bledem(komunikat):
    print(komunikat)
    sys.exit(1)


def wersje_rozwiazan(folder):
    """Niepuste foldery rozwiazanie*."""
    return [n for n in foldery(folder) if n.startswith("rozwiazanie") and ma_pliki(os.path.join(folder, n))]


def ma_pliki(folder):
    return any(not p.startswith(".") for _, _, nazwy in os.walk(folder) for p in nazwy)


def wybierz_egzaminy(wybor):
    """Lista (id, folder) wszystkich egzaminów, z jednego roku albo jednego egzaminu."""
    return [(egz, os.path.join(rok, kw, egz)) for rok, kw, egz, _, _ in zbierz_egzaminy()
            if wybor in (None, rok, egz)]


# ---------------------------------------------------------------------------
# stan
# ---------------------------------------------------------------------------

KOLUMNY = ["arkusz", "zasady", "archiwum", "materialy", "rozwiązanie", "sprawdz.py"]
BRAKI = ["brak arkusza", "brak zasad", "brak archiwum", "brak materialy/", "brak rozwiązania", "brak sprawdz.py"]


def stan_egzaminu(egz, folder):
    """Lista True/False w kolejności KOLUMNY."""
    nazwy = pliki(folder)
    return [
        f"{egz}-arkusz.pdf" in nazwy,
        f"{egz}-zasady.pdf" in nazwy or f"{egz}-zasady.xlsx" in nazwy,
        f"{egz}-pliki.7z" in nazwy or f"{egz}-pliki.zip" in nazwy,
        ma_pliki(os.path.join(folder, "materialy")),
        bool(wersje_rozwiazan(folder)),
        "sprawdz.py" in nazwy,
    ]


def niezgodne_nazwy(rok=None):
    """Ścieżki plików i folderów, które nie pasują do standardu nazw."""
    zle = []

    def przejrzyj(folder, wzor_folderu, wzor_pliku=None):
        """Zwraca podfoldery zgodne ze wzorem, resztę dopisuje do listy."""
        dobre = []
        for n in sorted(os.listdir(folder)):
            sciezka = os.path.join(folder, n)
            if n.startswith(".") or n == "__pycache__":
                continue
            jest_folderem = os.path.isdir(sciezka)
            wzor = wzor_folderu if jest_folderem else wzor_pliku
            if not wzor or not re.fullmatch(wzor, n):
                zle.append(sciezka + ("/" if jest_folderem else ""))
            elif jest_folderem:
                dobre.append(n)
        return dobre

    kwalifikacje = "|".join(NAZWY)
    lata = [n for n in przejrzyj(".", r"\d{4}|TEORIA", r".+\.(py|md|txt)") if n != "TEORIA"]
    for r in lata:
        if rok not in (None, r):
            continue
        for kw in przejrzyj(r, kwalifikacje):
            for egz in przejrzyj(f"{r}/{kw}", rf"{kw}-{r}-\d\d-\d\d"):
                przejrzyj(f"{r}/{kw}/{egz}", r"materialy|rozwiazanie(-[a-z0-9]+)*|moje.*",
                          rf"{egz}-(arkusz\.pdf|zasady\.(pdf|xlsx)|pliki\.(7z|zip))|sprawdz\.py")
    if os.path.isdir("TEORIA"):
        for r in przejrzyj("TEORIA", r"\d{4}"):
            if rok not in (None, r):
                continue
            for kw in przejrzyj(f"TEORIA/{r}", kwalifikacje):
                for test in przejrzyj(f"TEORIA/{r}/{kw}", rf"{kw}-{r}-\d\d"):
                    przejrzyj(f"TEORIA/{r}/{kw}/{test}", None, rf"{test}-(arkusz|odpowiedzi)\.pdf")
    return [os.path.normpath(z) + ("/" if z.endswith("/") else "") for z in zle]


def polecenie_stan(rok=None):
    egzaminy = wybierz_egzaminy(rok)
    testy = []
    if os.path.isdir("TEORIA"):
        testy = [(t, f"TEORIA/{r}/{kw}/{t}") for r in foldery("TEORIA") if rok in (None, r)
                 for kw in foldery(f"TEORIA/{r}") for t in foldery(f"TEORIA/{r}/{kw}")]
    zle_nazwy = niezgodne_nazwy(rok)
    if rok and not (re.fullmatch(r"\d{4}", rok) and (egzaminy or testy or zle_nazwy)):
        koniec_z_bledem(f"Nie ma egzaminów z roku „{rok}”.")

    braki = []
    if egzaminy:
        print(f"{'egzamin':<18}" + "  ".join(KOLUMNY))
    for egz, folder in egzaminy:
        stan = stan_egzaminu(egz, folder)
        print(f"{egz:<18}" + "  ".join(("✓" if s else "✗").center(len(k)) for s, k in zip(stan, KOLUMNY)).rstrip())
        if not all(stan):
            braki.append(f"{egz}: " + ", ".join(b for s, b in zip(stan, BRAKI) if not s))

    braki_teorii = []
    for test, folder in testy:
        brak = [opis for k, opis in (("arkusz", "brak arkusza"), ("odpowiedzi", "brak odpowiedzi"))
                if f"{test}-{k}.pdf" not in pliki(folder)]
        if brak:
            braki_teorii.append(f"TEORIA {test}: " + ", ".join(brak))

    print("\nBraki:")
    print("\n".join(f"  {b}" for b in braki + braki_teorii) or "  nie ma")
    print("\nNazwy niezgodne ze standardem:")
    print("\n".join(f"  {z}" for z in zle_nazwy) or "  nie ma")
    print(f"\nEgzaminy praktyczne: {len(egzaminy) - len(braki)}/{len(egzaminy)} kompletnych")
    print(f"Testy pisemne (TEORIA): {len(testy) - len(braki_teorii)}/{len(testy)} kompletnych")


# ---------------------------------------------------------------------------
# sprawdz
# ---------------------------------------------------------------------------

def sprawdz_srodowisko():
    """Kończy program z komunikatem, gdy brakuje bibliotek, MySQL albo php."""
    try:
        import pymysql
        import sprawdzarka
    except ImportError as e:
        koniec_z_bledem(f"Brakuje biblioteki {e.name}. Doinstaluj: pip install pymysql pillow beautifulsoup4")
    problemy = []
    try:
        pymysql.connect(host=sprawdzarka.DB_HOST, port=sprawdzarka.DB_PORT, user=sprawdzarka.DB_USER,
                        password=sprawdzarka.DB_PASS, connect_timeout=5).close()
    except Exception as e:
        problemy.append(f"MySQL / MariaDB nie odpowiada ({sprawdzarka.DB_USER}@{sprawdzarka.DB_HOST}:"
                        f"{sprawdzarka.DB_PORT}) – {sprawdzarka._URUCHOM_MYSQL}.\n    {e}")
    if not sprawdzarka._znajdz_php():
        problemy.append(sprawdzarka._BRAK_PHP if WINDOWS else
                        "Nie znaleziono php – zainstaluj je albo dodaj do PATH.")
    if problemy:
        koniec_z_bledem("Nie można uruchomić sprawdzania:\n" + "\n".join(f"  - {p}" for p in problemy))


def zatrzymaj(proces):
    """Przerywa sprawdz.py razem z uruchomionym przez niego serwerem PHP i przeglądarką. Zwraca uwagi o bazie."""
    bledy = ""
    try:
        # sprawdzarka po przerwaniu przywraca bazę, która istniała przed testem
        proces.send_signal(signal.CTRL_BREAK_EVENT if WINDOWS else signal.SIGINT)
        bledy = proces.communicate(timeout=LIMIT_PRZYWRACANIA)[1]
    except subprocess.TimeoutExpired:
        bledy = f"Sprawdzarka: baza nie została przywrócona w {LIMIT_PRZYWRACANIA} s – zrobi to następne uruchomienie"
    except OSError:
        pass
    if WINDOWS:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proces.pid)], capture_output=True)
    else:
        try:
            os.killpg(proces.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
    proces.communicate()
    return uwagi_o_bazie(bledy)


def uwagi_o_bazie(bledy):
    """Komunikaty sprawdzarki o kopii i przywracaniu bazy."""
    return "\n".join(li for li in bledy.splitlines() if li.startswith("Sprawdzarka:"))


def uruchom_sprawdz(folder, wersja, limit):
    """Zwraca (wyjście, błędy, kod wyjścia); kod None = przekroczony limit czasu."""
    grupa = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if WINDOWS else {"start_new_session": True}
    proces = subprocess.Popen([sys.executable, "sprawdz.py", wersja], cwd=folder, text=True, encoding="utf-8",
                              errors="replace", stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              env={**os.environ, "PYTHONIOENCODING": "utf-8"}, **grupa)
    koniec = time.monotonic() + limit
    try:
        while True:
            try:
                # w Windows Ctrl+C działa dopiero po zakończeniu czekania, więc czekamy krótkimi odcinkami
                wyjscie, bledy = proces.communicate(timeout=min(limit, 0.5) if WINDOWS else limit)
                return wyjscie, bledy, proces.returncode
            except subprocess.TimeoutExpired:
                if time.monotonic() >= koniec:
                    return "", zatrzymaj(proces), None
    except KeyboardInterrupt:
        print("\nPrzerywam test i przywracam bazę…", flush=True)
        uwagi = zatrzymaj(proces)
        if uwagi:
            print(uwagi)
        raise


def polecenie_sprawdz(wybor=None):
    egzaminy = wybierz_egzaminy(wybor)
    if not egzaminy:
        koniec_z_bledem(f"Nie ma egzaminu ani roku „{wybor}”.")
    sprawdz_srodowisko()

    wszystkich = bez_bledow = 0
    niespelnione, bledy_skryptow, pominiete = [], [], []
    for egz, folder in egzaminy:
        wersje = wersje_rozwiazan(folder)
        if not wersje or "sprawdz.py" not in pliki(folder):
            pominiete.append(f"{egz}: brak " + ("sprawdz.py" if wersje else "rozwiązania"))
            continue
        koniec = time.monotonic() + LIMIT_CZASU
        for wersja in wersje:
            nazwa = f"{egz} ({wersja})"
            wszystkich += 1
            poczatek = time.monotonic()
            wyjscie, bledy, kod = uruchom_sprawdz(folder, wersja, max(koniec - poczatek, 1))
            linie = wyjscie.splitlines()
            ile = {znak: sum(1 for li in linie if li.startswith(znak + " ")) for znak in "✓✗?"}
            zle = [li[2:] for li in linie if li.startswith("✗ ")]
            niespelnione += [f"{nazwa}: {li}" for li in zle]
            blad = None
            if kod is None:
                blad = f"przekroczony limit {LIMIT_CZASU} s na egzamin" + (f"\n{bledy}" if bledy else "")
            elif "Traceback" in bledy or not any(li.startswith("Podsumowanie:") for li in linie):
                blad = bledy.strip() or f"skrypt przerwany (kod {kod})"
            elif not any(ile.values()):
                blad = "sprawdz.py nie ma żadnych kryteriów"
            if blad:
                bledy_skryptow.append(f"{nazwa}: " + blad.replace("\n", "\n      "))
            elif not zle:
                bez_bledow += 1
            if not blad and uwagi_o_bazie(bledy):
                print(uwagi_o_bazie(bledy))
            print(f"{nazwa:<42} ✓ {ile['✓']:<3} ✗ {ile['✗']:<3} ? {ile['?']:<3} "
                  f"{time.monotonic() - poczatek:5.1f} s{'   BŁĄD SKRYPTU' if blad else ''}", flush=True)

    print("-" * 60)
    print(f"Wersje bez ✗: {bez_bledow}/{wszystkich}")
    for tytul, lista in (("Niespełnione kryteria", niespelnione), ("Błędy skryptów", bledy_skryptow),
                         ("Pominięte", pominiete)):
        if lista:
            print(f"\n{tytul} ({len(lista)}):")
            print("\n".join(f"  {x}" for x in lista))
    if niespelnione or bledy_skryptow:
        sys.exit(1)


# ---------------------------------------------------------------------------
# nowy
# ---------------------------------------------------------------------------

SZABLON = '''import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sprawdzarka import *

start("{egz}", bez_komentarzy=True)  # egzamin z bazą danych: dodaj baza="nazwa_bazy"

# R.1 ...
# recznie("R.1.1", "Zrzut ekranu z importu bazy")
# kryterium("R.2.1", "Tytuł strony: ...", html_tytul("index.php", "..."))

wynik()
'''


def tekst_pdf(plik):
    """Tekst z PDF-a (program pdftotext z pakietu poppler) albo "" – gdy się nie da."""
    if not shutil.which("pdftotext"):
        return ""
    return subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", plik, "-"],
                          capture_output=True, encoding="utf-8", errors="replace").stdout


def haslo_z_arkusza(plik):
    """Hasło do archiwum z treści arkusza („zabezpieczone hasłem: …”, „hasło: …”) albo None."""
    tekst = tekst_pdf(plik)
    m = re.search(r"has[łl]\w*[^:.\n]{0,40}:\s*(\S+)", tekst, re.I) \
        or re.search(r"zabezpieczon\w*\s+(?:jest\s+)?has[łl]em\s+(\S+)", tekst, re.I)
    return m.group(1) if m else None


def rozpoznaj(folder, nazwa):
    """Końcówka standardowej nazwy dla pobranego pliku (np. "arkusz.pdf") albo None."""
    niska = nazwa.lower()
    rozszerzenie = os.path.splitext(niska)[1]
    if rozszerzenie in (".7z", ".zip"):
        return "pliki" + rozszerzenie
    if rozszerzenie == ".xlsx":
        return "zasady.xlsx"
    if rozszerzenie != ".pdf":
        return None
    if re.search(r"zasady|oceniani|(?<![a-z])zo(?![a-z])", niska):
        return "zasady.pdf"
    if "arkusz" in niska:
        return "arkusz.pdf"
    tekst = tekst_pdf(os.path.join(folder, nazwa)).lower()
    if re.search(r"kod arkusza|zasady oceniania|\br\.1\.1\b", tekst):  # R.1.1 = numer kryterium
        return "zasady.pdf"
    if "czas trwania egzaminu" in tekst or "zdający" in tekst:
        return "arkusz.pdf"
    return None


def uporzadkuj_nazwy(folder, egz):
    znalezione = {}
    for nazwa in pliki(folder):
        if nazwa == "sprawdz.py" or re.fullmatch(rf"{egz}-(arkusz\.pdf|zasady\.(pdf|xlsx)|pliki\.(7z|zip))", nazwa):
            continue
        koncowka = rozpoznaj(folder, nazwa)
        if koncowka:
            znalezione.setdefault(koncowka, []).append(nazwa)
        else:
            print(f"  ! nie wiem, co to za plik: {nazwa} – zmień nazwę ręcznie na standardową")
    for koncowka, nazwy in znalezione.items():
        cel = f"{egz}-{koncowka}"
        if len(nazwy) > 1:
            print(f"  ! kilka plików pasuje do {cel}: {', '.join(nazwy)} – zmień nazwę ręcznie")
            continue
        zrodlo, sciezka_celu = os.path.join(folder, nazwy[0]), os.path.join(folder, cel)
        if os.path.exists(sciezka_celu) and not os.path.samefile(zrodlo, sciezka_celu):
            print(f"  ! {cel} już istnieje – zostawiam {nazwy[0]} bez zmian")
            continue
        os.rename(zrodlo, sciezka_celu)
        print(f"  {nazwy[0]} → {cel}")


def rozpakuj(archiwum, cel, haslo):
    """Rozpakowuje archiwum. Zwraca False, gdy hasło jest złe albo go brakuje."""
    if archiwum.endswith(".7z"):
        import lzma
        import py7zr
        try:
            with py7zr.SevenZipFile(archiwum, password=haslo) as z:
                if z.needs_password() and not haslo:
                    return False
                z.extractall(cel)
        except py7zr.exceptions.PasswordRequired:
            return False
        except (py7zr.exceptions.ArchiveError, lzma.LZMAError, zlib.error, EOFError, ValueError, TypeError):
            if haslo:  # przy złym haśle py7zr zgłasza różne błędy odczytu
                return False
            raise
        return True

    with zipfile.ZipFile(archiwum) as z:
        aes = any(i.compress_type == 99 for i in z.infolist())
    if aes:  # zwykły zipfile nie obsługuje szyfrowania AES
        import pyzipper
        otworz = pyzipper.AESZipFile
    else:
        otworz = zipfile.ZipFile
    try:
        with otworz(archiwum) as z:
            z.extractall(cel, pwd=haslo.encode() if haslo else None)
    except RuntimeError as e:
        if "password" in str(e).lower():
            return False
        raise
    except (zipfile.BadZipFile, zlib.error):
        if haslo:  # przypadkowo trafiona suma kontrolna hasła, ale dane są błędne
            return False
        raise
    return True


def rozpakuj_materialy(folder, egz):
    cel = os.path.join(folder, "materialy")
    archiwum = next((os.path.join(folder, f"{egz}-pliki.{r}") for r in ("7z", "zip")
                     if f"{egz}-pliki.{r}" in pliki(folder)), None)
    if os.path.isdir(cel) and os.listdir(cel):
        print("  materialy/ już istnieje – nie rozpakowuję")
        return
    if not archiwum:
        print(f"  ! brak archiwum – dodaj je do folderu i uruchom ponownie: {PYTHON} repo.py nowy {egz}")
        return

    haslo = None
    zrodlo = "bez hasła"
    zostalo_pytan = 3
    while True:
        robocze = tempfile.mkdtemp(prefix=".rozpakowywanie-", dir=folder)
        if WINDOWS:  # mkdtemp zawęża uprawnienia folderu, a materialy/ mają mieć takie jak reszta egzaminu
            os.rmdir(robocze)
            os.mkdir(robocze)
        try:
            if rozpakuj(archiwum, robocze, haslo):
                shutil.rmtree(os.path.join(robocze, "__MACOSX"), ignore_errors=True)
                srodek = robocze  # archiwa mają często wszystko w jednym folderze (pliki1/) – pomijamy go
                while len(os.listdir(srodek)) == 1 and os.path.isdir(os.path.join(srodek, os.listdir(srodek)[0])):
                    srodek = os.path.join(srodek, os.listdir(srodek)[0])
                if os.path.isdir(cel):
                    os.rmdir(cel)
                os.rename(srodek, cel)
                os.chmod(cel, 0o755)
                print(f"  rozpakowano materialy/ ({zrodlo})")
                return
        except ImportError as e:
            print(f"  ! do rozpakowania {os.path.basename(archiwum)} potrzebna jest biblioteka {e.name}. "
                  f"Doinstaluj: pip install {e.name}\n    i uruchom ponownie: {PYTHON} repo.py nowy {egz}")
            return
        except Exception as e:
            print(f"  ! nie udało się rozpakować {os.path.basename(archiwum)}: {e}")
            return
        finally:
            shutil.rmtree(robocze, ignore_errors=True)

        if zrodlo == "bez hasła":
            haslo = haslo_z_arkusza(os.path.join(folder, f"{egz}-arkusz.pdf"))
            zrodlo = f"hasło z arkusza: {haslo}"
            if haslo:
                continue
            print("  Nie udało się odczytać hasła z arkusza.")
        else:
            print(f"  Hasło „{haslo}” nie pasuje do archiwum.")
        try:
            haslo = input("  Podaj hasło do archiwum (Enter = pomiń): ").strip() if zostalo_pytan else ""
        except EOFError:
            print()
            haslo = ""
        zostalo_pytan -= 1
        zrodlo = "podane hasło"
        if not haslo:
            print("  ! archiwum nie zostało rozpakowane")
            return


def polecenie_nowy(egz):
    m = re.fullmatch(rf"({'|'.join(NAZWY)})-(\d{{4}})-(0[1-9]|1[0-2])-\d\d", egz)
    if not m:
        koniec_z_bledem(f"Zły identyfikator „{egz}”. Wzór: kwalifikacja-rok-miesiąc-numer, np. inf03-2027-01-01 "
                        f"(kwalifikacje: {', '.join(NAZWY)}).")
    folder = os.path.join(m.group(2), m.group(1), egz)
    print(f"{folder}/" + ("" if os.path.isdir(folder) else " – utworzono folder"))
    os.makedirs(folder, exist_ok=True)

    uporzadkuj_nazwy(folder, egz)
    rozpakuj_materialy(folder, egz)
    skrypt = os.path.join(folder, "sprawdz.py")
    if os.path.exists(skrypt):
        print("  sprawdz.py już istnieje – bez zmian")
    else:
        with open(skrypt, "w", encoding="utf-8", newline="\n") as f:
            f.write(SZABLON.format(egz=egz))
        print("  utworzono szablon sprawdz.py")

    brak = [b for s, b in zip(stan_egzaminu(egz, folder), BRAKI) if not s]
    print("Do uzupełnienia: " + (", ".join(brak) or "nic"))


# ---------------------------------------------------------------------------

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    # Program uruchomiony w tle (&) ignoruje SIGINT i przekazałby to sprawdz.py, którego nie dałoby się przerwać
    signal.signal(signal.SIGINT, signal.default_int_handler)
    for strumien in (sys.stdout, sys.stderr):
        strumien.reconfigure(encoding="utf-8")
    if WINDOWS:
        signal.signal(signal.SIGBREAK, signal.default_int_handler)
        if not sys.stdout.isatty() and not os.environ.get("PYTHONIOENCODING"):
            sys.stdout.write("\ufeff")  # po tym znaczniku PowerShell 5 poznaje UTF-8 przy przekierowaniu do pliku
        os.environ["PYTHONIOENCODING"] = "utf-8"  # sprawdzarka.py nie musi już ustawiać wyjścia
    polecenie, *argumenty = sys.argv[1:] or ["pomoc"]
    # nazwa: (funkcja, najmniej argumentów, najwięcej argumentów)
    polecenia = {"stan": (polecenie_stan, 0, 1), "readme": (polecenie_readme, 0, 0),
                 "sprawdz": (polecenie_sprawdz, 0, 1), "nowy": (polecenie_nowy, 1, 1)}
    if polecenie in ("pomoc", "-h", "--help"):
        print(POMOC)
    elif polecenie not in polecenia or not polecenia[polecenie][1] <= len(argumenty) <= polecenia[polecenie][2]:
        koniec_z_bledem(f"Nie rozumiem: {' '.join(sys.argv[1:])}\n\n{POMOC}")
    else:
        try:
            polecenia[polecenie][0](*argumenty)
        except KeyboardInterrupt:
            koniec_z_bledem("\nPrzerwano.")


if __name__ == "__main__":
    main()
