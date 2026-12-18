<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="styl.css">
    <title>Islandia</title>
</head>
<body>
    <?php
        $polaczenie = mysqli_connect('localhost', 'root', '', 'islandia');
    ?>
    <header>
        <h1><a href="islandia.php">Zwiedzaj Islandię</a></h1>
    </header>
    <aside>
        <h3>Do zwiedzania</h3>
        <ul>
            <li>Wodospady:
                <ol>
                    <!-- skrypt 1 -->
                    <?php
                        $zapytanie = "SELECT nazwa FROM obiekty WHERE idRodzaj = 10 AND panstwo = 'Islandia';";
                        $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                        while($obiekt = mysqli_fetch_array($odpowiedz)){
                            echo "<li>$obiekt[nazwa]</li>";
                        }
                    ?>
                </ol>
            </li>
            <li>Siedliska zwierząt:
                <ol>
                    <!-- skrypt 2 -->
                    <?php
                        $zapytanie = "SELECT nazwa FROM obiekty WHERE idRodzaj = 14 AND panstwo = 'Islandia';";
                        $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                        while($obiekt = mysqli_fetch_array($odpowiedz)){
                            echo "<li>$obiekt[nazwa]</li>";
                        }
                    ?>
                </ol>
            </li>
        </ul>
    </aside>
    <main>
        <h2>Galeria</h2>
        <section>
            <!-- skrypt 3 -->
            <?php
                $zapytanie = "SELECT idObiekt, plik, nazwa FROM obiekty WHERE panstwo = 'Islandia';";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while($obiekt = mysqli_fetch_array($odpowiedz)){
                    echo "<a href='obiekty.php?id=$obiekt[idObiekt]'><img src='$obiekt[plik]' alt='$obiekt[nazwa]' title='$obiekt[nazwa]' class='miniatury'></a>";
                }
            ?>
        </section>
    </main>
    <footer>
        <hr>
        <p>Autor: Szymon Maniak</p>
    </footer>
    <?php
        mysqli_close($polaczenie);
    ?>
</body>
</html>
