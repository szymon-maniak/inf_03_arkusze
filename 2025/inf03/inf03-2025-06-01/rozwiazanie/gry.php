<?php
    $polaczenie = mysqli_connect('localhost', 'root', '', 'gry');
    // skrypt 4
    if (!empty($_POST['nazwa'])) {
        $nazwa = $_POST['nazwa'];
        $opis = $_POST['opis'];
        $cena = (float)$_POST['cena'];
        $zdjecie = $_POST['zdjecie'];
        $zapytanieDodaj = "INSERT INTO gry (nazwa, opis, punkty, cena, zdjecie) VALUES ('$nazwa', '$opis', 0, $cena, '$zdjecie');";
        mysqli_query($polaczenie, $zapytanieDodaj);
    }
?>
<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Gry komputerowe</title>
    <link rel="stylesheet" href="styl.css">
</head>
<body>
    <header>
        <h1>Ranking gier komputerowych</h1>
    </header>
    <section id="lewy">
        <h3>Top 5 gier w tym miesiącu</h3>
        <ul>
            <!-- skrypt 1 -->
            <?php
                $zapytanieTop = "SELECT nazwa, punkty FROM gry ORDER BY punkty DESC LIMIT 5;";
                $wynikTop = mysqli_query($polaczenie, $zapytanieTop);
                while ($wierszTop = mysqli_fetch_row($wynikTop)) {
                    echo "<li>$wierszTop[0] <span class='punkty'>$wierszTop[1]</span></li>";
                }
            ?>
        </ul>
        <h3>Nasz sklep</h3>
        <a href="http://sklep.gry.pl">Tu kupisz gry</a>
        <h3>Stronę wykonał</h3>
        <p>Szymon Maniak</p>
    </section>
    <section id="srodkowy">
        <!-- skrypt 2 -->
        <?php
            $zapytanieGry = "SELECT id, nazwa, zdjecie FROM gry;";
            $wynikGry = mysqli_query($polaczenie, $zapytanieGry);
            while ($wierszGry = mysqli_fetch_row($wynikGry)) {
                echo "<div class='gra'>";
                echo "<img src='$wierszGry[2]' alt='$wierszGry[1]' title='$wierszGry[0]'>";
                echo "<p>$wierszGry[1]</p>";
                echo "</div>";
            }
        ?>
    </section>
    <section id="prawy">
        <h3>Dodaj nową grę</h3>
        <form method="post" action="gry.php">
            <label for="nazwa">nazwa</label><br>
            <input type="text" id="nazwa" name="nazwa"><br>
            <label for="opis">opis</label><br>
            <input type="text" id="opis" name="opis"><br>
            <label for="cena">cena</label><br>
            <input type="text" id="cena" name="cena"><br>
            <label for="zdjecie">zdjęcie</label><br>
            <input type="text" id="zdjecie" name="zdjecie"><br>
            <input type="submit" value="DODAJ">
        </form>
    </section>
    <footer>
        <form method="post" action="gry.php">
            <input type="text" name="id">
            <input type="submit" value="Pokaż opis">
        </form>
        <!-- skrypt 3 -->
        <?php
            if (!empty($_POST['id'])) {
                $idGry = (int)$_POST['id'];
                $zapytanieOpis = "SELECT nazwa, LEFT(opis, 100), punkty, cena FROM gry WHERE id = $idGry;";
                $wynikOpis = mysqli_query($polaczenie, $zapytanieOpis);
                while ($wierszOpis = mysqli_fetch_row($wynikOpis)) {
                    echo "<h2>$wierszOpis[0], $wierszOpis[2] punktów, $wierszOpis[3] zł</h2>";
                    echo "<p>$wierszOpis[1]</p>";
                }
            }
            mysqli_close($polaczenie);
        ?>
    </footer>
</body>
</html>
