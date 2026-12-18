function dodajWzor() {
    let sciezka = document.getElementById("wzor").value;
    let kolor = document.getElementById("kolor").value;
    let cena = document.getElementById("cena").value;

    let nazwaPliku = sciezka.substring(sciezka.lastIndexOf("\\") + 1);

    alert("Wzór: " + nazwaPliku + ", kolor " + kolor + " w cenie " + cena + " zł");

    let obraz = document.createElement("img");
    obraz.src = nazwaPliku;
    obraz.alt = nazwaPliku;
    obraz.classList.add("miniatury");
    document.getElementById("galeria").appendChild(obraz);
}
