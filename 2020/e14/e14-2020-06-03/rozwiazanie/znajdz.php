<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Kwiaty</title>
    <link rel="stylesheet" href="styl.css">
</head>
<body>
    <header>
        <h1>Moje kwiaty</h1>
    </header>
    <section id="lewy">
        <h3>Kwiaty dla Ciebie!</h3>
        <a href="https://www.swiatkwiatow.pl/">Rozpoznaj kwiaty</a><br>
        <a href="znajdz.php">Znajdź kwiaciarnię</a><br>
        <img src="gozdzik.jpg" alt="Goździk">
    </section>
    <section id="prawy">
        <img src="gerbera.jpg" alt="Gerbera">
        <img src="gozdzik.jpg" alt="Goździk">
        <img src="roza.jpg" alt="Róża">
        <p>Podaj miejscowość, w której poszukujesz kwiaciarni:</p>
        <form action="znajdz.php" method="post">
            <input type="text" name="miasto">
            <input type="submit" value="SPRAWDŹ">
        </form>
        <!-- skrypt 1 -->
        <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'kwiaciarnia');
            if (!empty($_POST['miasto'])) {
                $miasto = $_POST['miasto'];
                $zapytanie = "SELECT nazwa, ulica FROM kwiaciarnie WHERE miasto = '$miasto';";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while ($tab = mysqli_fetch_array($odpowiedz)) {
                    echo "$tab[0], $tab[1]";
                }
            }
            mysqli_close($polaczenie);
        ?>
    </section>
    <footer>
        <h3>Stronę opracował: Szymon Maniak</h3>
    </footer>
</body>
</html>
