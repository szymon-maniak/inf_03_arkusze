<?php
$polaczenie = mysqli_connect('localhost', 'root', '', 'baza');
if (!empty($_POST['imie']) && !empty($_POST['nazwisko']) && !empty($_POST['stanowisko'])) {
    $imie = $_POST['imie'];
    $nazwisko = $_POST['nazwisko'];
    $stanowisko = $_POST['stanowisko'];
    $zapytanie = "INSERT INTO pracownicy (imie, nazwisko, stanowisko) VALUES ('$imie', '$nazwisko', $stanowisko);";
    mysqli_query($polaczenie, $zapytanie);
    echo "Dodano dane rekrutacyjne do bazy";
}
mysqli_close($polaczenie);
?>
