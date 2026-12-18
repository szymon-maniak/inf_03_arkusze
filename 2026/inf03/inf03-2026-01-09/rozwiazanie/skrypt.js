function pokazSekcje(numer) {
    for (let i = 1; i <= 3; i++) {
        let sekcja = document.getElementById("sekcja" + i);
        let przycisk = document.getElementById("przycisk" + i);
        if (i == numer) {
            sekcja.style.display = "block";
            przycisk.style.backgroundColor = "Salmon";
        }
        else {
            sekcja.style.display = "none";
            przycisk.style.backgroundColor = "Crimson";
        }
    }
}
