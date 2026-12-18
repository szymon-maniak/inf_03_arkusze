<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="styl.css">
    <title>ZGŁOSZENIA</title>
</head>
<body>
    <?php
        $polaczenie = mysqli_connect('localhost', 'root', '', 'zgloszenia');
    ?>
    <header>
        <h1>Zgłoszenia wydarzeń</h1>
    </header>
    <main>
        <section id="lewa">
            <h2>Personel</h2>
            <form action="index.php" method="post">
                <input type="radio" name="opcja" value="policjant" id="policjant" checked>
                <label for="policjant">Policjant</label>
                <input type="radio" name="opcja" value="ratownik" id="ratownik">
                <label for="ratownik">Ratownik</label>
                <button type="submit">Pokaż</button>
            </form>
            <!-- skrypt 1 -->
            <?php
                $opcja = "policjant";
                if(!empty($_POST['opcja'])){
                    $opcja = $_POST['opcja'];
                }
                echo "<h3>Wybrano opcję: $opcja</h3>";
            ?>
            <table>
                <tr>
                    <th>Id</th>
                    <th>Imię</th>
                    <th>Nazwisko</th>
                </tr>
                <?php
                    $zapytanie = "SELECT id, imie, nazwisko FROM personel WHERE status = '$opcja';";
                    $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                    while($osoba = mysqli_fetch_array($odpowiedz)){
                        echo "<tr><td>$osoba[id]</td><td>$osoba[imie]</td><td>$osoba[nazwisko]</td></tr>";
                    }
                ?>
            </table>
        </section>
        <section id="prawa">
            <h2>Nowe zgłoszenie</h2>
            <ol>
                <!-- skrypt 2 -->
                <?php
                    $zapytanie = "SELECT id, nazwisko FROM personel WHERE id NOT IN (SELECT id_personel FROM rejestr);";
                    $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                    while($osoba = mysqli_fetch_array($odpowiedz)){
                        echo "<li>$osoba[id] $osoba[nazwisko]</li>";
                    }
                ?>
            </ol>
            <form action="index.php" method="post">
                <label for="idOsoby">Wybierz id osoby z listy: </label>
                <input type="number" name="idOsoby" id="idOsoby">
                <button type="submit">Dodaj zgłoszenie</button>
            </form>
            <!-- skrypt 3 -->
            <?php
                if(!empty($_POST['idOsoby'])){
                    $idOsoby = $_POST['idOsoby'];
                    $zapytanie = "INSERT INTO rejestr(data, id_personel, id_pojazd) VALUES (CURDATE(), $idOsoby, 14);";
                    mysqli_query($polaczenie, $zapytanie);
                }
            ?>
        </section>
    </main>
    <footer>
        <p>Stronę wykonał: Szymon Maniak</p>
    </footer>
    <?php
        mysqli_close($polaczenie);
    ?>
</body>
</html>
