import discord
from discord.ext import commands


class WelcomeMessage(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_Join(self, member: discord.Member):
        channel = self.bot.get_channel(1577237690108354581)

        await channel.send(
            f"Welcome {member.mention}! Ready for the BEST LAN?!"
        )


async def setup(bot):
    await bot.add_cog(WelcomeMessage(bot))
