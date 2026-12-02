"""In-memory statistics shown in the admin panel.

Kept in a plain module (not a cog) so the data survives /reload.
Data is reset when the bot process restarts.
"""

import time
from collections import Counter, deque
from datetime import datetime, timezone

MAX_EVENTS = 50

started_at = time.time()
command_usage = Counter()
events = deque(maxlen=MAX_EVENTS)


def record_event(event: str, detail: str = ""):
    events.appendleft({
        "event": event,
        "detail": detail,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })


def record_command(name: str, guild_name: str | None):
    command_usage[name] += 1
    record_event("Command executed", f"/{name} · {guild_name or 'Direct message'}")
