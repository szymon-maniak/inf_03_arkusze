<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Hurtownia komputerowa</title>
    <link rel="stylesheet" href="styl2.css">
</head>
<body>
    <section id="lista">
        <ul>
            <li>Producenci
                <ol>
                    <li>Intel</li>
                    <li>AMD</li>
                    <li>Motorola</li>
                    <li>Corsair</li>
                    <li>ADATA</li>
                    <li>WD</li>
                    <li>Kingstone</li>
                    <li>Patriot</li>
                    <li>Asus</li>
                </ol>
            </li>
        </ul>
    </section>
    <section id="formularz">
        <h1>Dystrybucja sprzętu komputerowego</h1>
        <form action="hurtownia.php" method="post">
            Wybierz producenta<br>
            <input type="number" name="producent">
            <input type="submit" value="WYŚWIETL">
        </form>
    </section>
    <section id="logo">
        <img src="sprzet.png" alt="Sprzedajemy komputery">
    </section>
    <section id="glowny">
        <h2>Podzespoły wybranego producenta</h2>
        <!-- skrypt 1 -->
        <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'sklep');
            if (!empty($_POST['producent'])) {
                $producent = $_POST['producent'];
                $zapytanie = "SELECT nazwa, dostepnosc, cena FROM podzespoly WHERE producenci_id = $producent;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                if (mysqli_num_rows($odpowiedz) > 0) {
                    while ($tab = mysqli_fetch_array($odpowiedz)) {
                        if ($tab[1] == 1) {
                            $dostepnosc = "DOSTĘPNY";
                        } else {
                            $dostepnosc = "NIEDOSTĘPNY";
                        }
                        echo "<p>$tab[0] CENA: $tab[2] $dostepnosc</p>";
                    }
                } else {
                    echo "<p>Wybierz producenta</p>";
                }
            } else {
                echo "<p>Wybierz producenta</p>";
            }
            mysqli_close($polaczenie);
        ?>
    </section>
    <footer>
        <h4>Zapraszamy od poniedziałku do soboty w godzinach 7<sup>30</sup>-16<sup>30</sup></h4>
        Strony partnerów:
        <a href="http://adata.pl/" target="_blank">ADATA</a>
        <a href="http://patriot.pl/" target="_blank">Patriot</a>
        <a href="mailto:biuro@hurt.pl">Napisz</a>
        <p>Stronę wykonał: Szymon Maniak</p>
    </footer>
</body>
</html>
