# A.M.O.

Responsieve statische website voor het amateurorkest A.M.O.

## Onderdelen

- Over A.M.O.: doel en activiteiten van de vereniging
- Orkest: dirigent en orkest opstelling
- Concert-agenda: publicatie van concertdata
- Media: links naar foto’s en video’s van concerten
- Contactgegevens: gegevens van het bestuur en de vereniging
- Leden-login: front-end prototype van de leden-login
- Publicatiegegevens ANBI: doel, activiteiten en registratiegegevens

## Lokaal bekijken

Open `index.html` in een browser. Er zijn geen dependencies of build-stappen.

## Controles

```bash
python3 scripts/validate_site.py
node --check assets/script.js
```

De GitHub Actions-workflow voert deze controles uit bij pushes en pull requests.

## Nog aan te vullen

- Biografie en foto van Vincent Robert
- Contactgegevens en bestuursnamen
- Concertdata, programma’s en locaties
- Officiële ANBI-registratiegegevens
- Backend voor het ledeninloggen
