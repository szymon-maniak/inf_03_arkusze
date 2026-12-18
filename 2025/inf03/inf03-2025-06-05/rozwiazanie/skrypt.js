function dodajDoKoszyka() {
    let sciezka = document.getElementById("plik").value;
    let liczbaKopii = Number(document.getElementById("kopie").value);
    let papierBlyszczacy = document.getElementById("blyszczacy");
    let papierMatowy = document.getElementById("matowy");
    let koszyk = document.getElementById("koszyk");

    let cena = 0;
    if (papierBlyszczacy.checked) {
        cena = liczbaKopii * 1.5;
    } else if (papierMatowy.checked) {
        cena = liczbaKopii * 2;
    }

    let indeks = sciezka.lastIndexOf("\\");
    let nazwaPliku = sciezka.substr(indeks + 1);

    let obraz = document.createElement("img");
    obraz.src = nazwaPliku;

    let akapitKopii = document.createElement("p");
    akapitKopii.innerHTML = "Liczba kopii: " + liczbaKopii;

    let akapitCeny = document.createElement("p");
    akapitCeny.innerHTML = "Cena: " + cena;

    koszyk.appendChild(obraz);
    koszyk.appendChild(akapitKopii);
    koszyk.appendChild(akapitCeny);
}
