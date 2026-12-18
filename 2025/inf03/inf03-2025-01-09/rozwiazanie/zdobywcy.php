<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>ZDOBYWCY GÓR</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <header>
        <h1>Klub zdobywców gór polskich</h1>
    </header>
    <nav>
        <a href="kw1.png">kwerenda1</a>
        <a href="kw2.png">kwerenda2</a>
        <a href="kw3.png">kwerenda3</a>
        <a href="kw4.png">kwerenda4</a>
    </nav>
    <aside>
        <img src="logo.png" alt="logo zdobywcy">
        <h3>razem z nami:</h3>
        <ul>
            <li>wyjazdy</li>
            <li>szkolenia</li>
            <li>rekreacja</li>
            <li>wypoczynek</li>
            <li>wyzwania</li>
        </ul>
    </aside>
    <section>
        <h2>Dołącz do naszego zespołu!</h2>
        <p>Wpisz swoje dane do formularza:</p>
        <form action="zdobywcy.php" method="post">
            <label for="nazwisko">Nazwisko: </label>
            <input type="text" id="nazwisko" name="nazwisko">
            <label for="imie">Imię: </label>
            <input type="text" id="imie" name="imie">
            <label for="funkcja">Funkcja: </label>
            <select id="funkcja" name="funkcja">
                <option value="uczestnik">uczestnik</option>
                <option value="przewodnik">przewodnik</option>
                <option value="zaopatrzeniowiec">zaopatrzeniowiec</option>
                <option value="organizator">organizator</option>
                <option value="ratownik">ratownik</option>
            </select>
            <label for="email">Email: </label>
            <input type="email" id="email" name="email">
            <input type="submit" value="Dodaj">
        </form>
        <!-- skrypt 2 -->
        <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'zdobywcy');
            if (!empty($_POST['nazwisko']) && !empty($_POST['imie']) && !empty($_POST['funkcja']) && !empty($_POST['email'])) {
                $nazwisko = $_POST['nazwisko'];
                $imie = $_POST['imie'];
                $funkcja = $_POST['funkcja'];
                $email = $_POST['email'];
                $zapytanieDodaj = "INSERT INTO osoby VALUES (NULL, '$nazwisko', '$imie', '$funkcja', '$email');";
                mysqli_query($polaczenie, $zapytanieDodaj);
            }
        ?>
        <table>
            <tr>
                <th>Nazwisko</th>
                <th>Imię</th>
                <th>Funkcja</th>
                <th>Email</th>
            </tr>
            <!-- skrypt 1 -->
            <?php
                $zapytanieLista = "SELECT nazwisko, imie, funkcja, email FROM osoby;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanieLista);
                while ($wiersz = mysqli_fetch_row($odpowiedz)) {
                    echo "<tr>";
                    echo "<td>$wiersz[0]</td>";
                    echo "<td>$wiersz[1]</td>";
                    echo "<td>$wiersz[2]</td>";
                    echo "<td>$wiersz[3]</td>";
                    echo "</tr>";
                }
                mysqli_close($polaczenie);
            ?>
        </table>
    </section>
    <footer>
        <p>Stronę wykonał: Szymon Maniak</p>
    </footer>
</body>
</html>
