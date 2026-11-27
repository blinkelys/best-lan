import discord
from discord.ext import commands
from discord.ui import View, Select, UserSelect

# --- KONFIGURASJON ---
TRIGGER_CHANNEL_ID = 1575416554013724672  # ID-en til "Join to create"-kanalen
CATEGORY_ID = 1574333483277353022        # ID-en til kategorien der rommene opprettes


class ChannelControlView(View):
    def __init__(self, channel: discord.VoiceChannel, owner: discord.Member):
        super().__init__(timeout=None)
        self.channel = channel
        self.owner = owner

    # 1. Personvern (Åpen / Privat)
    @discord.ui.select(
        placeholder="Velg personvern for kanalen",
        options=[
            discord.SelectOption(label="Åpen (Alle kan joine)", value="open", emoji="🔓"),
            discord.SelectOption(label="Privat (Låst for andre)", value="private", emoji="🔒"),
        ]
    )
    async def privacy_select(self, interaction: discord.Interaction, select: Select):
        if interaction.user != self.owner:
            await interaction.response.send_message("Bare eieren av kanalen kan endre dette!", ephemeral=True)
            return

        overwrite = self.channel.overwrites_for(interaction.guild.default_role)
        if select.values[0] == "private":
            overwrite.connect = False
            await self.channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)
            await interaction.response.send_message("Kanalen er nå satt til **Privat** 🔒.", ephemeral=True)
        else:
            overwrite.connect = True
            await self.channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)
            await interaction.response.send_message("Kanalen er nå satt til **Åpen** 🔓.", ephemeral=True)

    # 2. Brukergrense (Limit)
    @discord.ui.select(
        placeholder="Velg person-grense",
        options=[
            discord.SelectOption(label="Ingen grense (OFF)", value="0"),
            discord.SelectOption(label="2 brukere", value="2"),
            discord.SelectOption(label="5 brukere", value="5"),
            discord.SelectOption(label="10 brukere", value="10"),
        ]
    )
    async def limit_select(self, interaction: discord.Interaction, select: Select):
        if interaction.user != self.owner:
            await interaction.response.send_message("Bare eieren av kanalen kan endre dette!", ephemeral=True)
            return
        
        limit = int(select.values[0])
        await self.channel.edit(user_limit=limit)
        limit_text = str(limit) if limit > 0 else "Ubegrenset"
        await interaction.response.send_message(f"Brukergrense satt til: **{limit_text}**", ephemeral=True)

    # 3. Søkbar bruker-velger for å GI TILGANG
    @discord.ui.select(
        cls=UserSelect,
        placeholder="➕ Velg person(er) som får bli med...",
        min_values=1,
        max_values=5
    )
    async def allow_user_select(self, interaction: discord.Interaction, select: UserSelect):
        if interaction.user != self.owner:
            await interaction.response.send_message("Bare eieren av kanalen kan gjøre dette!", ephemeral=True)
            return

        added_users = []
        for target_member in select.values:
            if target_member == self.owner or target_member.bot:
                continue
            await self.channel.set_permissions(target_member, connect=True, view_channel=True)
            added_users.append(target_member.mention)

        if added_users:
            await interaction.response.send_message(
                f"✅ {', '.join(added_users)} har nå fått tilgang til å bli med i kanalen.",
                ephemeral=True
            )
        else:
            await interaction.response.send_message("Kunne ikke endre tilgang for valgte bruker(e).", ephemeral=True)

    # 4. Søkbar bruker-velger for å BLOKKERE / KASTE UT
    @discord.ui.select(
        cls=UserSelect,
        placeholder="🚫 Velg person(er) som skal blokkeres...",
        min_values=1,
        max_values=5
    )
    async def block_user_select(self, interaction: discord.Interaction, select: UserSelect):
        if interaction.user != self.owner:
            await interaction.response.send_message("Bare eieren av kanalen kan gjøre dette!", ephemeral=True)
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
                f"🚫 {', '.join(blocked_users)} er nå blokkert fra kanalen.",
                ephemeral=True
            )
        else:
            await interaction.response.send_message("Kunne ikke blokkere valgte bruker(e).", ephemeral=True)


class JoinToCreate(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.active_channels = {}

    @commands.Cog.listener()
    async def on_voice_state_update(self, member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):
        if after.channel and after.channel.id == TRIGGER_CHANNEL_ID:
            guild = member.guild
            category = guild.get_channel(CATEGORY_ID) if CATEGORY_ID else None

            channel_name = f"🔊│ {member.display_name}'s rom"

            try:
                # Starter STENGT for alle andre
                overwrites = {
                    guild.default_role: discord.PermissionOverwrite(connect=False),
                    member: discord.PermissionOverwrite(connect=True, manage_channels=True, move_members=True, view_channel=True),
                    guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, embed_links=True, connect=True, manage_channels=True, move_members=True)
                }
                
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

                embed = discord.Embed(
                    title=f"Velkommen til din midlertidige kanal, {member.display_name}!",
                    description=(
                        f"Hei {member.mention}! Rommet ditt har startet **låst** for andre.\n\n"
                        "• **Personvern**: Åpne rommet for alle, eller hold det privat.\n"
                        "• **Brukergrense**: Sett maks antall personer.\n"
                        "• **Velg personer**: Søk opp og velg opptil 5 personer om gangen for å gi tilgang eller blokkere."
                    ),
                    color=discord.Color.blue()
                )
                view = ChannelControlView(new_channel, member)
                
                try:
                    await new_channel.send(content=f"{member.mention}", embed=embed, view=view)
                except Exception as e:
                    print(f"Kunne ikke sende kontrollpanel: {e}")

            except Exception as e:
                print(f"Feil ved opprettelse av talekanal: {e}")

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