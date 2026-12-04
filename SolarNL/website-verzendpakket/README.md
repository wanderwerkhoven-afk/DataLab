# SolarNL-website

Deze map bevat de zelfstandige website voor het SolarNL-onderzoek.

## Inhoud

- `index.html` — de volledige website, inclusief de onderzoeksinhoud en de ingebedde meetdata.

## Website lokaal openen in Visual Studio Code

1. Pak de zip uit als die nog is ingepakt.
2. Open Visual Studio Code.
3. Kies **File > Open Folder...** en selecteer de map `website-verzendpakket`.
4. Installeer zo nodig de extensie **Live Server** van **Ritwick Dey** via het Extensions-paneel in VS Code.
5. Klik in de Explorer met de rechtermuisknop op `index.html` en kies **Open with Live Server**. De website opent daarna in je browser via een lokaal adres, meestal iets als `http://127.0.0.1:5500`.
6. Stop de lokale server door in VS Code op **Port: 5500** of **Go Live** te klikken.

## Een zip maken om te versturen

Klik op je laptop met de rechtermuisknop op de map `website-verzendpakket` en kies **Comprimeren naar ZIP-bestand** (Windows: **Send to > Compressed (zipped) folder**). Verstuur het gemaakte zipbestand. De ontvanger kan het uitpakken en bovenstaande stappen volgen.

## Internetverbinding

De meetdata en websitecode staan in `index.html`. Voor de interactieve grafieken haalt de pagina Plotly versie 4.1.1 op vanaf `cdn.plot.ly`. Daarom is een internetverbinding nodig wanneer de website wordt geopend.
