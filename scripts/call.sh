#!/bin/sh
# Usage: ./scripts/call.sh <url> [token]
if [ -n "$1" ] && [ -n "$2" ]; then
  curl -s -o /dev/null -w "HTTP %{http_code}  $1\n" \
    -H "Authorization: Bearer $2" "$1"
else
  curl -s -o /dev/null -w "HTTP %{http_code}  $1\n" "$1"
fi