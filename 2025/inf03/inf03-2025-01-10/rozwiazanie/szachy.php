<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>KOŁO SZACHOWE</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <header>
        <h2>Koło szachowe <em>gambit piona</em></h2>
    </header>
    <aside>
        <h4>Polecane linki</h4>
        <ul>
            <li><a href="kw1.png">kwerenda1</a></li>
            <li><a href="kw2.png">kwerenda2</a></li>
            <li><a href="kw3.png">kwerenda3</a></li>
            <li><a href="kw4.png">kwerenda4</a></li>
        </ul>
        <img src="logo.png" alt="Logo koła">
    </aside>
    <section>
        <h3>Najlepsi gracze naszego koła</h3>
        <table>
            <tr>
                <th>Pozycja</th>
                <th>Pseudonim</th>
                <th>Tytuł</th>
                <th>Ranking</th>
                <th>Klasa</th>
            </tr>
            <!-- skrypt 1 -->
            <?php
                $polaczenie = mysqli_connect('localhost', 'root', '', 'szachy');
                $zapytanieRanking = "SELECT pseudonim, tytul, ranking, klasa FROM zawodnicy WHERE ranking > 2787 ORDER BY ranking DESC;";
                $wynikRanking = mysqli_query($polaczenie, $zapytanieRanking);
                $pozycja = 1;
                while ($wiersz = mysqli_fetch_row($wynikRanking)) {
                    echo "<tr>";
                    echo "<td>$pozycja</td>";
                    echo "<td>$wiersz[0]</td>";
                    echo "<td>$wiersz[1]</td>";
                    echo "<td>$wiersz[2]</td>";
                    echo "<td>$wiersz[3]</td>";
                    echo "</tr>";
                    $pozycja++;
                }
            ?>
        </table>
        <form action="szachy.php" method="post">
            <input type="submit" value="Losuj nową parę graczy">
        </form>
        <!-- skrypt 2 -->
        <?php
            $zapytanieLosowanie = "SELECT pseudonim, klasa FROM zawodnicy ORDER BY RAND() LIMIT 2;";
            $wynikLosowania = mysqli_query($polaczenie, $zapytanieLosowanie);
            echo "<h4>";
            while ($gracz = mysqli_fetch_row($wynikLosowania)) {
                echo "$gracz[0] $gracz[1] ";
            }
            echo "</h4>";
            mysqli_close($polaczenie);
        ?>
        <p>Legenda: AM - Absolutny Mistrz, SM - Szkolny Mistrz, PM - Mistrz Poziomu, KM - Mistrz Klasowy</p>
    </section>
    <footer>
        <p>Stronę wykonał: Szymon Maniak</p>
    </footer>
</body>
</html>
