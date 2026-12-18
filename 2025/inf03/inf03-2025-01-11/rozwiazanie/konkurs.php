<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>WOLONTARIAT SZKOLNY</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <header>
        <h1>KONKURS - WOLONTARIAT SZKOLNY</h1>
    </header>
    <section>
        <h3>Konkursowe nagrody</h3>
        <form action="konkurs.php" method="get">
            <button type="submit">Losuj nowe nagrody</button>
        </form>
        <table>
            <tr>
                <th>Nr</th>
                <th>Nazwa</th>
                <th>Opis</th>
                <th>Wartość</th>
            </tr>
            <!-- skrypt 1 -->
            <?php
                $polaczenie = mysqli_connect('localhost', 'root', '', 'konkurs');
                $zapytanie = "SELECT nazwa, opis, cena FROM nagrody ORDER BY RAND() LIMIT 5;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                $numer = 1;
                while ($wiersz = mysqli_fetch_row($odpowiedz)) {
                    echo "<tr>";
                    echo "<td>$numer</td>";
                    echo "<td>$wiersz[0]</td>";
                    echo "<td>$wiersz[1]</td>";
                    echo "<td>$wiersz[2]</td>";
                    echo "</tr>";
                    $numer++;
                }
                mysqli_close($polaczenie);
            ?>
        </table>
    </section>
    <aside>
        <img src="puchar.png" alt="Puchar dla wolontariusza">
        <h4>Polecane linki</h4>
        <ul>
            <li><a href="kw1.png">Kwerenda1</a></li>
            <li><a href="kw2.png">Kwerenda2</a></li>
            <li><a href="kw3.png">Kwerenda3</a></li>
            <li><a href="kw4.png">Kwerenda4</a></li>
        </ul>
    </aside>
    <footer>
        <p>Numer zdającego: Szymon Maniak</p>
    </footer>
</body>
</html>
