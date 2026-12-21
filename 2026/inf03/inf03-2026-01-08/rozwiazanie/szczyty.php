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
        <!-- skrypt 3 -->
        <?php
            if(isset($_GET['id'])){
                $id = $_GET['id'];
                $zapytanie = "SELECT plik, nazwa, wysokosc, pasmo, opis FROM szczyty JOIN opis ON szczyty.id = opis.szczyty_id WHERE szczyty.id = $id;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while($szczyt = mysqli_fetch_array($odpowiedz)){
                    echo "<img src='$szczyt[plik]' alt='szczyt'>";
                    echo "<h2>$szczyt[nazwa]</h2>";
                    echo "<h3>wysokość: $szczyt[wysokosc] metrów n.p.m.</h3>";
                    echo "<h3>pasmo górskie: $szczyt[pasmo]</h3>";
                    echo "<p>$szczyt[opis]</p>";
                }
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
