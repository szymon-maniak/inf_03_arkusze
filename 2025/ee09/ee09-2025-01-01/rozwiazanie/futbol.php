<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Rozgrywki futbolowe</title>
    <link rel="stylesheet" href="styl.css">
</head>
<body>
    <header>
        <h2>Światowe rozgrywki piłkarskie</h2>
        <img src="obraz1.jpg" alt="boisko">
    </header>
    <section id="mecze">
        <!-- skrypt 1 -->
        <?php
        $polaczenie = mysqli_connect('localhost', 'root', '', 'egzamin');
        $zapytanie = "SELECT zespol1, zespol2, wynik, data_rozgrywki FROM rozgrywka WHERE zespol1 = 'EVG';";
        $odpowiedz = mysqli_query($polaczenie, $zapytanie);
        while ($tab = mysqli_fetch_array($odpowiedz)) {
            echo "<section class='mecz'>";
            echo "<h3>$tab[0] - $tab[1]</h3>";
            echo "<h4>$tab[2]</h4>";
            echo "<p>w dniu: $tab[3]</p>";
            echo "</section>";
        }
        mysqli_close($polaczenie);
        ?>
    </section>
    <main>
        <h2>Reprezentacja Polski</h2>
    </main>
    <section id="lewy">
        <p>Podaj pozycję zawodników (1-bramkarze, 2-obrońcy, 3-pomocnicy, 4-napastnicy):</p>
        <form action="futbol.php" method="post">
            <input type="number" name="pozycja">
            <input type="submit" value="Sprawdź">
        </form>
        <ul>
            <!-- skrypt 2 -->
            <?php
            if (!empty($_POST['pozycja'])) {
                $polaczenie = mysqli_connect('localhost', 'root', '', 'egzamin');
                $pozycja = $_POST['pozycja'];
                $zapytanie = "SELECT imie, nazwisko FROM zawodnik WHERE pozycja_id = $pozycja;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while ($tab = mysqli_fetch_array($odpowiedz)) {
                    echo "<li><p>$tab[0] $tab[1]</p></li>";
                }
                mysqli_close($polaczenie);
            }
            ?>
        </ul>
    </section>
    <section id="prawy">
        <img src="zad1.png" alt="piłkarz">
        <p>Autor: Szymon Maniak</p>
    </section>
</body>
</html>
