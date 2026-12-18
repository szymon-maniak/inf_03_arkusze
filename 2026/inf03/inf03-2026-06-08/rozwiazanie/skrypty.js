function licznik() {
    let liczba = localStorage.getItem("licznik");

    if (liczba == null) {
        liczba = 0;
    }

    liczba = Number(liczba) + 1;
    localStorage.setItem("licznik", liczba);

    document.getElementById("licznik").innerText = "Liczba wejść na stronę: " + liczba;
}
