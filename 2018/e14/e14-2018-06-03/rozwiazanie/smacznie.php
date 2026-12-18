<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Bar Smacznie i Miło</title>
    <link rel="stylesheet" href="styl3.css">
</head>
<body>
    <header>
        <h1><img src="menu.jpg" alt="menu"> Bar Smacznie i Miło już otwarty! <img src="menu.jpg" alt="menu"></h1>
    </header>
    <section id="lewy">
        <h2>Dania mięsne</h2>
        <!-- skrypt 1 -->
        <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'baza');
            $zapytanie = "SELECT nazwa, cena FROM dania WHERE typ = 2;";
            $odpowiedz = mysqli_query($polaczenie, $zapytanie);
            while($tab = mysqli_fetch_array($odpowiedz)){
                echo "<p>$tab[0] $tab[1]</p>";
            }
            mysqli_close($polaczenie);
        ?>
    </section>
    <section id="srodkowy">
        <h2>Zupy</h2>
        <!-- skrypt 2 -->
        <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'baza');
            $zapytanie = "SELECT nazwa, cena FROM dania WHERE typ = 1;";
            $odpowiedz = mysqli_query($polaczenie, $zapytanie);
            while($tab = mysqli_fetch_array($odpowiedz)){
                echo "<p>$tab[0] $tab[1]</p>";
            }
            mysqli_close($polaczenie);
        ?>
    </section>
    <section id="prawy">
        <p>Średnia cena naszej zupy to 
            <!-- skrypt 3 -->
            <?php
                $polaczenie = mysqli_connect('localhost', 'root', '', 'baza');
                $zapytanie = "SELECT AVG(cena) FROM dania WHERE typ = 1;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while($tab = mysqli_fetch_array($odpowiedz)){
                    echo "$tab[0]";
                }
                mysqli_close($polaczenie);
            ?>
        </p>
        <ol>
            <li>Obiady od 40 zł</li>
            <li>Przekąski od 10 zł</li>
            <li>Kolacje od 20 zł</li>
        </ol>
    </section>
    <footer>
        Stronę internetową opracował: <strong>Szymon Maniak</strong>
    </footer>
</body>
</html>
