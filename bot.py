import asyncio
import discord
import os

import utils
from discord.ext import commands
from dotenv import load_dotenv

# Leser .env ved lokal utvikling. Variabler som allerede er satt
# (f.eks. fra systemd sin EnvironmentFile) blir ikke overskrevet.
load_dotenv()

PREFIX = '!'

class DiscordBot(commands.Bot):
    async def setup_hook(self):
        await self.tree.sync()


async def main():
    intents = discord.Intents().all()
    intents.members = True
    bot = DiscordBot(command_prefix=commands.when_mentioned_or(PREFIX), intents=intents, case_insensitive=True)

    await utils.setup_bot(bot)

    token = os.environ.get("DISCORD_TOKEN")
    if not token:
        raise SystemExit("DISCORD_TOKEN er ikke satt (se /etc/discordbot/bot.env på serveren).")

    await bot.start(token)

if __name__=='__main__':
    asyncio.run(main())
