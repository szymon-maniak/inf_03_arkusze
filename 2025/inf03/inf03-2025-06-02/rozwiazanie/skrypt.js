function oznaczWykonane(przycisk) {
    let elementListy = przycisk.parentElement;
    elementListy.style.textDecoration = "line-through";
}

function dodajZadanie() {
    let poleZadania = document.getElementById("poleZadania");
    let trescZadania = poleZadania.value;
    if (trescZadania === "") {
        return;
    }

    let listaZadan = document.getElementById("listaZadan");
    let nowyElement = document.createElement("li");
    nowyElement.appendChild(document.createTextNode(trescZadania + " "));

    let nowyPrzycisk = document.createElement("button");
    nowyPrzycisk.type = "button";
    nowyPrzycisk.textContent = "Wykonane";
    nowyPrzycisk.onclick = function () {
        oznaczWykonane(this);
    };

    nowyElement.appendChild(nowyPrzycisk);
    listaZadan.appendChild(nowyElement);
    poleZadania.value = "";
}
