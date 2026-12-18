<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="styl.css">
    <title>Hurtownia szkolna</title>
</head>
<body>
    <header>
        <h1>Hurtownia z najlepszymi cenami</h1>
    </header>
    <section id="lewy">
        <h2>Nasze ceny</h2>
        <table>
            <!-- skrypt 1 -->
            <?php
                $polaczenie = mysqli_connect('localhost', 'root', '', 'sklep');
                $zapytanie = "SELECT nazwa, cena FROM towary LIMIT 4;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while($tab = mysqli_fetch_array($odpowiedz)){
                    echo "<tr><td>$tab[0]</td><td>$tab[1]</td></tr>";
                }
                mysqli_close($polaczenie);
            ?>
        </table>
    </section>
    <section id="srodkowy">
        <h2>Koszt zakupów</h2>
        <form action="index.php" method="post">
            wybierz artykuł: 
            <select name="artykul">
                <option>Zeszyt 60 kartek</option>
                <option>Zeszyt 32 kartki</option>
                <option>Cyrkiel</option>
                <option>Linijka 30 cm</option>
            </select><br>
            liczba sztuk: <input type="number" name="liczba"><br>
            <button type="submit">OBLICZ</button>
        </form>
        <!-- skrypt 2 -->
        <?php
            if(!empty($_POST['artykul']) && !empty($_POST['liczba'])){
                $artykul = $_POST['artykul'];
                $liczba = $_POST['liczba'];
                $polaczenie = mysqli_connect('localhost', 'root', '', 'sklep');
                $zapytanie = "SELECT cena FROM towary WHERE nazwa = '$artykul';";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while($tab = mysqli_fetch_array($odpowiedz)){
                    $wartosc = $tab[0] * $liczba;
                    echo "wartość zakupów: $wartosc";
                }
                mysqli_close($polaczenie);
            }
        ?>
    </section>
    <section id="prawy">
        <h2>Kontakt</h2>
        <img src="zakupy.png" alt="hurtownia">
        <p>e-mail: <a href="mailto:hurt@poczta2.pl">hurt@poczta2.pl</a></p>
    </section>
    <footer>
        <h4>Witrynę wykonał: Szymon Maniak</h4>
    </footer>
</body>
</html>
