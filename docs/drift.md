# Drift og sikkerhet

## 1. Server og kjøremiljø

| Ubuntu-versjon | 26.04.1 LTS |
| Hostname | mor |
| Python-versjon | 3.14.4 |
| Linux-bruker for boten | discord |
| Repositorymappe | /opt/best-lan |
| Virtuelt Python-miljø | For eksempel /opt/best-lan/.venv |
| Startfil | bot.py |
| Tjenestenavn | discordbot.service |


## 2. Installasjon og konfigurasjon

| Steg | Kommando eller endring | Hvorfor? | Kontroll av resultat |
|---|---|---|---|
| Ubuntu-installasjon | Åpnet opp bios på laptop og endret boot order til å prioritere USB. Bootet inn i ubuntu installer fra usb. Følgte installasjons prosessen. Fikk error som løste seg ved restart av installatøren. Satte felt for hostname basert på gruppe info. Fullførte installasjon og fjernet usb pinnen. Startet opp serveren. |
| SSH fra Mac | Prøvde først å bruke standard ssh via openSSH, men grunnet nettverks infastrukturen på bygget ble dette uødvendig tungvindt, i og med at wifi og ethernet er på forskjellige subnet (og sikkert vlan også). Derfor brukte jeg en alternativ løsning som heter tailscale. Dette lar meg registrere enheten og administrere over ssh på åpent nett, ikke over port 22. |
| Egen botbruker | Opprettet først discordbot bruker, men glemte å registrere rettigheter, så laget heller en ny bruker som heter "discord", gav den sudo til actions og andre rettigheter den trengte. |
| Tilgang til privat GitHub-repository | Opprettet en egen ssh nøkkel til server brukeren "discordbot" som bruker av github actions og manuelt til å klone / oppdatere direkte fra github via local runner for ci/cd action. |
| Kloning og virtuelt miljø | [Fyll ut] | [Fyll ut] | [Fyll ut] |
| Avhengigheter | Henter ut pakker fra requirements.txt og oppdaterer automatisk via action. Dette gjør at vi så og si ikke trenger å være inni serveren lengere. |
| systemd-tjeneste | Opprettet ´discordbot.service´ og ´actions.runner.blinkelys-best-lan.mor.service´. Discord bot servicen er ansvarlig for å restarte botten automatisk om den kræsjer og starte den ved system boot. Den gjør også andre mindre util oppgaver for å sikre helsen til botten. Actions runner servicen er ansvarlig for å starte github runner tjensten som kjører ci/cd action workflowen. Den henter ned oppdateringer ved endringer til main branch, tester og deployer oppdatert version av botten. |

## 3. Token og tilgang

- Token-variabel: DISCORD_TOKEN
- Hvor token konfigureres: i .env via dotenv pakken for python.
- Filens eierskap og rettigheter: eies av discord brukeren på ubuntu serveren.
- GitHub-tilgang: ka ma det?
- Administrative Discord-kommandoer: gjennom github???? idfk

Tilgang til oppdatering skal gis eksplisitt, for eksempel via kontrollerte bruker-ID-er eller rolle-ID-er. Ikke bruk visningsnavn som autorisasjon. Dersom `commands.is_owner()` brukes, er botens eier ikke nødvendigvis Discord-serverens administrator.

### Sikkerhetssjekk

- [ x ] Token, `.env` og private nøkler er utelatt fra Git.
- [ x ] Boten kjører som egen Linux-bruker, ikke root.
- [ ] GitHub deploy key har bare lesetilgang, hvis denne modellen brukes. - Brukes ikke (vi bruker actions)
- [ ] Administrative kommandoer har eksplisitt tilgangskontroll. - Oliver eller raiden??
- [ ] Ingen vilkårlige shellkommandoer kan sendes fra Discord. - Ingen shell kommandoer skal sendes fra discord???
- [ ] Logger og skjermbilder er kontrollert for hemmeligheter. - fuck you mean?

Ved lekkasje: varsle lærer, tilbakekall eller erstatt hemmeligheten og oppdater serveren. Det er ikke nok å slette filen fra GitHub.

## 4. Daglig drift og feilsøking

```bash
sudo systemctl status discordbot.service
sudo systemctl restart discordbot.service
sudo journalctl -u discordbot.service -n 100 --no-pager
sudo journalctl -u discordbot.service -f
free -h
df -h
top
```

| Symptom | Hva undersøker vi først? | Mulig tiltak |
|---|---|---|
| Boten er offline | Tjenestestatus og journal | [Fyll ut] |
| Kommando svarer ikke | Registrering, prefiks, intents og rettigheter | [Fyll ut] |
| Cog lastes ikke | Import- og oppstartsfeil i journalen | [Fyll ut] |
| Git-oppdatering feiler | SSH-tilgang, gren og lokale endringer | [Fyll ut] |

