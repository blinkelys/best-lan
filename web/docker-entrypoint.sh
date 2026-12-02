#!/bin/sh
set -eu

API_UPSTREAM="${API_UPSTREAM:-http://api:5000}"

# Inject runtime API upstream into nginx config
sed "s|http://api:5000|${API_UPSTREAM}|g" /etc/nginx/conf.d/default.conf.template > /etc/nginx/conf.d/default.conf

exec nginx -g "daemon off;"