# Testing, forbedring, kilder og refleksjon

Fyll ut etter hvert som dere tester. Ikke marker en test som godkjent før den er gjennomført. Dokumenter resultater uten token, private nøkler eller unødvendige personopplysninger.

## 1. Tekniske tester

Syntakskontroll er minstekravet til automatisert kontroll. Oppstart og funksjonalitet testes separat.

| Test | Forventet resultat | Faktisk resultat | Status og dokumentasjon |
|---|---|---|---|
| Push med gyldig Python | CI består | [Fyll ut] | Per 14/12/2026, fungerer CI/CD når man pusher direkte til MAIN eller pusher til branch også til merger til main.  |
| Syntaksfeil i egen testbranch | CI feiler | [Fyll ut] | [Lenke/status] |
| Omstart av Ubuntu-server | Boten starter automatisk | Botten er satt opp i docker som gjennom systemd. Dette sikrer at docker og sine konteinere starter automatisk når maskinen skrus på. | [Bevis] Du let mesta berre sjå sjøl. Det e sann trust me bro opplegg. |
| Uventet avslutning av botprosess | systemd starter boten igjen I docker compose er "restart unless: stopped" konfigurert. Dette betyr at hvis tjenestene kræsjer vil docker automatisk restarte dem. Dette gjelder for alle tjenester (bot, web, db, api) | docker compose |
| Vanlig brukerkommando | Riktig svar | HÆ | [Bevis] |
| Ugyldig input | Forståelig feil uten krasj | Siden vi bruker discord slash commands, hånderer discord feil input for oss, sann at botten ikke kan ta imot feil commanoder. Den registrer heller ikke ugylidge commandoer som ikke er lagt til.  | ![alt text](image.png) |
| Bruker uten administrativ tilgang | Administrativ kommando avvises | Ja | ![alt text](error.png) |
| Oppdatering av botkode | Ny versjon hentes og fungerer etter aktivering | Hentes automatisk av CI/CD, puller kode også restarter den påvirkede docker containers med endringer. | Ref: alle commits til koden de siste 2 ukene. |
| Gjenoppretting fra backup | Avtalte data eller konfigurasjon gjenopprettes | I dette tilfelle brukes github som hovud backup kilde. Det eneste som ikke blir lagret der er brukerene i databasen til web panelet, og sidde trengs strengt tatt ikke å bli sikkerhets kopiert. | github.com |

Feiltester gjennomføres kontrollert og avtales med lærer når de påvirker andre. Ikke legg bevisste feil på driftsgrenen bare for å teste CI.

## 2. Brukertest med en annen gruppe

- Testgruppe: [AN]
- Dato: [8.12.26]

Be testgruppen løse disse oppgavene uten muntlig veiledning først:

1. Finn serverens formål og regler.
2. Finn hvordan du får hjelp.
3. Bruk gruppas viktigste botfunksjon.
4. Meld en avtalt, ufarlig supportsak.

| Oppgave | Observasjon | Tilbakemelding | Foreslått tiltak |
|---|---|---|---|
| [Oppgave] | [Hva skjedde?] | [Test bottens funksjoner inkludert voice join og support system.t] | [Det gikk bra, vi fant ett glipp i embeds kommandoen, han manglet tilgang til å se noen announcements kanaler. Tickets systemet fungerte fjell, samme gjelder velkommen melding.] |

## 3. Forbedringer

Gjennomfør minst én forbedring basert på brukertesten.

| Funn | Endring vi gjorde | Hvorfor prioriterte vi dette? | Resultat etter ny test |
|---|---|---|---|
| Kunne bruke embeds kommanden uten admin permissions. | La til en admin sjekk i embeds cogget. | Fordi det gjorde at han kunne selge hva han ville i alle private, inkludert private admin kanaler. | Bruker kan ikke lengere bruke embeds kommanoden og får feil melding. |

Gjenstående feil og begrensninger: ingen kjente.

## 4. Kilder

Registrer kilder dere faktisk brukte. Oppgi konkrete dokumentasjonssider og aktuell versjon når det er relevant.

