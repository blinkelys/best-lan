import asyncio
import discord
import os

import utils
from discord.ext import commands
from dotenv import load_dotenv

# Leser .env ved lokal utvikling. Variabler som allerede er satt
# (f.eks. fra systemd sin EnvironmentFile) blir ikke overskrevet.
try:
    load_dotenv()
except PermissionError:
    # In Docker the repo (and its root-only .env) is mounted, but compose
    # already passes the needed variables, so the file isn't needed.
    pass

class DiscordBot(commands.Bot):
    async def setup_hook(self):
        await utils.setup_bot(self)
        
        synced = await self.tree.sync()
        print(f"Synced {len(synced)} slash commands", flush=True)


async def main():
    intents = discord.Intents().all()
    intents.members = True
    # All commands are slash commands. commands.Bot still needs a prefix,
    # so mentioning the bot is used, but no prefix commands are registered.
    bot = DiscordBot(command_prefix=commands.when_mentioned, intents=intents, help_command=None)

    token = os.environ.get("DISCORD_TOKEN")
    if not token:
        raise SystemExit("DISCORD_TOKEN er ikke satt (se /etc/discordbot/bot.env på serveren).")

    await bot.start(token)

if __name__=='__main__':
    asyncio.run(main())