<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Obuwie</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header>
        <h1>Obuwie męskie</h1>
    </header>
    <main>
        <form action="zamow.php" method="post">
            <label for="model">Model: </label>
            <select name="model" id="model" class="kontrolki">
                <!-- skrypt 1 -->
                <?php
                    $polaczenie = mysqli_connect('localhost', 'root', '', 'obuwie');
                    $zapytanie = "SELECT model FROM produkt;";
                    $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                    while ($wiersz = mysqli_fetch_array($odpowiedz)) {
                        echo "<option value='$wiersz[0]'>$wiersz[0]</option>";
                    }
                    mysqli_close($polaczenie);
                ?>
            </select>
            <label for="rozmiar">Rozmiar: </label>
            <select name="rozmiar" id="rozmiar" class="kontrolki">
                <option value="40">40</option>
                <option value="41">41</option>
                <option value="42">42</option>
                <option value="43">43</option>
            </select>
            <label for="liczbaPar">Liczba par: </label>
            <input type="number" name="liczbaPar" id="liczbaPar" class="kontrolki">
            <button type="submit" class="kontrolki">Zamów</button>
        </form>
        <!-- skrypt 2 -->
        <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'obuwie');
            $zapytanie = "SELECT buty.model, buty.nazwa, buty.cena, produkt.nazwa_pliku FROM buty JOIN produkt ON buty.model = produkt.model;";
            $odpowiedz = mysqli_query($polaczenie, $zapytanie);
            while ($wiersz = mysqli_fetch_array($odpowiedz)) {
                echo "<div class='buty'>";
                echo "<img src='$wiersz[3]' alt='but męski'>";
                echo "<h2>$wiersz[1]</h2>";
                echo "<h5>Model: $wiersz[0]</h5>";
                echo "<h4>Cena: $wiersz[2]</h4>";
                echo "</div>";
            }
            mysqli_close($polaczenie);
        ?>
    </main>
    <footer>
        <p>Autor strony: Szymon Maniak</p>
    </footer>
</body>
</html>
