<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="styl.css">
    <title>Informacje o aktorze | KinoTEKA</title>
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
        <div id="aktorzy">
            <!-- skrypt 2 -->
            <?php
                if(isset($_GET['id'])){
                    $id = $_GET['id'];
                    $zapytanie = "SELECT imie, nazwisko, plik_awatara FROM aktorzy WHERE id_aktora = $id;";
                    $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                    $aktor = mysqli_fetch_array($odpowiedz);
                    $imie = $aktor['imie'];
                    echo "<div class='aktor-strona'>";
                    echo "<img src='img/$aktor[plik_awatara]' alt='$aktor[imie] $aktor[nazwisko]' title='$aktor[imie] $aktor[nazwisko]'>";
                    echo "<h1>$aktor[imie] $aktor[nazwisko]</h1>";
                    echo "</div>";
                }
            ?>
        </div>
        <!-- skrypt 3 -->
        <?php
            if(isset($_GET['id'])){
                $zapytanie = "SELECT filmy.id_filmu, tytul, rok_produkcji FROM filmy JOIN filmy_aktorzy ON filmy.id_filmu = filmy_aktorzy.id_filmu WHERE filmy_aktorzy.id_aktora = $id;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                $liczbaFilmow = mysqli_num_rows($odpowiedz);
                if($liczbaFilmow == 0){
                    echo "<p>$imie nie znajduje się na listach obsady znanych nam produkcji.</p>";
                }
                else{
                    echo "<p>$imie znajduje się na listach obsady $liczbaFilmow znanych nam produkcji.</p>";
                }
            }
        ?>
    </main>
    <footer>
        <p>Autor: <strong>Szymon Maniak</strong></p>
    </footer>
    <?php
        mysqli_close($polaczenie);
    ?>
</body>
</html>
