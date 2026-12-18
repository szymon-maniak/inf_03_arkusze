function przeliczNaBinarny() {
    let liczba = parseInt(document.getElementById("liczbaDziesietna").value);
    let paragrafWynik = document.getElementById("wynik");

    if (isNaN(liczba) || liczba < 0) {
        paragrafWynik.innerHTML = "Brak obliczeń";
        return;
    }

    let binarna = "";
    if (liczba === 0) {
        binarna = "0";
    } else {
        let tymczasowa = liczba;
        while (tymczasowa > 0) {
            binarna = (tymczasowa % 2) + binarna;
            tymczasowa = Math.floor(tymczasowa / 2);
        }
    }

    let sformatowana = "";
    let licznik = 0;
    for (let indeks = binarna.length - 1; indeks >= 0; indeks--) {
        if (licznik > 0 && licznik % 4 === 0) {
            sformatowana = " " + sformatowana;
        }
        sformatowana = binarna[indeks] + sformatowana;
        licznik++;
    }

    paragrafWynik.innerHTML = sformatowana + "<sub>(2)</sub>";
}
