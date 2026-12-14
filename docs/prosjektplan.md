# Prosjektplan

Fyll ut før dere begynner å bygge løsningen. Oppdater planen når dere endrer omfang eller arbeidsfordeling.

## 1. Tema og målgruppe

- **Tema:** [Discord server for LAN.]
- **Målgruppe:** [De som er interreserte i LAN, sosialisering og video spill.]
- **Behov:** [Folk kan trenge hjelp med å hva de skal ta med seg på LAN, finne folk å sosialisere med, info over hva de burde ta med på LAN og teknisk hjelp skulle de ikke vite hvordan man f.eks oppdatere drivere.]
- **Formål:** [Lag det beste LAN-et mulig og skape nye vennskap mellom individer med lignende interresser.]
- **Avgrensning:** [Et miljø over folk blir trakkasert, mobbet eller utestengt.]

## 2. Planlagte botfunksjoner

Prioriter én nyttig funksjon før dere utvider løsningen.

| Funksjon | Behov den løser | Prioritet | Hvordan testes den? |
|---|---|---|---|
| [Tillater midlertidlige VC-er å bli lagd.] | [Midlertidlige VC-er lar så mange som vil lage nye VC-er som slettes når de blir tomme.] | [Må kunne lage nye VC-er ved å joine "Join to Create" vc-en, og skal slette tomme VC-er laget på denne måten.] | [Ved å joine "Join to Create", se at den lager en ny VC som andre kan bli med i, og se at det slette når tømt.] |

## 3. Arbeidsfordeling

Begge skal delta i DRS, BRS og UTV, selv om dere fordeler hovedansvar.

| Område | Hovedansvarlig | Partnerens bidrag |
|---|---|---|
| Ubuntu, SSH og systemd | [Martinus] | [Oliver: configurert Tailscape] |
| Discord-struktur og support | [Oliver] | [Raiden] |
| Botutvikling | [Oliver] | [Martinus: Fikset opp problemer og grunn struktur] |
| Testing og dokumentasjon | [Alle] | [Alle testet og dokumenterte det de gjorde] |

## 4. Milepæler

| Milepæl | Ferdig når | Planlagt dato | Status |
|---|---|---|---|
| Plan godkjent | Tema, behov og omfang er avklart | [20.11.26] | [Ferdig] |
| Grunnoppsett | SSH fungerer og boten er tilkoblet Discord | [23.11.26] | [Ferdig] |
| Første funksjon | Egen funksjon virker på serveren | [4.12.26] | [Ferdig] |
| Drift og CI | systemd og syntakskontroll fungerer | [23.11.26] | [Ferdig] |
| Brukertest | En annen gruppe har testet løsningen | [8.12.26] | [Ferdig] |
| Leveranse | Forbedringer og dokumentasjon er ferdige | [14.12.26] | [Frdig] |

## 5. Risiko og tiltak

| Risiko | Tiltak | Ansvarlig |
|---|---|---|
| Token blir delt | Hold det utenfor Git; tilbakekall og erstatt ved lekkasje | [Martinus] |
| Laptop går i hvilemodus | Test strøm- og lokkinnstillinger | [Burde ikke skje, men Martius eller de som er til stede fikser] |
| Oppdatering gjør boten ustabil | Behold kjent fungerende versjon og dokumenter tilbakeføring | [Oliver] |
| For stort omfang | Prioriter nødvendig funksjon først | [Raiden] |

## 6. Arbeidsrutine

1. Opprett en Issue med mål og ferdigkriterier.
2. Arbeid i en egen branch.
3. Commit og push med forståelige meldinger.
4. Opprett pull request og la partneren gjennomgå endringen.
5. Kontroller CI før fletting og utrulling.
6. Oppdater relevant dokumentasjon og lukk oppgaven.

## 7. Kort arbeidslogg

| Dato | Hva gjorde vi, og hvem gjorde det? | Hindringer eller endringer | Neste steg |
|---|---|---|---|
| [23.11.26 - 27.11.26] | [Vi jobbet med å besteme idee, sette opp en enkel discord server og sette opp server sammen med bot] | [Ingen] | [Vet ikke] |
| [30.11.26 - 4.12.26] | [Jobbet med de forskjellige funksjonene til boten] | [Ingen] | [Vet ikke] |
| [7.12.26 - 11.12.26] | [Vi begynte på dokumentasjon] | [Burde startet med litt tidliger. For eksempel med logg] | [Vet ikke] |
| [14.12.26] | [Gjorde ferdig dokumentasjon] | [Ingen] | [Filme] |
| [15.12.26] | [Vi filmer inn koden og Discord serveren] | [Vi får se] | [Levere inn] |