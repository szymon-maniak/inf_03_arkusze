<?php
$polaczenie = mysqli_connect('localhost', 'root', '', 'ogloszenia');
if (!empty($_POST['kategoria']) && isset($_POST['podkategoria']) && $_POST['podkategoria'] !== '' && !empty($_POST['tytul']) && !empty($_POST['tresc'])) {
    $kategoria = $_POST['kategoria'];
    $podkategoria = $_POST['podkategoria'];
    $tytul = $_POST['tytul'];
    $tresc = $_POST['tresc'];
    $zapytanie = "INSERT INTO ogloszenie VALUES (NULL, 1, '$kategoria', '$podkategoria', '$tytul', '$tresc');";
    mysqli_query($polaczenie, $zapytanie);
}
mysqli_close($polaczenie);
?>
