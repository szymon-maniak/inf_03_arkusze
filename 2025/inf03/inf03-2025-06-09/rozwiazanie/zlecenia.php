<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Remonty</title>
    <link rel="stylesheet" href="styl.css">
</head>
<body>
    <header>
        <h1>Malowanie i gipsowanie</h1>
    </header>
    <main>
        <nav>
            <a href="kontakt.html">Kontakt</a>
            <a href="https://remonty.pl" target="_blank">Partnerzy</a>
        </nav>
        <aside>
            <img src="tapeta_lewa.png" alt="usługi">
            <img src="tapeta_prawa.png" alt="usługi">
            <img src="tapeta_lewa.png" alt="usługi">
        </aside>
        <section>
            <h2>Dla klientów</h2>
            <form method="post" action="zlecenia.php">
                <label for="pracownicy">Ilu co najmniej pracowników potrzebujesz?</label><br>
                <input type="number" id="pracownicy" name="pracownicy">
                <button type="submit">Szukaj firm</button>
            </form>
            <!-- skrypt 1 -->
            <?php
                $polaczenie = mysqli_connect('localhost', 'root', '', 'remonty');
                if (isset($_POST['pracownicy']) && $_POST['pracownicy'] !== '') {
                    $liczbaPracownikow = (int)$_POST['pracownicy'];
                    $zapytanieFirmy = "SELECT nazwa_firmy, liczba_pracownikow FROM wykonawcy WHERE liczba_pracownikow >= $liczbaPracownikow;";
                    $wynikFirmy = mysqli_query($polaczenie, $zapytanieFirmy);
                    while ($wierszFirmy = mysqli_fetch_array($wynikFirmy)) {
                        echo "<p>{$wierszFirmy['nazwa_firmy']}, {$wierszFirmy['liczba_pracownikow']} pracowników</p>";
                    }
                }
            ?>
        </section>
        <section>
            <h2>Dla wykonawców</h2>
            <form method="post" action="zlecenia.php">
                <select name="miasto">
                    <!-- skrypt 2 -->
                    <?php
                        $zapytanieMiasta = "SELECT DISTINCT miasto FROM klienci ORDER BY miasto ASC;";
                        $wynikMiasta = mysqli_query($polaczenie, $zapytanieMiasta);
                        while ($wierszMiasto = mysqli_fetch_array($wynikMiasta)) {
                            echo "<option value='{$wierszMiasto['miasto']}'>{$wierszMiasto['miasto']}</option>";
                        }
                    ?>
                </select><br>
                <input type="radio" id="malowanie" name="rodzaj" value="malowanie" checked>
                <label for="malowanie">malowanie</label><br>
                <input type="radio" id="gipsowanie" name="rodzaj" value="gipsowanie">
                <label for="gipsowanie">gipsowanie</label><br>
                <button type="submit">Szukaj klientów</button>
            </form>
            <ul>
                <!-- skrypt 3 -->
                <?php
                    if (isset($_POST['miasto'], $_POST['rodzaj']) && $_POST['miasto'] !== '') {
                        $wybraneMiasto = $_POST['miasto'];
                        $wybranyRodzaj = $_POST['rodzaj'];
                        $zapytanieKlienci = "SELECT imie, cena FROM klienci JOIN zlecenia USING (id_klienta) WHERE miasto = '$wybraneMiasto' AND rodzaj = '$wybranyRodzaj';";
                        $wynikKlienci = mysqli_query($polaczenie, $zapytanieKlienci);
                        while ($wierszKlient = mysqli_fetch_array($wynikKlienci)) {
                            echo "<li>{$wierszKlient['imie']} - {$wierszKlient['cena']}</li>";
                        }
                    }
                    mysqli_close($polaczenie);
                ?>
            </ul>
        </section>
    </main>
    <footer>
        <p><strong>Stronę wykonał: Szymon Maniak</strong></p>
    </footer>
</body>
</html>
