var pacjenci = {
    "id": "1",
    "imie": "Agnieszka",
    "nazwisko": "Nowak",
    "wystawca": "lek. Marian Kowal",
    "numer": "4387203",
    "recepty": [
        {"id": "0",  "data": "8.03.2025", "kod": "1220", "lek1": "Witamina C", "lek2": "Potas", "lek3": "Syrop prawoślazowy"},
        {"id": "1",  "data": "23.04.2025", "kod": "4634", "lek1": "APAP", "lek2": "Witamina B", "lek3": ""},
        {"id": "2",  "data": "13.05.2025", "kod": "2913", "lek1": "Melatonina", "lek2": "", "lek3": ""},
        {"id": "3",  "data": "30.10.2025", "kod": "1105", "lek1": "Witamina C", "lek2": "Calcium", "lek3": "Sinupret"}
    ]
};

function dodajLek(lista, nazwaLeku) {
    if (nazwaLeku != "") {
        let lek = document.createElement("li");
        lek.innerText = nazwaLeku;
        lista.appendChild(lek);
    }
}

function generujRecepty() {
    let prawy = document.getElementById("prawa2");

    for (let i = 0; i < pacjenci.recepty.length; i++) {
        let recepta = pacjenci.recepty[i];

        let blok = document.createElement("div");
        blok.classList.add("recepty");

        let data = document.createElement("p");
        data.innerText = "Data wystawienia: " + recepta.data;
        blok.appendChild(data);

        let listaLekow = document.createElement("ol");
        dodajLek(listaLekow, recepta.lek1);
        dodajLek(listaLekow, recepta.lek2);
        dodajLek(listaLekow, recepta.lek3);
        blok.appendChild(listaLekow);

        let kod = document.createElement("h4");
        kod.innerText = "Kod: " + recepta.kod;
        blok.appendChild(kod);

        prawy.appendChild(blok);
    }
}
