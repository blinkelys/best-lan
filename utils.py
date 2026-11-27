
import os
import asyncio

from discord.ext import commands


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
COGS_DIR = os.path.join(BASE_DIR, "cogs")

update_lock = asyncio.Lock()


async def get_cogs():
    if not os.path.isdir(COGS_DIR):
        return []

    return sorted(
        f"cogs.{file[:-3]}"
        for file in os.listdir(COGS_DIR)
        if file.endswith(".py") and not file.startswith("_")
    )


async def reload_cogs(bot: commands.Bot):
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

    try:
        synced = await bot.tree.sync()
        results.append(f"🔄 Synced {len(synced)} slash commands")
    except Exception as error:
        print(f"Command sync failed: {error}", flush=True)
        results.append("❌ Slash command sync failed")

    return results or ["No cogs found."]


def register_update_command(bot: commands.Bot):
    @bot.hybrid_command(
        name="reload",
        description="Reload all cogs"
    )
    @commands.is_owner()
    async def reload(ctx):
        results = await reload_cogs(bot)
        await ctx.send(
            "\n".join(results),
            ephemeral=ctx.interaction is not None
        )


@commands.command(name="update")
@commands.is_owner()
@commands.guild_only()
async def update(ctx):
    if update_lock.locked():
        await ctx.send("En oppdatering pågår allerede.")
        return

    async with update_lock:
        await ctx.send("Sjekker etter oppdateringer på GitHub …")

        env = os.environ.copy()
        env["GIT_TERMINAL_PROMPT"] = "0"
        env["GIT_SSH_COMMAND"] = "ssh -o BatchMode=yes"

        async def run_git(*args):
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

        try:
            old_commit = await run_git("rev-parse", "HEAD")
            await run_git("pull", "--ff-only")
            new_commit = await run_git("rev-parse", "HEAD")

            if old_commit == new_commit:
                await ctx.send(
                    "✅ Ingen nye oppdateringer. "
                    "Serveren har allerede siste versjon."
                )
                return

            changes = await run_git(
                "diff",
                "--name-status",
                "--no-renames",
                old_commit,
                new_commit,
                "--",
            )

        except asyncio.TimeoutError:
            await ctx.send(
                "❌ Git-operasjonen tok for lang tid og ble avbrutt."
            )
            return

        except (RuntimeError, OSError) as error:
            print(f"Git update failed: {error}", flush=True)
            await ctx.send(
                "❌ Oppdateringen feilet. Se serverloggen."
            )
            return

        await ctx.send(
            f"✅ Oppdatert fra `{old_commit[:7]}` "
            f"til `{new_commit[:7]}`."
        )

        if not changes:
            await ctx.send(
                "Nye commits ble hentet, men filinnholdet er uendret."
            )
            return

        labels = {
            "A": "➕ Lagt til",
            "M": "✏️ Endret",
            "D": "🗑️ Slettet",
            "T": "🔄 Endret filtype",
        }

        for line in changes.splitlines():
            status, path = line.split("\t", 1)
            label = labels.get(status, status)

            safe_path = path.replace("`", "'").replace("@", "@\u200b")
            await ctx.send(f"{label}: `{safe_path[:1500]}`")

        await ctx.send("🔄 Laster inn cogs ...")

        results = await reload_cogs(ctx.bot)
        await ctx.send("\n".join(results))

        await ctx.send(
            "Oppdateringen er fullført. "
            "Endringer i startfilen, utils.py eller avhengigheter "
            "kan kreve restart eller manuell installasjon."
        )


@update.error
async def update_error(ctx, error):
    print(f"Feil i update: {type(error).__name__}: {error}", flush=True)

    if isinstance(error, commands.NotOwner):
        await ctx.send(
            "Denne kommandoen er bare tilgjengelig for botens eier."
        )
    else:
        await ctx.send("Kommandoen feilet. Se serverloggen.")


async def setup_bot(bot: commands.Bot):
    register_update_command(bot)
    bot.add_command(update)

    print("Loading cogs...", flush=True)

    results = await reload_cogs(bot)

    for result in results:
        print(result, flush=True)

    print("Bot setup complete.", flush=True)
