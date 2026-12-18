<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Gromady kręgowców</title>
    <link rel="stylesheet" href="style12.css">
</head>
<body>
    <section id="menu">
        <a href="gromada-ryby.html">gromada ryb</a>
        <a href="gromada-ptaki.html">gromada ptaków</a>
        <a href="gromada-ssaki.html">gromada ssaków</a>
    </section>
    <section id="logo">
        <h2>GROMADY KRĘGOWCÓW</h2>
    </section>
    <section id="lewy">
        <!-- skrypt 1 -->
        <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'baza');
            $zapytanie = "SELECT id, Gromady_id, gatunek, wystepowanie FROM zwierzeta WHERE Gromady_id = 4 OR Gromady_id = 5;";
            $odpowiedz = mysqli_query($polaczenie, $zapytanie);
            while ($tab = mysqli_fetch_array($odpowiedz)) {
                echo "<p>$tab[0]. $tab[2]</p>";
                if ($tab[1] == 4) {
                    $gromada = "ptaki";
                } else if ($tab[1] == 5) {
                    $gromada = "ssaki";
                }
                echo "<p>Występowanie: $tab[3], gromada $gromada</p>";
                echo "<hr>";
            }
            mysqli_close($polaczenie);
        ?>
    </section>
    <section id="prawy">
        <h1>PTAKI</h1>
        <ol>
            <!-- skrypt 2 -->
            <?php
                $polaczenie = mysqli_connect('localhost', 'root', '', 'baza');
                $zapytanie = "SELECT gatunek, obraz FROM zwierzeta WHERE Gromady_id = 4;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while ($tab = mysqli_fetch_array($odpowiedz)) {
                    echo "<li><a href='$tab[1]'>$tab[0]</a></li>";
                }
                mysqli_close($polaczenie);
            ?>
        </ol>
        <img src="sroka.jpg" alt="Sroka zwyczajna, gromada ptaki">
    </section>
    <footer>
        Stronę o kręgowcach przygotował: Szymon Maniak
    </footer>
</body>
</html>
