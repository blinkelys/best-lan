#!/bin/bash

# Exit immediately on error
set -e

docker compose -f docker-compose.dev.yml up -d --build