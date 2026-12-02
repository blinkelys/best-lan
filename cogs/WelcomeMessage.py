import discord
from discord.ext import commands

import bot_config


def render_welcome(template: str, member: discord.Member) -> str:
    # Plain replace instead of str.format, so the template from the admin
    # panel can't read object attributes like {member.guild.owner}.
    return (
        template
        .replace("{member}", member.mention)
        .replace("{name}", member.display_name)
        .replace("{server}", member.guild.name)
    )


class WelcomeMessage(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        config = bot_config.get_config()
        if not config["welcome_enabled"]:
            return

        channel_id = bot_config.get_id("welcome_channel_id")
        channel = self.bot.get_channel(channel_id) if channel_id else None
        if channel is None:
            return

        try:
            await channel.send(
                render_welcome(config["welcome_message"], member),
                # Only ping the new member, never @everyone or roles.
                allowed_mentions=discord.AllowedMentions(
                    everyone=False, roles=False, users=[member]
                ),
            )
        except discord.HTTPException as error:
            print(f"Could not send welcome message: {error}", flush=True)


async def setup(bot):
    await bot.add_cog(WelcomeMessage(bot))
