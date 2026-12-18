let zdjecia = ["1.jpg", "2.jpg", "3.jpg"];
let miejsca = ["Barcelona", "Rzym", "Londyn"];
let numer = 0;

function ustawSekcje(sekcja1Aktywna) {
    document.getElementById("imie").disabled = !sekcja1Aktywna;
    document.getElementById("nazwisko").disabled = !sekcja1Aktywna;
    document.getElementById("osoby").disabled = sekcja1Aktywna;
    document.getElementById("wylot").disabled = sekcja1Aktywna;
    document.getElementById("sniadania").disabled = sekcja1Aktywna;
    document.getElementById("obiadokolacje").disabled = sekcja1Aktywna;
    document.getElementById("allInclusive").disabled = sekcja1Aktywna;
}

function uczestnik() {
    document.getElementById("przyciskUczestnik").style.backgroundColor = "DodgerBlue";
    document.getElementById("przyciskRezerwacja").style.backgroundColor = "SkyBlue";
    ustawSekcje(true);
}

function rezerwacja() {
    document.getElementById("przyciskUczestnik").style.backgroundColor = "SkyBlue";
    document.getElementById("przyciskRezerwacja").style.backgroundColor = "DodgerBlue";
    ustawSekcje(false);
}

function pokazWycieczke() {
    document.getElementById("zdjecie").src = zdjecia[numer];
    document.getElementById("miejsce").innerHTML = miejsca[numer];
}

function poprzednie() {
    numer--;
    if (numer < 0) {
        numer = 2;
    }
    pokazWycieczke();
}

function nastepne() {
    numer++;
    if (numer > 2) {
        numer = 0;
    }
    pokazWycieczke();
}
