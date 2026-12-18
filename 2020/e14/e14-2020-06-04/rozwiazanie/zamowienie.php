<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>Sklep</title>
    <link rel="stylesheet" href="styl.css">
</head>
<body>
    <header>
        <h1>Ozdoby – sklep</h1>
    </header>
    <section id="lewy">
        <h2>OZDOBY</h2>
        <a href="galeria.html">Galeria</a><br>
        <a href="zamowienie.php">Zamówienie</a>
    </section>
    <section id="srodkowy">
        <p>Dodaj użytkownika</p>
        <form action="zamowienie.php" method="post">
            Imię: <input type="text" name="imie"><br>
            Nazwisko: <input type="text" name="nazwisko"><br>
            e-mail: <input type="email" name="email"><br>
            <input type="submit" value="WYŚLIJ">
        </form>
        <!-- skrypt 2 -->
        <?php
            $polaczenie = mysqli_connect('localhost', 'root', '', 'sklep');
            if (!empty($_POST['imie']) && !empty($_POST['nazwisko']) && !empty($_POST['email'])) {
                $imie = $_POST['imie'];
                $nazwisko = $_POST['nazwisko'];
                $email = $_POST['email'];
                $zapytanie = "INSERT INTO zamowienia (imie, nazwisko, adres_email) VALUES ('$imie', '$nazwisko', '$email');";
                mysqli_query($polaczenie, $zapytanie);
            }
            mysqli_close($polaczenie);
        ?>
    </section>
    <section id="prawy">
        <img src="animacja.gif" alt="animacja">
    </section>
    <footer>
        <h3>Autor strony: Szymon Maniak</h3>
    </footer>
</body>
</html>
