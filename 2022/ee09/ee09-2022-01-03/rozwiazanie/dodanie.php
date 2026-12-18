<?php
$polaczenie = mysqli_connect('localhost', 'root', '', 'ee09');
if (!empty($_POST['karetka']) && !empty($_POST['ratownik1']) && !empty($_POST['ratownik2']) && !empty($_POST['ratownik3'])) {
    $karetka = $_POST['karetka'];
    $ratownik1 = $_POST['ratownik1'];
    $ratownik2 = $_POST['ratownik2'];
    $ratownik3 = $_POST['ratownik3'];
    $zapytanie = "INSERT INTO ratownicy VALUES (NULL, '$karetka', '$ratownik1', '$ratownik2', '$ratownik3');";
    mysqli_query($polaczenie, $zapytanie);
    echo "Do bazy zostało wysłane zapytanie: $zapytanie";
}
mysqli_close($polaczenie);
?>
