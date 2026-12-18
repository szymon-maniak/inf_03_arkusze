<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="styl.css">
    <title>Lista aktorów | KinoTEKA</title>
</head>
<body>
    <?php
        $polaczenie = mysqli_connect('localhost', 'root', '', 'kino');
    ?>
    <header id="naglowek1">
        <h2><a href="index.php">KinoTEKA</a></h2>
    </header>
    <header id="naglowek2">
        <p><em>W naszej bazie znajdują się najlepsi aktorzy</em></p>
    </header>
    <main>
        <h1>Najlepsi aktorzy tylko w naszym kinie</h1>
        <div id="aktorzy">
            <!-- skrypt 1 -->
            <?php
                $zapytanie = "SELECT * FROM aktorzy ORDER BY nazwisko ASC, imie ASC;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while($aktor = mysqli_fetch_array($odpowiedz)){
                    echo "<a href='aktor.php?id=$aktor[id_aktora]'>";
                    echo "<div class='aktor'>";
                    echo "<img src='img/$aktor[plik_awatara]' alt='$aktor[imie] $aktor[nazwisko]' title='$aktor[imie] $aktor[nazwisko]'>";
                    echo "<p>$aktor[imie] $aktor[nazwisko]</p>";
                    echo "</div>";
                    echo "</a>";
                }
            ?>
        </div>
    </main>
    <footer>
        <p>Autor: <strong>Szymon Maniak</strong></p>
    </footer>
    <?php
        mysqli_close($polaczenie);
    ?>
</body>
</html>
