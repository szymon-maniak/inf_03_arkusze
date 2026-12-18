function oblicz() {
    let rodzaj = document.getElementById("rodzaj").value;
    let litry = document.getElementById("litry").value;
    let cena = 0;

    if (rodzaj == 1) {
        cena = 4;
    }
    else if (rodzaj == 2) {
        cena = 3.5;
    }

    let koszt = litry * cena;
    document.getElementById("wynik").innerHTML = "koszt paliwa: " + koszt + " zł";
}