| Kilde/URL | Hva brukte vi den til? | Hva lærte vi? | Hvordan kontrollerte vi resultatet? |
|---|---|---|---|
| [https://discordpy.readthedocs.io/en/stable/] | Generell læring om discord bot utvikling. | Spesielt utvikling rundt async og cogs, samt hvordan bruke intents. | Idk |
| [Kilde] | [Fyll ut] | [Fyll ut] | [Fyll ut] |
| [Kilde] | [Fyll ut] | [Fyll ut] | [Fyll ut] |
| [Kilde] | [Fyll ut] | [Fyll ut] | [Fyll ut] |
| [Kilde] | [Fyll ut] | [Fyll ut] | [Fyll ut] |
| [https://chatgpt.com/] | [Brukt til å lære hvordan discrd bot urvikling fungerer og genrel hjelp når vi ikke viste hvordan vi skulle fikse ett problem] | [De forskjellige delene av discord boter] | [Testing] |
| [https://docs.github.com/en/actions/concepts/runners/self-hosted-runners] | Finne ut hvordan man kjører lokale CI/CD listeners | Se forrige rute... | CI/CD fungerer |
| [https://claude.ai/new] | Brukt for å effektivt integrere web panel med discord botten. | Hvor bra ai er. | Testet nettpanelet ig. |

Aktuelle kildetyper er dokumentasjonen til discord.py, Discord API, Python, Ubuntu Server, GitHub Actions og lokale manualsider som `man systemd.service` og `man journalctl`.

## 5. KI-bruk

KI kan brukes som hjelp, men dere skal forstå og kunne forklare løsningen. Ikke del token, passord, private nøkler eller personopplysninger med KI-verktøy.

| Verktøy | Hva ba vi om hjelp til? | Hva tok vi i bruk? | Hvordan verifiserte vi det? |
|---|---|---|---|
| Claude | Integrer web panel med discord botten. | Claude code. | Skumlas over koden, sjekket for åpenbare sikkerhets feil og kjørte gjennom ci/cd. |
| [ChatGPT] | [Forklare hvordan forskjellig kode skulle fungere, lære spesefike discord kode og hjelp til problemer vi møtte] | [Kodeeksempler, forklaringer og hjelp til feilsøking] | [Testet koden i praksis, sjekket at funksjonene fungerte som forventet og kontrollerte eventuelle feil] |
| [Verktøy] | [Kort beskrivelse] | [Fyll ut] | [Test eller dokumentasjon] |

Hvis KI ikke er brukt, skriv det.

## 6. Gruppas oppsummering

- Hva leverer vi, og hvilket behov løser det? Vi leverer en full funksjonabel discord bot med eget hostet web panel, en sikker hosting solution for botten og en discord server konfigurert for bruket. Vi leverer også mye dokumentasjon som kan brukes til å lettere gjenskape eller videre utvikle prosjektet.
- Hvordan henger DRS, BRS og UTV sammen i løsningen? Alle fagene er brukt for å gi ende brukeren og administratorene en lettere bedre opplevelse. Eksempelvis, vi laget en brukervenlig discord server i BRS med hjelpe systemer utviklet i botten i UTV, som er kjørt av en server konfigurert i DRS.
- Hvilket teknisk valg var viktigst, og hvorfor? Det absolutt viktigste tekniske valget vi gjorde var å integrere en god CI/CD pipeline tidlig. Dette sparte mye tid og avlastet Martinus fra git oppgaver. Det sikret også høyre kvalitets kode og tidlig error finnelse.
- Hva ville vi gjort annerledes neste gang? Ikke brukt template fra leander og markus, ikke brukt disse AI genererte dokumentasjons filene.....

## 7. Individuell refleksjon


### Gruppemedlem 1: Martinus

- Mine viktigste bidrag: system utvikling og hardware setup, git veiledning
- Dette lærte jeg i DRS: Hardware setup for discordbotter spesifikt
- Dette lærte jeg i BRS: Oppsett av hjelpe system og brukervenlig administrativt system
- Dette lærte jeg i UTV: faen me ingenting. 
- En feil jeg undersøkte og hvordan jeg løste den: slash command registrar, måtte skrive om hele register systemet og fase ut prefix metoden for å implementere fast støtte for slash commands.
- Dette kan jeg forklare og demonstrere selv: Hele utviklings prosessen, kodebasen, web panelet, hardware oppsettet, git.

### Gruppemedlem 2: [Raiden]

- Mine viktigste bidrag: [Fyll ut]
- Dette lærte jeg i DRS: [Fyll ut]
- Dette lærte jeg i BRS: [Fyll ut]
- Dette lærte jeg i UTV: [Fyll ut]
- En feil jeg undersøkte og hvordan jeg løste den: [Fyll ut]
- Dette kan jeg forklare og demonstrere selv: [Fyll ut]

### Gruppemedlem 3: [Oliver]

- Mine viktigste bidrag: [Mine viktigste bidrag er Join to create kanalen, og en god del av discord serveren]
- Dette lærte jeg i DRS: [Github, litt om hvordan man setter opp en server]
- Dette lærte jeg i BRS: [Hvordan lage en Discord server som brukere kan bruke]
- Dette lærte jeg i UTV: [Github, De forskjellige funksjoner som er spesefike til discord, og litt forskjellige andre deler]
- En feil jeg undersøkte og hvordan jeg løste den: [Medlemer kunne ikke se all informasjonen i serveren selv om de skulle. Fikset det med å forandre på roller og permissions.]
- Dette kan jeg forklare og demonstrere selv: [Discord serveren, mesteparten av koden fra join to create of ticets]
