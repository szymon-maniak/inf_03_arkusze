<?php
    // skrypt 1
    session_start();
    if(isset($_POST['login']) && isset($_POST['haslo'])){
        if($_POST['login'] == "admin" && $_POST['haslo'] == "TajneHaslo321*"){
            $_SESSION['uzytkownik'] = $_POST['login'];
            header("Location: wyniki.php");
            exit();
        }
    }
?>
<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="styl.css">
    <title>Zaloguj się</title>
</head>
<body>
    <header>
        <h1>Portal laboratorium</h1>
    </header>
    <main id="logowanie">
        <h2>Zaloguj się do systemu</h2>
        <form action="login.php" method="post">
            <label for="login">Login:</label>
            <input type="text" name="login" id="login"><br>
            <label for="haslo">Hasło:</label>
            <input type="password" name="haslo" id="haslo"><br>
            <button type="submit" id="zaloguj">Zaloguj</button>
        </form>
    </main>
    <footer>
        <p>Wykonał: Szymon Maniak</p>
    </footer>
</body>
</html>
