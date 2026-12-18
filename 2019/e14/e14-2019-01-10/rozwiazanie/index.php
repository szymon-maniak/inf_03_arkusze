<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Odżywianie zwierząt</title>
    <link rel="stylesheet" href="styl4.css">
</head>
<body>
    <header>
        <h2>DRAPIEŻNIKI I INNE</h2>
    </header>
    <section id="formularz">
        <h3>Wybierz styl życia:</h3>
        <form action="index.php" method="post">
            <select name="styl">
                <option value="1">Drapieżniki</option>
                <option value="2">Roślinożerne</option>
                <option value="3">Padlinożerne</option>
                <option value="4">Wszystkożerne</option>
            </select>
            <input type="submit" value="Zobacz">
        </form>
    </section>
    <section id="lewy">
        <h3>Lista zwierząt</h3>
        <ul>
            <!-- skrypt 1 -->
            <?php
                $polaczenie = mysqli_connect('localhost', 'root', '', 'baza');
                $zapytanie = "SELECT zwierzeta.gatunek, odzywianie.rodzaj FROM zwierzeta JOIN odzywianie ON zwierzeta.Odzywianie_id = odzywianie.id;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while ($tab = mysqli_fetch_array($odpowiedz)) {
                    echo "<li>$tab[0] -> $tab[1]</li>";
                }
                mysqli_close($polaczenie);
            ?>
        </ul>
    </section>
    <section id="srodkowy">
        <!-- skrypt 2 -->
        <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'baza');
            if (!empty($_POST['styl'])) {
                $styl = $_POST['styl'];
                if ($styl == 1) {
                    echo "<h3>Drapieżniki</h3>";
                } else if ($styl == 2) {
                    echo "<h3>Roślinożerne</h3>";
                } else if ($styl == 3) {
                    echo "<h3>Padlinożerne</h3>";
                } else if ($styl == 4) {
                    echo "<h3>Wszystkożerne</h3>";
                }
                $zapytanie = "SELECT id, gatunek, wystepowanie FROM zwierzeta WHERE Odzywianie_id = $styl;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while ($tab = mysqli_fetch_array($odpowiedz)) {
                    echo "$tab[0]. $tab[1], $tab[2]<br>";
                }
            }
            mysqli_close($polaczenie);
        ?>
    </section>
    <section id="prawy">
        <img src="drapieznik.jpg" alt="Wilki">
    </section>
    <footer>
        <a href="http://pl.wikipedia.org" target="_blank">Poczytaj o zwierzętach na Wikipedii</a>, autor strony: Szymon Maniak
    </footer>
</body>
</html>
