<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="styl.css">
    <title>Wykaz chorób</title>
</head>
<body>
    <?php
        $polaczenie = mysqli_connect('localhost', 'root', '', 'choroby');
    ?>
    <header>
        <h1>Informacja o chorobach w Polsce</h1>
    </header>
    <nav>
        <a href="https://szpitale.pl/" target="_blank">Szpitale</a>
        <a href="https://www.przychodnie.pl/" target="_blank">Przychodnie</a>
        <a href="https://www.nfz.gov.pl/" target="_blank">NFZ</a>
    </nav>
    <main>
        <section id="lewa">
            <h2>Choroby zakaźne</h2>
            <ol>
                <!-- skrypt 1 -->
                <?php
                    $zapytanie = "SELECT nazwa FROM choroby WHERE zakazna = 'T' ORDER BY nazwa ASC;";
                    $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                    while($choroba = mysqli_fetch_array($odpowiedz)){
                        echo "<li>$choroba[nazwa]</li>";
                    }
                ?>
            </ol>
        </section>
        <section id="prawa">
            <h2>Objawy chorób</h2>
            <form action="zdrowie.php" method="post">
                <select name="choroba">
                    <!-- skrypt 2 -->
                    <?php
                        $zapytanie = "SELECT id, nazwa FROM choroby;";
                        $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                        while($choroba = mysqli_fetch_array($odpowiedz)){
                            echo "<option value='$choroba[id]'>$choroba[nazwa]</option>";
                        }
                    ?>
                </select>
                <button type="submit">Sprawdź</button>
            </form>
            <div id="objawy">
                <!-- skrypt 3 -->
                <?php
                    if(isset($_POST['choroba'])){
                        $idChoroby = $_POST['choroba'];
                        $zapytanie = "SELECT nazwa FROM objawy JOIN choroby_objawy ON objawy.id = choroby_objawy.id_objawy WHERE id_choroby = $idChoroby;";
                        $odpowiedz = mysqli_query($polaczenie, $zapytanie);
                        while($objaw = mysqli_fetch_array($odpowiedz)){
                            echo "<span> $objaw[nazwa] </span>";
                        }
                    }
                ?>
            </div>
        </section>
    </main>
    <footer>
        <p>Stronę opracował: Szymon Maniak</p>
    </footer>
    <img src="zdrowia.png" alt="Życzymy zdrowia!">
    <?php
        mysqli_close($polaczenie);
    ?>
</body>
</html>
