"""Internal HTTP API that the admin panel backend (api/) reads bot data from.

The server only starts when BOT_API_TOKEN is set (at least 32 characters).
Every request must send "Authorization: Bearer <BOT_API_TOKEN>". The API is
meant for the internal Docker network / localhost only: never publish its
port to the internet.
"""

import hmac
import os
import time
from datetime import datetime, timedelta, timezone

import discord
from aiohttp import web
from discord import app_commands
from discord.ext import commands

import bot_config
import bot_stats

MIN_TOKEN_LENGTH = 32
TOP_COMMANDS = 5


def _id(value):
    return str(value) if value is not None else None


def serialize_command(command, prefix=""):
    """Flatten an app command (or group) into a list of dicts."""
    if isinstance(command, app_commands.Group):
        result = []
        for child in command.commands:
            result.extend(serialize_command(child))
        return result

    if isinstance(command, app_commands.ContextMenu):
        return [{
            "name": command.name,
            "description": "",
            "type": "context_menu",
            "guild_only": command.guild_only,
            "cog": None,
            "options": [],
            "uses": bot_stats.command_usage.get(command.qualified_name, 0),
        }]

    binding = getattr(command, "binding", None)
    return [{
        "name": command.qualified_name,
        "description": command.description,
        "type": "slash",
        "guild_only": command.guild_only,
        "cog": type(binding).__name__ if binding else None,
        "options": [
            {
                "name": parameter.name,
                "description": parameter.description,
                "required": parameter.required,
                "type": parameter.type.name,
            }
            for parameter in command.parameters
        ],
        "uses": bot_stats.command_usage.get(command.qualified_name, 0),
    }]


