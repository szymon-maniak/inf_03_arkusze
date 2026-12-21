"""Odswieza w README.md tabelke postepu i liste nierozwiazanych arkuszy.

Uruchom w folderze repo:  python3 aktualizuj_readme.py
Arkusz liczy sie jako rozwiazany, gdy ma folder zaczynajacy sie od "rozwiazanie" z plikami w srodku.
Pliki ukryte (np. .DS_Store) sa pomijane.
"""
import os
import re

NAZWY = {"inf03": "INF.03", "ee09": "EE.09", "e14": "E.14"}
START = "<!-- postep:start -->"
KONIEC = "<!-- postep:koniec -->"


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
    if START not in tekst or KONIEC not in tekst:
        print(f"Brak znacznikow {START} i {KONIEC} w README.md")
        return
    przed = tekst.split(START)[0]
    po = tekst.split(KONIEC)[1]
    egzaminy = zbierz_egzaminy()
    nowy = przed + START + "\n" + zbuduj_sekcje(egzaminy, policz_teorie()) + "\n" + KONIEC + po
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(nowy)
    rozw = sum(1 for e in egzaminy if e[3])
    print(f"README zaktualizowane: {rozw}/{len(egzaminy)} arkuszy rozwiązanych.")


if __name__ == "__main__":
    main()
