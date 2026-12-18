var gracz = "kolko";

function ruch(obraz) {
    if (obraz.getAttribute("src") != "nic.png") {
        return;
    }

    if (gracz == "kolko") {
        obraz.src = "o.png";
        document.getElementById("lewa").style.visibility = "hidden";
        document.getElementById("prawa").style.visibility = "visible";
        gracz = "krzyzyk";
    } else {
        obraz.src = "x.png";
        document.getElementById("lewa").style.visibility = "visible";
        document.getElementById("prawa").style.visibility = "hidden";
        gracz = "kolko";
    }
}
