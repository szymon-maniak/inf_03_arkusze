<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="styl.css">
    <title>Pogoda</title>
</head>
<body>
    <?php
        $polaczenie = mysqli_connect('localhost', 'root', '', 'pogoda');
    ?>
    <header id="naglowek1">
        <img src="slonce.png" alt="Słonecznie">
    </header>
    <header id="naglowek2">
        <h1>Pogoda w Europie</h1>
    </header>
    <main>
        <section id="lewa">
            <h2>Temperatury w lipcu</h2>
            <table>
                <tr>
                    <th>Miasto</th>
                    <th>Kraj</th>
                    <th>Temperatura</th>
                    <th>Pogoda</th>
                </tr>
                <!-- skrypt 1 -->
                <?php
                    $zapytanie = "SELECT nazwa, kraj, temperatura FROM miejscowosc JOIN pomiary ON miejscowosc.id = pomiary.id_miejscowosc WHERE id_miesiac = 7;";
                    $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                    while($pomiar = mysqli_fetch_array($odpowiedz)){
                        $temperatura = $pomiar['temperatura'];
                        if($temperatura > 30){
                            $obraz = "slonce.png";
                        }
                        else if($temperatura < 26){
                            $obraz = "deszcz.png";
                        }
                        else{
                            $obraz = "chmury.png";
                        }
                        echo "<tr><td>$pomiar[nazwa]</td><td>$pomiar[kraj]</td><td>$temperatura</td><td><img src='$obraz' alt='pogoda'></td></tr>";
                    }
                ?>
            </table>
        </section>
        <section id="prawa">
            <h2>Średnie temperatury w roku</h2>
            <a href="index.php?miesiac=1">Styczeń</a>
            <a href="index.php?miesiac=2">Luty</a>
            <a href="index.php?miesiac=3">Marzec</a>
            <a href="index.php?miesiac=4">Kwiecień</a>
            <a href="index.php?miesiac=5">Maj</a>
            <a href="index.php?miesiac=6">Czerwiec</a>
            <a href="index.php?miesiac=7">Lipiec</a>
            <a href="index.php?miesiac=8">Sierpień</a>
            <a href="index.php?miesiac=9">Wrzesień</a>
            <a href="index.php?miesiac=10">Październik</a>
            <a href="index.php?miesiac=11">Listopad</a>
            <a href="index.php?miesiac=12">Grudzień</a>
            <p>Średnia temperatura dla wybranego miesiąca wynosi</p>
            <!-- skrypt 2 -->
            <?php
                if(isset($_GET['miesiac'])){
                    $miesiac = $_GET['miesiac'];
                    $zapytanie = "SELECT ROUND(AVG(temperatura), 2) FROM pomiary WHERE id_miesiac = $miesiac;";
                    $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                    $wiersz = mysqli_fetch_array($odpowiedz);
                    echo "<h3>$wiersz[0] stopni</h3>";
                }
            ?>
        </section>
    </main>
    <footer>
        <p>Numer zdającego: Szymon Maniak</p>
    </footer>
    <?php
        mysqli_close($polaczenie);
    ?>
</body>
</html>
