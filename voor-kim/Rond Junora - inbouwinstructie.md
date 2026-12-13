# Rond Junora: kaart inbouwen op junora.fr

Hoi Kim,

Voor de site van Junora is er een interactieve kaart gemaakt met wat je allemaal kunt doen rond de camping: ruim 300 plekken in 9 tabbladen (uitstapjes, musea, actief, restaurants, wijn & streek, markten, stranden en golf). Bij elke plek staan een korte beschrijving, de rijtijd vanaf Junora en knoppen voor reviews, video's en de route.

**Live:** https://sanderkemper1968.github.io/rond-junora/

De kaart staat al online en werkt op telefoon en computer. Je hoeft dus niets te hosten; kies hieronder hoe je hem op de site zet.

---

## Optie 1: link of knop (simpelst, werkt overal)

Zet bijvoorbeeld onder het menu "Ontdekken" een item of een knop **"Kaart: wat te doen rond Junora"** met deze link:

```
https://sanderkemper1968.github.io/rond-junora/
```

Laat hem gerust in een nieuw tabblad openen. Op de telefoon is dit de prettigste manier, want dan krijgt de kaart het hele scherm.

## Optie 2: de kaart in een pagina (iframe)

Plak dit in een HTML-blok, bijvoorbeeld op de pagina "Ontdekken":

```html
<iframe src="https://sanderkemper1968.github.io/rond-junora/"
        title="Wat te doen rond Junora"
        style="width:100%; height:85vh; min-height:600px; border:0; border-radius:12px;"
        loading="lazy"></iframe>
```

**Belangrijk: CSP.** Als de site een Content-Security-Policy heeft (de nieuwe site heeft er een), moet het kaartadres er als frame-bron bij. Anders blijft het vak leeg:

```
frame-src https://sanderkemper1968.github.io;
```

Staat er al een `frame-src`, voeg het adres dan aan die regel toe. Bij Netlify staat de CSP meestal in `netlify.toml` of in het bestand `_headers`.

Op WordPress.com werkt een iframe alleen met een betaald abonnement (blok "Aangepaste HTML"). Op een gratis abonnement wordt hij weggehaald; neem dan optie 1.

---

## Liever zelf hosten?

`index.html` in deze map is de complete kaart in één bestand. Je kunt hem bijvoorbeeld als `/kaart/index.html` op de site zetten. Let wel op: hij laadt Leaflet van `unpkg.com` en de kaarttegels van `tile.openstreetmap.org`. Bij een strenge CSP moeten die er dus bij (`script-src`/`style-src https://unpkg.com` en `img-src https://*.tile.openstreetmap.org`). Een nadeel van zelf hosten is dat updates niet vanzelf doorkomen. Optie 1 of 2 is daarom makkelijker: aanpassingen aan de kaart staan dan direct op de site.

## Mooier adres (optioneel)

De kaart kan ook op **kaart.junora.fr** komen. Voeg daarvoor in de DNS van junora.fr deze regel toe:

```
kaart   CNAME   sanderkemper1968.github.io.
```

Laat het even weten als dat staat, dan koppelen wij het domein aan de kaart (https gaat automatisch). Gebruik in optie 1 en 2 daarna `https://kaart.junora.fr/` en `frame-src https://kaart.junora.fr`.

---

## Vragen?

- **Over het inbouwen:** plak deze instructie in Claude (of een andere AI-assistent) en vraag bijvoorbeeld: *"Hoe zet ik deze iframe op mijn site, en waar pas ik de CSP aan?"* Vermeld erbij waarmee de site gebouwd is (Netlify, WordPress, …); dan krijg je stap-voor-stap uitleg voor jouw situatie.
- **Iets aanpassen aan de kaart zelf** (plekken, teksten, kleuren, kaart.junora.fr koppelen): laat het Sander weten, dan wordt het aan onze kant aangepast. Het komt dan automatisch op de site.
