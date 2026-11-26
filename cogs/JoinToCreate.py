import discord
from discord.ext import commands
from discord.ui import View, Select, Button, Modal, TextInput

# --- KONFIGURASJON FOR DIN NYE SERVER ---
# Bytt ut disse med ID-ene fra din andre server:
TRIGGER_CHANNEL_ID = 1575416554013724672  # ID-en til "Join to create"-kanalen
CATEGORY_ID = 1574333483277353022        # ID-en til kategorien der rommene skal opprettes


class UserAccessModal(Modal):
    def __init__(self, channel: discord.VoiceChannel, allow: bool):
        title = "Gi tilgang til bruker" if allow else "Blokker bruker"
        super().__init__(title=title)
        self.channel = channel
        self.allow = allow

        self.user_input = TextInput(
            label="Brukernavn eller ID",
            placeholder="Skriv inn brukernavn (f.eks. brukernavn)...",
            required=True,
            max_length=50
        )
        self.add_item(self.user_input)

    async def on_submit(self, interaction: discord.Interaction):
        query = self.user_input.value.strip().lower()
        guild = interaction.guild
        target_member = None

        for member in guild.members:
            if (
                str(member.id) == query
                or member.name.lower() == query
                or member.display_name.lower() == query
            ):
                target_member = member
                break

        if not target_member:
            await interaction.response.send_message(
                f"Fant ingen på serveren som heter **{self.user_input.value}**.",
                ephemeral=True
            )
            return

        if target_member == interaction.user:
            await interaction.response.send_message("Du kan ikke endre tilgang for deg selv.", ephemeral=True)
            return

        if self.allow:
            await self.channel.set_permissions(target_member, connect=True, view_channel=True)
            await interaction.response.send_message(
                f"✅ {target_member.mention} har fått tilgang til kanalen.",
                ephemeral=True
            )
        else:
            await self.channel.set_permissions(target_member, connect=False)
            if target_member in self.channel.members:
                await target_member.move_to(None)
            await interaction.response.send_message(
                f"🚫 {target_member.mention} har blitt blokkert fra kanalen.",
                ephemeral=True
            )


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

    # 3. Knapp for å legge til bruker
    @discord.ui.button(label="Legg til bruker", style=discord.ButtonStyle.success, emoji="➕")
    async def allow_user_btn(self, interaction: discord.Interaction, button: Button):
        if interaction.user != self.owner:
            await interaction.response.send_message("Bare eieren kan gjøre dette!", ephemeral=True)
            return
        await interaction.response.send_modal(UserAccessModal(self.channel, allow=True))

    # 4. Knapp for å blokkere bruker
    @discord.ui.button(label="Blokker bruker", style=discord.ButtonStyle.danger, emoji="🚫")
    async def block_user_btn(self, interaction: discord.Interaction, button: Button):
        if interaction.user != self.owner:
            await interaction.response.send_message("Bare eieren kan gjøre dette!", ephemeral=True)
            return
        await interaction.response.send_modal(UserAccessModal(self.channel, allow=False))


class JoinToCreate(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.active_channels = {}

    @commands.Cog.listener()
    async def on_voice_state_update(self, member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):
        # 1. Sjekk om brukeren joinet trigger-kanalen
        if after.channel and after.channel.id == TRIGGER_CHANNEL_ID:
            guild = member.guild
            category = guild.get_channel(CATEGORY_ID) if CATEGORY_ID else None

            channel_name = f"🔊│ {member.display_name}'s rom"

            try:
                # Starter STENGT for alle andre (connect=False for default_role)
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

                # Sjekk rask utlogging (race condition)
                if not member.voice or member.voice.channel != after.channel:
                    await new_channel.delete(reason="User left before the channel was ready.")
                    return

                await member.move_to(new_channel)
                self.active_channels[new_channel.id] = member.id

                # Sender embed der den tagger eieren med {member.mention}
                embed = discord.Embed(
                    title=f"Velkommen til din midlertidige kanal, {member.display_name}!",
                    description=(
                        f"Hei {member.mention}! Rommet ditt har startet **låst** for andre.\n\n"
                        "• **Personvern**: Åpne rommet slik at andre kan joine fritt, eller hold det privat.\n"
                        "• **Brukergrense**: Sett maks antall personer.\n"
                        "• **Legg til / Blokker**: Gi spesifikke personer tilgang eller kast dem ut."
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

        # 2. Sjekk om kanalen blir tom og slett den
        if before.channel and before.channel.id in self.active_channels:
            if len(before.channel.members) == 0:
                try:
                    await before.channel.delete(reason="Empty temporary voice channel.")
                except discord.Exception:
                    pass
                finally:
                    self.active_channels.pop(before.channel.id, None)

async def setup(bot):
    await bot.add_cog(JoinToCreate(bot))