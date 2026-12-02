# Adminpanel

Adminpanelet består av tre deler:

| Del | Mappe | Hva den gjør |
|---|---|---|
| Bot | `cogs/AdminApi.py` | Internt HTTP-API som gir status, servere, kommandoer, aktivitet og konfigurasjon fra discord.py |
| API | `api/` | Express-server med innlogging. Videresender bot-data til panelet, men bare for innloggede admins |
| Web | `web/` | Vue-panelet (Overview, Commands, Configuration, Users) |

```
nettleser ──► web (nginx :8080) ──► api (:5000) ──► bot internt API (:8000)
                                         │
                                         └──► MongoDB (brukere og sesjoner)
```

## Oppsett med Docker

1. Kopier `.env.example` til `.env` og fyll ut `DISCORD_TOKEN`, `BOT_API_TOKEN`,
   `SESSION_SECRET` og `MONGO_ROOT_PASSWORD`. Lag hemmeligheter med
   `openssl rand -hex 32`.
2. Start: `docker compose up -d --build`
3. Lag første admin-bruker:

   ```sh
   docker compose exec -e ADMIN_USERNAME=admin -e ADMIN_PASSWORD='et-langt-passord' api npm run create-admin
   ```

   Legg til `-e ADMIN_RESET=1` for å nullstille passordet til en bruker som finnes.
4. Åpne panelet. I produksjon (`NODE_ENV=production`) settes innloggings-cookien
   som `Secure`, så panelet **må** kjøres bak HTTPS (f.eks. Caddy eller Cloudflare
   foran port 8080). Sett da `TRUST_PROXY_HOPS=2` for API-et.

Hvis MongoDB-volumet ble laget før passord ble innført, blir ikke root-brukeren
opprettet. Slett volumet (`docker compose down -v`, sletter all data) eller lag
brukeren manuelt.

## Sikkerhet

- Bare `web` er eksponert. API, botens interne API og MongoDB er bare tilgjengelige
  på Docker-nettverket.
- Botens interne API krever `Authorization: Bearer <BOT_API_TOKEN>` og starter ikke
  uten et token på minst 32 tegn.
- Innlogging: maks 10 feilede forsøk per IP per 15 minutter, ny sesjons-ID ved
  innlogging, sesjoner utløper etter 8 timer uten aktivitet.
- Bytter du passord, logges alle andre sesjoner ut. Sletter du en admin, logges
  den ut med en gang.

## Konfigurasjon

Innstillinger fra Configuration-siden lagres i `data/config.json` (ikke i git) og
brukes med en gang, uten omstart. Velkomstmeldingen støtter `{member}`, `{name}`
og `{server}`.

Kommandobruk og aktivitet holdes i minnet og nullstilles når boten starter på nytt.
