# 💻 Egzamin zawodowy INF.03 / EE.09 / E.14

Zbiór arkuszy z egzaminu zawodowego z kwalifikacji **INF.03** oraz starszych **EE.09** i **E.14** – części praktycznej i pisemnej.

- **164 arkusze praktyczne** z materiałami, zasadami oceniania i rozwiązaniami,
- **sprawdzarka** – do każdego arkusza skrypt, który sprawdza rozwiązanie kryterium po kryterium według oficjalnych zasad oceniania,
- **35 testów pisemnych** z kluczem odpowiedzi.

Część rozwiązań napisałem sam, a część powstała z pomocą AI (Claude i Gemini).

## 📥 Pobieranie

Kliknij zielony przycisk **Code** na górze strony i wybierz:

| Co wybrać | Co dostaniesz |
|---|---|
| **Download ZIP** – najprościej, do nauki | arkusze, zasady oceniania, materiały, rozwiązania i testy pisemne (ok. 690 MB) |
| **HTTPS** (adres do `git clone`) albo **Open with GitHub Desktop** | wszystko, razem ze sprawdzarką i oryginalnymi archiwami z hasłem |

W ZIP-ie nie ma sprawdzarki ani archiwów z hasłem – ich zawartość jest rozpakowana w folderach `materialy/`.

Repo z całą historią jest duże, więc szybciej pobierzesz je tak:

```bash
git clone --depth 1 https://github.com/szymon-maniak/arkusze-inf03-ee09-e14.git
```

## 🚀 Jak korzystać

