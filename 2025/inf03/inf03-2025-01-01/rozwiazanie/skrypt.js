function oblicz() {
    let kursReact = document.getElementById("react").checked;
    let kursJs = document.getElementById("js").checked;
    let liczbaRat = document.getElementById("raty").value;
    let miasto = document.getElementById("miasto").value;
    let kwota = 0;

    if (kursReact) {
        kwota += 5000;
    }
    if (kursJs) {
        kwota += 3000;
    }

    let rata = kwota / liczbaRat;
    document.getElementById("wynik").innerHTML = "Kurs odbędzie się w " + miasto + ". Koszt całkowity: " + kwota + " zł. Płacisz " + liczbaRat + " rat po " + rata + " zł";
}
