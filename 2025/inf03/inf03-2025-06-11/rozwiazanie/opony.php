<?php header('Refresh: 10'); ?>
<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>OPONY</title>
    <link rel="stylesheet" href="styl.css">
</head>
<body>
    <main>
        <aside>
            <!-- skrypt 1 -->
            <?php
                $polaczenie = mysqli_connect('localhost', 'root', '', 'opony');
                $zapytanieOferty = "SELECT nr_kat, producent, model, sezon, cena FROM opony ORDER BY cena ASC LIMIT 10;";
                $wynikOferty = mysqli_query($polaczenie, $zapytanieOferty);
                while ($wierszOpona = mysqli_fetch_array($wynikOferty)) {
                    $obrazSezonu = 'lato.png';
                    if ($wierszOpona['sezon'] === 'zimowa') {
                        $obrazSezonu = 'zima.png';
                    } else if ($wierszOpona['sezon'] === 'uniwersalna') {
                        $obrazSezonu = 'uniwer.png';
                    }
                    echo "<div class='opona'>";
                    echo "<img src='$obrazSezonu' alt='opona'>";
                    echo "<h4>Opona: {$wierszOpona['producent']} {$wierszOpona['model']}</h4>";
                    echo "<h3>Cena: {$wierszOpona['cena']}</h3>";
                    echo "</div>";
                }
            ?>
            <p><a href="https://opona.pl/">więcej ofert</a></p>
        </aside>
        <section id="sekcja1">
            <img src="opona.png" alt="Opona">
            <h2>Opona dnia</h2>
            <!-- skrypt 2 -->
            <?php
                $zapytanieDnia = "SELECT producent, model, sezon, cena FROM opony WHERE nr_kat = 9;";
                $wynikDnia = mysqli_query($polaczenie, $zapytanieDnia);
                while ($wierszDnia = mysqli_fetch_array($wynikDnia)) {
                    echo "<h2>{$wierszDnia['producent']} model {$wierszDnia['model']}</h2>";
                    echo "<h2>Sezon: {$wierszDnia['sezon']}</h2>";
                    echo "<h2>Tylko {$wierszDnia['cena']} zł!</h2>";
                }
            ?>
        </section>
        <section id="sekcja2">
            <h2>Najnowsze zamówienie</h2>
            <!-- skrypt 3 -->
            <?php
                $zapytanieZamowienie = "SELECT id_zam, ilosc, model, cena FROM zamowienie JOIN opony USING (nr_kat) ORDER BY RAND() LIMIT 1;";
                $wynikZamowienie = mysqli_query($polaczenie, $zapytanieZamowienie);
                while ($wierszZamowienie = mysqli_fetch_array($wynikZamowienie)) {
                    $wartosc = $wierszZamowienie['ilosc'] * $wierszZamowienie['cena'];
                    echo "<h2>{$wierszZamowienie['id_zam']} {$wierszZamowienie['ilosc']} sztuki modelu {$wierszZamowienie['model']}</h2>";
                    echo "<h2>Wartość zamówienia $wartosc zł</h2>";
                }
                mysqli_close($polaczenie);
            ?>
        </section>
    </main>
    <footer>
        <p>Stronę wykonał: Szymon Maniak</p>
    </footer>
</body>
</html>