`active (running)` er ikke alene bevis på fungerende Discord-tilkobling. Test også en kommando.

## 5. CI og oppdatering

- Workflow-fil: .github/workflows/ci.yml kjører github actions runner på lokal runner hos serveren. Discord-log kjører en cloud hosted runner som skriver log på commits til main fra github for å holde admins oppdatert på endringene.
- Driftsgren: runner av main, merger alt inn fra andre branches.
- Hvordan sikrer vi at CI er godkjent før utrulling? Kjører flere test funksjoner bygd inn i python for å sikre syntax og at prosjektet bygger sikkelig før det blir deployet til serveren.
- Hvordan startes oppdateringen? Oppdateringen starter ved pull på github main branch (remote main), og kjører en lokal github actions runner som tester og deployer koden automatisk.

Rutine:

1. Kontroller godkjent endring og bestått syntakskontroll.
2. Registrer gammel commit-ID og kontroller lokale kodeendringer.
3. Hent ny kode og kontroller resultatet.
4. Se hvilke filer som ble endret.
5. Installer avhengigheter ved behov.
6. Reload cogs eller restart tjenesten.
7. Test Discord-tilkobling og relevant funksjon.
8. Registrer ny commit-ID og resultat.

| Endring | Typisk handling etter henting |
|---|---|
| Eksisterende cog | Reload aktuell extension og test |
| Ny eller slettet cog | Load/unload eksplisitt eller restart, og kontroller |
| bot.py eller utils.py | Restart tjenesten |
| Felles importerte hjelpemoduler | Restart er tryggest med mindre avhengigheter håndteres eksplisitt |
| requirements.txt | Installer avhengigheter og restart |

`git pull` oppdaterer filer, men laster dem ikke automatisk inn i boten og kontrollerer ikke CI-status. Reload av `cogs.*` reloader ikke automatisk `utils.py` eller alle importerte moduler.

## 6. Backup og tilbakeføring

| Hva sikkerhetskopieres? | Hvor ofte? | Hvor lagres kopien? | Hvem har tilgang? |
|---|---|---|---|
| Lokal konfigurasjon | [Fyll ut] | [Fyll ut] | [Fyll ut] |
| Eventuelle botdata | [Fyll ut] | [Fyll ut] | [Fyll ut] |
| Tjenestefil | [Fyll ut] | [Fyll ut] | [Fyll ut] |

GitHub versjonskontrollerer koden, men tar ikke automatisk backup av lokale data og hemmeligheter. Kopier med sensitive opplysninger må beskyttes.

- Hvordan gjenoppretter vi backup? [Beskriv stegene]
- Hvordan går vi tilbake til en kjent fungerende versjon? [Beskriv stegene og avhengighetene]
- Hvordan kontrollerer vi resultatet? [Fyll ut]
- Gjennomført gjenopprettingstest: [Dato og resultat, eller ikke gjennomført]

## 7. Laptop og vedlikehold

- Strøm og lokk-lukking: Laptop er "installert" i distro racket hos gaming rommet, hvor vi har direkte ethernet og strøm tilgang for å sikre kontinulerilig drift. Fant ut via ubuntu dokumentasjon at man kunne sette Lid Behaviour og power button behaviour i `/etc/systemd/logind.conf`. Der konfigurerte jeg følgende flagg:
HandlePowerKey=ignore
HandlePowerKeyLongPress=ignore
HandleRebootKey=ignore
HandleRebootKeyLongPress=ignore
HandleSuspendKey=ignore
HandleSuspendKeyLongPress=ignore
HandleHibernateKey=ignore
HandleHibernateKeyLongPress=ignore
HandleLidSwitch=ignore
HandleLidSwitchExternalPower=ignore
HandleLidSwitchDocked=ignore
IdleAction=ignore

I tilegg skrudde jeg av følgende tjenester: sudo systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target
- Hvilemodus: Sikrett ved flag over at knappen ikke skulle påvirke system status. Siden serveren kjører ubuntu server, går den ikke inn i hvilemodus ved standard konfigurasjon.
- Sikkerhetsoppdateringer: [Rutine og ansvar]
- Ved avslutning av prosjektet: overlevering av prosjektet skjer over github, og evt fysisk overlevering av laptop med notat om innlogging. Sletting av data går som følgende: wipe ubuntu med ny ubuntu install, slett discord server, slett discord dev team. Dette forsikrer att all dataen blir fjernet permanent.
