<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Biblioteka miejska</title>
    <link rel="stylesheet" href="styl.css">
</head>
<body>
    <header>
        <!-- skrypt 1 -->
        <?php
            for ($licznik = 0; $licznik < 20; $licznik++) {
                echo "<img src='obraz.png' alt='książki'>";
            }
        ?>
    </header>
    <section>
        <h2>Liryka</h2>
        <form method="post" action="biblioteka.php">
            <select name="liryka">
                <!-- skrypt 2 -->
                <?php
                    $polaczenie = mysqli_connect('localhost', 'root', '', 'biblioteka');
                    $zapytanieLiryka = "SELECT id, tytul FROM ksiazka WHERE gatunek = 'liryka';";
                    $wynikLiryka = mysqli_query($polaczenie, $zapytanieLiryka);
                    while ($wierszLiryka = mysqli_fetch_array($wynikLiryka)) {
                        echo "<option value='{$wierszLiryka['id']}'>{$wierszLiryka['tytul']}</option>";
                    }
                ?>
            </select>
            <button type="submit">Rezerwuj</button>
        </form>
        <!-- skrypt 3 -->
        <?php
            if (isset($_POST['liryka'])) {
                $idKsiazki = (int)$_POST['liryka'];
                $zapytanieTytul = "SELECT tytul FROM ksiazka WHERE id = $idKsiazki;";
                $wynikTytul = mysqli_query($polaczenie, $zapytanieTytul);
                while ($wierszTytul = mysqli_fetch_array($wynikTytul)) {
                    echo "<p>Książka {$wierszTytul['tytul']} została zarezerwowana</p>";
                }
                $zapytanieRezerwacja = "UPDATE ksiazka SET rezerwacja = 1 WHERE id = $idKsiazki;";
                mysqli_query($polaczenie, $zapytanieRezerwacja);
            }
        ?>
    </section>
    <section>
        <h2>Epika</h2>
        <form method="post" action="biblioteka.php">
            <select name="epika">
                <!-- skrypt 2 -->
                <?php
                    $zapytanieEpika = "SELECT id, tytul FROM ksiazka WHERE gatunek = 'epika';";
                    $wynikEpika = mysqli_query($polaczenie, $zapytanieEpika);
                    while ($wierszEpika = mysqli_fetch_array($wynikEpika)) {
                        echo "<option value='{$wierszEpika['id']}'>{$wierszEpika['tytul']}</option>";
                    }
                ?>
            </select>
            <button type="submit">Rezerwuj</button>
        </form>
        <!-- skrypt 3 -->
        <?php
            if (isset($_POST['epika'])) {
                $idKsiazki = (int)$_POST['epika'];
                $zapytanieTytul = "SELECT tytul FROM ksiazka WHERE id = $idKsiazki;";
                $wynikTytul = mysqli_query($polaczenie, $zapytanieTytul);
                while ($wierszTytul = mysqli_fetch_array($wynikTytul)) {
                    echo "<p>Książka {$wierszTytul['tytul']} została zarezerwowana</p>";
                }
                $zapytanieRezerwacja = "UPDATE ksiazka SET rezerwacja = 1 WHERE id = $idKsiazki;";
                mysqli_query($polaczenie, $zapytanieRezerwacja);
            }
        ?>
    </section>
    <section>
        <h2>Dramat</h2>
        <form method="post" action="biblioteka.php">
            <select name="dramat">
                <!-- skrypt 2 -->
                <?php
                    $zapytanieDramat = "SELECT id, tytul FROM ksiazka WHERE gatunek = 'dramat';";
                    $wynikDramat = mysqli_query($polaczenie, $zapytanieDramat);
                    while ($wierszDramat = mysqli_fetch_array($wynikDramat)) {
                        echo "<option value='{$wierszDramat['id']}'>{$wierszDramat['tytul']}</option>";
                    }
                ?>
            </select>
            <button type="submit">Rezerwuj</button>
        </form>
        <!-- skrypt 3 -->
        <?php
            if (isset($_POST['dramat'])) {
                $idKsiazki = (int)$_POST['dramat'];
                $zapytanieTytul = "SELECT tytul FROM ksiazka WHERE id = $idKsiazki;";
                $wynikTytul = mysqli_query($polaczenie, $zapytanieTytul);
                while ($wierszTytul = mysqli_fetch_array($wynikTytul)) {
                    echo "<p>Książka {$wierszTytul['tytul']} została zarezerwowana</p>";
                }
                $zapytanieRezerwacja = "UPDATE ksiazka SET rezerwacja = 1 WHERE id = $idKsiazki;";
                mysqli_query($polaczenie, $zapytanieRezerwacja);
            }
        ?>
    </section>
    <section>
        <h2>Zaległe książki</h2>
        <ul>
            <!-- skrypt 4 -->
            <?php
                $zapytanieZalegle = "SELECT tytul, id_cz, data_odd FROM ksiazka JOIN wypozyczenia ON ksiazka.id = wypozyczenia.id_ks ORDER BY data_odd ASC LIMIT 15;";
                $wynikZalegle = mysqli_query($polaczenie, $zapytanieZalegle);
                while ($wierszZalegle = mysqli_fetch_array($wynikZalegle)) {
                    echo "<li>{$wierszZalegle['tytul']} {$wierszZalegle['id_cz']} {$wierszZalegle['data_odd']}</li>";
                }
                mysqli_close($polaczenie);
            ?>
        </ul>
    </section>
    <footer>
        <p><strong>Autor: Szymon Maniak</strong></p>
    </footer>
</body>
</html>
