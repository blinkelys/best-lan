import os
import asyncio

import discord
from discord import app_commands
from discord.ext import commands


async def get_cogs():
    """Gets all cog extensions in the cogs directory."""
    cogs_dir = os.path.join(os.path.dirname(__file__), "cogs")
    cogs = []
    for file in os.listdir(cogs_dir):
        if file.endswith('.py') and not file.startswith('_'):
            cogs.append(f"cogs.{file[:-3]}")
    return cogs


def register_update_command(bot):
    @bot.hybrid_command(name="reload", description="Reload all loaded cogs")
    @commands.is_owner()
    async def update(ctx):
        extensions = sorted(name for name in bot.extensions if name.startswith("cogs."))
        results = []

        # Load any new cogs that were added since startup, reload the rest.
        for extension in await get_cogs():
            if extension not in extensions:
                extensions.append(extension)

        for extension in extensions:
            try:
                if extension in bot.extensions:
                    await bot.reload_extension(extension)
                else:
                    await bot.load_extension(extension)
            except commands.ExtensionNotFound:
                # Cog file was removed or renamed.
                if extension in bot.extensions:
                    await bot.unload_extension(extension)
                results.append(f"🗑️ {extension}: unloaded (file not found)")
            except Exception as error:
                print(f"Failed to reload {extension}: {type(error).__name__}: {error}")
                results.append(f"❌ {extension}: reload failed (see bot console)")
            else:
                results.append(f"✅ {extension}: reloaded")

        if not results:
            results.append("No loaded cogs to reload.")

        try:
            synced = await bot.tree.sync()
            results.append(f"🔄 Synced {len(synced)} slash commands")
        except Exception as error:
            results.append(f"❌ Slash command sync failed: {error}")

        await ctx.send("\n".join(results), ephemeral=ctx.interaction is not None)

update_lock = asyncio.Lock()


async def get_cogs():
    if not os.path.isdir(COGS_DIR):
        return []

    return sorted(
        f"cogs.{file[:-3]}"
        for file in os.listdir(COGS_DIR)
        if file.endswith(".py") and not file.startswith("_")
    )


async def reload_cogs(bot: commands.Bot, sync: bool = True):
    current_files = set(await get_cogs())

    loaded_extensions = {
        name for name in bot.extensions
        if name.startswith("cogs.")
    }

    results = []

    for extension in sorted(loaded_extensions - current_files):
        try:
            await bot.unload_extension(extension)
            results.append(f"🗑️ {extension}: unloaded")
        except Exception as error:
            print(f"Failed to unload {extension}: {error}", flush=True)
            results.append(f"❌ {extension}: unload failed")

    for extension in sorted(current_files):
        try:
            if extension in bot.extensions:
                await bot.reload_extension(extension)
                results.append(f"✅ {extension}: reloaded")
            else:
                await bot.load_extension(extension)
                results.append(f"➕ {extension}: loaded")

        except Exception as error:
            print(f"Failed to load {extension}: {error}", flush=True)
            results.append(f"❌ {extension}: failed")

    # Syncing needs the bot to be logged in. At startup, setup_hook in
    # bot.py syncs instead, so sync=False is passed from setup_bot.
    if not sync:
        return results or ["No cogs found."]

    try:
        synced = await bot.tree.sync()
        results.append(f"🔄 Synced {len(synced)} slash commands")
    except Exception as error:
        print(f"Command sync failed: {error}", flush=True)
        results.append("❌ Slash command sync failed")

    return results or ["No cogs found."]


MAX_MESSAGE_LENGTH = 1900


def owner_only():
    """App command check: only the bot owner may run the command."""
    async def predicate(interaction: discord.Interaction) -> bool:
        if await interaction.client.is_owner(interaction.user):
            return True
        raise app_commands.CheckFailure("not owner")

    return app_commands.check(predicate)


def chunk_lines(lines):
    """Split lines into messages that fit within Discord's 2000 character limit."""
    chunks, current = [], ""
    for line in lines:
        line = line[:MAX_MESSAGE_LENGTH]
        if current and len(current) + len(line) + 1 > MAX_MESSAGE_LENGTH:
            chunks.append(current)
            current = ""
        current = f"{current}\n{line}" if current else line
    if current:
        chunks.append(current)
    return chunks


async def send_lines(interaction: discord.Interaction, lines):
    """Send lines as ephemeral follow-ups (the interaction must be deferred)."""
    for chunk in chunk_lines(lines):
        await interaction.followup.send(chunk, ephemeral=True)


