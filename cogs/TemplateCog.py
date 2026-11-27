import discord
from discord import app_commands
from discord.ext import commands


class TemplateCog(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_ready(self):
        print("Template ready")

    @app_commands.command(name="test", description="A template command")
    async def template(self, interaction: discord.Interaction):
        await interaction.response.send_message(
            'this is a template command :) og jeg blir oppdatert gjennom github og discord)'
        )


async def setup(bot):
    await bot.add_cog(TemplateCog(bot))
