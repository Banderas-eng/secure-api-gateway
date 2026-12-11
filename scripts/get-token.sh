#!/bin/sh
# Usage: ./scripts/get-token.sh <username> <password>
curl -s -X POST \
  http://localhost:8080/realms/demo/protocol/openid-connect/token \
  -d grant_type=password \
  -d client_id=api-client \
  -d username="$1" \
  -d password="$2" \
  -d scope=openid \
  | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])"