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
        <h3>Wybierz ucznia z listy:</h3>
        <!-- skrypt 2 -->
        <?php
            $zapytanie = "SELECT id, imie, nazwisko FROM maturzysta WHERE szkola = 'T3' ORDER BY nazwisko ASC;";
            $odpowiedz = mysqli_query($polaczenie, $zapytanie);
            while($uczen = mysqli_fetch_array($odpowiedz)){
                echo "<a href='wynik.php?id=$uczen[id]&imie=$uczen[imie]&nazwisko=$uczen[nazwisko]'>$uczen[id]. $uczen[imie] $uczen[nazwisko]</a><br>";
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
