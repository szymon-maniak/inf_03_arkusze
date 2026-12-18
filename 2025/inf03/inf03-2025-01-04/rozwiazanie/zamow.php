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
        <h2>Zamówienie</h2>
        <!-- skrypt 3 -->
        <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'obuwie');
            if (!empty($_POST['model']) && isset($_POST['rozmiar']) && isset($_POST['liczbaPar'])) {
                $wybranyModel = $_POST['model'];
                $rozmiar = $_POST['rozmiar'];
                $liczbaPar = (int)$_POST['liczbaPar'];
                $zapytanie = "SELECT buty.nazwa, buty.cena, produkt.kolor, produkt.kod_produktu, produkt.material, produkt.nazwa_pliku FROM buty JOIN produkt ON buty.model = produkt.model WHERE buty.model = '$wybranyModel';";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while ($wiersz = mysqli_fetch_array($odpowiedz)) {
                    $wartoscCalkowita = $wiersz['cena'] * $liczbaPar;
                    echo "<img src='{$wiersz['nazwa_pliku']}' alt='but męski'>";
                    echo "<h2>{$wiersz['nazwa']}</h2>";
                    echo "<p>cena za $liczbaPar par: $wartoscCalkowita zł</p>";
                    echo "<p>Szczegóły produktu: {$wiersz['kolor']}, {$wiersz['material']}</p>";
                    echo "<p>Rozmiar: $rozmiar</p>";
                }
            }
            mysqli_close($polaczenie);
        ?>
        <a href="index.php">Strona główna</a>
    </main>
    <footer>
        <p>Autor strony: Szymon Maniak</p>
    </footer>
</body>
</html>
