<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Filmoteka</title>
    <link rel="stylesheet" href="styl3.css">
</head>
<body>
    <section class="gorny">
        <img src="klaps.png" alt="Nasze filmy">
    </section>
    <section class="gorny">
        <h1>BAZA FILMÓW</h1>
    </section>
    <section class="gorny">
        <form action="index.php" method="post">
            <select name="gatunek">
                <option value="1">Sci-Fi</option>
                <option value="2">animacja</option>
                <option value="3">dramat</option>
                <option value="4">horror</option>
                <option value="5">komedia</option>
            </select>
            <input type="submit" value="Filmy">
        </form>
    </section>
    <section class="gorny">
        <img src="gwiezdneWojny.jpg" alt="szturmowcy">
    </section>
    <section class="glowny">
        <h2>Wybrano filmy:</h2>
        <!-- skrypt 1 -->
        <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'dane');
            if (isset($_POST['gatunek'])) {
                $gatunek = $_POST['gatunek'];
                $zapytanie = "SELECT tytul, rok, ocena FROM filmy WHERE gatunki_id = $gatunek;";
                $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                while ($tab = mysqli_fetch_array($odpowiedz)) {
                    echo "<p>Tytuł: $tab[0], Rok produkcji: $tab[1], Ocena: $tab[2]</p>";
                }
            }
            mysqli_close($polaczenie);
        ?>
    </section>
    <section class="glowny">
        <h2>Wszystkie filmy</h2>
        <!-- skrypt 2 -->
        <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'dane');
            $zapytanie = "SELECT filmy.id, filmy.tytul, rezyserzy.imie, rezyserzy.nazwisko FROM filmy JOIN rezyserzy ON filmy.rezyserzy_id = rezyserzy.id;";
            $odpowiedz = mysqli_query($polaczenie, $zapytanie);
            while ($tab = mysqli_fetch_array($odpowiedz)) {
                echo "<p>$tab[0]. $tab[1], reżyseria: $tab[2] $tab[3]</p>";
            }
            mysqli_close($polaczenie);
        ?>
    </section>
    <footer>
        <p>Autor: Szymon Maniak</p>
        <a href="kwerendy.txt">Zapytania do bazy</a>
        <a href="http://filmy.pl" target="_blank">Przejdź do filmy.pl</a>
    </footer>
</body>
</html>
