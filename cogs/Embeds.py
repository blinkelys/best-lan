import discord
from discord import app_commands
from discord.ext import commands

class EmbedCommands(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(
        name="embed",
        description="Create a custom Discord embed"
    )
    @app_commands.describe(
        title="Embed title",
        description="Embed description",
        color="Hex color (e.g. #D6A84B)",
        footer="Footer text",
        image="Image URL",
        thumbnail="Thumbnail URL"
    )
    async def embed(
        self,
        interaction: discord.Interaction,
        title: str,
        description: str,
        color: str = "#5865F2",
        footer: str = None,
        image: str = None,
        thumbnail: str = None
    ):
        try:
            embed_color = discord.Color.from_str(color)
        except ValueError:
            await interaction.response.send_message(
                "Invalid color. Use HEX format, e.g. #D6A84B.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title=title,
            description=description,
            color=embed_color
        )

        if footer:
            embed.set_footer(text=footer)

        if image:
            embed.set_image(url=image)

        if thumbnail:
            embed.set_thumbnail(url=thumbnail)

        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(EmbedCommands(bot))