import asyncio
import discord
import os

import utils
from discord.ext import commands
from dotenv import load_dotenv

try:
    load_dotenv()
except PermissionError:
    # In Docker the repo (and its root-only .env) is mounted, but compose
    # already passes the needed variables, so the file isn't needed.
    pass

class DiscordBot(commands.Bot):
    async def setup_hook(self):
        # 1. Last inn cogs først (flyttet hit for at Tickets-cogen skal bli registrert i tide)
        await utils.setup_bot(self)
        
        # 2. Synkroniser alle kommandoer (inkludert Tickets)
        synced = await self.tree.sync()
        print(f"Synced {len(synced)} slash commands", flush=True)


async def main():
    intents = discord.Intents().all()
    intents.members = True
    bot = DiscordBot(command_prefix=commands.when_mentioned, intents=intents, help_command=None)

    # (utils.setup_bot(bot) er fjernet herfra, siden den nå kjøres trygt i setup_hook ovenfor)

    token = os.environ.get("DISCORD_TOKEN")
    if not token:
        raise SystemExit("DISCORD_TOKEN er ikke satt (se /etc/discordbot/bot.env på serveren).")

    await bot.start(token)

if __name__=='__main__':
    asyncio.run(main())