1. Wybierz arkusz ze [spisu](#spis-arkuszy) i otwórz jego treść (`…-arkusz.pdf`).
2. Pliki do zadania są w folderze `materialy/` (albo w oryginalnym archiwum `…-pliki.7z` / `.zip` – hasło jest w arkuszu).
3. Rozwiąż zadanie samodzielnie, najlepiej w osobnym folderze w katalogu egzaminu, np. `moje/` (foldery `moje*` nie trafiają do gita).
4. Jeśli masz repo ze sprawdzarką (przez git clone), sprawdź się: w folderze egzaminu uruchom `python3 sprawdz.py moje` i zobacz, które kryteria spełniasz.
5. Na koniec porównaj swoją pracę z folderem `rozwiazanie/` i z zasadami oceniania.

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
      sprawdz.py                     – sprawdzarka tego arkusza
TEORIA/
  2024/
    ee09/
      ee09-2024-01/
        ee09-2024-01-arkusz.pdf      – test pisemny
        ee09-2024-01-odpowiedzi.pdf  – klucz odpowiedzi
```

Nazwa folderu i plików to zawsze `kwalifikacja-rok-miesiąc-numer`, np. `inf03-2025-06-01` to INF.03, czerwiec 2025, arkusz nr 01. Miesiąc `01` to sesja zimowa (styczeń), `06` to sesja letnia (czerwiec).

Niektóre rozwiązania mają kilka wersji – wtedy są w folderach `rozwiazanie-2`, `rozwiazanie-php`, `rozwiazanie-js` albo `rozwiazanie-petla-for` / `rozwiazanie-petla-while`.

W rozwiązaniach nie ma zrzutów ekranu (np. `kw1.png`), których wymaga część zadań – kryteria z nimi sprawdzarka oznacza jako „do sprawdzenia ręcznie”. W stopkach stron zamiast numeru PESEL jest imię i nazwisko.

## ✅ Sprawdzarka

W folderze każdego egzaminu jest skrypt `sprawdz.py` (korzysta ze wspólnego modułu `sprawdzarka.py`), który sprawdza rozwiązanie kryterium po kryterium z zasad oceniania. Strony PHP są uruchamiane na lokalnym serwerze, zapytania wykonywane na prawdziwej bazie, a skrypty JS – w przeglądarce bez okna.

Sprawdzarkę (`sprawdzarka.py` i skrypty `sprawdz.py`) napisały modele AI – Claude i Gemini – na podstawie oficjalnych zasad oceniania. Może się mylić, więc w razie wątpliwości decydują zasady oceniania w pliku `…-zasady.pdf`.

> ⚠️ Sprawdzarka została sprawdzona na **macOS** i **Windows 11** (XAMPP z PHP 8.5 i MariaDB 10.11, Python 3.13, Edge). Na Linuksie może nie działać poprawnie. Arkusze, materiały i rozwiązania są zwykłymi plikami, więc można z nich korzystać na każdym systemie.

Wymagania:
- Python 3 oraz pakiety: `pip install pymysql pillow beautifulsoup4`
- uruchomiony serwer MySQL / MariaDB (`localhost`, użytkownik `root`, bez hasła – ustawienia na górze `sprawdzarka.py`)
- `php` dostępny w `PATH` albo zainstalowany z XAMPP (dla arkuszy z PHP)
- opcjonalnie Chrome, Chromium albo Edge (do uruchamiania skryptów JS; bez przeglądarki takie kryteria są oznaczane „do sprawdzenia ręcznie”)

Uruchamianie z folderu konkretnego egzaminu:

```bash
python3 sprawdz.py                  # sprawdza folder rozwiazanie/
python3 sprawdz.py rozwiazanie-2    # sprawdza inną wersję rozwiązania
python3 sprawdz.py moje             # sprawdza Twoje rozwiązanie
```

Jeśli masz już bazę o tej samej nazwie co baza z arkusza (np. `sklep`), na czas testu jest ona zapisywana przez `mysqldump`, a potem przywracana – także po błędzie i Ctrl+C. Tak samo wracają konta MySQL. Kopie leżą w `~/.sprawdzarka_kopie/` i znikają po udanym przywróceniu. Gdy skrypt zostanie zabity w trakcie, bazę przywróci następne uruchomienie dowolnego testu z bazą, a to, co było w niej w tym momencie, zostawi w pliku `…-zastapiona.sql`. Bez programów `mysqldump` i `mysql` (są w XAMPP i Homebrew) istniejąca baza nie jest ruszana, a test się nie uruchomi.

Wynik to lista kryteriów: ✓ spełnione, ✗ niespełnione (z powodem), ? do sprawdzenia ręcznie. Opis funkcji do pisania własnych `sprawdz.py` jest w pliku [SPRAWDZARKA.md](https://github.com/szymon-maniak/arkusze-inf03-ee09-e14/blob/main/SPRAWDZARKA.md).

### Windows

1. Zainstaluj [XAMPP](https://www.apachefriends.org/) w `C:\xampp` (albo `D:\xampp`) i [Pythona 3](https://www.python.org/downloads/) z zaznaczoną opcją „Add python.exe to PATH”.
2. Otwórz XAMPP Control Panel i kliknij **Start** przy **MySQL**. Apache nie jest potrzebny.
3. W PowerShell albo cmd zainstaluj pakiety: `python -m pip install pymysql pillow beautifulsoup4 tzdata`
4. W folderze egzaminu uruchom sprawdzarkę – wszędzie wpisuj `python` zamiast `python3`:

```powershell
python sprawdz.py moje
```

## 🛠️ Zarządzanie repo

Wszystko robi jeden skrypt `repo.py` (`python3 repo.py` wypisuje listę poleceń):

- `python3 repo.py stan [rok]` – tabela: co jest, a czego brakuje przy każdym egzaminie i teście pisemnym,
- `python3 repo.py readme` – odświeża w tym pliku postęp i spis arkuszy (po dodaniu arkusza albo rozwiązania),
- `python3 repo.py sprawdz [rok | id]` – uruchamia `sprawdz.py` na wszystkich wersjach rozwiązań i podsumowuje wyniki,
- `python3 repo.py nowy <id>` – przygotowuje folder nowego egzaminu: nazwy plików, `materialy/` z archiwum, szablon `sprawdz.py` (do 7z i zip z AES: `pip install py7zr pyzipper`, do odczytu hasła z arkusza: `pdftotext` z pakietu poppler).

Skrypt `repo.py` napisał Claude.

<!-- postep:start -->
## 📊 Postęp

| Kwalifikacja | Arkusze praktyczne | Rozwiązane | Nierozwiązane | Testy pisemne |
|---|---|---|---|---|
| INF.03 | 82 | 82 | 0 | 0 |
| EE.09 | 44 | 44 | 0 | 11 |
| E.14 | 38 | 38 | 0 | 24 |
| **Razem** | **164** | **164** | **0** | **35** |

Wszystkie arkusze są rozwiązane ✅

### Arkusze bez zasad oceniania

[e14-2018-01-01](2018/e14/e14-2018-01-01), [e14-2018-01-02](2018/e14/e14-2018-01-02), [e14-2018-01-03](2018/e14/e14-2018-01-03), [e14-2018-01-04](2018/e14/e14-2018-01-04), [e14-2024-01-01](2024/e14/e14-2024-01-01), [ee09-2024-01-01](2024/ee09/ee09-2024-01-01), [ee09-2024-01-02](2024/ee09/ee09-2024-01-02), [inf03-2024-01-03](2024/inf03/inf03-2024-01-03), [inf03-2024-01-07](2024/inf03/inf03-2024-01-07), [e14-2025-01-01](2025/e14/e14-2025-01-01), [ee09-2025-01-01](2025/ee09/ee09-2025-01-01)

<!-- postep:koniec -->

<!-- spis:start -->
<a id="spis-arkuszy"></a>

## 🗂️ Spis arkuszy

Kliknij rok, żeby rozwinąć listę. 📄 – treść zadania, 📋 – zasady oceniania.

<details>
<summary><b>2026</b> (24)</summary>

| Arkusz | Treść | Zasady | Rozwiązanie | Technologie |
|---|---|---|---|---|
| [inf03-2026-01-01](2026/inf03/inf03-2026-01-01) | [📄](2026/inf03/inf03-2026-01-01/inf03-2026-01-01-arkusz.pdf) | [📋](2026/inf03/inf03-2026-01-01/inf03-2026-01-01-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-01-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2026-01-02](2026/inf03/inf03-2026-01-02) | [📄](2026/inf03/inf03-2026-01-02/inf03-2026-01-02-arkusz.pdf) | [📋](2026/inf03/inf03-2026-01-02/inf03-2026-01-02-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-01-02/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2026-01-03](2026/inf03/inf03-2026-01-03) | [📄](2026/inf03/inf03-2026-01-03/inf03-2026-01-03-arkusz.pdf) | [📋](2026/inf03/inf03-2026-01-03/inf03-2026-01-03-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-01-03/rozwiazanie) | `HTML` `CSS` `JS` |
| [inf03-2026-01-04](2026/inf03/inf03-2026-01-04) | [📄](2026/inf03/inf03-2026-01-04/inf03-2026-01-04-arkusz.pdf) | [📋](2026/inf03/inf03-2026-01-04/inf03-2026-01-04-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-01-04/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2026-01-05](2026/inf03/inf03-2026-01-05) | [📄](2026/inf03/inf03-2026-01-05/inf03-2026-01-05-arkusz.pdf) | [📋](2026/inf03/inf03-2026-01-05/inf03-2026-01-05-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-01-05/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2026-01-06](2026/inf03/inf03-2026-01-06) | [📄](2026/inf03/inf03-2026-01-06/inf03-2026-01-06-arkusz.pdf) | [📋](2026/inf03/inf03-2026-01-06/inf03-2026-01-06-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-01-06/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2026-01-07](2026/inf03/inf03-2026-01-07) | [📄](2026/inf03/inf03-2026-01-07/inf03-2026-01-07-arkusz.pdf) | [📋](2026/inf03/inf03-2026-01-07/inf03-2026-01-07-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-01-07/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2026-01-08](2026/inf03/inf03-2026-01-08) | [📄](2026/inf03/inf03-2026-01-08/inf03-2026-01-08-arkusz.pdf) | [📋](2026/inf03/inf03-2026-01-08/inf03-2026-01-08-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-01-08/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2026-01-09](2026/inf03/inf03-2026-01-09) | [📄](2026/inf03/inf03-2026-01-09/inf03-2026-01-09-arkusz.pdf) | [📋](2026/inf03/inf03-2026-01-09/inf03-2026-01-09-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-01-09/rozwiazanie) | `HTML` `CSS` `PHP` `JS` `SQL` |
| [inf03-2026-01-10](2026/inf03/inf03-2026-01-10) | [📄](2026/inf03/inf03-2026-01-10/inf03-2026-01-10-arkusz.pdf) | [📋](2026/inf03/inf03-2026-01-10/inf03-2026-01-10-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-01-10/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2026-01-11](2026/inf03/inf03-2026-01-11) | [📄](2026/inf03/inf03-2026-01-11/inf03-2026-01-11-arkusz.pdf) | [📋](2026/inf03/inf03-2026-01-11/inf03-2026-01-11-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-01-11/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2026-01-12](2026/inf03/inf03-2026-01-12) | [📄](2026/inf03/inf03-2026-01-12/inf03-2026-01-12-arkusz.pdf) | [📋](2026/inf03/inf03-2026-01-12/inf03-2026-01-12-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-01-12/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2026-06-01](2026/inf03/inf03-2026-06-01) | [📄](2026/inf03/inf03-2026-06-01/inf03-2026-06-01-arkusz.pdf) | [📋](2026/inf03/inf03-2026-06-01/inf03-2026-06-01-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-06-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2026-06-02](2026/inf03/inf03-2026-06-02) | [📄](2026/inf03/inf03-2026-06-02/inf03-2026-06-02-arkusz.pdf) | [📋](2026/inf03/inf03-2026-06-02/inf03-2026-06-02-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-06-02/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2026-06-03](2026/inf03/inf03-2026-06-03) | [📄](2026/inf03/inf03-2026-06-03/inf03-2026-06-03-arkusz.pdf) | [📋](2026/inf03/inf03-2026-06-03/inf03-2026-06-03-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-06-03/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2026-06-04](2026/inf03/inf03-2026-06-04) | [📄](2026/inf03/inf03-2026-06-04/inf03-2026-06-04-arkusz.pdf) | [📋](2026/inf03/inf03-2026-06-04/inf03-2026-06-04-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-06-04/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2026-06-05](2026/inf03/inf03-2026-06-05) | [📄](2026/inf03/inf03-2026-06-05/inf03-2026-06-05-arkusz.pdf) | [📋](2026/inf03/inf03-2026-06-05/inf03-2026-06-05-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-06-05/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2026-06-06](2026/inf03/inf03-2026-06-06) | [📄](2026/inf03/inf03-2026-06-06/inf03-2026-06-06-arkusz.pdf) | [📋](2026/inf03/inf03-2026-06-06/inf03-2026-06-06-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-06-06/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2026-06-07](2026/inf03/inf03-2026-06-07) | [📄](2026/inf03/inf03-2026-06-07/inf03-2026-06-07-arkusz.pdf) | [📋](2026/inf03/inf03-2026-06-07/inf03-2026-06-07-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-06-07/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2026-06-08](2026/inf03/inf03-2026-06-08) | [📄](2026/inf03/inf03-2026-06-08/inf03-2026-06-08-arkusz.pdf) | [📋](2026/inf03/inf03-2026-06-08/inf03-2026-06-08-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-06-08/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2026-06-09](2026/inf03/inf03-2026-06-09) | [📄](2026/inf03/inf03-2026-06-09/inf03-2026-06-09-arkusz.pdf) | [📋](2026/inf03/inf03-2026-06-09/inf03-2026-06-09-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-06-09/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2026-06-10](2026/inf03/inf03-2026-06-10) | [📄](2026/inf03/inf03-2026-06-10/inf03-2026-06-10-arkusz.pdf) | [📋](2026/inf03/inf03-2026-06-10/inf03-2026-06-10-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-06-10/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2026-06-11](2026/inf03/inf03-2026-06-11) | [📄](2026/inf03/inf03-2026-06-11/inf03-2026-06-11-arkusz.pdf) | [📋](2026/inf03/inf03-2026-06-11/inf03-2026-06-11-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-06-11/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2026-06-12](2026/inf03/inf03-2026-06-12) | [📄](2026/inf03/inf03-2026-06-12/inf03-2026-06-12-arkusz.pdf) | [📋](2026/inf03/inf03-2026-06-12/inf03-2026-06-12-zasady.pdf) | [rozwiązanie](2026/inf03/inf03-2026-06-12/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |

</details>

<details>
<summary><b>2025</b> (26)</summary>

| Arkusz | Treść | Zasady | Rozwiązanie | Technologie |
|---|---|---|---|---|
| [inf03-2025-01-01](2025/inf03/inf03-2025-01-01) | [📄](2025/inf03/inf03-2025-01-01/inf03-2025-01-01-arkusz.pdf) | [📋](2025/inf03/inf03-2025-01-01/inf03-2025-01-01-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-01-01/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2025-01-02](2025/inf03/inf03-2025-01-02) | [📄](2025/inf03/inf03-2025-01-02/inf03-2025-01-02-arkusz.pdf) | [📋](2025/inf03/inf03-2025-01-02/inf03-2025-01-02-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-01-02/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2025-01-03](2025/inf03/inf03-2025-01-03) | [📄](2025/inf03/inf03-2025-01-03/inf03-2025-01-03-arkusz.pdf) | [📋](2025/inf03/inf03-2025-01-03/inf03-2025-01-03-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-01-03/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2025-01-04](2025/inf03/inf03-2025-01-04) | [📄](2025/inf03/inf03-2025-01-04/inf03-2025-01-04-arkusz.pdf) | [📋](2025/inf03/inf03-2025-01-04/inf03-2025-01-04-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-01-04/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2025-01-05](2025/inf03/inf03-2025-01-05) | [📄](2025/inf03/inf03-2025-01-05/inf03-2025-01-05-arkusz.pdf) | [📋](2025/inf03/inf03-2025-01-05/inf03-2025-01-05-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-01-05/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2025-01-06](2025/inf03/inf03-2025-01-06) | [📄](2025/inf03/inf03-2025-01-06/inf03-2025-01-06-arkusz.pdf) | [📋](2025/inf03/inf03-2025-01-06/inf03-2025-01-06-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-01-06/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2025-01-07](2025/inf03/inf03-2025-01-07) | [📄](2025/inf03/inf03-2025-01-07/inf03-2025-01-07-arkusz.pdf) | [📋](2025/inf03/inf03-2025-01-07/inf03-2025-01-07-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-01-07/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2025-01-08](2025/inf03/inf03-2025-01-08) | [📄](2025/inf03/inf03-2025-01-08/inf03-2025-01-08-arkusz.pdf) | [📋](2025/inf03/inf03-2025-01-08/inf03-2025-01-08-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-01-08/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2025-01-09](2025/inf03/inf03-2025-01-09) | [📄](2025/inf03/inf03-2025-01-09/inf03-2025-01-09-arkusz.pdf) | [📋](2025/inf03/inf03-2025-01-09/inf03-2025-01-09-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-01-09/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2025-01-10](2025/inf03/inf03-2025-01-10) | [📄](2025/inf03/inf03-2025-01-10/inf03-2025-01-10-arkusz.pdf) | [📋](2025/inf03/inf03-2025-01-10/inf03-2025-01-10-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-01-10/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2025-01-11](2025/inf03/inf03-2025-01-11) | [📄](2025/inf03/inf03-2025-01-11/inf03-2025-01-11-arkusz.pdf) | [📋](2025/inf03/inf03-2025-01-11/inf03-2025-01-11-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-01-11/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2025-01-12](2025/inf03/inf03-2025-01-12) | [📄](2025/inf03/inf03-2025-01-12/inf03-2025-01-12-arkusz.pdf) | [📋](2025/inf03/inf03-2025-01-12/inf03-2025-01-12-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-01-12/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2025-06-01](2025/inf03/inf03-2025-06-01) | [📄](2025/inf03/inf03-2025-06-01/inf03-2025-06-01-arkusz.pdf) | [📋](2025/inf03/inf03-2025-06-01/inf03-2025-06-01-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-06-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2025-06-02](2025/inf03/inf03-2025-06-02) | [📄](2025/inf03/inf03-2025-06-02/inf03-2025-06-02-arkusz.pdf) | [📋](2025/inf03/inf03-2025-06-02/inf03-2025-06-02-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-06-02/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2025-06-03](2025/inf03/inf03-2025-06-03) | [📄](2025/inf03/inf03-2025-06-03/inf03-2025-06-03-arkusz.pdf) | [📋](2025/inf03/inf03-2025-06-03/inf03-2025-06-03-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-06-03/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2025-06-04](2025/inf03/inf03-2025-06-04) | [📄](2025/inf03/inf03-2025-06-04/inf03-2025-06-04-arkusz.pdf) | [📋](2025/inf03/inf03-2025-06-04/inf03-2025-06-04-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-06-04/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2025-06-05](2025/inf03/inf03-2025-06-05) | [📄](2025/inf03/inf03-2025-06-05/inf03-2025-06-05-arkusz.pdf) | [📋](2025/inf03/inf03-2025-06-05/inf03-2025-06-05-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-06-05/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2025-06-06](2025/inf03/inf03-2025-06-06) | [📄](2025/inf03/inf03-2025-06-06/inf03-2025-06-06-arkusz.pdf) | [📋](2025/inf03/inf03-2025-06-06/inf03-2025-06-06-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-06-06/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2025-06-07](2025/inf03/inf03-2025-06-07) | [📄](2025/inf03/inf03-2025-06-07/inf03-2025-06-07-arkusz.pdf) | [📋](2025/inf03/inf03-2025-06-07/inf03-2025-06-07-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-06-07/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2025-06-08](2025/inf03/inf03-2025-06-08) | [📄](2025/inf03/inf03-2025-06-08/inf03-2025-06-08-arkusz.pdf) | [📋](2025/inf03/inf03-2025-06-08/inf03-2025-06-08-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-06-08/rozwiazanie) | `HTML` `CSS` `PHP` `JS` `SQL` |
| [inf03-2025-06-09](2025/inf03/inf03-2025-06-09) | [📄](2025/inf03/inf03-2025-06-09/inf03-2025-06-09-arkusz.pdf) | [📋](2025/inf03/inf03-2025-06-09/inf03-2025-06-09-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-06-09/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2025-06-10](2025/inf03/inf03-2025-06-10) | [📄](2025/inf03/inf03-2025-06-10/inf03-2025-06-10-arkusz.pdf) | [📋](2025/inf03/inf03-2025-06-10/inf03-2025-06-10-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-06-10/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2025-06-11](2025/inf03/inf03-2025-06-11) | [📄](2025/inf03/inf03-2025-06-11/inf03-2025-06-11-arkusz.pdf) | [📋](2025/inf03/inf03-2025-06-11/inf03-2025-06-11-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-06-11/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2025-06-12](2025/inf03/inf03-2025-06-12) | [📄](2025/inf03/inf03-2025-06-12/inf03-2025-06-12-arkusz.pdf) | [📋](2025/inf03/inf03-2025-06-12/inf03-2025-06-12-zasady.pdf) | [rozwiązanie](2025/inf03/inf03-2025-06-12/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2025-01-01](2025/ee09/ee09-2025-01-01) | [📄](2025/ee09/ee09-2025-01-01/ee09-2025-01-01-arkusz.pdf) | — | [rozwiązanie](2025/ee09/ee09-2025-01-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2025-01-01](2025/e14/e14-2025-01-01) | [📄](2025/e14/e14-2025-01-01/e14-2025-01-01-arkusz.pdf) | — | [rozwiązanie](2025/e14/e14-2025-01-01/rozwiazanie) | `HTML` `CSS` `JS` |

</details>

<details>
<summary><b>2024</b> (24)</summary>

| Arkusz | Treść | Zasady | Rozwiązanie | Technologie |
|---|---|---|---|---|
| [inf03-2024-01-01](2024/inf03/inf03-2024-01-01) | [📄](2024/inf03/inf03-2024-01-01/inf03-2024-01-01-arkusz.pdf) | [📋](2024/inf03/inf03-2024-01-01/inf03-2024-01-01-zasady.pdf) | [rozwiązanie](2024/inf03/inf03-2024-01-01/rozwiazanie) | `HTML` `CSS` `JS` |
| [inf03-2024-01-02](2024/inf03/inf03-2024-01-02) | [📄](2024/inf03/inf03-2024-01-02/inf03-2024-01-02-arkusz.pdf) | [📋](2024/inf03/inf03-2024-01-02/inf03-2024-01-02-zasady.pdf) | [rozwiązanie](2024/inf03/inf03-2024-01-02/rozwiazanie) | `HTML` `CSS` `JS` |
| [inf03-2024-01-03](2024/inf03/inf03-2024-01-03) | [📄](2024/inf03/inf03-2024-01-03/inf03-2024-01-03-arkusz.pdf) | — | [rozwiązanie](2024/inf03/inf03-2024-01-03/rozwiazanie) | `HTML` `CSS` `JS` |
| [inf03-2024-01-04](2024/inf03/inf03-2024-01-04) | [📄](2024/inf03/inf03-2024-01-04/inf03-2024-01-04-arkusz.pdf) | [📋](2024/inf03/inf03-2024-01-04/inf03-2024-01-04-zasady.pdf) | [rozwiązanie](2024/inf03/inf03-2024-01-04/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2024-01-05](2024/inf03/inf03-2024-01-05) | [📄](2024/inf03/inf03-2024-01-05/inf03-2024-01-05-arkusz.pdf) | [📋](2024/inf03/inf03-2024-01-05/inf03-2024-01-05-zasady.pdf) | [rozwiązanie](2024/inf03/inf03-2024-01-05/rozwiazanie), [js](2024/inf03/inf03-2024-01-05/rozwiazanie-js) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2024-01-06](2024/inf03/inf03-2024-01-06) | [📄](2024/inf03/inf03-2024-01-06/inf03-2024-01-06-arkusz.pdf) | [📋](2024/inf03/inf03-2024-01-06/inf03-2024-01-06-zasady.pdf) | [rozwiązanie](2024/inf03/inf03-2024-01-06/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2024-01-07](2024/inf03/inf03-2024-01-07) | [📄](2024/inf03/inf03-2024-01-07/inf03-2024-01-07-arkusz.pdf) | — | [rozwiązanie](2024/inf03/inf03-2024-01-07/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2024-01-08](2024/inf03/inf03-2024-01-08) | [📄](2024/inf03/inf03-2024-01-08/inf03-2024-01-08-arkusz.pdf) | [📋](2024/inf03/inf03-2024-01-08/inf03-2024-01-08-zasady.pdf) | [rozwiązanie](2024/inf03/inf03-2024-01-08/rozwiazanie), [2](2024/inf03/inf03-2024-01-08/rozwiazanie-2), [js](2024/inf03/inf03-2024-01-08/rozwiazanie-js) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2024-06-01](2024/inf03/inf03-2024-06-01) | [📄](2024/inf03/inf03-2024-06-01/inf03-2024-06-01-arkusz.pdf) | [📋](2024/inf03/inf03-2024-06-01/inf03-2024-06-01-zasady.pdf) | [rozwiązanie](2024/inf03/inf03-2024-06-01/rozwiazanie), [2](2024/inf03/inf03-2024-06-01/rozwiazanie-2), [php](2024/inf03/inf03-2024-06-01/rozwiazanie-php) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2024-06-02](2024/inf03/inf03-2024-06-02) | [📄](2024/inf03/inf03-2024-06-02/inf03-2024-06-02-arkusz.pdf) | [📋](2024/inf03/inf03-2024-06-02/inf03-2024-06-02-zasady.pdf) | [rozwiązanie](2024/inf03/inf03-2024-06-02/rozwiazanie), [2](2024/inf03/inf03-2024-06-02/rozwiazanie-2) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2024-06-03](2024/inf03/inf03-2024-06-03) | [📄](2024/inf03/inf03-2024-06-03/inf03-2024-06-03-arkusz.pdf) | [📋](2024/inf03/inf03-2024-06-03/inf03-2024-06-03-zasady.pdf) | [rozwiązanie](2024/inf03/inf03-2024-06-03/rozwiazanie), [2](2024/inf03/inf03-2024-06-03/rozwiazanie-2), [php](2024/inf03/inf03-2024-06-03/rozwiazanie-php) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2024-06-04](2024/inf03/inf03-2024-06-04) | [📄](2024/inf03/inf03-2024-06-04/inf03-2024-06-04-arkusz.pdf) | [📋](2024/inf03/inf03-2024-06-04/inf03-2024-06-04-zasady.pdf) | [rozwiązanie](2024/inf03/inf03-2024-06-04/rozwiazanie), [2](2024/inf03/inf03-2024-06-04/rozwiazanie-2), [php](2024/inf03/inf03-2024-06-04/rozwiazanie-php) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2024-06-05](2024/inf03/inf03-2024-06-05) | [📄](2024/inf03/inf03-2024-06-05/inf03-2024-06-05-arkusz.pdf) | [📋](2024/inf03/inf03-2024-06-05/inf03-2024-06-05-zasady.pdf) | [rozwiązanie](2024/inf03/inf03-2024-06-05/rozwiazanie), [2](2024/inf03/inf03-2024-06-05/rozwiazanie-2), [php](2024/inf03/inf03-2024-06-05/rozwiazanie-php) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2024-06-06](2024/inf03/inf03-2024-06-06) | [📄](2024/inf03/inf03-2024-06-06/inf03-2024-06-06-arkusz.pdf) | [📋](2024/inf03/inf03-2024-06-06/inf03-2024-06-06-zasady.pdf) | [rozwiązanie](2024/inf03/inf03-2024-06-06/rozwiazanie), [2](2024/inf03/inf03-2024-06-06/rozwiazanie-2) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2024-06-07](2024/inf03/inf03-2024-06-07) | [📄](2024/inf03/inf03-2024-06-07/inf03-2024-06-07-arkusz.pdf) | [📋](2024/inf03/inf03-2024-06-07/inf03-2024-06-07-zasady.pdf) | [rozwiązanie](2024/inf03/inf03-2024-06-07/rozwiazanie), [2](2024/inf03/inf03-2024-06-07/rozwiazanie-2), [php](2024/inf03/inf03-2024-06-07/rozwiazanie-php) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2024-06-08](2024/inf03/inf03-2024-06-08) | [📄](2024/inf03/inf03-2024-06-08/inf03-2024-06-08-arkusz.pdf) | [📋](2024/inf03/inf03-2024-06-08/inf03-2024-06-08-zasady.pdf) | [rozwiązanie](2024/inf03/inf03-2024-06-08/rozwiazanie), [2](2024/inf03/inf03-2024-06-08/rozwiazanie-2) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2024-06-09](2024/inf03/inf03-2024-06-09) | [📄](2024/inf03/inf03-2024-06-09/inf03-2024-06-09-arkusz.pdf) | [📋](2024/inf03/inf03-2024-06-09/inf03-2024-06-09-zasady.pdf) | [rozwiązanie](2024/inf03/inf03-2024-06-09/rozwiazanie), [2](2024/inf03/inf03-2024-06-09/rozwiazanie-2), [js](2024/inf03/inf03-2024-06-09/rozwiazanie-js) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2024-06-10](2024/inf03/inf03-2024-06-10) | [📄](2024/inf03/inf03-2024-06-10/inf03-2024-06-10-arkusz.pdf) | [📋](2024/inf03/inf03-2024-06-10/inf03-2024-06-10-zasady.pdf) | [rozwiązanie](2024/inf03/inf03-2024-06-10/rozwiazanie), [2](2024/inf03/inf03-2024-06-10/rozwiazanie-2), [js](2024/inf03/inf03-2024-06-10/rozwiazanie-js) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2024-06-11](2024/inf03/inf03-2024-06-11) | [📄](2024/inf03/inf03-2024-06-11/inf03-2024-06-11-arkusz.pdf) | [📋](2024/inf03/inf03-2024-06-11/inf03-2024-06-11-zasady.pdf) | [rozwiązanie](2024/inf03/inf03-2024-06-11/rozwiazanie), [2](2024/inf03/inf03-2024-06-11/rozwiazanie-2), [php](2024/inf03/inf03-2024-06-11/rozwiazanie-php) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2024-06-12](2024/inf03/inf03-2024-06-12) | [📄](2024/inf03/inf03-2024-06-12/inf03-2024-06-12-arkusz.pdf) | [📋](2024/inf03/inf03-2024-06-12/inf03-2024-06-12-zasady.pdf) | [rozwiązanie](2024/inf03/inf03-2024-06-12/rozwiazanie), [2](2024/inf03/inf03-2024-06-12/rozwiazanie-2), [js](2024/inf03/inf03-2024-06-12/rozwiazanie-js) | `HTML` `CSS` `JS` `SQL` |
| [ee09-2024-01-01](2024/ee09/ee09-2024-01-01) | [📄](2024/ee09/ee09-2024-01-01/ee09-2024-01-01-arkusz.pdf) | — | [rozwiązanie](2024/ee09/ee09-2024-01-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2024-01-02](2024/ee09/ee09-2024-01-02) | [📄](2024/ee09/ee09-2024-01-02/ee09-2024-01-02-arkusz.pdf) | — | [rozwiązanie](2024/ee09/ee09-2024-01-02/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2024-06-01](2024/ee09/ee09-2024-06-01) | [📄](2024/ee09/ee09-2024-06-01/ee09-2024-06-01-arkusz.pdf) | [📋](2024/ee09/ee09-2024-06-01/ee09-2024-06-01-zasady.pdf) | [rozwiązanie](2024/ee09/ee09-2024-06-01/rozwiazanie), [2](2024/ee09/ee09-2024-06-01/rozwiazanie-2), [php](2024/ee09/ee09-2024-06-01/rozwiazanie-php) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2024-01-01](2024/e14/e14-2024-01-01) | [📄](2024/e14/e14-2024-01-01/e14-2024-01-01-arkusz.pdf) | — | [rozwiązanie](2024/e14/e14-2024-01-01/rozwiazanie) | `HTML` `CSS` `JS` |

</details>

<details>
<summary><b>2023</b> (13)</summary>

| Arkusz | Treść | Zasady | Rozwiązanie | Technologie |
|---|---|---|---|---|
| [inf03-2023-01-01](2023/inf03/inf03-2023-01-01) | [📄](2023/inf03/inf03-2023-01-01/inf03-2023-01-01-arkusz.pdf) | [📋](2023/inf03/inf03-2023-01-01/inf03-2023-01-01-zasady.pdf) | [rozwiązanie](2023/inf03/inf03-2023-01-01/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2023-01-02](2023/inf03/inf03-2023-01-02) | [📄](2023/inf03/inf03-2023-01-02/inf03-2023-01-02-arkusz.pdf) | [📋](2023/inf03/inf03-2023-01-02/inf03-2023-01-02-zasady.pdf) | [rozwiązanie](2023/inf03/inf03-2023-01-02/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2023-01-03](2023/inf03/inf03-2023-01-03) | [📄](2023/inf03/inf03-2023-01-03/inf03-2023-01-03-arkusz.pdf) | [📋](2023/inf03/inf03-2023-01-03/inf03-2023-01-03-zasady.pdf) | [rozwiązanie](2023/inf03/inf03-2023-01-03/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2023-01-04](2023/inf03/inf03-2023-01-04) | [📄](2023/inf03/inf03-2023-01-04/inf03-2023-01-04-arkusz.pdf) | [📋](2023/inf03/inf03-2023-01-04/inf03-2023-01-04-zasady.pdf) | [rozwiązanie](2023/inf03/inf03-2023-01-04/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2023-01-05](2023/inf03/inf03-2023-01-05) | [📄](2023/inf03/inf03-2023-01-05/inf03-2023-01-05-arkusz.pdf) | [📋](2023/inf03/inf03-2023-01-05/inf03-2023-01-05-zasady.pdf) | [rozwiązanie](2023/inf03/inf03-2023-01-05/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2023-06-01](2023/inf03/inf03-2023-06-01) | [📄](2023/inf03/inf03-2023-06-01/inf03-2023-06-01-arkusz.pdf) | [📋](2023/inf03/inf03-2023-06-01/inf03-2023-06-01-zasady.pdf) | [rozwiązanie](2023/inf03/inf03-2023-06-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2023-06-02](2023/inf03/inf03-2023-06-02) | [📄](2023/inf03/inf03-2023-06-02/inf03-2023-06-02-arkusz.pdf) | [📋](2023/inf03/inf03-2023-06-02/inf03-2023-06-02-zasady.pdf) | [rozwiązanie](2023/inf03/inf03-2023-06-02/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2023-06-04](2023/inf03/inf03-2023-06-04) | [📄](2023/inf03/inf03-2023-06-04/inf03-2023-06-04-arkusz.pdf) | [📋](2023/inf03/inf03-2023-06-04/inf03-2023-06-04-zasady.pdf) | [rozwiązanie](2023/inf03/inf03-2023-06-04/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2023-06-07](2023/inf03/inf03-2023-06-07) | [📄](2023/inf03/inf03-2023-06-07/inf03-2023-06-07-arkusz.pdf) | [📋](2023/inf03/inf03-2023-06-07/inf03-2023-06-07-zasady.pdf) | [rozwiązanie](2023/inf03/inf03-2023-06-07/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2023-01-01](2023/ee09/ee09-2023-01-01) | [📄](2023/ee09/ee09-2023-01-01/ee09-2023-01-01-arkusz.pdf) | [📋](2023/ee09/ee09-2023-01-01/ee09-2023-01-01-zasady.pdf) | [rozwiązanie](2023/ee09/ee09-2023-01-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2023-01-02](2023/ee09/ee09-2023-01-02) | [📄](2023/ee09/ee09-2023-01-02/ee09-2023-01-02-arkusz.pdf) | [📋](2023/ee09/ee09-2023-01-02/ee09-2023-01-02-zasady.pdf) | [rozwiązanie](2023/ee09/ee09-2023-01-02/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [ee09-2023-01-03](2023/ee09/ee09-2023-01-03) | [📄](2023/ee09/ee09-2023-01-03/ee09-2023-01-03-arkusz.pdf) | [📋](2023/ee09/ee09-2023-01-03/ee09-2023-01-03-zasady.pdf) | [rozwiązanie](2023/ee09/ee09-2023-01-03/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [ee09-2023-01-04](2023/ee09/ee09-2023-01-04) | [📄](2023/ee09/ee09-2023-01-04/ee09-2023-01-04-arkusz.pdf) | [📋](2023/ee09/ee09-2023-01-04/ee09-2023-01-04-zasady.pdf) | [rozwiązanie](2023/ee09/ee09-2023-01-04/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |

</details>

<details>
<summary><b>2022</b> (15)</summary>

| Arkusz | Treść | Zasady | Rozwiązanie | Technologie |
|---|---|---|---|---|
| [inf03-2022-01-01](2022/inf03/inf03-2022-01-01) | [📄](2022/inf03/inf03-2022-01-01/inf03-2022-01-01-arkusz.pdf) | [📋](2022/inf03/inf03-2022-01-01/inf03-2022-01-01-zasady.pdf) | [rozwiązanie](2022/inf03/inf03-2022-01-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2022-06-01](2022/inf03/inf03-2022-06-01) | [📄](2022/inf03/inf03-2022-06-01/inf03-2022-06-01-arkusz.pdf) | [📋](2022/inf03/inf03-2022-06-01/inf03-2022-06-01-zasady.pdf) | [rozwiązanie](2022/inf03/inf03-2022-06-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [inf03-2022-06-02](2022/inf03/inf03-2022-06-02) | [📄](2022/inf03/inf03-2022-06-02/inf03-2022-06-02-arkusz.pdf) | [📋](2022/inf03/inf03-2022-06-02/inf03-2022-06-02-zasady.pdf) | [rozwiązanie](2022/inf03/inf03-2022-06-02/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [inf03-2022-06-03](2022/inf03/inf03-2022-06-03) | [📄](2022/inf03/inf03-2022-06-03/inf03-2022-06-03-arkusz.pdf) | [📋](2022/inf03/inf03-2022-06-03/inf03-2022-06-03-zasady.pdf) | [rozwiązanie](2022/inf03/inf03-2022-06-03/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2022-01-01](2022/ee09/ee09-2022-01-01) | [📄](2022/ee09/ee09-2022-01-01/ee09-2022-01-01-arkusz.pdf) | [📋](2022/ee09/ee09-2022-01-01/ee09-2022-01-01-zasady.pdf) | [rozwiązanie](2022/ee09/ee09-2022-01-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2022-01-02](2022/ee09/ee09-2022-01-02) | [📄](2022/ee09/ee09-2022-01-02/ee09-2022-01-02-arkusz.pdf) | [📋](2022/ee09/ee09-2022-01-02/ee09-2022-01-02-zasady.pdf) | [rozwiązanie](2022/ee09/ee09-2022-01-02/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2022-01-03](2022/ee09/ee09-2022-01-03) | [📄](2022/ee09/ee09-2022-01-03/ee09-2022-01-03-arkusz.pdf) | [📋](2022/ee09/ee09-2022-01-03/ee09-2022-01-03-zasady.pdf) | [rozwiązanie](2022/ee09/ee09-2022-01-03/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2022-01-04](2022/ee09/ee09-2022-01-04) | [📄](2022/ee09/ee09-2022-01-04/ee09-2022-01-04-arkusz.pdf) | [📋](2022/ee09/ee09-2022-01-04/ee09-2022-01-04-zasady.pdf) | [rozwiązanie](2022/ee09/ee09-2022-01-04/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2022-01-05](2022/ee09/ee09-2022-01-05) | [📄](2022/ee09/ee09-2022-01-05/ee09-2022-01-05-arkusz.pdf) | [📋](2022/ee09/ee09-2022-01-05/ee09-2022-01-05-zasady.pdf) | [rozwiązanie](2022/ee09/ee09-2022-01-05/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2022-01-06](2022/ee09/ee09-2022-01-06) | [📄](2022/ee09/ee09-2022-01-06/ee09-2022-01-06-arkusz.pdf) | [📋](2022/ee09/ee09-2022-01-06/ee09-2022-01-06-zasady.pdf) | [rozwiązanie](2022/ee09/ee09-2022-01-06/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [ee09-2022-01-07](2022/ee09/ee09-2022-01-07) | [📄](2022/ee09/ee09-2022-01-07/ee09-2022-01-07-arkusz.pdf) | [📋](2022/ee09/ee09-2022-01-07/ee09-2022-01-07-zasady.pdf) | [rozwiązanie](2022/ee09/ee09-2022-01-07/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [ee09-2022-06-01](2022/ee09/ee09-2022-06-01) | [📄](2022/ee09/ee09-2022-06-01/ee09-2022-06-01-arkusz.pdf) | [📋](2022/ee09/ee09-2022-06-01/ee09-2022-06-01-zasady.pdf) | [rozwiązanie](2022/ee09/ee09-2022-06-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2022-06-02](2022/ee09/ee09-2022-06-02) | [📄](2022/ee09/ee09-2022-06-02/ee09-2022-06-02-arkusz.pdf) | [📋](2022/ee09/ee09-2022-06-02/ee09-2022-06-02-zasady.pdf) | [rozwiązanie](2022/ee09/ee09-2022-06-02/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [ee09-2022-06-03](2022/ee09/ee09-2022-06-03) | [📄](2022/ee09/ee09-2022-06-03/ee09-2022-06-03-arkusz.pdf) | [📋](2022/ee09/ee09-2022-06-03/ee09-2022-06-03-zasady.pdf) | [rozwiązanie](2022/ee09/ee09-2022-06-03/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2022-06-04](2022/ee09/ee09-2022-06-04) | [📄](2022/ee09/ee09-2022-06-04/ee09-2022-06-04-arkusz.pdf) | [📋](2022/ee09/ee09-2022-06-04/ee09-2022-06-04-zasady.pdf) | [rozwiązanie](2022/ee09/ee09-2022-06-04/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |

</details>

<details>
<summary><b>2021</b> (11)</summary>

| Arkusz | Treść | Zasady | Rozwiązanie | Technologie |
|---|---|---|---|---|
| [inf03-2021-06-01](2021/inf03/inf03-2021-06-01) | [📄](2021/inf03/inf03-2021-06-01/inf03-2021-06-01-arkusz.pdf) | [📋](2021/inf03/inf03-2021-06-01/inf03-2021-06-01-zasady.pdf) | [rozwiązanie](2021/inf03/inf03-2021-06-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2021-01-01](2021/ee09/ee09-2021-01-01) | [📄](2021/ee09/ee09-2021-01-01/ee09-2021-01-01-arkusz.pdf) | [📋](2021/ee09/ee09-2021-01-01/ee09-2021-01-01-zasady.pdf) | [rozwiązanie](2021/ee09/ee09-2021-01-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2021-01-02](2021/ee09/ee09-2021-01-02) | [📄](2021/ee09/ee09-2021-01-02/ee09-2021-01-02-arkusz.pdf) | [📋](2021/ee09/ee09-2021-01-02/ee09-2021-01-02-zasady.pdf) | [rozwiązanie](2021/ee09/ee09-2021-01-02/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2021-01-03](2021/ee09/ee09-2021-01-03) | [📄](2021/ee09/ee09-2021-01-03/ee09-2021-01-03-arkusz.pdf) | [📋](2021/ee09/ee09-2021-01-03/ee09-2021-01-03-zasady.pdf) | [rozwiązanie](2021/ee09/ee09-2021-01-03/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2021-01-04](2021/ee09/ee09-2021-01-04) | [📄](2021/ee09/ee09-2021-01-04/ee09-2021-01-04-arkusz.pdf) | [📋](2021/ee09/ee09-2021-01-04/ee09-2021-01-04-zasady.pdf) | [rozwiązanie](2021/ee09/ee09-2021-01-04/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2021-01-05](2021/ee09/ee09-2021-01-05) | [📄](2021/ee09/ee09-2021-01-05/ee09-2021-01-05-arkusz.pdf) | [📋](2021/ee09/ee09-2021-01-05/ee09-2021-01-05-zasady.pdf) | [rozwiązanie](2021/ee09/ee09-2021-01-05/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2021-01-06](2021/ee09/ee09-2021-01-06) | [📄](2021/ee09/ee09-2021-01-06/ee09-2021-01-06-arkusz.pdf) | [📋](2021/ee09/ee09-2021-01-06/ee09-2021-01-06-zasady.pdf) | [rozwiązanie](2021/ee09/ee09-2021-01-06/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2021-06-01](2021/ee09/ee09-2021-06-01) | [📄](2021/ee09/ee09-2021-06-01/ee09-2021-06-01-arkusz.pdf) | [📋](2021/ee09/ee09-2021-06-01/ee09-2021-06-01-zasady.pdf) | [rozwiązanie](2021/ee09/ee09-2021-06-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2021-06-02](2021/ee09/ee09-2021-06-02) | [📄](2021/ee09/ee09-2021-06-02/ee09-2021-06-02-arkusz.pdf) | [📋](2021/ee09/ee09-2021-06-02/ee09-2021-06-02-zasady.pdf) | [rozwiązanie](2021/ee09/ee09-2021-06-02/rozwiazanie), [php](2021/ee09/ee09-2021-06-02/rozwiazanie-php) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2021-06-03](2021/ee09/ee09-2021-06-03) | [📄](2021/ee09/ee09-2021-06-03/ee09-2021-06-03-arkusz.pdf) | [📋](2021/ee09/ee09-2021-06-03/ee09-2021-06-03-zasady.pdf) | [rozwiązanie](2021/ee09/ee09-2021-06-03/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2021-06-04](2021/ee09/ee09-2021-06-04) | [📄](2021/ee09/ee09-2021-06-04/ee09-2021-06-04-arkusz.pdf) | [📋](2021/ee09/ee09-2021-06-04/ee09-2021-06-04-zasady.pdf) | [rozwiązanie](2021/ee09/ee09-2021-06-04/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |

</details>

<details>
<summary><b>2020</b> (17)</summary>

| Arkusz | Treść | Zasady | Rozwiązanie | Technologie |
|---|---|---|---|---|
| [ee09-2020-01-01](2020/ee09/ee09-2020-01-01) | [📄](2020/ee09/ee09-2020-01-01/ee09-2020-01-01-arkusz.pdf) | [📋](2020/ee09/ee09-2020-01-01/ee09-2020-01-01-zasady.pdf) | [rozwiązanie](2020/ee09/ee09-2020-01-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2020-01-02](2020/ee09/ee09-2020-01-02) | [📄](2020/ee09/ee09-2020-01-02/ee09-2020-01-02-arkusz.pdf) | [📋](2020/ee09/ee09-2020-01-02/ee09-2020-01-02-zasady.pdf) | [rozwiązanie](2020/ee09/ee09-2020-01-02/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [ee09-2020-01-03](2020/ee09/ee09-2020-01-03) | [📄](2020/ee09/ee09-2020-01-03/ee09-2020-01-03-arkusz.pdf) | [📋](2020/ee09/ee09-2020-01-03/ee09-2020-01-03-zasady.pdf) | [rozwiązanie](2020/ee09/ee09-2020-01-03/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2020-06-01](2020/ee09/ee09-2020-06-01) | [📄](2020/ee09/ee09-2020-06-01/ee09-2020-06-01-arkusz.pdf) | [📋](2020/ee09/ee09-2020-06-01/ee09-2020-06-01-zasady.pdf) | [rozwiązanie](2020/ee09/ee09-2020-06-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2020-06-02](2020/ee09/ee09-2020-06-02) | [📄](2020/ee09/ee09-2020-06-02/ee09-2020-06-02-arkusz.pdf) | [📋](2020/ee09/ee09-2020-06-02/ee09-2020-06-02-zasady.pdf) | [rozwiązanie](2020/ee09/ee09-2020-06-02/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2020-06-03](2020/ee09/ee09-2020-06-03) | [📄](2020/ee09/ee09-2020-06-03/ee09-2020-06-03-arkusz.pdf) | [📋](2020/ee09/ee09-2020-06-03/ee09-2020-06-03-zasady.pdf) | [rozwiązanie](2020/ee09/ee09-2020-06-03/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2020-06-04](2020/ee09/ee09-2020-06-04) | [📄](2020/ee09/ee09-2020-06-04/ee09-2020-06-04-arkusz.pdf) | [📋](2020/ee09/ee09-2020-06-04/ee09-2020-06-04-zasady.pdf) | [rozwiązanie](2020/ee09/ee09-2020-06-04/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [ee09-2020-06-05](2020/ee09/ee09-2020-06-05) | [📄](2020/ee09/ee09-2020-06-05/ee09-2020-06-05-arkusz.pdf) | [📋](2020/ee09/ee09-2020-06-05/ee09-2020-06-05-zasady.pdf) | [rozwiązanie](2020/ee09/ee09-2020-06-05/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [ee09-2020-06-06](2020/ee09/ee09-2020-06-06) | [📄](2020/ee09/ee09-2020-06-06/ee09-2020-06-06-arkusz.pdf) | [📋](2020/ee09/ee09-2020-06-06/ee09-2020-06-06-zasady.pdf) | [rozwiązanie](2020/ee09/ee09-2020-06-06/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2020-01-01](2020/e14/e14-2020-01-01) | [📄](2020/e14/e14-2020-01-01/e14-2020-01-01-arkusz.pdf) | [📋](2020/e14/e14-2020-01-01/e14-2020-01-01-zasady.pdf) | [rozwiązanie](2020/e14/e14-2020-01-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2020-01-02](2020/e14/e14-2020-01-02) | [📄](2020/e14/e14-2020-01-02/e14-2020-01-02-arkusz.pdf) | [📋](2020/e14/e14-2020-01-02/e14-2020-01-02-zasady.pdf) | [rozwiązanie](2020/e14/e14-2020-01-02/rozwiazanie) | `HTML` `CSS` `JS` |
| [e14-2020-01-03](2020/e14/e14-2020-01-03) | [📄](2020/e14/e14-2020-01-03/e14-2020-01-03-arkusz.pdf) | [📋](2020/e14/e14-2020-01-03/e14-2020-01-03-zasady.pdf) | [rozwiązanie](2020/e14/e14-2020-01-03/rozwiazanie) | `HTML` `CSS` `JS` |
| [e14-2020-01-04](2020/e14/e14-2020-01-04) | [📄](2020/e14/e14-2020-01-04/e14-2020-01-04-arkusz.pdf) | [📋](2020/e14/e14-2020-01-04/e14-2020-01-04-zasady.pdf) | [rozwiązanie](2020/e14/e14-2020-01-04/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2020-06-01](2020/e14/e14-2020-06-01) | [📄](2020/e14/e14-2020-06-01/e14-2020-06-01-arkusz.pdf) | [📋](2020/e14/e14-2020-06-01/e14-2020-06-01-zasady.pdf) | [rozwiązanie](2020/e14/e14-2020-06-01/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [e14-2020-06-02](2020/e14/e14-2020-06-02) | [📄](2020/e14/e14-2020-06-02/e14-2020-06-02-arkusz.pdf) | [📋](2020/e14/e14-2020-06-02/e14-2020-06-02-zasady.pdf) | [rozwiązanie](2020/e14/e14-2020-06-02/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2020-06-03](2020/e14/e14-2020-06-03) | [📄](2020/e14/e14-2020-06-03/e14-2020-06-03-arkusz.pdf) | [📋](2020/e14/e14-2020-06-03/e14-2020-06-03-zasady.pdf) | [rozwiązanie](2020/e14/e14-2020-06-03/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2020-06-04](2020/e14/e14-2020-06-04) | [📄](2020/e14/e14-2020-06-04/e14-2020-06-04-arkusz.pdf) | [📋](2020/e14/e14-2020-06-04/e14-2020-06-04-zasady.pdf) | [rozwiązanie](2020/e14/e14-2020-06-04/rozwiazanie) | `HTML` `CSS` `PHP` `JS` `SQL` |

</details>

<details>
<summary><b>2019</b> (24)</summary>

| Arkusz | Treść | Zasady | Rozwiązanie | Technologie |
|---|---|---|---|---|
| [ee09-2019-06-01](2019/ee09/ee09-2019-06-01) | [📄](2019/ee09/ee09-2019-06-01/ee09-2019-06-01-arkusz.pdf) | [📋](2019/ee09/ee09-2019-06-01/ee09-2019-06-01-zasady.pdf) | [rozwiązanie](2019/ee09/ee09-2019-06-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2019-06-02](2019/ee09/ee09-2019-06-02) | [📄](2019/ee09/ee09-2019-06-02/ee09-2019-06-02-arkusz.pdf) | [📋](2019/ee09/ee09-2019-06-02/ee09-2019-06-02-zasady.pdf) | [rozwiązanie](2019/ee09/ee09-2019-06-02/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [ee09-2019-06-03](2019/ee09/ee09-2019-06-03) | [📄](2019/ee09/ee09-2019-06-03/ee09-2019-06-03-arkusz.pdf) | [📋](2019/ee09/ee09-2019-06-03/ee09-2019-06-03-zasady.pdf) | [rozwiązanie](2019/ee09/ee09-2019-06-03/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [ee09-2019-06-04](2019/ee09/ee09-2019-06-04) | [📄](2019/ee09/ee09-2019-06-04/ee09-2019-06-04-arkusz.pdf) | [📋](2019/ee09/ee09-2019-06-04/ee09-2019-06-04-zasady.pdf) | [rozwiązanie](2019/ee09/ee09-2019-06-04/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [ee09-2019-06-05](2019/ee09/ee09-2019-06-05) | [📄](2019/ee09/ee09-2019-06-05/ee09-2019-06-05-arkusz.pdf) | [📋](2019/ee09/ee09-2019-06-05/ee09-2019-06-05-zasady.pdf) | [rozwiązanie](2019/ee09/ee09-2019-06-05/rozwiazanie) | `HTML` `CSS` `JS` `SQL` |
| [ee09-2019-06-06](2019/ee09/ee09-2019-06-06) | [📄](2019/ee09/ee09-2019-06-06/ee09-2019-06-06-arkusz.pdf) | [📋](2019/ee09/ee09-2019-06-06/ee09-2019-06-06-zasady.pdf) | [rozwiązanie](2019/ee09/ee09-2019-06-06/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2019-01-01](2019/e14/e14-2019-01-01) | [📄](2019/e14/e14-2019-01-01/e14-2019-01-01-arkusz.pdf) | [📋](2019/e14/e14-2019-01-01/e14-2019-01-01-zasady.pdf) | [rozwiązanie](2019/e14/e14-2019-01-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2019-01-02](2019/e14/e14-2019-01-02) | [📄](2019/e14/e14-2019-01-02/e14-2019-01-02-arkusz.pdf) | [📋](2019/e14/e14-2019-01-02/e14-2019-01-02-zasady.pdf) | [rozwiązanie](2019/e14/e14-2019-01-02/rozwiazanie) | `HTML` `CSS` `JS` |
| [e14-2019-01-03](2019/e14/e14-2019-01-03) | [📄](2019/e14/e14-2019-01-03/e14-2019-01-03-arkusz.pdf) | [📋](2019/e14/e14-2019-01-03/e14-2019-01-03-zasady.pdf) | [rozwiązanie](2019/e14/e14-2019-01-03/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2019-01-04](2019/e14/e14-2019-01-04) | [📄](2019/e14/e14-2019-01-04/e14-2019-01-04-arkusz.pdf) | [📋](2019/e14/e14-2019-01-04/e14-2019-01-04-zasady.pdf) | [rozwiązanie](2019/e14/e14-2019-01-04/rozwiazanie) | `HTML` `CSS` `JS` |
| [e14-2019-01-05](2019/e14/e14-2019-01-05) | [📄](2019/e14/e14-2019-01-05/e14-2019-01-05-arkusz.pdf) | [📋](2019/e14/e14-2019-01-05/e14-2019-01-05-zasady.pdf) | [rozwiązanie](2019/e14/e14-2019-01-05/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2019-01-06](2019/e14/e14-2019-01-06) | [📄](2019/e14/e14-2019-01-06/e14-2019-01-06-arkusz.pdf) | [📋](2019/e14/e14-2019-01-06/e14-2019-01-06-zasady.pdf) | [rozwiązanie](2019/e14/e14-2019-01-06/rozwiazanie) | `HTML` `CSS` `PHP` |
| [e14-2019-01-07](2019/e14/e14-2019-01-07) | [📄](2019/e14/e14-2019-01-07/e14-2019-01-07-arkusz.pdf) | [📋](2019/e14/e14-2019-01-07/e14-2019-01-07-zasady.pdf) | [rozwiązanie](2019/e14/e14-2019-01-07/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2019-01-08](2019/e14/e14-2019-01-08) | [📄](2019/e14/e14-2019-01-08/e14-2019-01-08-arkusz.pdf) | [📋](2019/e14/e14-2019-01-08/e14-2019-01-08-zasady.pdf) | [rozwiązanie](2019/e14/e14-2019-01-08/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2019-01-09](2019/e14/e14-2019-01-09) | [📄](2019/e14/e14-2019-01-09/e14-2019-01-09-arkusz.pdf) | [📋](2019/e14/e14-2019-01-09/e14-2019-01-09-zasady.pdf) | [rozwiązanie](2019/e14/e14-2019-01-09/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2019-01-10](2019/e14/e14-2019-01-10) | [📄](2019/e14/e14-2019-01-10/e14-2019-01-10-arkusz.pdf) | [📋](2019/e14/e14-2019-01-10/e14-2019-01-10-zasady.pdf) | [rozwiązanie](2019/e14/e14-2019-01-10/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2019-01-11](2019/e14/e14-2019-01-11) | [📄](2019/e14/e14-2019-01-11/e14-2019-01-11-arkusz.pdf) | [📋](2019/e14/e14-2019-01-11/e14-2019-01-11-zasady.pdf) | [rozwiązanie](2019/e14/e14-2019-01-11/rozwiazanie) | `HTML` `CSS` `JS` |
| [e14-2019-01-12](2019/e14/e14-2019-01-12) | [📄](2019/e14/e14-2019-01-12/e14-2019-01-12-arkusz.pdf) | [📋](2019/e14/e14-2019-01-12/e14-2019-01-12-zasady.pdf) | [rozwiązanie](2019/e14/e14-2019-01-12/rozwiazanie) | `HTML` `CSS` `JS` |
| [e14-2019-06-01](2019/e14/e14-2019-06-01) | [📄](2019/e14/e14-2019-06-01/e14-2019-06-01-arkusz.pdf) | [📋](2019/e14/e14-2019-06-01/e14-2019-06-01-zasady.pdf) | [rozwiązanie](2019/e14/e14-2019-06-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2019-06-02](2019/e14/e14-2019-06-02) | [📄](2019/e14/e14-2019-06-02/e14-2019-06-02-arkusz.pdf) | [📋](2019/e14/e14-2019-06-02/e14-2019-06-02-zasady.pdf) | [rozwiązanie](2019/e14/e14-2019-06-02/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2019-06-03](2019/e14/e14-2019-06-03) | [📄](2019/e14/e14-2019-06-03/e14-2019-06-03-arkusz.pdf) | [📋](2019/e14/e14-2019-06-03/e14-2019-06-03-zasady.pdf) | [rozwiązanie](2019/e14/e14-2019-06-03/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2019-06-04](2019/e14/e14-2019-06-04) | [📄](2019/e14/e14-2019-06-04/e14-2019-06-04-arkusz.pdf) | [📋](2019/e14/e14-2019-06-04/e14-2019-06-04-zasady.pdf) | [rozwiązanie](2019/e14/e14-2019-06-04/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2019-06-05](2019/e14/e14-2019-06-05) | [📄](2019/e14/e14-2019-06-05/e14-2019-06-05-arkusz.pdf) | [📋](2019/e14/e14-2019-06-05/e14-2019-06-05-zasady.pdf) | [rozwiązanie](2019/e14/e14-2019-06-05/rozwiazanie) | `HTML` `CSS` `JS` |
| [e14-2019-06-06](2019/e14/e14-2019-06-06) | [📄](2019/e14/e14-2019-06-06/e14-2019-06-06-arkusz.pdf) | [📋](2019/e14/e14-2019-06-06/e14-2019-06-06-zasady.pdf) | [rozwiązanie](2019/e14/e14-2019-06-06/rozwiazanie) | `HTML` `CSS` `JS` |

</details>

<details>
<summary><b>2018</b> (10)</summary>

| Arkusz | Treść | Zasady | Rozwiązanie | Technologie |
|---|---|---|---|---|
| [e14-2018-01-01](2018/e14/e14-2018-01-01) | [📄](2018/e14/e14-2018-01-01/e14-2018-01-01-arkusz.pdf) | — | [rozwiązanie](2018/e14/e14-2018-01-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2018-01-02](2018/e14/e14-2018-01-02) | [📄](2018/e14/e14-2018-01-02/e14-2018-01-02-arkusz.pdf) | — | [petla-for](2018/e14/e14-2018-01-02/rozwiazanie-petla-for), [petla-while](2018/e14/e14-2018-01-02/rozwiazanie-petla-while) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2018-01-03](2018/e14/e14-2018-01-03) | [📄](2018/e14/e14-2018-01-03/e14-2018-01-03-arkusz.pdf) | — | [rozwiązanie](2018/e14/e14-2018-01-03/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2018-01-04](2018/e14/e14-2018-01-04) | [📄](2018/e14/e14-2018-01-04/e14-2018-01-04-arkusz.pdf) | — | [rozwiązanie](2018/e14/e14-2018-01-04/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2018-06-01](2018/e14/e14-2018-06-01) | [📄](2018/e14/e14-2018-06-01/e14-2018-06-01-arkusz.pdf) | [📋](2018/e14/e14-2018-06-01/e14-2018-06-01-zasady.pdf) | [rozwiązanie](2018/e14/e14-2018-06-01/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2018-06-02](2018/e14/e14-2018-06-02) | [📄](2018/e14/e14-2018-06-02/e14-2018-06-02-arkusz.pdf) | [📋](2018/e14/e14-2018-06-02/e14-2018-06-02-zasady.pdf) | [rozwiązanie](2018/e14/e14-2018-06-02/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2018-06-03](2018/e14/e14-2018-06-03) | [📄](2018/e14/e14-2018-06-03/e14-2018-06-03-arkusz.pdf) | [📋](2018/e14/e14-2018-06-03/e14-2018-06-03-zasady.pdf) | [rozwiązanie](2018/e14/e14-2018-06-03/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2018-06-04](2018/e14/e14-2018-06-04) | [📄](2018/e14/e14-2018-06-04/e14-2018-06-04-arkusz.pdf) | [📋](2018/e14/e14-2018-06-04/e14-2018-06-04-zasady.pdf) | [rozwiązanie](2018/e14/e14-2018-06-04/rozwiazanie) | `HTML` `CSS` `PHP` `SQL` |
| [e14-2018-06-05](2018/e14/e14-2018-06-05) | [📄](2018/e14/e14-2018-06-05/e14-2018-06-05-arkusz.pdf) | [📋](2018/e14/e14-2018-06-05/e14-2018-06-05-zasady.pdf) | [rozwiązanie](2018/e14/e14-2018-06-05/rozwiazanie) | `HTML` `CSS` `JS` |
| [e14-2018-06-06](2018/e14/e14-2018-06-06) | [📄](2018/e14/e14-2018-06-06/e14-2018-06-06-arkusz.pdf) | [📋](2018/e14/e14-2018-06-06/e14-2018-06-06-zasady.pdf) | [rozwiązanie](2018/e14/e14-2018-06-06/rozwiazanie) | `HTML` `CSS` `JS` |

</details>

### 📝 Testy pisemne (TEORIA)

| Kwalifikacja | Sesje |
|---|---|
| EE.09 | [2019-06](TEORIA/2019/ee09/ee09-2019-06), [2020-01](TEORIA/2020/ee09/ee09-2020-01), [2020-06](TEORIA/2020/ee09/ee09-2020-06), [2021-01](TEORIA/2021/ee09/ee09-2021-01), [2021-06](TEORIA/2021/ee09/ee09-2021-06), [2022-01](TEORIA/2022/ee09/ee09-2022-01), [2022-06](TEORIA/2022/ee09/ee09-2022-06), [2023-01](TEORIA/2023/ee09/ee09-2023-01), [2023-06](TEORIA/2023/ee09/ee09-2023-06), [2024-01](TEORIA/2024/ee09/ee09-2024-01), [2024-06](TEORIA/2024/ee09/ee09-2024-06) |
| E.14 | [2014-06](TEORIA/2014/e14/e14-2014-06), [2014-09](TEORIA/2014/e14/e14-2014-09), [2015-01](TEORIA/2015/e14/e14-2015-01), [2015-06](TEORIA/2015/e14/e14-2015-06), [2015-09](TEORIA/2015/e14/e14-2015-09), [2016-01](TEORIA/2016/e14/e14-2016-01), [2016-06](TEORIA/2016/e14/e14-2016-06), [2016-10](TEORIA/2016/e14/e14-2016-10), [2017-01](TEORIA/2017/e14/e14-2017-01), [2017-06](TEORIA/2017/e14/e14-2017-06), [2018-01](TEORIA/2018/e14/e14-2018-01), [2018-06](TEORIA/2018/e14/e14-2018-06), [2019-01](TEORIA/2019/e14/e14-2019-01), [2019-06](TEORIA/2019/e14/e14-2019-06), [2020-01](TEORIA/2020/e14/e14-2020-01), [2020-06](TEORIA/2020/e14/e14-2020-06), [2021-01](TEORIA/2021/e14/e14-2021-01), [2021-06](TEORIA/2021/e14/e14-2021-06), [2022-01](TEORIA/2022/e14/e14-2022-01), [2022-06](TEORIA/2022/e14/e14-2022-06), [2023-01](TEORIA/2023/e14/e14-2023-01), [2023-06](TEORIA/2023/e14/e14-2023-06), [2024-01](TEORIA/2024/e14/e14-2024-01), [2024-06](TEORIA/2024/e14/e14-2024-06) |

<!-- spis:koniec -->

## ⚖️ Licencja i prawa autorskie

Arkusze egzaminacyjne, zasady oceniania, klucze odpowiedzi i materiały do zadań (pliki `*-arkusz.pdf`, `*-zasady.*`, `*-odpowiedzi.pdf`, `*-pliki.*`, foldery `materialy/` oraz pochodzące z nich pliki w rozwiązaniach) pochodzą z **Centralnej Komisji Egzaminacyjnej (CKE)** i nie są moją własnością. Udostępniam je wyłącznie w celach edukacyjnych, do nauki do egzaminu zawodowego.

Licencja [MIT](LICENSE.txt) obejmuje tylko rozwiązania (`rozwiazanie*/`) i skrypty (`sprawdz.py`, `sprawdzarka.py`, `repo.py`).

**Powodzenia na egzaminie!** 💪
