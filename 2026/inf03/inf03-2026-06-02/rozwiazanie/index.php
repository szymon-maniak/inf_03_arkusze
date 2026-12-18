<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="styl.css">
    <title>Wodospady</title>
</head>
<body>
    <?php
        $polaczenie = mysqli_connect('localhost', 'root', '', 'wodospady');
    ?>
    <header>
        <h2>Łowcy wodospadów</h2>
    </header>
    <main>
        <aside>
            <!-- skrypt 1 -->
            <?php
                $zapytanie = "SELECT idKontynent, nazwa FROM kontynenty;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while($kontynent = mysqli_fetch_array($odpowiedz)){
                    echo "<a href='index.php?kontynent=$kontynent[idKontynent]'>$kontynent[nazwa]</a>";
                }
            ?>
        </aside>
        <section>
            <table>
                <tr>
                    <th>Identyfikator</th>
                    <th>Państwo</th>
                    <th>Nazwa wodospadu</th>
                    <th>Wysokość</th>
                </tr>
                <!-- skrypt 2 -->
                <?php
                    $idKontynentu = 6;
                    if(isset($_GET['kontynent'])){
                        $idKontynentu = $_GET['kontynent'];
                    }
                    $zapytanie = "SELECT idObiekt, panstwo, nazwa, wartoscCechy FROM obiekty WHERE idRodzaj = 10 AND idKontynent = $idKontynentu;";
                    $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                    while($wodospad = mysqli_fetch_array($odpowiedz)){
                        echo "<tr><td>$wodospad[idObiekt]</td><td>$wodospad[panstwo]</td><td>$wodospad[nazwa]</td><td>$wodospad[wartoscCechy]</td></tr>";
                    }
                ?>
            </table>
            <h4>Wpisz osiągnięcie do bazy</h4>
            <form action="index.php" method="post">
                <label for="idWodospadu">identyfikator wodospadu</label>
                <input type="number" name="idWodospadu" id="idWodospadu">
                <label for="turysta">turysta</label>
                <select name="turysta" id="turysta">
                    <!-- skrypt 3 -->
                    <?php
                        $zapytanie = "SELECT idTurysta, nick FROM turysci;";
                        $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                        while($turysta = mysqli_fetch_array($odpowiedz)){
                            echo "<option value='$turysta[idTurysta]'>$turysta[nick]</option>";
                        }
                    ?>
                </select>
                <button type="submit">Wpisz</button>
            </form>
            <!-- skrypt 4 -->
            <?php
                if(!empty($_POST['idWodospadu']) && !empty($_POST['turysta'])){
                    $idWodospadu = $_POST['idWodospadu'];
                    $idTurysty = $_POST['turysta'];
                    $zapytanie = "INSERT INTO osiagniecia(idObiekt, idTurysta) VALUES ($idWodospadu, $idTurysty);";
                    mysqli_query($polaczenie, $zapytanie);
                }
            ?>
        </section>
    </main>
    <article>
        <h3>Wodospady w Polsce</h3>
        <img src="kamienczyk.jpg" alt="wodospad">
        <img src="siklawica.jpg" alt="wodospad">
        <img src="siklawa.jpg" alt="wodospad">
        <img src="wilczki.jpg" alt="wodospad">
    </article>
    <footer>
        <p>Autor: Szymon Maniak</p>
    </footer>
    <?php
        mysqli_close($polaczenie);
    ?>
</body>
</html>
