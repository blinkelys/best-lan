"""Sender en loggmelding til Discord for push- og pull request-hendelser.

Kjøres av GitHub Actions (.github/workflows/discord-log.yml). Bruker bare
standardbiblioteket, så workflowen trenger ikke installere avhengigheter.

Miljøvariabler:
    DISCORD_TOKEN       Bot-token (GitHub-secret).
    DISCORD_CHANNEL_ID  Kanalen meldingen sendes til.
    GITHUB_EVENT_NAME   Settes av GitHub Actions.
    GITHUB_EVENT_PATH   Settes av GitHub Actions (JSON med hendelsen).
"""

import json
import os
import sys
import urllib.error
import urllib.request

API_URL = "https://discord.com/api/v10/channels/{channel_id}/messages"
MAX_COMMITS = 10

COLORS = {
    "push": 0x5865F2,
    "opened": 0x57F287,
    "reopened": 0x57F287,
    "merged": 0x9B59B6,
    "closed": 0xED4245,
    "ready_for_review": 0xFEE75C,
}


def truncate(text, limit):
    """Kort ned tekst så den passer Discord sine grenser."""
    return text if len(text) <= limit else text[: limit - 1] + "…"


def clean(text, limit):
    """Kort ned tekst og hindre @everyone/@here og brukeromtaler."""
    return truncate((text or "").replace("@", "@\u200b"), limit)


def push_embed(event):
    repo = event["repository"]["full_name"]
    branch = event["ref"].removeprefix("refs/heads/").removeprefix("refs/tags/")
    pusher = event.get("pusher", {}).get("name") or event["sender"]["login"]
    commits = event.get("commits", [])

    if event.get("deleted"):
        title = f"🗑️ [{repo}] {clean(branch, 100)} ble slettet"
        description = ""
    else:
        title = f"⬆️ [{repo}] {len(commits)} ny(e) commit(s) til {clean(branch, 100)}"
        lines = []
        for commit in commits[:MAX_COMMITS]:
            message = commit["message"].splitlines()[0]
            lines.append(
                f"[`{commit['id'][:7]}`]({commit['url']}) "
                f"{clean(message, 100)} – {clean(commit['author']['name'], 40)}"
            )
        if len(commits) > MAX_COMMITS:
            lines.append(f"… og {len(commits) - MAX_COMMITS} til")
        if event.get("forced"):
            lines.insert(0, "⚠️ **Force push**")
        description = "\n".join(lines)

    return {
        "title": truncate(title, 256),
        "url": event.get("compare") or event["repository"]["html_url"],
        "description": truncate(description, 4000),
        "color": COLORS["push"],
        "author": {"name": clean(pusher, 256)},
    }


def pull_request_embed(event):
    action = event["action"]
    pr = event["pull_request"]
    repo = event["repository"]["full_name"]

    if action == "closed" and pr.get("merged"):
        action = "merged"

    verbs = {
        "opened": "🆕 åpnet",
        "reopened": "🔁 gjenåpnet",
        "closed": "❌ lukket",
        "merged": "✅ merget",
        "ready_for_review": "👀 klar for review",
    }
    title = f"[{repo}] PR #{pr['number']} {verbs.get(action, action)}: {clean(pr['title'], 150)}"

    description = f"`{clean(pr['head']['ref'], 100)}` → `{clean(pr['base']['ref'], 100)}`"
    if action == "opened" and pr.get("body"):
        description += "\n\n" + clean(pr["body"], 500)

    return {
        "title": truncate(title, 256),
        "url": pr["html_url"],
        "description": truncate(description, 4000),
        "color": COLORS.get(action, COLORS["push"]),
        "author": {"name": clean(event["sender"]["login"], 256)},
    }


def main():
    # Fjern linjeskift, mellomrom og anførselstegn som kan følge med når
    # secreten limes inn eller kopieres fra en .env-fil.
    token = (os.environ.get("DISCORD_TOKEN") or "").strip().strip("\"'")
    channel_id = os.environ.get("DISCORD_CHANNEL_ID")
    event_name = os.environ.get("GITHUB_EVENT_NAME")
    event_path = os.environ.get("GITHUB_EVENT_PATH")

    if not token:
        sys.exit("DISCORD_TOKEN mangler (legg den inn som GitHub-secret).")
    if not channel_id or not event_path:
        sys.exit("DISCORD_CHANNEL_ID eller GITHUB_EVENT_PATH mangler.")

    with open(event_path, encoding="utf-8") as file:
        event = json.load(file)

    if event_name == "push":
        embed = push_embed(event)
    elif event_name == "pull_request":
        embed = pull_request_embed(event)
    else:
        print(f"Hendelsen {event_name} støttes ikke, hopper over.")
        return

    request = urllib.request.Request(
        API_URL.format(channel_id=channel_id),
        data=json.dumps(
            {"embeds": [embed], "allowed_mentions": {"parse": []}}
        ).encode(),
        headers={
            "Authorization": f"Bot {token}",
            "Content-Type": "application/json",
            "User-Agent": "DiscordBot (github-log, 1.0)",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            print(f"Sendt til Discord (status {response.status}).")
    except urllib.error.HTTPError as error:
        sys.exit(f"Discord svarte {error.code}: {error.read().decode(errors='replace')}")


if __name__ == "__main__":
    main()
