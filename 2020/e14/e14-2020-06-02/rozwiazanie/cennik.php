<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Pokoje</title>
    <link rel="stylesheet" href="styl.css">
</head>
<body>
    <section id="baner1">
        <h2>WYNAJEM POKOI</h2>
    </section>
    <section id="menu1">
        <a href="index.html">POKOJE</a>
    </section>
    <section id="menu2">
        <a href="cennik.php">CENNIK</a>
    </section>
    <section id="menu3">
        <a href="kalkulator.html">KALKULATOR</a>
    </section>
    <section id="baner2"></section>
    <section id="lewy"></section>
    <section id="srodkowy">
        <h1>Cennik</h1>
        <table>
            <!-- skrypt 1 -->
            <?php
                $polaczenie = mysqli_connect('localhost', 'root', '', 'wynajem');
                $zapytanie = "SELECT * FROM pokoje;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while ($tab = mysqli_fetch_array($odpowiedz)) {
                    echo "<tr><td>$tab[0]</td><td>$tab[1]</td><td>$tab[2]</td></tr>";
                }
                mysqli_close($polaczenie);
            ?>
        </table>
    </section>
    <section id="prawy"></section>
    <footer>
        <p>Stronę opracował: Szymon Maniak</p>
    </footer>
</body>
</html>
