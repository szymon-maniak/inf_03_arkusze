<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Biblioteka miejska</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header>
        <h2>Miejska Biblioteka Publiczna w Książkowicach</h2>
    </header>
    <section id="lewy">
        <h3>W naszych zbiorach znajdziesz dzieła następujących autorów:</h3>
        <ul>
            <!-- skrypt 1 -->
            <?php
                $polaczenie = mysqli_connect('localhost', 'root', '', 'biblioteka');
                $zapytanie = "SELECT imie, nazwisko FROM autorzy;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while ($tab = mysqli_fetch_array($odpowiedz)) {
                    echo "<li>$tab[0] $tab[1]</li>";
                }
                mysqli_close($polaczenie);
            ?>
        </ul>
    </section>
    <section id="srodkowy">
        <h3>Dodaj nowego czytelnika</h3>
        <form action="biblioteka.php" method="post">
            imię: <input type="text" name="imie"><br>
            nazwisko: <input type="text" name="nazwisko"><br>
            rok urodzenia: <input type="number" name="rok"><br>
            <input type="submit" value="DODAJ">
        </form>
        <!-- skrypt 2 -->
        <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'biblioteka');
            if (!empty($_POST['imie']) && !empty($_POST['nazwisko']) && !empty($_POST['rok'])) {
                $imie = $_POST['imie'];
                $nazwisko = $_POST['nazwisko'];
                $rok = $_POST['rok'];
                echo "Czytelnik: $imie $nazwisko został dodany do bazy danych";
                $kod = strtoupper(substr($imie, 0, 2) . substr($nazwisko, 0, 2)) . substr($rok, -2);
                $zapytanie = "INSERT INTO czytelnicy (imie, nazwisko, kod) VALUES ('$imie', '$nazwisko', '$kod');";
                mysqli_query($polaczenie, $zapytanie);
            }
            mysqli_close($polaczenie);
        ?>
    </section>
    <section id="prawy">
        <img src="biblioteka.png" alt="książki">
        <h4>ul. Czytelnicza 25<br>12-120 Książkowice<br>tel.: 123123123<br>e-mail: <a href="mailto:biuro@biblioteka.pl">biuro@biblioteka.pl</a></h4>
    </section>
    <footer>
        <p>Projekt strony: Szymon Maniak</p>
    </footer>
</body>
</html>
