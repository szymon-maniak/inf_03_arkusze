<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="styl.css">
    <script src="skrypt.js"></script>
    <title>Stylizacja paznokci</title>
</head>
<body>
    <aside>
        <img src="manicure.jpg" alt="Stylizacja paznokci">
    </aside>
    <main>
        <header>
            <h1>Twoje wymarzone paznokcie</h1>
        </header>
        <nav>
            <button id="przycisk1" onmouseover="pokazSekcje(1)">Kolor</button>
            <button id="przycisk2" onmouseover="pokazSekcje(2)">Kształt</button>
            <button id="przycisk3" onmouseover="pokazSekcje(3)">Wzór</button>
        </nav>
        <section id="sekcja1">
            <h2>Kolor</h2>
            <img src="kolory.png" alt="Kolory paznokci"><br>
            <input type="color" value="#FF0000">
        </section>
        <section id="sekcja2">
            <h2>Kształt</h2>
            <img src="ksztalt.png" alt="Kształty paznokci"><br>
            <select>
                <option>migdał</option>
                <option>zaokrąglony</option>
                <option>kwadratowy</option>
                <option>balerina</option>
                <option>zaokrąglony kwadrat</option>
            </select>
        </section>
        <section id="sekcja3">
            <h2>Wzór</h2>
            <!-- skrypt 1 -->
            <?php
                for($numer = 1; $numer <= 10; $numer++){
                    echo "<img src='$numer.jpg' alt='wzór $numer' title='$numer' class='wzory'>";
                }
            ?>
            <br>
            <input type="number" min="1" max="10">
        </section>
        <footer>
            <p>Autor strony: <em>Szymon Maniak</em></p>
        </footer>
    </main>
</body>
</html>
