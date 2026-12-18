<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="styl.css">
    <title>Konfigurator samochodów</title>
</head>
<body>
    <header>
        <h1>Serwis konfiguracji samochodów</h1>
    </header>
    <nav>
        <h2>Samochody</h2>
        <h2>Konfigurator</h2>
        <h2>Kontakt</h2>
    </nav>
    <main>
        <section id="lewa">
            <table>
                <!-- skrypt 1 -->
                <?php
                    $polaczenie = mysqli_connect('localhost', 'root', '', 'samochody');
                    $zapytanie = "SELECT marka, model, cena, nazwa, doplata FROM pojazdy JOIN kolory ON pojazdy.kolor = kolory.id WHERE model = 'alfa';";
                    $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                    while($wiersz = mysqli_fetch_array($odpowiedz)){
                        $cenaCalkowita = $wiersz['cena'] + $wiersz['doplata'];
                        echo "<tr><td>$wiersz[marka]</td><td>$wiersz[model]</td><td>$wiersz[nazwa]</td><td>$cenaCalkowita</td></tr>";
                    }
                    mysqli_close($polaczenie);
                ?>
            </table>
        </section>
        <section id="srodkowa">
            <table>
                <tr>
                    <th colspan="2">Konfiguracja</th>
                    <th>Cena</th>
                </tr>
                <tr>
                    <td colspan="3"><img src="a1.jpg" alt="Konfiguracja 1"></td>
                </tr>
                <!-- skrypt 2 -->
                <?php
                    $polaczenie = mysqli_connect('localhost', 'root', '', 'samochody');
                    $zapytanie = "SELECT marka, model, cena FROM pojazdy ORDER BY RAND() LIMIT 2;";
                    $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                    $pojazd = mysqli_fetch_array($odpowiedz);
                    echo "<tr><td>Marka</td><td>$pojazd[marka]</td><td rowspan='2'>$pojazd[cena]</td></tr>";
                    echo "<tr><td>Model</td><td>$pojazd[model]</td></tr>";
                ?>
                <tr>
                    <td colspan="3"><img src="a2.jpg" alt="Konfiguracja 2"></td>
                </tr>
                <?php
                    $pojazd = mysqli_fetch_array($odpowiedz);
                    echo "<tr><td>Marka</td><td>$pojazd[marka]</td><td rowspan='2'>$pojazd[cena]</td></tr>";
                    echo "<tr><td>Model</td><td>$pojazd[model]</td></tr>";
                    mysqli_close($polaczenie);
                ?>
            </table>
        </section>
        <section id="prawa">
            <h3>111 222 444</h3>
            <img src="a3.png" alt="Samochód">
        </section>
    </main>
    <footer>
        <p>Stronę wykonał: Szymon Maniak</p>
    </footer>
</body>
</html>
