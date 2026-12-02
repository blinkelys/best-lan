import discord
from discord.ext import commands
from discord.ui import View, Select, UserSelect

import bot_config
import bot_stats

# The IDs for the "Join to create"-channel, the category where channels are
# created and the Omega Admin role are set from the admin panel (see bot_config.py).

# This class is used to create and control the control panel in the vc.
class ChannelControlView(View):
    def __init__(self, channel: discord.VoiceChannel, owner: discord.Member):
        super().__init__(timeout=None)
        self.channel = channel
        self.owner = owner

    # 1. Choose the privacy setting for the channel. Either open or closed.
    @discord.ui.select(
        placeholder="Choose privacy setting",
        options=[
            discord.SelectOption(label="Open (Everyone can join)", value="open", emoji="🔓"),
            discord.SelectOption(label="Private (Locked for others)", value="private", emoji="🔒"),
        ]
    )
    #This function is used to change the privacy setting of the channel.
    async def privacy_select(self, interaction: discord.Interaction, select: Select):
        if interaction.user != self.owner:
            await interaction.response.send_message("Only the owner of the channel can change this!", ephemeral=True)
            return

        overwrite = self.channel.overwrites_for(interaction.guild.default_role)
        if select.values[0] == "private":
            overwrite.connect = False
            await self.channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)
            await interaction.response.send_message("The channel is now set to **Private** 🔒.", ephemeral=True)
        else:
            overwrite.connect = True
            await self.channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)
            await interaction.response.send_message("The channel is now set to **Open** 🔓.", ephemeral=True)

    # 2. Choose the user limit for the channel.
    @discord.ui.select(
        placeholder="Choose user limit",
        options=[
            discord.SelectOption(label="No limit (OFF)", value="0"),
            discord.SelectOption(label="1 user", value="1"),
            discord.SelectOption(label="2 users", value="2"),
            discord.SelectOption(label="3 users", value="3"),
            discord.SelectOption(label="4 users", value="4"),
            discord.SelectOption(label="5 users", value="5"),
            discord.SelectOption(label="6 users", value="6"),
            discord.SelectOption(label="7 users", value="7"),
            discord.SelectOption(label="8 users", value="8"),
            discord.SelectOption(label="9 users", value="9"),
            discord.SelectOption(label="10 users", value="10"),
        ]
    )
    async def limit_select(self, interaction: discord.Interaction, select: Select):
        if interaction.user != self.owner:
            await interaction.response.send_message("Only the owner of the channel can change this!", ephemeral=True)
            return
        
        limit = int(select.values[0])
        await self.channel.edit(user_limit=limit)
        limit_text = str(limit) if limit > 0 else "Unlimited"
        await interaction.response.send_message(f"User limit set to: **{limit_text}**", ephemeral=True)

    # 3. Users choose who they want to allow access to join the channel.
    @discord.ui.select(
        cls=UserSelect,
        placeholder="➕ Choose user(s) to grant access...",
        min_values=1,
        max_values=10
    )
    async def allow_user_select(self, interaction: discord.Interaction, select: UserSelect):
        if interaction.user != self.owner:
            await interaction.response.send_message("Only the owner of the channel can change this!", ephemeral=True)
            return

        added_users = []
        for target_member in select.values:
            if target_member == self.owner or target_member.bot:
                continue
            await self.channel.set_permissions(target_member, connect=True, view_channel=True)
            added_users.append(target_member.mention)

        if added_users:
            await interaction.response.send_message(
                f"✅ {', '.join(added_users)} have now been granted access to the channel.",
                ephemeral=True
            )
        else:
            await interaction.response.send_message("Could not change permissions for the selected user(s).", ephemeral=True)

    # 4. This is for stopping specific users from joining the channel.
    @discord.ui.select(
        cls=UserSelect,
        placeholder="🚫 Choose user(s) to block...",
        min_values=1,
        max_values=10
    )
    async def block_user_select(self, interaction: discord.Interaction, select: UserSelect):
        if interaction.user != self.owner:
            await interaction.response.send_message("Only the owner of the channel can change this!", ephemeral=True)
            return
        
        blocked_users = []
        for target_member in select.values:
            if target_member == self.owner or target_member.bot:
                continue
            await self.channel.set_permissions(target_member, connect=False)
            if target_member in self.channel.members:
                await target_member.move_to(None)
            blocked_users.append(target_member.mention)

        if blocked_users:
            await interaction.response.send_message(
                f"🚫 {', '.join(blocked_users)} are now blocked from the channel.",
                ephemeral=True
            )
        else:
            await interaction.response.send_message("Could not block the selected user(s).", ephemeral=True)

#This class is used to create the temporary voice channel when someone joins the "Join to create"-channel.
class JoinToCreate(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.active_channels = {}

    @commands.Cog.listener()
    async def on_voice_state_update(self, member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):
        config = bot_config.get_config()
        trigger_channel_id = bot_config.get_id("jtc_trigger_channel_id")
        category_id = bot_config.get_id("jtc_category_id")
        admin_role_id = bot_config.get_id("jtc_admin_role_id")

        if (
            config["jtc_enabled"]
            and trigger_channel_id
            and after.channel
            and after.channel.id == trigger_channel_id
        ):
            guild = member.guild
            category = guild.get_channel(category_id) if category_id else None
            omega_role = guild.get_role(admin_role_id) if admin_role_id else None

            channel_name = f"🔊│ {member.display_name}'s rom"

            try:
                # Sets permissions for the new channel.
                overwrites = {
                    guild.default_role: discord.PermissionOverwrite(connect=False),
                    member: discord.PermissionOverwrite(connect=True, manage_channels=True, move_members=True, view_channel=True),
                    guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, embed_links=True, connect=True, manage_channels=True, move_members=True)
                }

                # Grant Omega Admin role permission to join regardless
                if omega_role:
                    overwrites[omega_role] = discord.PermissionOverwrite(connect=True, view_channel=True)
                
                new_channel = await guild.create_voice_channel(
                    name=channel_name,
                    category=category,
                    overwrites=overwrites
                )

                if not member.voice or member.voice.channel != after.channel:
                    await new_channel.delete(reason="User left before the channel was ready.")
                    return

                await member.move_to(new_channel)
                self.active_channels[new_channel.id] = member.id
                bot_stats.session["temp_rooms_created"] += 1

                #The text that pops up where it tells you what you can do with the channel.
                embed = discord.Embed(
                    title=f"Welcome to your temporary channel, {member.display_name}!",
                    description=(
                        f"Hi {member.mention}! Your room has started **locked** for others "
                        "(members with the **Omega Admin** role can always join).\n\n"
                        "• **Privacy**: Open the room for everyone, or keep it private.\n"
                        "• **User Limit**: Set the maximum number of people.\n"
                        "• **Select Users**: Search and select up to 10 users at a time to grant access or block."
                    ),
                    color=discord.Color.blue()
                )
                view = ChannelControlView(new_channel, member)
                
                try:
                    await new_channel.send(content=f"{member.mention}", embed=embed, view=view)
                except Exception as e:
                    print(f"Could not send control panel: {e}")

            except Exception as e:
                print(f"Error creating voice channel: {e}")

        if before.channel and before.channel.id in self.active_channels:
            if len(before.channel.members) == 0:
                try:
                    await before.channel.delete(reason="Empty temporary voice channel.")
                except discord.HTTPException:
                    pass
                finally:
                    self.active_channels.pop(before.channel.id, None)

async def setup(bot):
    await bot.add_cog(JoinToCreate(bot))