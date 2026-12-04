import discord
from discord import app_commands
from discord.ext import commands

#These are the channels where stuff will happen.
TICKET_CREATE_CHANNEL_ID = 1574334591446286347
ADMIN_CHANNEL_ID = 1574338801113763911

#This class is used to create a modal for users to submit their support tickets.
class TicketModal(discord.ui.Modal, title="Create Support Ticket"):
    problem_input = discord.ui.TextInput(
        label="What is your problem?",
        style=discord.TextStyle.paragraph,
        placeholder="Describe your issue here...",
        required=True,
        max_length=1000
    )

    def __init__(self, staff_channel: discord.TextChannel):
        super().__init__()
        self.staff_channel = staff_channel

    async def on_submit(self, interaction: discord.Interaction):
        # Send a confirmation to the user
        await interaction.response.send_message(
            "✅ Your ticket has been submitted to the staff! They will look into it soon.",
            ephemeral=True
        )

        # Create an embed for the staff channel containing the user's problem
        embed = discord.Embed(
            title="New Support Ticket",
            description=self.problem_input.value,
            color=discord.Color.green()
        )
        embed.set_author(name=str(interaction.user), icon_url=interaction.user.display_avatar.url)
        embed.add_field(name="User", value=interaction.user.mention, inline=False)
        embed.set_footer(text=f"User ID: {interaction.user.id}")

        # Forward the ticket to the internal staff channel
        try:
            await self.staff_channel.send(embed=embed)
        except Exception as e:
            print(f"Could not send ticket to staff channel: {e}")


class TicketButtonView(discord.ui.View):
    def __init__(self, bot):
        super().__init__(timeout=None)  # Persistent view so it works even if bot restarts
        self.bot = bot

    @discord.ui.button(label="Create Ticket", style=discord.ButtonStyle.primary, emoji="🎫", custom_id="persistent_ticket:create")
    async def create_ticket_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        staff_channel = self.bot.get_channel(ADMIN_CHANNEL_ID)
        if not staff_channel:
            await interaction.response.send_message(
                "Ticket system is currently misconfigured. Please contact an administrator.",
                ephemeral=True
            )
            return

        # Open the modal/form for the user to type their problem right away
        modal = TicketModal(staff_channel)
        await interaction.response.send_modal(modal)


class Tickets(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        # Register the persistent view so the button stays active when bot reboots
        self.bot.add_view(TicketButtonView(bot))

    @commands.Cog.listener()
    async def on_ready(self):
        print("Ticket system loaded successfully.")

    # Slash command for an admin to post the persistent button message in the specified channel
    @app_commands.command(
        name="setup_tickets",
        description="Deploy the persistent ticket creation panel"
    )
    @app_commands.checks.has_permissions(administrator=True)
    async def setup_tickets(self, interaction: discord.Interaction):
        channel = self.bot.get_channel(TICKET_CREATE_CHANNEL_ID)
        if not channel:
            await interaction.response.send_message(
                "Could not find the ticket create channel. Check TICKET_CREATE_CHANNEL_ID.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="Support Tickets",
            description="Click the button below to create a support ticket and describe your issue.",
            color=discord.Color.blue()
        )
        view = TicketButtonView(self.bot)
        await channel.send(embed=embed, view=view)
        
        await interaction.response.send_message(
            f"Ticket panel successfully sent to {channel.mention}!",
            ephemeral=True
        )

    @setup_tickets.error
    async def setup_tickets_error(self, interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.MissingPermissions):
            await interaction.response.send_message(
                "You do not have permission to use this command! (Administrator required)",
                ephemeral=True
            )

async def setup(bot):
    await bot.add_cog(Tickets(bot))