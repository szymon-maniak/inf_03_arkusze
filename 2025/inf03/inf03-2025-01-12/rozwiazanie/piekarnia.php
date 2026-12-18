<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>PIEKARNIA</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <img src="wypieki.png" alt="Produkty naszej piekarni">
    <nav>
        <a href="kw1.png">KWERENDA1</a>
        <a href="kw2.png">KWERENDA2</a>
        <a href="kw3.png">KWERENDA3</a>
        <a href="kw4.png">KWERENDA4</a>
    </nav>
    <header>
        <h1>WITAMY</h1>
        <h4>NA STRONIE PIEKARNI</h4>
        <p>Od 31 lat oferujemy najwyższej jakości pieczywo. Naturalnie świeże, naturalnie smaczne. Pieczemy wyłącznie wypieki na naturalnym zakwasie bez polepszaczy i zagęstników. Korzystamy wyłącznie z najlepszych ziaren pochodzących z ekologicznych upraw położonych w rejonach zgierskim i ozorkowskim.</p>
    </header>
    <main>
        <h4>Wybierz rodzaj wypieków:</h4>
        <form action="piekarnia.php" method="post">
            <select name="rodzaj">
                <!-- skrypt 1 -->
                <?php
                    $polaczenie = mysqli_connect('localhost', 'root', '', 'piekarnia');
                    $zapytanieRodzaje = "SELECT DISTINCT Rodzaj FROM wyroby ORDER BY Rodzaj DESC;";
                    $wynikRodzaje = mysqli_query($polaczenie, $zapytanieRodzaje);
                    while ($wierszRodzaj = mysqli_fetch_row($wynikRodzaje)) {
                        echo "<option value='$wierszRodzaj[0]'>$wierszRodzaj[0]</option>";
                    }
                ?>
            </select>
            <input type="submit" value="Wybierz">
        </form>
        <table>
            <tr>
                <th>Rodzaj</th>
                <th>Nazwa</th>
                <th>Gramatura</th>
                <th>Cena</th>
            </tr>
            <!-- skrypt 2 -->
            <?php
                if (!empty($_POST['rodzaj'])) {
                    $wybranyRodzaj = $_POST['rodzaj'];
                    $zapytanieWyroby = "SELECT Rodzaj, Nazwa, Gramatura, Cena FROM wyroby WHERE Rodzaj = '$wybranyRodzaj';";
                    $wynikWyroby = mysqli_query($polaczenie, $zapytanieWyroby);
                    while ($wierszWyrob = mysqli_fetch_row($wynikWyroby)) {
                        echo "<tr>";
                        echo "<td>$wierszWyrob[0]</td>";
                        echo "<td>$wierszWyrob[1]</td>";
                        echo "<td>$wierszWyrob[2]</td>";
                        echo "<td>$wierszWyrob[3]</td>";
                        echo "</tr>";
                    }
                }
                mysqli_close($polaczenie);
            ?>
        </table>
    </main>
    <footer>
        <p>AUTOR Szymon Maniak</p>
        <p>Data: 18.12.2026</p>
    </footer>
</body>
</html>
