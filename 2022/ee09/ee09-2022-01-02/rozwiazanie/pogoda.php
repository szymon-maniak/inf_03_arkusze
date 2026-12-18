<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Prognoza pogody Wrocław</title>
    <link rel="stylesheet" href="styl2.css">
</head>
<body>
    <section id="baner-lewy">
        <img src="logo.png" alt="meteo">
    </section>
    <section id="baner-srodkowy">
        <h1>Prognoza dla Wrocławia</h1>
    </section>
    <section id="baner-prawy">
        <p>maj, 2019 r.</p>
    </section>
    <main>
        <table>
            <tr>
                <th>DATA</th>
                <th>TEMPERATURA W NOCY</th>
                <th>TEMPERATURA W DZIEŃ</th>
                <th>OPADY [mm/h]</th>
                <th>CIŚNIENIE [hPa]</th>
            </tr>
            <!-- skrypt 1 -->
            <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'prognoza');
            $zapytanie = "SELECT * FROM pogoda WHERE miasta_id = 1 ORDER BY data_prognozy ASC;";
            $odpowiedz = mysqli_query($polaczenie, $zapytanie);
            while ($tab = mysqli_fetch_array($odpowiedz)) {
                echo "<tr>";
                echo "<td>$tab[2]</td>";
                echo "<td>$tab[3]</td>";
                echo "<td>$tab[4]</td>";
                echo "<td>$tab[5]</td>";
                echo "<td>$tab[6]</td>";
                echo "</tr>";
            }
            mysqli_close($polaczenie);
            ?>
        </table>
    </main>
    <section id="lewy">
        <img src="obraz.jpg" alt="Polska, Wrocław">
    </section>
    <section id="prawy">
        <a href="kwerendy.txt">Pobierz kwerendy</a>
    </section>
    <footer>
        <p>Stronę wykonał: Szymon Maniak</p>
    </footer>
</body>
</html>
