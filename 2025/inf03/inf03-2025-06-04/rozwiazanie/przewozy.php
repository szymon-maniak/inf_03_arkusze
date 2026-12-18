<?php
    $polaczenie = mysqli_connect('localhost', 'root', '', 'przewozy');
    if (!empty($_GET['usun'])) {
        $idUsuwanego = (int)$_GET['usun'];
        $zapytanieUsun = "DELETE FROM zadania WHERE id_zadania = $idUsuwanego;";
        mysqli_query($polaczenie, $zapytanieUsun);
    }
    // skrypt 2
    if (!empty($_POST['zadanie']) && !empty($_POST['data'])) {
        $zadanie = $_POST['zadanie'];
        $data = $_POST['data'];
        $zapytanieDodaj = "INSERT INTO zadania VALUES (NULL, '$zadanie', '$data', 1);";
        mysqli_query($polaczenie, $zapytanieDodaj);
    }
?>
<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Firma Przewozowa</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <header>
        <h1>Firma przewozowa Półdarmo</h1>
    </header>
    <nav>
        <a href="kw1.png">kwerenda1</a>
        <a href="kw2.png">kwerenda2</a>
        <a href="kw3.png">kwerenda3</a>
        <a href="kw4.png">kwerenda4</a>
    </nav>
    <main>
        <section id="lewy">
            <h2>Zadania do wykonania</h2>
            <table>
                <tr>
                    <th>Zadanie do wykonania</th>
                    <th>Data realizacji</th>
                    <th>Akcja</th>
                </tr>
                <!-- skrypt 1 -->
                <?php
                    $zapytanieLista = "SELECT id_zadania, zadanie, data FROM zadania;";
                    $odpowiedz = mysqli_query($polaczenie, $zapytanieLista);
                    while ($wiersz = mysqli_fetch_row($odpowiedz)) {
                        echo "<tr>";
                        echo "<td>$wiersz[1]</td>";
                        echo "<td>$wiersz[2]</td>";
                        echo "<td><a href='przewozy.php?usun=$wiersz[0]'>Usuń</a></td>";
                        echo "</tr>";
                    }
                    mysqli_close($polaczenie);
                ?>
            </table>
            <form method="post" action="przewozy.php">
                <label for="zadanie">Zadanie do wykonania: </label>
                <input type="text" id="zadanie" name="zadanie"><br>
                <label for="data">Data realizacji: </label>
                <input type="date" id="data" name="data">
                <button type="submit">Dodaj</button>
            </form>
        </section>
        <section id="prawy">
            <img src="auto.png" alt="auto firmowe">
            <h3>Nasza specjalność</h3>
            <ul>
                <li>Przeprowadzki</li>
                <li>Przewóz mebli</li>
                <li>Przesyłki gabarytowe</li>
                <li>Wynajem pojazdów</li>
                <li>Zakupy towarów</li>
            </ul>
        </section>
    </main>
    <footer>
        <p>Stronę wykonał: Szymon Maniak</p>
    </footer>
</body>
</html>
