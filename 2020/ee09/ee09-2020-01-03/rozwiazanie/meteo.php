<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Prognoza pogody Poznań</title>
    <link rel="stylesheet" href="styl4.css">
</head>
<body>
    <section id="baner-lewy">
        <p>maj, 2019 r.</p>
    </section>
    <section id="baner-srodkowy">
        <h2>Prognoza dla Poznania</h2>
    </section>
    <section id="baner-prawy">
        <img src="logo.png" alt="prognoza">
    </section>
    <section id="lewy">
        <a href="kwerendy.txt">Kwerendy</a>
    </section>
    <section id="prawy">
        <img src="obraz.jpg" alt="Polska, Poznań">
    </section>
    <main>
        <table>
            <tr>
                <th>Lp.</th>
                <th>DATA</th>
                <th>NOC - TEMPERATURA</th>
                <th>DZIEŃ - TEMPERATURA</th>
                <th>OPADY [mm/h]</th>
                <th>CIŚNIENIE [hPa]</th>
            </tr>
            <!-- skrypt 1 -->
            <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'prognoza');
            $zapytanie = "SELECT * FROM pogoda WHERE miasta_id = 2 ORDER BY data_prognozy DESC;";
            $odpowiedz = mysqli_query($polaczenie, $zapytanie);
            $lp = 1;
            while ($tab = mysqli_fetch_array($odpowiedz)) {
                echo "<tr>";
                echo "<td>$lp</td>";
                echo "<td>$tab[2]</td>";
                echo "<td>$tab[3]</td>";
                echo "<td>$tab[4]</td>";
                echo "<td>$tab[5]</td>";
                echo "<td>$tab[6]</td>";
                echo "</tr>";
                $lp++;
            }
            mysqli_close($polaczenie);
            ?>
        </table>
    </main>
    <footer>
        <p>Stronę wykonał: Szymon Maniak</p>
    </footer>
</body>
</html>
