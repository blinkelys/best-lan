import discord
from discord import app_commands
from discord.ext import commands

import bot_stats


class Stats(commands.Cog):
    """Collects usage data for the admin panel."""

    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_app_command_completion(
        self,
        interaction: discord.Interaction,
        command: app_commands.Command | app_commands.ContextMenu,
    ):
        guild_name = interaction.guild.name if interaction.guild else None
        bot_stats.record_command(command.qualified_name, guild_name)

    @commands.Cog.listener()
    async def on_guild_join(self, guild: discord.Guild):
        bot_stats.record_event("Bot joined a server", guild.name)

    @commands.Cog.listener()
    async def on_guild_remove(self, guild: discord.Guild):
        bot_stats.record_event("Bot left a server", guild.name)

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        bot_stats.session["member_joins"] += 1
        bot_stats.record_event("Member joined", f"{member.display_name} · {member.guild.name}")

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        bot_stats.session["member_leaves"] += 1
        bot_stats.record_event("Member left", f"{member.display_name} · {member.guild.name}")


async def setup(bot):
    await bot.add_cog(Stats(bot))
