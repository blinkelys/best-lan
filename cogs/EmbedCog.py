import discord
from discord import app_commands
from discord.ext import commands


class EmbedCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(
        name="embed",
        description="Create a custom Discord embed"
    )
    @app_commands.checks.has_permissions(administrator=True)  # <-- Sperren du legger til
    @app_commands.describe(
        channel="Channel to send the embed to",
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
        channel: discord.TextChannel,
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

        try:
            await channel.send(embed=embed)
            await interaction.response.send_message(
                f"Embed successfully sent to {channel.mention}.",
                ephemeral=True
            )
        except discord.Forbidden:
            await interaction.response.send_message(
                "I don't have permission to send messages or embeds in that channel.",
                ephemeral=True
            )

    # Denne fanger opp feilen og gir en fin beskjed hvis en vanlig bruker prøver
    @embed.error
    async def embed_error(self, interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.MissingPermissions):
            await interaction.response.send_message(
                "You do not have permission to use this command! (Administrator required)",
                ephemeral=True
            )


async def setup(bot):
    await bot.add_cog(EmbedCog(bot))