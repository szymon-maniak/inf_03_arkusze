<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Firma szkoleniowa</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div id="kontener">
        <header>
            <img src="baner.jpg" alt="Szkolenia">
        </header>
        <nav>
            <ul>
                <li><a href="index.html">Strona główna</a></li>
                <li><a href="szkolenia.php">Szkolenia</a></li>
            </ul>
        </nav>
        <main>
            <!-- skrypt 1 -->
            <?php
                $polaczenie = mysqli_connect('localhost', 'root', '', 'firma');
                $zapytanie = "SELECT Data, Temat FROM szkolenia ORDER BY Data ASC;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                $plik = fopen("harmonogram.txt", "w");
                while ($wiersz = mysqli_fetch_array($odpowiedz)) {
                    echo "<p>$wiersz[0] $wiersz[1]</p>";
                    fwrite($plik, "$wiersz[0] $wiersz[1]\n");
                }
                fclose($plik);
                mysqli_close($polaczenie);
            ?>
        </main>
        <footer>
            <h2>Firma szkoleniowa, ul. Główna 1, 23-456 Warszawa</h2>
            <p>Autor: Szymon Maniak</p>
        </footer>
    </div>
</body>
</html>
