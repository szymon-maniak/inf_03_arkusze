<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Mój kalendarz</title>
    <link rel="stylesheet" href="styl5.css">
</head>
<body>
    <section id="baner1">
        <img src="logo1.png" alt="Mój kalendarz">
    </section>
    <section id="baner2">
        <h1>KALENDARZ</h1>
        <!-- skrypt 1 -->
        <?php
        $polaczenie = mysqli_connect('localhost', 'root', '', 'egzamin5');
        $zapytanie = "SELECT miesiac, rok FROM zadania WHERE dataZadania = '2020-07-01';";
        $odpowiedz = mysqli_query($polaczenie, $zapytanie);
        while ($tab = mysqli_fetch_array($odpowiedz)) {
            echo "<h3>miesiąc: $tab[0], rok: $tab[1]</h3>";
        }
        mysqli_close($polaczenie);
        ?>
    </section>
    <main>
        <!-- skrypt 2 -->
        <?php
        $polaczenie = mysqli_connect('localhost', 'root', '', 'egzamin5');
        if (!empty($_POST['wpis'])) {
            $wpis = $_POST['wpis'];
            $zapytanie_update = "UPDATE zadania SET wpis = '$wpis' WHERE dataZadania = '2020-07-13';";
            mysqli_query($polaczenie, $zapytanie_update);
        }
        $zapytanie = "SELECT dataZadania, wpis FROM zadania WHERE miesiac = 'lipiec';";
        $odpowiedz = mysqli_query($polaczenie, $zapytanie);
        while ($tab = mysqli_fetch_array($odpowiedz)) {
            echo "<section class='dzien'>";
            echo "<h5>$tab[0]</h5>";
            echo "<p>$tab[1]</p>";
            echo "</section>";
        }
        mysqli_close($polaczenie);
        ?>
    </main>
    <footer>
        <form action="kalendarz.php" method="post">
            <label>dodaj wpis: <input type="text" name="wpis"></label>
            <input type="submit" value="DODAJ">
        </form>
        <p>Stronę wykonał: Szymon Maniak</p>
    </footer>
</body>
</html>
