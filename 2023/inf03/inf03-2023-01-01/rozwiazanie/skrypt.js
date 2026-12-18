function policz() {
    let powierzchnia = document.getElementById("powierzchnia").value;
    let puszki = Math.ceil(powierzchnia / 4);
    document.getElementById("wynik").innerHTML = "Liczba potrzebnych puszek: " + puszki;
}
