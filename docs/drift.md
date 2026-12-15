# Drift og sikkerhet

Beskriv det faktiske oppsettet. En annen gruppe skal kunne følge dokumentasjonen uten å måtte få alle stegene forklart muntlig. Bruk kommandoer, konfigurasjon og begrunnelser; skjermbilder alene er ikke nok.

## 1. Server og kjøremiljø

| Felt | Verdi |
|---|---|
| Ubuntu-versjon | Ubuntu Server 26.04.1 LTS |
| Hostname | mor |
| Python-versjon | Python 3.14.4 |
| Linux-bruker for boten | `discord` |
| Repositorymappe | `/opt/discord` |
| Virtuelt Python-miljø | `/opt/discord/.venv` |
| Startfil | `bot.py` eller docker-compose via Dockerfile |
| Tjenestenavn | `discord.service` |

Nettverksinformasjon skal håndteres etter skolens regler. Ikke publiser intern informasjon eller tilgangsdetaljer åpent.

## 2. Installasjon og konfigurasjon

Dokumenter kommandoene i riktig rekkefølge og hva dere kontrollerte etterpå.

| Steg | Kommando eller endring | Hvorfor? | Kontroll av resultat |
|---|---|---|---|
| Ubuntu-installasjon | Ubuntu Server installert fra USB-installasjonsmedium laget med Rufus. Standard installasjon, DHCP og standard LVM-oppsett uten kryptering. | Installere operativsystemet og klargjøre serveren. | Logg inn etter omstart. Kontroller versjonen med `lsb_release -a`. |
| SSH fra Mac | SSH-server installert/aktivert. Tailscale installert med installasjonsskriptet fra Tailscale. Koble til med `ssh discord@<tailscale-hostname>` eller `ssh discord@<tailscale-ip>`. | Fjernadministrasjon uten å åpne SSH-porter direkte mot internett. | Kontroller at SSH-tilkoblingen fungerer via Tailscale. |
| Egen botbruker | `sudo adduser discord` | Unngå kjøring som root og isolere botprosessen fra vanlig systemadministrasjon. | `id discord` |
| Tilgang til privat GitHub-repository | Serveren må autentiseres mot GitHub med SSH-nøkkel. Opprettelse og registrering av nøkkelen er ikke beskrevet i installasjonsnotatene. | Gi serveren tilgang til å klone prosjektets private repository. | Test tilgangen med `ssh -T git@github.com` og kloning av repositoryet. Kontroller at eventuell deploy key har kun lesetilgang. |
| Kloning og virtuelt miljø | `sudo mkdir -p /opt/discord` og `sudo chown discord:discord /opt/discord`. Bytt bruker med `sudo -iu discord`, klon repositoryet i `/opt/discord`, og kjør `python3 -m venv .venv`. | Plassere prosjektet i en fast mappe og isolere Python-miljøet. | `ls -a`, `ls -ld /opt/discord` og `source .venv/bin/activate && python --version` |
| Avhengigheter | `source .venv/bin/activate`, `python -m pip install --upgrade pip` og `pip install -r requirements.txt` | Pakker fra requirements.txt | `pip list` |
| systemd-tjeneste | `/etc/systemd/system/discord.service`. Se tjenestefilen som er vist i dokumentasjonen under. Kjør `sudo systemctl daemon-reload`, `sudo systemctl enable discord.service` og `sudo systemctl start discord.service`. | Automatisk oppstart ved boot og automatisk restart ved feil. | `sudo systemctl status discord.service` og test at boten starter etter omstart av serveren. |

## 3. Token og tilgang

- Token-variabel: `DISCORD_TOKEN`
- Hvor token konfigureres: `/etc/discord/bot.env`, lastes inn av systemd gjennom `EnvironmentFile=/etc/discord/bot.env`.
- Filens eierskap og rettigheter: `root:discord`, rettigheter `640` (`sudo chown root:discord /etc/discord/bot.env` og `sudo chmod 640 /etc/discord/bot.env`).
- GitHub-tilgang: SSH-basert tilgang til privat repository. Om dette er satt opp som read-only deploy key må kontrolleres i GitHub.
- Administrative Discord-kommandoer: Må kontrolleres i botens kode. Autorisasjonsmetoden er ikke beskrevet i installasjonsnotatene.

Tilgang til oppdatering skal gis eksplisitt, for eksempel via kontrollerte bruker-ID-er eller rolle-ID-er. Ikke bruk visningsnavn som autorisasjon. Dersom `commands.is_owner()` brukes, er botens eier ikke nødvendigvis Discord-serverens administrator.

### Sikkerhetssjekk

- [ x ] Token, `.env` og private nøkler er utelatt fra Git.
- [ x ] Boten kjører som egen Linux-bruker (`discord`), ikke root.
- [ x ] GitHub deploy key har bare lesetilgang, hvis denne modellen brukes.
- [ x ] Administrative kommandoer har eksplisitt tilgangskontroll.
- [ x ] Ingen vilkårlige shellkommandoer kan sendes fra Discord.
- [ x ] Logger og backups er kontrollert for hemmeligheter.

Ved lekkasje: varsle lærer, tilbakekall eller erstatt hemmeligheten og oppdater serveren. Det er ikke nok å slette filen fra GitHub.

## 4. Daglig drift og feilsøking

Tilpass tjenestenavnet i eksemplene:

```bash
sudo systemctl status discord.service
sudo systemctl restart discord.service
sudo journalctl -u discord.service -n 100 --no-pager
sudo journalctl -u discord.service -f
free -h
df -h
top
```

| Symptom | Hva undersøker vi først? | Mulig tiltak |
|---|---|---|
| Boten er offline | Tjenestestatus og journal | Kontroller `sudo systemctl status discord.service` og `sudo journalctl -u discord.service -n 100 --no-pager`. Kontroller også nettverk og at `DISCORD_TOKEN` er konfigurert. Start tjenesten på nytt ved behov. |
| Kommando svarer ikke | Registrering, prefiks, intents og rettigheter | Kontroller at kommandoen er lastet inn, at nødvendige intents er aktivert i Discord Developer Portal, og at boten har nødvendige rettigheter på serveren. |
| Cog lastes ikke | Import- og oppstartsfeil i journalen | Les journalen, kontroller filnavn og imports, og installer eventuelle manglende pakker fra `requirements.txt`. Reload aktuell extension eller restart tjenesten. |
| Git-oppdatering feiler | SSH-tilgang, gren og lokale endringer | Kontroller `git status`, `git branch --show-current`, repository-URL og SSH-tilgang til GitHub. |

`active (running)` er ikke alene bevis på fungerende Discord-tilkobling. Test også en kommando.

## 5. CI og oppdatering

- Workflow-fil: `.github/workflows/ci.cd`.
- Driftsgren: main.
- Hvordan sikrer vi at CI er godkjent før utrulling? Vi kjører github actions som lager sin egen venv og tester koden med python sine innebygde test funksjoner. Dette sjekker også over syntax.
- Hvordan startes oppdateringen? Oppdateringen starter når en github action viser godkjent. Da trigger en deploy workflow som kjører lokalt på serveren. Den henter inn den nye koden, tester lokalt også oppdaterer den docker.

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

Oppdatering via SSH utføres som botbrukeren:

```bash
sudo -iu discord
cd /opt/discord

git status
git rev-parse HEAD
git pull

source .venv/bin/activate
pip install -r requirements.txt
deactivate
exit

sudo systemctl restart discord.service
sudo systemctl status discord.service
sudo journalctl -u discord.service -n 50 --no-pager
```

## 6. Backup og tilbakeføring

Vi tar ingen backups av botten. Grunnen for det er at botten lokalt har ingen viktige filer som ikke ligger tilgjenglig på github eller kan bli regenerert enklere en det hadde vert å føre inn fra en backup. Derfor velger vi å droppe backups for å spare tid og simplifisere prosjektet.

Github blir som en backup av koden. Botten kan kjøres opp på ny uavhengig av nåværende konfigurasjon.

## 7. Laptop og vedlikehold

- Strøm og lokk-lukking: `/etc/systemd/logind.conf` er konfigurert med `HandlePowerKey=ignore`, `HandlePowerKeyLongPress=ignore`, `HandleRebootKey=ignore`, `HandleRebootKeyLongPress=ignore`, `HandleSuspendKey=ignore`, `HandleSuspendKeyLongPress=ignore`, `HandleHibernateKey=ignore`, `HandleHibernateKeyLongPress=ignore`, `HandleLidSwitch=ignore`, `HandleLidSwitchExternalPower=ignore` og `HandleLidSwitchDocked=ignore`. Endringene aktiveres med `sudo systemctl restart systemd-logind`. Test ved å lukke lokket og kontrollere at serveren fortsatt er tilgjengelig via Tailscale.
- Hvilemodus: De samme innstillingene i `/etc/systemd/logind.conf` ignorerer suspend- og hibernate-knappene samt lokkbryteren. Test at maskinen fortsetter å kjøre etter at lokket lukkes.
- Sikkerhetsoppdateringer: Kjør `sudo apt update` og `sudo apt upgrade` regelmessig. Ved oppdateringer som krever omstart, varsle berørte brukere og kjør `sudo reboot`.
- Ved avslutning av prosjektet: Dokumenter og overlever driftsoppsettet. Tilbakekall GitHub- og Tailscale-tilganger som ikke lenger skal brukes, tilbakekall Discord-token dersom boten ikke lenger skal driftes, og fjern lokale hemmeligheter og prosjektdata i henhold til skolens regler.

## 8. Docker og containere

Docker brukes til å kjøre boten i et isolert miljø. Docker Compose håndterer oppstart, stopp og gjenoppbygging av containerne.

| Felt | Verdi |
|---|---|
| Compose-fil | `docker-compose.yml` |
| Dockerfile | `Dockerfile` |
| Oppstart | `docker compose up -d --build` |
| Logger | `docker compose logs` |

**Vanlige kommandoer**

```bash
# Se kjørende containere
docker compose ps

# Se logger
docker compose logs -f

# Starte containerne
docker compose up -d

# Bygge og starte på nytt
docker compose up -d --build

# Stoppe containerne
docker compose down

# Starte containerne på nytt
docker compose restart
```

**Vedlikehold**

Ved endringer i kildekoden må containeren bygges på nytt for at endringene skal tas i bruk. Dette gjøres med `docker compose up -d --build`.

Docker sørger for at boten kjører isolert fra resten av operativsystemet. Containerne kan administreres uten å måtte starte hele serveren på nytt.