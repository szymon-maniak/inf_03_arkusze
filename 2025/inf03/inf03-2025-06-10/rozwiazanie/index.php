<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Szkolenia i kursy</title>
    <link rel="stylesheet" href="styl.css">
</head>
<body>
    <header>
        <h1>SZKOLENIA</h1>
    </header>
    <main>
        <section id="lewa">
            <table>
                <tr>
                    <th>Kurs</th>
                    <th>Nazwa</th>
                    <th>Cena</th>
                </tr>
                <!-- skrypt 1 -->
                <?php
                    $polaczenie = mysqli_connect('localhost', 'root', '', 'szkolenia');
                    $zapytanieKursy = "SELECT kod, nazwa, cena FROM kursy ORDER BY cena ASC;";
                    $wynikKursy = mysqli_query($polaczenie, $zapytanieKursy);
                    while ($wierszKurs = mysqli_fetch_array($wynikKursy)) {
                        echo "<tr>";
                        echo "<td><img src='{$wierszKurs['kod']}.jpg' alt='kurs'></td>";
                        echo "<td>{$wierszKurs['nazwa']}</td>";
                        echo "<td>{$wierszKurs['cena']}</td>";
                        echo "</tr>";
                    }
                ?>
            </table>
        </section>
        <section id="prawa">
            <h2>Zapisy na kursy</h2>
            <form method="post" action="index.php">
                <label for="imie">Imię</label><br>
                <input type="text" id="imie" name="imie"><br>
                <label for="nazwisko">Nazwisko</label><br>
                <input type="text" id="nazwisko" name="nazwisko"><br>
                <label for="wiek">Wiek</label><br>
                <input type="number" id="wiek" name="wiek"><br>
                <label for="kurs">Rodzaj kursu</label><br>
                <select id="kurs" name="kurs">
                    <!-- skrypt 2 -->
                    <?php
                        $zapytanieNazwy = "SELECT nazwa FROM kursy;";
                        $wynikNazwy = mysqli_query($polaczenie, $zapytanieNazwy);
                        while ($wierszNazwa = mysqli_fetch_array($wynikNazwy)) {
                            echo "<option value='{$wierszNazwa['nazwa']}'>{$wierszNazwa['nazwa']}</option>";
                        }
                    ?>
                </select><br>
                <input type="submit" value="Dodaj dane">
            </form>
            <!-- skrypt 3 -->
            <?php
                if (!empty($_POST['imie']) && !empty($_POST['nazwisko']) && !empty($_POST['wiek'])) {
                    $imie = $_POST['imie'];
                    $nazwisko = $_POST['nazwisko'];
                    $wiek = (int)$_POST['wiek'];
                    $zapytanieDodaj = "INSERT INTO uczestnicy (imie, nazwisko, wiek) VALUES ('$imie', '$nazwisko', $wiek);";
                    mysqli_query($polaczenie, $zapytanieDodaj);
                    echo "<p>Dane uczestnika $imie $nazwisko zostały dodane</p>";
                } else {
                    echo "<p>Wprowadź wszystkie dane</p>";
                }
                mysqli_close($polaczenie);
            ?>
        </section>
    </main>
    <footer>
        <p>Stronę wykonał: Szymon Maniak</p>
    </footer>
</body>
</html>
