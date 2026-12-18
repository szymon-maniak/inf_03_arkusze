<?php
    // skrypt 2
    session_start();
    if(!isset($_SESSION['uzytkownik'])){
        header("Location: login.php");
        exit();
    }
?>
<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="styl.css">
    <title>Przeglądaj wyniki</title>
</head>
<body>
    <header>
        <h1>Portal laboratorium</h1>
        <p>Witaj, <strong><?php echo $_SESSION['uzytkownik']; ?></strong></p>
        <p><a href="wyloguj.php">Wyloguj</a></p>
    </header>
    <main>
        <h2>Wyniki pacjentów</h2>
        <div id="wyniki">
            <table>
                <tr>
                    <th>Imię pacjenta</th>
                    <th>Nazwisko pacjenta</th>
                    <th>PESEL</th>
                    <th>Data zlecenia</th>
                    <th>Data wykonania</th>
                    <th>Wynik</th>
                </tr>
                <!-- skrypt 3 -->
                <?php
                    $polaczenie = mysqli_connect('localhost', 'root', '', 'laboratorium');
                    $zapytanie = "SELECT imie, nazwisko, pesel, Zlecenie.data AS dataZlecenia, Wynik.data AS dataWyniku, plik FROM Pacjent JOIN Zlecenie ON Zlecenie.idPacjenta = Pacjent.id LEFT JOIN Wynik ON Wynik.idZlecenia = Zlecenie.id;";
                    $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                    while($wiersz = mysqli_fetch_array($odpowiedz)){
                        echo "<tr>";
                        echo "<td>$wiersz[imie]</td>";
                        echo "<td>$wiersz[nazwisko]</td>";
                        echo "<td>$wiersz[pesel]</td>";
                        echo "<td>$wiersz[dataZlecenia]</td>";
                        echo "<td>$wiersz[dataWyniku]</td>";
                        if(!empty($wiersz['plik'])){
                            echo "<td><a href='$wiersz[plik]' target='_blank'>wynik</a></td>";
                        }
                        else{
                            echo "<td></td>";
                        }
                        echo "</tr>";
                    }
                    mysqli_close($polaczenie);
                ?>
            </table>
        </div>
    </main>
    <footer>
        <p>Wykonał: Szymon Maniak</p>
    </footer>
</body>
</html>
