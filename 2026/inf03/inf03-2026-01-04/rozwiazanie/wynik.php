<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="styl.css">
    <title>Matura</title>
</head>
<body>
    <?php
        $polaczenie = mysqli_connect('localhost', 'root', '', 'matura');
    ?>
    <header>
        <h1>System informacji dla maturzystów</h1>
    </header>
    <aside>
        <img src="ma.jpg" alt="Matura"><br>
        <img src="tu.jpg" alt="Matura"><br>
        <img src="ra.jpg" alt="Matura">
    </aside>
    <section id="sekcja1">
        <!-- skrypt 3 -->
        <?php
            if(isset($_GET['id']) && isset($_GET['imie']) && isset($_GET['nazwisko'])){
                $id = $_GET['id'];
                $imie = $_GET['imie'];
                $nazwisko = $_GET['nazwisko'];
                echo "<h2>$imie $nazwisko</h2>";
                $zapytanie = "SELECT rok, sesja, przedmiot, punkty FROM arkusz JOIN wynik ON arkusz.symbol = wynik.symbol WHERE maturzysta_id = $id;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while($egzamin = mysqli_fetch_array($odpowiedz)){
                    echo "<h3>$egzamin[rok] $egzamin[sesja]</h3>";
                    echo "<p>$egzamin[przedmiot]: $egzamin[punkty]</p>";
                }
            }
        ?>
    </section>
    <section id="sekcja2">
        <!-- skrypt 1 -->
        <div class="blok">
            <h4>Przedmioty</h4>
            <?php
                $zapytanie = "SELECT DISTINCT przedmiot FROM arkusz;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while($wiersz = mysqli_fetch_array($odpowiedz)){
                    echo "$wiersz[przedmiot] ";
                }
            ?>
        </div>
        <div class="blok">
            <h4>Lata</h4>
            <?php
                $zapytanie = "SELECT MIN(rok), MAX(rok) FROM arkusz;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                $wiersz = mysqli_fetch_array($odpowiedz);
                echo "$wiersz[0] - $wiersz[1]";
            ?>
        </div>
        <div class="blok">
            <h4>Najlepszy wynik</h4>
            <?php
                $zapytanie = "SELECT maturzysta_id, AVG(punkty) AS Wynik FROM wynik GROUP BY maturzysta_id ORDER BY Wynik DESC LIMIT 1;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                $wiersz = mysqli_fetch_array($odpowiedz);
                echo "$wiersz[Wynik]%";
            ?>
        </div>
        <div class="blok">
            <h4>Najgorszy wynik</h4>
            <?php
                $zapytanie = "SELECT maturzysta_id, AVG(punkty) AS Wynik FROM wynik GROUP BY maturzysta_id ORDER BY Wynik ASC LIMIT 1;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                $wiersz = mysqli_fetch_array($odpowiedz);
                echo "$wiersz[Wynik]%";
            ?>
        </div>
    </section>
    <footer>
        <p>Stronę wykonał: Szymon Maniak</p>
    </footer>
    <?php
        mysqli_close($polaczenie);
    ?>
</body>
</html>
