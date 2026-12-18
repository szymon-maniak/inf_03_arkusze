<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Biuro turystyczne</title>
    <link rel="stylesheet" href="styl.css">
</head>
<body>
    <nav>
        <ul>
            <li><a href="wczasy.html">Wczasy</a></li>
            <li><a href="wycieczki.html">Wycieczki</a></li>
            <li><a href="allinclusive.html">All inclusive</a></li>
        </ul>
    </nav>
    <main>
        <aside>
            <h3>Twój cel wyprawy</h3>
            <form method="post" action="index.php">
                <label for="miejsce">Miejsce wycieczki</label><br>
                <select id="miejsce" name="miejsce">
                    <!-- skrypt 1 -->
                    <?php
                        $polaczenie = mysqli_connect('localhost', 'root', '', 'wyprawy');
                        $zapytanieMiejsca = "SELECT nazwa FROM miejsca ORDER BY nazwa ASC;";
                        $wynikMiejsca = mysqli_query($polaczenie, $zapytanieMiejsca);
                        while ($wierszMiejsca = mysqli_fetch_row($wynikMiejsca)) {
                            echo "<option value='$wierszMiejsca[0]'>$wierszMiejsca[0]</option>";
                        }
                    ?>
                </select><br>
                <label for="dorosli">Ile dorosłych?</label><br>
                <input type="number" id="dorosli" name="dorosli"><br>
                <label for="dzieci">Ile dzieci?</label><br>
                <input type="number" id="dzieci" name="dzieci"><br>
                <label for="termin">Termin</label><br>
                <input type="date" id="termin" name="termin"><br>
                <button type="submit">Symulacja ceny</button>
            </form>
            <h4>Koszt wycieczki</h4>
            <!-- skrypt 2 -->
            <?php
                if (isset($_POST['miejsce'])) {
                    $miejsce = $_POST['miejsce'];
                    $liczbaDoroslych = (int)$_POST['dorosli'];
                    $liczbaDzieci = (int)$_POST['dzieci'];
                    $termin = $_POST['termin'];
                    $zapytanieCena = "SELECT cena FROM miejsca WHERE nazwa = '$miejsce';";
                    $wynikCena = mysqli_query($polaczenie, $zapytanieCena);
                    while ($wierszCena = mysqli_fetch_row($wynikCena)) {
                        $wartosc = ($liczbaDoroslych * $wierszCena[0]) + ($liczbaDzieci * $wierszCena[0] * 0.5);
                        echo "<p>W dniu: $termin</p>";
                        echo "<p>$wartosc złotych</p>";
                    }
                }
            ?>
        </aside>
        <section>
            <h3>Wycieczki</h3>
            <!-- skrypt 3 -->
            <?php
                $zapytanieWycieczki = "SELECT nazwa, cena, link_obraz FROM miejsca WHERE link_obraz LIKE '0%';";
                $wynikWycieczki = mysqli_query($polaczenie, $zapytanieWycieczki);
                while ($wierszWycieczki = mysqli_fetch_row($wynikWycieczki)) {
                    echo "<div class='wycieczka'>";
                    echo "<img src='$wierszWycieczki[2]' alt='zdjęcie z wycieczki'>";
                    echo "<h2>$wierszWycieczki[0]</h2>";
                    echo "<p>$wierszWycieczki[1]</p>";
                    echo "</div>";
                }
                mysqli_close($polaczenie);
            ?>
        </section>
    </main>
    <footer>
        <p>Autor: Szymon Maniak</p>
    </footer>
</body>
</html>
