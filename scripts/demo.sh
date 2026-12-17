#!/bin/sh
# Runs every demo case through the gateway
cd "$(dirname "$0")"

J=$(./get-token.sh james james123)
K=$(./get-token.sh john john123)
FAKE=${J%??????????}AAAAAAAAAA

echo "--- No token (expect 401)"
./call.sh localhost/orders
echo "--- Forged token (expect 401)"
./call.sh localhost/orders "$FAKE"
echo "--- James, normal route (expect 200)"
./call.sh localhost/orders "$J"
echo "--- James, admin route (expect 403)"
./call.sh localhost/orders/admin "$J"
echo "--- John, admin route (expect 200)"
./call.sh localhost/orders/admin "$K"
echo "--- Waiting 65 s for James's token to expire..."
sleep 65
echo "--- Expired token (expect 401)"
./call.sh localhost/orders "$J"