async def run_git(*args):
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_SSH_COMMAND"] = "ssh -o BatchMode=yes"

    process = await asyncio.create_subprocess_exec(
        "/usr/bin/git",
        "-C",
        BASE_DIR,
        *args,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        env=env,
    )

    try:
        stdout, stderr = await asyncio.wait_for(
            process.communicate(),
            timeout=60,
        )
    except asyncio.TimeoutError:
        if process.returncode is None:
            process.kill()
        await process.communicate()
        raise

    output = stdout.decode(errors="replace").strip()
    errors = stderr.decode(errors="replace").strip()

    print(
        f"Git {args}: exit={process.returncode}\n"
        f"{output}\n{errors}",
        flush=True,
    )

    if process.returncode != 0:
        raise RuntimeError(f"Git command failed: {args}")

    return output


@app_commands.command(name="reload", description="Reload all cogs")
@owner_only()
async def reload(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True, thinking=True)
    results = await reload_cogs(interaction.client)
    await send_lines(interaction, results)


@app_commands.command(name="update", description="Pull the latest version from GitHub and reload cogs")
@app_commands.guild_only()
@owner_only()
async def update(interaction: discord.Interaction):
    if update_lock.locked():
        await interaction.response.send_message(
            "En oppdatering pågår allerede.", ephemeral=True
        )
        return

    # Git can take a while; defer so the interaction doesn't time out (3 s).
    await interaction.response.defer(ephemeral=True, thinking=True)

    async with update_lock:
        try:
            # Finn versjonen som ligger på serveren før oppdateringen.
            old_commit = await run_git("rev-parse", "HEAD")

            await run_git("pull", "--ff-only")

            # Finn versjonen etter oppdateringen.
            new_commit = await run_git("rev-parse", "HEAD")

            if old_commit == new_commit:
                await interaction.followup.send(
                    "✅ Ingen nye oppdateringer. "
                    "Serveren har allerede siste versjon.",
                    ephemeral=True,
                )
                return

            # Sammenlign filene i gammel og ny versjon.
            changes = await run_git(
                "diff",
                "--name-status",
                "--no-renames",
                old_commit,
                new_commit,
                "--",
            )

        except asyncio.TimeoutError:
            await interaction.followup.send(
                "❌ Git-operasjonen tok for lang tid og ble avbrutt.",
                ephemeral=True,
            )
            return

        except (RuntimeError, OSError) as error:
            print(f"Git update failed: {error}", flush=True)
            await interaction.followup.send(
                "❌ Oppdateringen feilet. Se serverloggen.",
                ephemeral=True,
            )
            return

        lines = [f"✅ Oppdatert fra `{old_commit[:7]}` til `{new_commit[:7]}`."]

        labels = {
            "A": "➕ Lagt til",
            "M": "✏️ Endret",
            "D": "🗑️ Slettet",
            "T": "🔄 Endret filtype",
        }

        if not changes:
            lines.append("Nye commits ble hentet, men filinnholdet er uendret.")
        else:
            for line in changes.splitlines():
                status, path = line.split("\t", 1)
                label = labels.get(status, status)
                safe_path = path.replace("`", "'").replace("@", "@\u200b")
                lines.append(f"{label}: `{safe_path}`")

            lines.append("")
            lines.append("🔄 Laster inn cogs ...")
            lines.extend(await reload_cogs(interaction.client))
            lines.append(
                "Oppdateringen er fullført. "
                "Endringer i startfilen, utils.py eller avhengigheter "
                "kan kreve restart eller manuell installasjon."
            )

        await send_lines(interaction, lines)


async def on_app_command_error(
    interaction: discord.Interaction, error: app_commands.AppCommandError
):
    if isinstance(error, app_commands.CheckFailure):
        message = "Denne kommandoen er bare tilgjengelig for botens eier."
    else:
        command = interaction.command.name if interaction.command else "?"
        print(f"Feil i /{command}: {type(error).__name__}: {error}", flush=True)
        message = "Kommandoen feilet. Se serverloggen."

    if interaction.response.is_done():
        await interaction.followup.send(message, ephemeral=True)
    else:
        await interaction.response.send_message(message, ephemeral=True)


async def setup_bot(bot: commands.Bot):
    bot.tree.add_command(reload)
    bot.tree.add_command(update)
    bot.tree.on_error = on_app_command_error

    print("Loading cogs...", flush=True)

    # Don't sync here: the bot isn't logged in yet. setup_hook syncs.
    results = await reload_cogs(bot, sync=False)

    for result in results:
        print(result, flush=True)

    print("Bot setup complete.", flush=True)
