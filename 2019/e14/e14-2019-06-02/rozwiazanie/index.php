<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Hurtownia papiernicza</title>
    <link rel="stylesheet" href="styl.css">
</head>
<body>
    <header>
        <h1>W naszej hurtowni kupisz najtaniej</h1>
    </header>
    <section id="lewy">
        <h3>Ceny wybranych artykułów w hurtowni:</h3>
        <table>
            <!-- skrypt 1 -->
            <?php
                $polaczenie = mysqli_connect('localhost', 'root', '', 'sklep');
                $zapytanie = "SELECT nazwa, cena FROM towary LIMIT 4;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while ($tab = mysqli_fetch_array($odpowiedz)) {
                    echo "<tr><td>$tab[0]</td><td>$tab[1] zł</td></tr>";
                }
                mysqli_close($polaczenie);
            ?>
        </table>
    </section>
    <section id="srodkowy">
        <h3>Ile będą kosztować Twoje zakupy?</h3>
        <form action="index.php" method="post">
            wybierz artykuł
            <select name="artykul">
                <option value="Zeszyt 60 kartek">Zeszyt 60 kartek</option>
                <option value="Zeszyt 32 kartki">Zeszyt 32 kartki</option>
                <option value="Cyrkiel">Cyrkiel</option>
                <option value="Linijka 30 cm">Linijka 30 cm</option>
                <option value="Ekierka">Ekierka</option>
                <option value="Linijka 50 cm">Linijka 50 cm</option>
            </select><br>
            liczba sztuk: <input type="number" name="liczba" value="1"><br>
            <input type="submit" value="OBLICZ">
        </form>
        <!-- skrypt 2 -->
        <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'sklep');
            if (isset($_POST['artykul']) && isset($_POST['liczba'])) {
                $artykul = $_POST['artykul'];
                $liczba = $_POST['liczba'];
                $zapytanie = "SELECT cena FROM towary WHERE nazwa = '$artykul';";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while ($tab = mysqli_fetch_array($odpowiedz)) {
                    $kwota = round($tab[0] * $liczba, 1);
                    echo "<p>$kwota</p>";
                }
            }
            mysqli_close($polaczenie);
        ?>
    </section>
    <section id="prawy">
        <img src="zakupy2.png" alt="hurtownia">
        <h3>Kontakt</h3>
        <p>telefon:<br>111222333<br>e-mail:<br><a href="mailto:hurt@wp.pl">hurt@wp.pl</a></p>
    </section>
    <footer>
        <h4>Witrynę wykonał Szymon Maniak</h4>
    </footer>
</body>
</html>
