<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Twój wskaźnik BMI</title>
    <link rel="stylesheet" href="styl4.css">
</head>
<body>
    <section id="baner">
        <h2>Oblicz wskaźnik BMI</h2>
    </section>
    <section id="logo">
        <img src="wzor.png" alt="liczymy BMI">
    </section>
    <section id="lewy">
        <img src="rys1.png" alt="zrzuć kalorie!">
    </section>
    <section id="prawy">
        <h1>Podaj dane</h1>
        <form action="waga.php" method="post">
            <label>Waga: <input type="number" name="waga"></label><br>
            <label>Wzrost [cm]: <input type="number" name="wzrost"></label><br>
            <input type="submit" value="Licz BMI i zapisz wynik">
        </form>
        <!-- skrypt 1 -->
        <?php
        if (!empty($_POST['waga']) && !empty($_POST['wzrost'])) {
            $polaczenie = mysqli_connect('localhost', 'root', '', 'egzamin');
            $waga = $_POST['waga'];
            $wzrost = $_POST['wzrost'];
            $bmi = $waga / ($wzrost * $wzrost) * 10000;
            echo "Twoja waga: $waga; Twój wzrost: $wzrost<br>BMI wynosi: $bmi";
            if ($bmi < 19) {
                $bmi_id = 1;
            } elseif ($bmi < 26) {
                $bmi_id = 2;
            } elseif ($bmi < 31) {
                $bmi_id = 3;
            } else {
                $bmi_id = 4;
            }
            $data = date('Y-m-d');
            $zapytanie = "INSERT INTO wynik (bmi_id, data_pomiaru, wynik) VALUES ($bmi_id, '$data', $bmi);";
            mysqli_query($polaczenie, $zapytanie);
            mysqli_close($polaczenie);
        }
        ?>
    </section>
    <main>
        <table>
            <tr>
                <th>lp.</th>
                <th>Interpretacja</th>
                <th>zaczyna się od...</th>
            </tr>
            <!-- skrypt 2 -->
            <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'egzamin');
            $zapytanie = "SELECT id, informacja, wart_min FROM bmi;";
            $odpowiedz = mysqli_query($polaczenie, $zapytanie);
            while ($tab = mysqli_fetch_array($odpowiedz)) {
                echo "<tr>";
                echo "<td>$tab[0]</td>";
                echo "<td>$tab[1]</td>";
                echo "<td>$tab[2]</td>";
                echo "</tr>";
            }
            mysqli_close($polaczenie);
            ?>
        </table>
    </main>
    <footer>
        Autor: Szymon Maniak
        <a href="kw2.jpg">Wynik działania kwerendy 2</a>
    </footer>
</body>
</html>
