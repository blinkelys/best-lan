# Image for the Discord bot (bot.py + cogs/).
#
# Only the Python dependencies are baked in. The repository is mounted at
# /app (see docker-compose.yml), so /update can `git pull` and reload cogs
# without rebuilding. Rebuild when requirements.txt changes.
FROM python:3.14-slim

# git + ssh for the /update command (utils.py calls /usr/bin/git)
RUN apt-get update \
    && apt-get install -y --no-install-recommends git openssh-client \
    && rm -rf /var/lib/apt/lists/*

# Run as the same UID/GID that owns the repository on the host, so git
# pull and data/config.json writes work on the mounted files.
ARG BOT_UID=1000
ARG BOT_GID=1000
RUN groupadd --non-unique --gid "${BOT_GID}" bot \
    && useradd --non-unique --uid "${BOT_UID}" --gid "${BOT_GID}" --create-home bot \
    && git config --system --add safe.directory /app

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

ENV PYTHONUNBUFFERED=1
USER bot

CMD ["python", "bot.py"]
