#!/bin/sh
# Usage: ./scripts/whoami.sh <token>
KC=http://localhost:8080/realms/demo/protocol/openid-connect
curl -s -o /dev/null -w "HTTP %{http_code}\n" \
  -H "Authorization: Bearer $1" \
  $KC/userinfo