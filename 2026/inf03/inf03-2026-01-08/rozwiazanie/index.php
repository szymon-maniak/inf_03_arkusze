<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="styl.css">
    <title>Korona gór polskich</title>
</head>
<body>
    <?php
        $polaczenie = mysqli_connect('localhost', 'root', '', 'korona');
    ?>
    <header id="naglowek1">
        <img src="logo.png" alt="Logo">
    </header>
    <header id="naglowek2">
        <h1>Korona Gór Polskich</h1>
    </header>
    <main>
        <!-- skrypt 1 -->
        <?php
            $zapytanie = "SELECT id, nazwa FROM szczyty ORDER BY wysokosc DESC;";
            $odpowiedz = mysqli_query($polaczenie, $zapytanie);
            while($szczyt = mysqli_fetch_array($odpowiedz)){
                echo "<span><a href='szczyty.php?id=$szczyt[id]'>$szczyt[nazwa]</a></span> ";
            }
        ?>
    </main>
    <section>
        <!-- skrypt 2 -->
        <?php
            $zapytanie = "SELECT plik, nazwa FROM szczyty LIMIT 10;";
            $odpowiedz = mysqli_query($polaczenie, $zapytanie);
            while($szczyt = mysqli_fetch_array($odpowiedz)){
                echo "<img src='$szczyt[plik]' alt='$szczyt[nazwa]' class='miniatury'>";
            }
        ?>
    </section>
    <footer id="stopka1">
        <h3>Kontakt</h3>
        <ul>
            <li>Zadzwoń do nas: 111 222 333</li>
            <li><a href="mailto:korona@gory.pl">Napisz do nas</a></li>
        </ul>
    </footer>
    <footer id="stopka2">
        <h3>&copy; Wykonane przez: Szymon Maniak</h3>
    </footer>
    <?php
        mysqli_close($polaczenie);
    ?>
</body>
</html>
