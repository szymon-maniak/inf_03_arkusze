# 💻 Egzamin zawodowy INF.03 / EE.09 / E.14

Zbiór arkuszy z egzaminu zawodowego z kwalifikacji **INF.03** oraz starszych **EE.09** i **E.14** – części praktycznej i pisemnej. Do każdego arkusza praktycznego są materiały potrzebne do wykonania zadań, zasady oceniania i (tam, gdzie już są) moje rozwiązania.

Najlepiej najpierw rozwiązać zadanie samodzielnie, a dopiero potem zajrzeć do folderu `rozwiazanie`.

## 📂 Struktura

Arkusze są podzielone najpierw na **lata**, a w każdym roku na **kwalifikacje**:

```
2025/
  inf03/
    inf03-2025-06-01/
      inf03-2025-06-01-arkusz.pdf    – treść zadania
      inf03-2025-06-01-zasady.pdf    – zasady oceniania
      inf03-2025-06-01-pliki.7z      – oryginalne archiwum z egzaminu (hasło jest w arkuszu)
      materialy/                     – rozpakowane pliki do wykonania zadania
      rozwiazanie/                   – rozwiązanie
TEORIA/
  2024/
    ee09/
      ee09-2024-01/
        ee09-2024-01-arkusz.pdf      – test pisemny
        ee09-2024-01-odpowiedzi.pdf  – klucz odpowiedzi
```

Nazwa folderu i plików to zawsze `kwalifikacja-rok-miesiąc-numer`, np. `inf03-2025-06-01` to INF.03, czerwiec 2025, arkusz nr 01. Miesiąc `01` to sesja zimowa (styczeń), `06` to sesja letnia (czerwiec).

Niektóre rozwiązania mają kilka wersji – wtedy są w folderach `rozwiazanie-2`, `rozwiazanie-php`, `rozwiazanie-js` albo `rozwiazanie-petla-for` / `rozwiazanie-petla-while`.

Po dodaniu nowego rozwiązania odśwież poniższe statystyki poleceniem `python3 aktualizuj_readme.py`.

## ✅ Sprawdzarka

W folderach egzaminów znajdują się skrypty `sprawdz.py` (korzystające ze wspólnego modułu `sprawdzarka.py`), które sprawdzają rozwiązanie kryterium po kryterium z zasad oceniania.

Wymagania:
- Python 3 oraz pakiety: `pip install pymysql pillow beautifulsoup4`
- uruchomiony serwer MySQL / MariaDB (`localhost`, użytkownik `root`, bez hasła – ustawienia na górze `sprawdzarka.py`)
- `php` dostępny w `PATH` (dla arkuszy z PHP)

Uruchamianie z folderu konkretnego egzaminu:

```bash
python3 sprawdz.py                  # sprawdza folder rozwiazanie/
python3 sprawdz.py rozwiazanie-2    # sprawdza inną wersję rozwiązania
```

<!-- postep:start -->
## 📊 Postęp

| Kwalifikacja | Arkusze praktyczne | Rozwiązane | Nierozwiązane | Testy pisemne |
|---|---|---|---|---|
| INF.03 | 82 | 82 | 0 | 0 |
| EE.09 | 44 | 44 | 0 | 11 |
| E.14 | 38 | 38 | 0 | 24 |
| **Razem** | **164** | **164** | **0** | **35** |

## ❌ Arkusze bez rozwiązania

Przy każdym arkuszu podany jest miesiąc i numer, np. `06-01` = czerwiec, arkusz 01.

### Arkusze bez zasad oceniania

[e14-2018-01-01](2018/e14/e14-2018-01-01), [e14-2018-01-02](2018/e14/e14-2018-01-02), [e14-2018-01-03](2018/e14/e14-2018-01-03), [e14-2018-01-04](2018/e14/e14-2018-01-04), [e14-2024-01-01](2024/e14/e14-2024-01-01), [ee09-2024-01-01](2024/ee09/ee09-2024-01-01), [ee09-2024-01-02](2024/ee09/ee09-2024-01-02), [inf03-2024-01-03](2024/inf03/inf03-2024-01-03), [inf03-2024-01-07](2024/inf03/inf03-2024-01-07), [e14-2025-01-01](2025/e14/e14-2025-01-01), [ee09-2025-01-01](2025/ee09/ee09-2025-01-01)

<!-- postep:koniec -->

**Powodzenia!** 💪
