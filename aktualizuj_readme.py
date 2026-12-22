"""Odswieza w README.md tabelke postepu, liste nierozwiazanych arkuszy i spis wszystkich arkuszy.

Uruchom w folderze repo:  python3 aktualizuj_readme.py
Arkusz liczy sie jako rozwiazany, gdy ma folder zaczynajacy sie od "rozwiazanie" z plikami w srodku.
Pliki ukryte (np. .DS_Store) sa pomijane.
"""
import os
import re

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


def main():
    with open("README.md", encoding="utf-8") as f:
        tekst = f.read()
    egzaminy = zbierz_egzaminy()
    tekst = podmien(tekst, START, KONIEC, zbuduj_sekcje(egzaminy, policz_teorie()))
    tekst = podmien(tekst, SPIS_START, SPIS_KONIEC, zbuduj_spis(egzaminy))
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(tekst)
    rozw = sum(1 for e in egzaminy if e[3])
    print(f"README zaktualizowane: {rozw}/{len(egzaminy)} arkuszy rozwiązanych.")


if __name__ == "__main__":
    main()
