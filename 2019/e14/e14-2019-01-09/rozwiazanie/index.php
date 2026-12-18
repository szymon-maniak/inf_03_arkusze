<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Dane o zwierzętach</title>
    <link rel="stylesheet" href="styl3.css">
</head>
<body>
    <header>
        <h1>ATLAS ZWIERZĄT</h1>
    </header>
    <section id="formularz">
        <h2>Gromady:</h2>
        <ol>
            <li>Ryby</li>
            <li>Płazy</li>
            <li>Gady</li>
            <li>Ptaki</li>
            <li>Ssaki</li>
        </ol>
        <form action="index.php" method="post">
            Wybierz gromadę: <input type="number" name="gromada">
            <input type="submit" value="Wyświetl">
        </form>
    </section>
    <section id="lewy">
        <img src="zwierzeta.jpg" alt="dzikie zwierzęta">
    </section>
    <section id="srodkowy">
        <!-- skrypt 1 -->
        <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'baza');
            if (!empty($_POST['gromada'])) {
                $gromada = $_POST['gromada'];
                if ($gromada == 1) {
                    echo "<h2>RYBY</h2>";
                } else if ($gromada == 2) {
                    echo "<h2>PŁAZY</h2>";
                } else if ($gromada == 3) {
                    echo "<h2>GADY</h2>";
                } else if ($gromada == 4) {
                    echo "<h2>PTAKI</h2>";
                } else if ($gromada == 5) {
                    echo "<h2>SSAKI</h2>";
                }
                $zapytanie = "SELECT gatunek, wystepowanie FROM zwierzeta WHERE Gromady_id = $gromada;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while ($tab = mysqli_fetch_array($odpowiedz)) {
                    echo "$tab[0], $tab[1]<br>";
                }
            }
            mysqli_close($polaczenie);
        ?>
    </section>
    <section id="prawy">
        <h2>Wszystkie zwierzęta w bazie</h2>
        <!-- skrypt 2 -->
        <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'baza');
            $zapytanie = "SELECT zwierzeta.id, zwierzeta.gatunek, gromady.nazwa FROM zwierzeta JOIN gromady ON zwierzeta.Gromady_id = gromady.id;";
            $odpowiedz = mysqli_query($polaczenie, $zapytanie);
            while ($tab = mysqli_fetch_array($odpowiedz)) {
                echo "$tab[0]. $tab[1], $tab[2]<br>";
            }
            mysqli_close($polaczenie);
        ?>
    </section>
    <footer>
        <a href="http://atlas-zwierzat.pl" target="_blank">Poznaj inne strony o zwierzętach</a>, autor Atlasu zwierząt: Szymon Maniak
    </footer>
</body>
</html>
