<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Mieszalnia farb</title>
    <link rel="icon" type="image/png" href="fav.png">
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header>
        <img src="baner.png" alt="Mieszalnia farb">
    </header>
    <section id="formularz">
        <form method="post" action="index.php">
            <label for="data_od">Data odbioru od: </label>
            <input type="date" id="data_od" name="data_od">
            <label for="data_do">do: </label>
            <input type="date" id="data_do" name="data_do">
            <input type="submit" value="Wyszukaj">
        </form>
    </section>
    <main>
        <table>
            <tr>
                <th>Nr zamówienia</th>
                <th>Nazwisko</th>
                <th>Imię</th>
                <th>Kolor</th>
                <th>Pojemność [ml]</th>
                <th>Data odbioru</th>
            </tr>
            <!-- skrypt 1 -->
            <?php
                $polaczenie = mysqli_connect('localhost', 'root', '', 'mieszalnia');
                if (!empty($_POST['data_od']) && !empty($_POST['data_do'])) {
                    $dataOd = $_POST['data_od'];
                    $dataDo = $_POST['data_do'];
                    $zapytanie = "SELECT Nazwisko, Imie, zamowienia.id, kod_koloru, pojemnosc, data_odbioru FROM klienci JOIN zamowienia ON klienci.Id = zamowienia.id_klienta WHERE data_odbioru >= '$dataOd' AND data_odbioru <= '$dataDo' ORDER BY data_odbioru ASC;";
                } else {
                    $zapytanie = "SELECT Nazwisko, Imie, zamowienia.id, kod_koloru, pojemnosc, data_odbioru FROM klienci JOIN zamowienia ON klienci.Id = zamowienia.id_klienta ORDER BY data_odbioru ASC;";
                }
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while ($wiersz = mysqli_fetch_array($odpowiedz)) {
                    echo "<tr>";
                    echo "<td>{$wiersz['id']}</td>";
                    echo "<td>{$wiersz['Nazwisko']}</td>";
                    echo "<td>{$wiersz['Imie']}</td>";
                    echo "<td style='background-color: #{$wiersz['kod_koloru']};'>{$wiersz['kod_koloru']}</td>";
                    echo "<td>{$wiersz['pojemnosc']}</td>";
                    echo "<td>{$wiersz['data_odbioru']}</td>";
                    echo "</tr>";
                }
                mysqli_close($polaczenie);
            ?>
        </table>
    </main>
    <footer>
        <h3>Egzamin INF.03</h3>
        <p>Autor: Szymon Maniak</p>
    </footer>
</body>
</html>