class AdminApi(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.runner: web.AppRunner | None = None
        self.token = os.environ.get("BOT_API_TOKEN", "")

    async def cog_load(self):
        if len(self.token) < MIN_TOKEN_LENGTH:
            print(
                f"Admin API disabled: BOT_API_TOKEN must be at least {MIN_TOKEN_LENGTH} characters.",
                flush=True,
            )
            return

        host = os.environ.get("BOT_API_HOST", "127.0.0.1")
        port = int(os.environ.get("BOT_API_PORT", "8000"))

        app = web.Application(
            middlewares=[self.auth_middleware],
            client_max_size=64 * 1024,
        )
        app.add_routes([
            web.get("/status", self.get_status),
            web.get("/server", self.get_server),
            web.get("/commands", self.get_commands),
            web.get("/activity", self.get_activity),
            web.get("/config", self.get_config),
            web.put("/config", self.put_config),
        ])

        self.runner = web.AppRunner(app, access_log=None)
        await self.runner.setup()
        await web.TCPSite(self.runner, host, port).start()
        print(f"Admin API listening on {host}:{port}", flush=True)

    async def cog_unload(self):
        if self.runner:
            await self.runner.cleanup()
            self.runner = None

    @web.middleware
    async def auth_middleware(self, request: web.Request, handler):
        header = request.headers.get("Authorization", "")
        expected = f"Bearer {self.token}"
        # Constant-time compare so the token can't be guessed by timing.
        if not hmac.compare_digest(header.encode(), expected.encode()):
            return web.json_response({"message": "Unauthorized"}, status=401)
        return await handler(request)

    # GET /status
    async def get_status(self, request: web.Request):
        bot = self.bot
        ready = bot.is_ready()
        user = bot.user

        return web.json_response({
            "online": ready,
            "user": {
                "id": _id(user.id),
                "name": user.name,
                "avatar_url": user.display_avatar.url,
            } if user else None,
            "latency_ms": round(bot.latency * 1000) if ready else None,
            "started_at": bot_stats.started_at,
            "uptime_seconds": round(time.time() - bot_stats.started_at),
            "guild_count": len(bot.guilds),
            "member_count": sum(guild.member_count or 0 for guild in bot.guilds),
            "commands_used": sum(bot_stats.command_usage.values()),
            "cogs": sorted(bot.cogs),
        })

    # GET /server
    async def get_server(self, request: web.Request):
        """Live stats for the server the bot runs in (the bot is single-server)."""
        guild = self.bot.guilds[0] if self.bot.guilds else None
        if guild is None:
            return web.json_response(None)

        now = datetime.now(timezone.utc)
        midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_ago = now - timedelta(days=7)

        humans = [m for m in guild.members if not m.bot]
        joined = [m.joined_at for m in humans if m.joined_at]

        voice_channels = []
        for channel in guild.voice_channels:
            members = [m for m in channel.members if not m.bot]
            if members:
                voice_channels.append({
                    "id": _id(channel.id),
                    "name": channel.name,
                    "members": [
                        {"name": m.display_name, "avatar_url": m.display_avatar.url}
                        for m in members
                    ],
                })
        voice_channels.sort(key=lambda c: len(c["members"]), reverse=True)

        jtc = self.bot.get_cog("JoinToCreate")

        return web.json_response({
            "name": guild.name,
            "icon_url": guild.icon.url if guild.icon else None,
            "members": {
                "total": guild.member_count or len(guild.members),
                "humans": len(humans),
                "bots": len(guild.members) - len(humans),
                # Needs the presence intent; without it everyone shows as offline.
                "online": sum(1 for m in humans if m.status != discord.Status.offline),
                "in_voice": sum(len(c["members"]) for c in voice_channels),
            },
            "new_members": {
                "today": sum(1 for d in joined if d >= midnight),
                "week": sum(1 for d in joined if d >= week_ago),
            },
            "text_channel_count": len(guild.text_channels),
            "voice_channel_count": len(guild.voice_channels),
            "role_count": len(guild.roles),
            "temp_rooms_active": len(jtc.active_channels) if jtc else 0,
            "voice_channels": voice_channels,
            "top_commands": [
                {"name": name, "uses": uses}
                for name, uses in bot_stats.command_usage.most_common(TOP_COMMANDS)
            ],
            "session": {
                "member_joins": bot_stats.session["member_joins"],
                "member_leaves": bot_stats.session["member_leaves"],
                "temp_rooms_created": bot_stats.session["temp_rooms_created"],
            },
        })

    # GET /commands
    async def get_commands(self, request: web.Request):
        result = []
        for command in self.bot.tree.get_commands():
            result.extend(serialize_command(command))
        result.sort(key=lambda c: c["name"])
        return web.json_response(result)

    # GET /activity
    async def get_activity(self, request: web.Request):
        return web.json_response(list(bot_stats.events))

    def config_options(self):
        """Channels and roles the admin panel can choose from."""
        options = {
            "text_channels": [],
            "voice_channels": [],
            "categories": [],
            "roles": [],
        }

        for guild in self.bot.guilds:
            for channel in guild.text_channels:
                options["text_channels"].append(
                    {"id": _id(channel.id), "name": f"#{channel.name}", "guild": guild.name}
                )
            for channel in guild.voice_channels:
                options["voice_channels"].append(
                    {"id": _id(channel.id), "name": channel.name, "guild": guild.name}
                )
            for category in guild.categories:
                options["categories"].append(
                    {"id": _id(category.id), "name": category.name, "guild": guild.name}
                )
            for role in reversed(guild.roles):
                if role.is_default() or role.managed:
                    continue
                options["roles"].append(
                    {"id": _id(role.id), "name": f"@{role.name}", "guild": guild.name}
                )

        return options

    # GET /config
    async def get_config(self, request: web.Request):
        return web.json_response({
            "config": bot_config.get_config(),
            "options": self.config_options(),
        })

    def check_ids_exist(self, update):
        """Make sure IDs point to a channel/role of the right type."""
        expected = {
            "welcome_channel_id": discord.TextChannel,
            "jtc_trigger_channel_id": discord.VoiceChannel,
            "jtc_category_id": discord.CategoryChannel,
        }

        for key, kind in expected.items():
            value = update.get(key)
            if value and not isinstance(self.bot.get_channel(int(value)), kind):
                raise ValueError(f"{key} is not a valid {kind.__name__}")

        role_id = update.get("jtc_admin_role_id")
        if role_id and not any(g.get_role(int(role_id)) for g in self.bot.guilds):
            raise ValueError("jtc_admin_role_id is not a valid role")

    # PUT /config
    async def put_config(self, request: web.Request):
        try:
            body = await request.json()
        except ValueError:
            return web.json_response({"message": "Invalid JSON"}, status=400)

        try:
            cleaned = bot_config.validate_update(body)
            if self.bot.is_ready():
                self.check_ids_exist(cleaned)
            config = bot_config.update_config(cleaned)
        except ValueError as error:
            return web.json_response({"message": str(error)}, status=400)

        bot_stats.record_event("Configuration updated", ", ".join(sorted(cleaned)) or "No changes")
        return web.json_response({"config": config})


async def setup(bot):
    await bot.add_cog(AdminApi(bot))
