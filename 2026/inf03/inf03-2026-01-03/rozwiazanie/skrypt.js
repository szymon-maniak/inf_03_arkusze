let wybranaFigura = "1d.bmp";

function wybierzFigure(plik) {
    wybranaFigura = plik;
    document.getElementById("figura").src = plik;
}

function obliczPole() {
    let bok1 = document.getElementById("bok1").value;
    let bok2 = document.getElementById("bok2").value;
    let pole;

    if (wybranaFigura == "2d.bmp") {
        pole = bok1 * bok2;
    }
    else {
        pole = bok1 * bok2 / 2;
    }

    document.getElementById("wynik").innerHTML = pole;
}
