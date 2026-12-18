// skrypt 1
function ustawWzrost() {
    let wartosc = document.getElementById("suwak").value;
    document.getElementById("wzrost").value = wartosc;
}

// skrypt 2
function obliczRame() {
    let wzrost = Number(document.getElementById("wzrost").value);
    let wspolczynnik = 0;

    if (document.getElementById("gorski").checked) {
        wspolczynnik = 0.26;
    } else if (document.getElementById("szosa").checked) {
        wspolczynnik = 0.3;
    } else if (document.getElementById("trekking").checked) {
        wspolczynnik = 0.28;
    }

    let rozmiar = Math.round(wzrost * wspolczynnik / 2.54);
    document.getElementById("wynik").innerText = "Zalecany rozmiar ramy to: " + rozmiar + " cali";
}

// skrypt 3
function pokazDate() {
    let data = new Date();
    let dzien = data.getDate();
    let miesiac = data.getMonth() + 1;
    let rok = data.getFullYear();

    if (dzien < 10) {
        dzien = "0" + dzien;
    }
    if (miesiac < 10) {
        miesiac = "0" + miesiac;
    }

    document.getElementById("data").innerText = dzien + "." + miesiac + "." + rok;
}
