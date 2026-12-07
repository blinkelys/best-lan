import discord
from discord import app_commands
from discord.ext import commands

TICKET_CREATE_CHANNEL_ID = 1574334591446286347
ADMIN_CHANNEL_ID = 1574338801113763911

class TicketModal(discord.ui.Modal, title="Create Support Ticket"):
    #This is where you put the title of what the problem is.
    ticket_title = discord.ui.TextInput(
        label="Ticket Title",
        style=discord.TextStyle.short,
        placeholder="Enter a brief title for your ticket...",
        required=True,
        max_length=100
    )
    
    #this is the field for the user to describe their problem.
    problem_input = discord.ui.TextInput(
        label="What is your problem?",
        style=discord.TextStyle.paragraph,
        placeholder="Describe your problem here...",
        required=True,
        max_length=1000
    )

    def __init__(self, admin_channel: discord.TextChannel):
        super().__init__()
        self.admin_channel = admin_channel

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.send_message(
            "✅ Your ticket has been submitted to the admins! They will look into it soon.",
            ephemeral=True
        )

        # Create an embed to send to the staff channel with the ticket details
        embed = discord.Embed(
            title=f"🎫 {self.ticket_title.value}",
            description=self.problem_input.value,
            color=discord.Color.greyple()
        )
        embed.set_author(name=str(interaction.user), icon_url=interaction.user.display_avatar.url)
        embed.add_field(name="User", value=interaction.user.mention, inline=False)
        embed.set_footer(text=f"User ID: {interaction.user.id}")

        # sends the embed to the admins chat where they can solve the problem.
        view = TicketAdminView()
        try:
            await self.admin_channel.send(embed=embed, view=view)
        except Exception as e:
            print(f"Could not send ticket to admin channel: {e}")


#This class is used to make the ticket system better for the admins to use.
class TicketAdminView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)  # Persistent view

    @discord.ui.button(label="Mark as Resolved", style=discord.ButtonStyle.green, emoji="✅", custom_id="persistent_ticket:resolve")
    async def resolve_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = interaction.message.embeds[0]
        #Updates the embed to show that the ticket has been resolved.
        embed.color = discord.Color.green()
        if not embed.title.startswith("[Solved]"):
            embed.title = f"[Solved] {embed.title}"

        #Deactivates the button so it can't be pressed again.
        button.disabled = True
        button.label = "Resolved"
        button.style = discord.ButtonStyle.secondary

        await interaction.response.edit_message(embed=embed, view=self)
        await interaction.followup.send(f"The ticket has been marked as resolved by {interaction.user.mention}.", ephemeral=True)


class TicketButtonView(discord.ui.View):
    def __init__(self, bot):
        super().__init__(timeout=None)
        self.bot = bot

    @discord.ui.button(label="Create Ticket", style=discord.ButtonStyle.primary, emoji="🎫", custom_id="persistent_ticket:create")
    async def create_ticket_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        admin_channel = self.bot.get_channel(ADMIN_CHANNEL_ID)
        if not admin_channel:
            await interaction.response.send_message(
                "Ticket system is currently misconfigured. Please contact an administrator.",
                ephemeral=True
            )
            return

        modal = TicketModal(admin_channel)
        await interaction.response.send_modal(modal)


class Tickets(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.bot.add_view(TicketButtonView(bot))
        self.bot.add_view(TicketAdminView())

    @commands.Cog.listener()
    async def on_ready(self):
        print("Ticket system loaded successfully.")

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
            description="Click the button below to create a support ticket and describe your issue. Our admins can also help you in chat if they are online, and its a smaller problem",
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