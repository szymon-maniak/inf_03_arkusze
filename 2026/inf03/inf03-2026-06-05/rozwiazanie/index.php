<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="styl.css">
    <title>Sprzedaż antyków</title>
</head>
<body>
    <?php
        $polaczenie = mysqli_connect('localhost', 'root', '', 'antyki');
    ?>
    <header>
        <h1>Najlepsze antyki w mieście</h1>
    </header>
    <main>
        <section>
            <h2>- Sofy -</h2>
        <!-- skrypt 1a -->
        <?php
            $zapytanie = "SELECT idMeble, nazwa, plik, styl, cena, opis FROM meble WHERE kategoria = 1;";
            $odpowiedz = mysqli_query($polaczenie, $zapytanie);
            while($mebel = mysqli_fetch_array($odpowiedz)){
                echo "<div class='mebel'>";
                echo "<div class='obraz'><img src='sofy/$mebel[plik]' alt='mebel'></div>";
                echo "<div class='informacje'>";
                echo "<h3>$mebel[nazwa]</h3>";
                echo "<h4>styl $mebel[styl]</h4>";
                echo "<h3>CENA: $mebel[cena] zł</h3>";
                echo "<form method='post'><button name='mebel' value='$mebel[idMeble]'>KUP</button></form>";
                echo "</div>";
                echo "<div class='opis'>$mebel[opis]</div>";
                echo "</div>";
            }
        ?>
        <h2>- Fotele -</h2>
        <!-- skrypt 1b -->
        <?php
            $zapytanie = "SELECT idMeble, nazwa, plik, styl, cena, opis FROM meble WHERE kategoria = 2;";
            $odpowiedz = mysqli_query($polaczenie, $zapytanie);
            while($mebel = mysqli_fetch_array($odpowiedz)){
                echo "<div class='mebel'>";
                echo "<div class='obraz'><img src='fotele/$mebel[plik]' alt='mebel'></div>";
                echo "<div class='informacje'>";
                echo "<h3>$mebel[nazwa]</h3>";
                echo "<h4>styl $mebel[styl]</h4>";
                echo "<h3>CENA: $mebel[cena] zł</h3>";
                echo "<form method='post'><button name='mebel' value='$mebel[idMeble]'>KUP</button></form>";
                echo "</div>";
                echo "<div class='opis'>$mebel[opis]</div>";
                echo "</div>";
            }
        ?>
        <h2>- Komody -</h2>
        <!-- skrypt 1c -->
        <?php
            $zapytanie = "SELECT idMeble, nazwa, plik, styl, cena, opis FROM meble WHERE kategoria = 3;";
            $odpowiedz = mysqli_query($polaczenie, $zapytanie);
            while($mebel = mysqli_fetch_array($odpowiedz)){
                echo "<div class='mebel'>";
                echo "<div class='obraz'><img src='komody/$mebel[plik]' alt='mebel'></div>";
                echo "<div class='informacje'>";
                echo "<h3>$mebel[nazwa]</h3>";
                echo "<h4>styl $mebel[styl]</h4>";
                echo "<h3>CENA: $mebel[cena] zł</h3>";
                echo "<form method='post'><button name='mebel' value='$mebel[idMeble]'>KUP</button></form>";
                echo "</div>";
                echo "<div class='opis'>$mebel[opis]</div>";
                echo "</div>";
            }
        ?>
        <!-- skrypt 2 -->
        <?php
            if(isset($_POST['mebel'])){
                $idMebla = $_POST['mebel'];
                $zapytanie = "INSERT INTO zakupy(idKlienci, idMeble, sztuk) VALUES (1, $idMebla, 1);";
                mysqli_query($polaczenie, $zapytanie);
            }
        ?>
        </section>
        <aside>
            <h2>Koszyk</h2>
            <p>Zalogowano: Anna Kowalska</p>
            <!-- skrypt 3 -->
            <?php
                $zapytanie = "SELECT nazwa, cena FROM zakupy JOIN meble ON zakupy.idMeble = meble.idMeble WHERE idKlienci = 1;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                $koszt = 0;
                echo "<ol>";
                while($zakup = mysqli_fetch_array($odpowiedz)){
                    echo "<li>$zakup[nazwa], cena: $zakup[cena]</li>";
                    $koszt += $zakup['cena'];
                }
                echo "</ol>";
                echo "<p>Koszt całkowity: $koszt</p>";
            ?>
        </aside>
    </main>
    <footer>
        <p>Stronę wykonał: Szymon Maniak</p>
    </footer>
    <?php
        mysqli_close($polaczenie);
    ?>
</body>
</html>
