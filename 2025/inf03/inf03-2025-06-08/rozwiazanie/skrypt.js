function pokazSekcje(wybrana) {
    let blokBaza = document.getElementById("blokBaza");
    let blokOpisy = document.getElementById("blokOpisy");
    let blokGaleria = document.getElementById("blokGaleria");

    let sekcjaBaza = document.getElementById("sekcjaBaza");
    let sekcjaOpisy = document.getElementById("sekcjaOpisy");
    let sekcjaGaleria = document.getElementById("sekcjaGaleria");

    blokBaza.style.backgroundColor = "#FFAEA5";
    blokOpisy.style.backgroundColor = "#FFAEA5";
    blokGaleria.style.backgroundColor = "#FFAEA5";

    sekcjaBaza.style.display = "none";
    sekcjaOpisy.style.display = "none";
    sekcjaGaleria.style.display = "none";

    if (wybrana === "baza") {
        blokBaza.style.backgroundColor = "MistyRose";
        sekcjaBaza.style.display = "block";
    } else if (wybrana === "opisy") {
        blokOpisy.style.backgroundColor = "MistyRose";
        sekcjaOpisy.style.display = "block";
    } else if (wybrana === "galeria") {
        blokGaleria.style.backgroundColor = "MistyRose";
        sekcjaGaleria.style.display = "block";
    }
}
