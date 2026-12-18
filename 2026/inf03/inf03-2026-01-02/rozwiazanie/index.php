<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="styl.css">
    <title>Zdrowy bazarek</title>
</head>
<body>
    <?php
        $polaczenie = mysqli_connect('localhost', 'root', '', 'bazar');
    ?>
    <header>
        <h1>Zdrowy bazarek</h1>
    </header>
    <nav>
        <!-- skrypt 1 -->
        <?php
            $zapytanie = "SELECT nazwa, plik FROM towar LIMIT 10;";
            $odpowiedz = mysqli_query($polaczenie, $zapytanie);
            while($towar = mysqli_fetch_array($odpowiedz)){
                echo "<img src='$towar[plik]' alt='$towar[nazwa]'>";
            }
        ?>
    </nav>
    <main>
        <aside>
            <img src="market.png" alt="bazarek">
        </aside>
        <section>
            <p>Wybierz owoc lub warzywo i podaj jego wagę:</p>
            <form action="index.php" method="post">
                <select name="towar">
                    <!-- skrypt 2 -->
                    <?php
                        $zapytanie = "SELECT id, nazwa FROM towar;";
                        $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                        while($towar = mysqli_fetch_array($odpowiedz)){
                            echo "<option value='$towar[id]'>$towar[nazwa]</option>";
                        }
                    ?>
                </select>
                <input type="number" name="kilogramy">
                <button type="submit">Zamów</button>
            </form>
            <!-- skrypt 3 -->
            <?php
                if(!empty($_POST['towar']) && !empty($_POST['kilogramy'])){
                    $idTowaru = $_POST['towar'];
                    $kilogramy = $_POST['kilogramy'];
                    $zapytanie = "SELECT rodzaj, nazwa, cena FROM towar WHERE id = $idTowaru;";
                    $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                    while($towar = mysqli_fetch_array($odpowiedz)){
                        $wartosc = $towar['cena'] * $kilogramy;
                        echo "<p>$towar[rodzaj] $towar[nazwa] wartość: $wartosc zł</p>";
                    }
                    $zapytanie = "INSERT INTO zamowienie(id_towar, id_sklep, liczba_kg) VALUES ($idTowaru, 2, $kilogramy);";
                    mysqli_query($polaczenie, $zapytanie);
                }
            ?>
        </section>
    </main>
    <footer>
        <p>Stronę opracował: Szymon Maniak</p>
    </footer>
    <?php
        mysqli_close($polaczenie);
    ?>
</body>
</html>
