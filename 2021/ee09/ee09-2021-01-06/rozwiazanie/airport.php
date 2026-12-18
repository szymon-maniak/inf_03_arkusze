<?php
if (!isset($_COOKIE['ciasteczko'])) {
    setcookie('ciasteczko', '1', time() + 3600);
}
?>
<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Odloty samolotów</title>
    <link rel="stylesheet" href="styl6.css">
</head>
<body>
    <section id="baner1">
        <h2>Odloty z lotniska</h2>
    </section>
    <section id="baner2">
        <img src="zad6.png" alt="logotyp">
    </section>
    <main>
        <h4>tabela odlotów</h4>
        <table>
            <tr>
                <th>lp.</th>
                <th>numer rejsu</th>
                <th>czas</th>
                <th>kierunek</th>
                <th>status</th>
            </tr>
            <!-- skrypt 1 -->
            <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'egzamin');
            $zapytanie = "SELECT id, nr_rejsu, czas, kierunek, status_lotu FROM odloty ORDER BY czas DESC;";
            $odpowiedz = mysqli_query($polaczenie, $zapytanie);
            while ($tab = mysqli_fetch_array($odpowiedz)) {
                echo "<tr>";
                echo "<td>$tab[0]</td>";
                echo "<td>$tab[1]</td>";
                echo "<td>$tab[2]</td>";
                echo "<td>$tab[3]</td>";
                echo "<td>$tab[4]</td>";
                echo "</tr>";
            }
            mysqli_close($polaczenie);
            ?>
        </table>
    </main>
    <section id="stopka1">
        <a href="kw1.jpg" target="_blank">Pobierz obraz</a>
    </section>
    <section id="stopka2">
        <!-- skrypt 2 -->
        <?php
        if (!isset($_COOKIE['ciasteczko'])) {
            echo "<p><em>Dzień dobry! Sprawdź regulamin naszej strony</em></p>";
        } else {
            echo "<p><strong>Miło nam, że nas znowu odwiedziłeś</strong></p>";
        }
        ?>
    </section>
    <section id="stopka3">
        Autor: Szymon Maniak
    </section>
</body>
</html>
