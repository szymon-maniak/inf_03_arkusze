function obliczKoszt() {
    let szerokosc = document.getElementById("szerokosc").value;
    let dlugosc = document.getElementById("dlugosc").value;
    let panelLaminowany = document.getElementById("laminowane");
    let panelWinylowy = document.getElementById("winylowe");
    let deskaPodlogowa = document.getElementById("deska");
    let wynik = document.getElementById("wynik");
    let stawka = 0;

    if (panelLaminowany.checked) {
        stawka = 12;
    } else if (panelWinylowy.checked) {
        stawka = 14;
    } else if (deskaPodlogowa.checked) {
        stawka = 18;
    }

    if (szerokosc === "" || dlugosc === "" || stawka === 0) {
        wynik.innerHTML = "Wprowadź poprawne dane.";
    } else {
        let pole = Number(szerokosc) * Number(dlugosc);
        let koszt = pole * stawka;
        wynik.innerHTML = "Pole powierzchni pomieszczenia: " + pole + ", koszt montażu " + koszt;
    }
}
