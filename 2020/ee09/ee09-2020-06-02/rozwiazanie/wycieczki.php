<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Wycieczki i urlopy</title>
    <link rel="stylesheet" href="styl3.css">
</head>
<body>
    <header>
        <h1>BIURO PODRÓŻY</h1>
    </header>
    <section id="lewy">
        <h2>KONTAKT</h2>
        <a href="mailto:biuro@wycieczki.pl">napisz do nas</a>
        <p>telefon: 555666777</p>
    </section>
    <section id="srodkowy">
        <h2>GALERIA</h2>
        <!-- skrypt 1 -->
        <?php
        $polaczenie = mysqli_connect('localhost', 'root', '', 'egzamin3');
        $zapytanie = "SELECT nazwaPliku, podpis FROM zdjecia ORDER BY podpis ASC;";
        $odpowiedz = mysqli_query($polaczenie, $zapytanie);
        while ($tab = mysqli_fetch_array($odpowiedz)) {
            echo "<img src='$tab[0]' alt='$tab[1]'>";
        }
        mysqli_close($polaczenie);
        ?>
    </section>
    <section id="prawy">
        <h2>PROMOCJE</h2>
        <table>
            <tr>
                <td>Jesień</td>
                <td>Grupa 4+</td>
                <td>Grupa 10+</td>
            </tr>
            <tr>
                <td>5%</td>
                <td>10%</td>
                <td>15%</td>
            </tr>
        </table>
    </section>
    <section id="dane">
        <h2>LISTA WYCIECZEK</h2>
        <!-- skrypt 2 -->
        <?php
        $polaczenie = mysqli_connect('localhost', 'root', '', 'egzamin3');
        $zapytanie = "SELECT id, dataWyjazdu, cel, cena FROM wycieczki WHERE dostepna = 1;";
        $odpowiedz = mysqli_query($polaczenie, $zapytanie);
        while ($tab = mysqli_fetch_array($odpowiedz)) {
            echo "$tab[0]. $tab[1], $tab[2], cena: $tab[3]<br>";
        }
        mysqli_close($polaczenie);
        ?>
    </section>
    <footer>
        <p>Stronę wykonał: Szymon Maniak</p>
    </footer>
</body>
</html>
