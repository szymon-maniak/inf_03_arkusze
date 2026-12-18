<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="styl.css">
    <title>Blog kulinarny</title>
</head>
<body>
    <?php
        $polaczenie = mysqli_connect('localhost', 'root', '', 'przepisy');
        $id = 7;
        if(isset($_GET['id'])){
            $id = $_GET['id'];
        }
    ?>
    <aside>
        <a href="przepisy.php?id=1">Sernik</a><br>
        <a href="przepisy.php?id=2">Sałatka</a><br>
        <a href="przepisy.php?id=3">Pankejki</a><br>
        <a href="przepisy.php?id=4">Nugetsy</a><br>
        <a href="przepisy.php?id=5">Łosoś</a><br>
        <a href="przepisy.php?id=6">Kociołek</a><br>
        <a href="przepisy.php?id=7">Jagnięcina</a><br>
        <a href="przepisy.php?id=8">Hamburgery</a><br>
        <a href="przepisy.php?id=9">Eklerki</a><br>
        <a href="przepisy.php?id=10">Churros</a><br>
        <p>Autor: Szymon Maniak</p>
    </aside>
    <main>
        <h1>
            <!-- skrypt 1 -->
            <?php
                $zapytanie = "SELECT nazwa, rodzaj FROM potrawy JOIN rodzaje ON potrawy.idRodzaje = rodzaje.idRodzaje WHERE idPotrawy = $id;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                $potrawa = mysqli_fetch_array($odpowiedz);
                echo $potrawa['rodzaj'];
            ?>
        </h1>
        <!-- skrypt 2 -->
        <?php
            $zapytanie = "SELECT nazwa, trudnosc, kalorie FROM potrawy WHERE idPotrawy = $id;";
            $odpowiedz = mysqli_query($polaczenie, $zapytanie);
            $potrawa = mysqli_fetch_array($odpowiedz);
            if($potrawa['trudnosc'] == 1){
                $trudnosc = "łatwe";
            }
            else if($potrawa['trudnosc'] == 2){
                $trudnosc = "średnie";
            }
            else{
                $trudnosc = "trudne";
            }
            echo "<h2>$potrawa[nazwa]</h2>";
            echo "<p>Trudność: $trudnosc, Kalorie: $potrawa[kalorie]</p>";
        ?>
        <img src="separator.png" alt="przepis">
        <p>Alergeny: 
            <!-- skrypt 3 -->
            <?php
                $zapytanie = "SELECT nazwa, alergen FROM potrawy JOIN lista_alergenow ON potrawy.idPotrawy = lista_alergenow.idPotrawy JOIN alergeny ON lista_alergenow.idAlergeny = alergeny.idAlergeny WHERE potrawy.idPotrawy = $id;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while($alergen = mysqli_fetch_array($odpowiedz)){
                    echo "$alergen[alergen] ";
                }
            ?>
        </p>
        <h2>Składniki</h2>
        <ul>
            <li>Lorem 1 kg</li>
            <li>Ipsum 2 szt.</li>
            <li>Dolor 200 g</li>
            <li>Sit amet (szczypta)</li>
        </ul>
        <p>
            <!-- skrypt 4 -->
            <?php
                $zapytanie = "SELECT przepis, plik FROM potrawy WHERE idPotrawy = $id;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                $potrawa = mysqli_fetch_array($odpowiedz);
                $plik = $potrawa['plik'];
                echo $potrawa['przepis'];
            ?>
        </p>
    </main>
    <section style="background-image: url('<?php echo $plik; ?>');">
        <h1>Blog Kulinarny</h1>
    </section>
    <?php
        mysqli_close($polaczenie);
    ?>
</body>
</html>
