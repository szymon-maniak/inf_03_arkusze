<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>piłka nożna</title>
    <link rel="stylesheet" href="styl2.css">
</head>
<body>
    <header>
        <h3>Reprezentacja polski w piłce nożnej</h3>
        <img src="obraz1.jpg" alt="reprezentacja">
    </header>
    <section id="lewy">
        <form action="liga.php" method="post">
            <select name="pozycja">
                <option value="1">Bramkarze</option>
                <option value="2">Obrońcy</option>
                <option value="3">Pomocnicy</option>
                <option value="4">Napastnicy</option>
            </select>
            <input type="submit" value="Zobacz">
        </form>
        <img src="zad2.png" alt="piłka">
        <p>Autor: Szymon Maniak</p>
    </section>
    <section id="prawy">
        <ol>
            <!-- skrypt 1 -->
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
        </ol>
    </section>
    <main>
        <h3>Liga mistrzów</h3>
    </main>
    <section id="liga">
        <!-- skrypt 2 -->
        <?php
        $polaczenie = mysqli_connect('localhost', 'root', '', 'egzamin');
        $zapytanie = "SELECT zespol, punkty, grupa FROM liga ORDER BY punkty DESC;";
        $odpowiedz = mysqli_query($polaczenie, $zapytanie);
        while ($tab = mysqli_fetch_array($odpowiedz)) {
            echo "<section class='druzyna'>";
            echo "<h2>$tab[0]</h2>";
            echo "<h1>$tab[1]</h1>";
            echo "<p>grupa: $tab[2]</p>";
            echo "</section>";
        }
        mysqli_close($polaczenie);
        ?>
    </section>
</body>
</html>
