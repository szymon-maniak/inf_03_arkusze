<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Przychodnia Medica</title>
    <link rel="icon" href="obraz2.png" type="image/png">
    <link rel="stylesheet" href="styl.css">
</head>
<body>
    <header>
        <h1>Abonamenty w przychodni Medica</h1>
    </header>
    <article>
        <!-- skrypt 1 -->
        <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'medica');
            $zapytanieAbonamenty = "SELECT nazwa, cena, opis FROM abonamenty;";
            $wynikAbonamenty = mysqli_query($polaczenie, $zapytanieAbonamenty);
            while ($wierszAbonament = mysqli_fetch_array($wynikAbonamenty)) {
                echo "<h3>Pakiet {$wierszAbonament['nazwa']} - cena {$wierszAbonament['cena']} zł</h3>";
                echo "<p>{$wierszAbonament['opis']}</p>";
            }
        ?>
        <a href="opis.html">Dowiedz się więcej</a>
    </article>
    <main>
        <section>
            <h2>Standardowy</h2>
            <ul>
                <!-- skrypt 2 -->
                <?php
                    $zapytanieStandard = "SELECT nazwa, cecha FROM abonamenty JOIN szczegolyabonamentu ON abonamenty.id = Abonamenty_id JOIN cechy ON cechy.id = Cechy_id WHERE abonamenty.id = 1;";
                    $wynikStandard = mysqli_query($polaczenie, $zapytanieStandard);
                    while ($wierszCecha = mysqli_fetch_array($wynikStandard)) {
                        echo "<li>{$wierszCecha['cecha']}</li>";
                    }
                ?>
            </ul>
        </section>
        <section>
            <h2>Premium</h2>
            <ul>
                <!-- skrypt 2 -->
                <?php
                    $zapytaniePremium = "SELECT nazwa, cecha FROM abonamenty JOIN szczegolyabonamentu ON abonamenty.id = Abonamenty_id JOIN cechy ON cechy.id = Cechy_id WHERE abonamenty.id = 2;";
                    $wynikPremium = mysqli_query($polaczenie, $zapytaniePremium);
                    while ($wierszCecha = mysqli_fetch_array($wynikPremium)) {
                        echo "<li>{$wierszCecha['cecha']}</li>";
                    }
                ?>
            </ul>
        </section>
        <section>
            <h2>Dziecko</h2>
            <ul>
                <!-- skrypt 2 -->
                <?php
                    $zapytanieDziecko = "SELECT nazwa, cecha FROM abonamenty JOIN szczegolyabonamentu ON abonamenty.id = Abonamenty_id JOIN cechy ON cechy.id = Cechy_id WHERE abonamenty.id = 3;";
                    $wynikDziecko = mysqli_query($polaczenie, $zapytanieDziecko);
                    while ($wierszCecha = mysqli_fetch_array($wynikDziecko)) {
                        echo "<li>{$wierszCecha['cecha']}</li>";
                    }
                    mysqli_close($polaczenie);
                ?>
            </ul>
        </section>
    </main>
    <footer>
        <p><img src="obraz2.png" alt="przychodnia">Stronę przygotował: Szymon Maniak</p>
    </footer>
</body>
</html>
