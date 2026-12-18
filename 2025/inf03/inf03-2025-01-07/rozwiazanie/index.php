<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Wyszukiwarka miast</title>
    <link rel="icon" type="image/png" href="fav.png">
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div id="kontener">
        <header>
            <img src="baner.jpg" alt="Polska">
        </header>
        <section id="lewy-gorny">
            <h4>Podaj początek nazwy miasta</h4>
            <form method="post" action="index.php">
                <input type="text" name="filtr">
                <input type="submit" value="Szukaj">
            </form>
        </section>
        <main id="prawy">
            <h1>Wyniki wyszukiwania miast z uwzględnieniem filtra:</h1>
            <!-- skrypt 1 -->
            <?php
                $polaczenie = mysqli_connect('localhost', 'root', '', 'wykaz');
                if (isset($_POST['filtr'])) {
                    $filtr = $_POST['filtr'];
                    echo "<p id='filtr'>$filtr</p>";
                    $zapytanie = "SELECT miasta.nazwa, wojewodztwa.nazwa FROM miasta JOIN wojewodztwa ON wojewodztwa.id = miasta.id_wojewodztwa WHERE miasta.nazwa LIKE '$filtr%' ORDER BY miasta.nazwa ASC;";
                    $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                    echo "<table>";
                    echo "<tr><th>Miasto</th><th>Województwo</th></tr>";
                    while ($wiersz = mysqli_fetch_row($odpowiedz)) {
                        echo "<tr><td>$wiersz[0]</td><td>$wiersz[1]</td></tr>";
                    }
                    echo "</table>";
                }
                mysqli_close($polaczenie);
            ?>
        </main>
        <section id="lewy-dolny">
            <p>Egzamin INF.03</p>
            <p>Autor: Szymon Maniak</p>
        </section>
    </div>
</body>
</html>
