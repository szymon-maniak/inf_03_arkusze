// skrypt 1
function dodajPotrawe(nazwa) {
    let element = document.createElement("li");
    element.innerText = nazwa;
    document.getElementById("zamowienie").appendChild(element);
}

// skrypt 2
function wyczysc() {
    document.getElementById("zamowienie").innerHTML = "";
}

// skrypt 3
function zatwierdz() {
    alert("Zamówienie zostało przekazane do realizacji");
    document.getElementById("zamowienie").innerHTML = "";
}
