# Secure API Gateway

A small microservice system where **every request is authenticated and authorised at the gateway** and again **inside each service**.

- **Keycloak** issues signed JWTs (RS256) for two demo users
- **Traefik** is the single entry point and asks an **auth** service to check every request (ForwardAuth)
- **users** and **orders** are FastAPI services that verify the token and roles themselves too (defence in depth)

Course project #14 "API gateway with authentication", Middleware Technology.

## Architecture

```mermaid
flowchart LR
    C[Client / curl] -->|1. login| KC[Keycloak<br/>realm demo]
    KC -->|2. JWT| C
    C -->|3. request + Bearer JWT| T[Traefik gateway<br/>:80]
    T -->|4. ForwardAuth /verify| A[auth service]
    A -.->|public keys JWKS| KC
    T -->|5. if 200| U[users service]
    T -->|5. if 200| O[orders service]
    U -.->|verify JWT again| KC
    O -.->|verify JWT again| KC
```

Only Traefik (port 80) is published to the outside. users, orders and auth are reachable only inside the Docker network.

### What happens on a request

```mermaid
sequenceDiagram
    participant C as Client
    participant T as Traefik
    participant A as auth
    participant O as orders
    C->>T: GET /orders/admin (Bearer JWT)
    T->>A: GET /verify (same headers + X-Forwarded-Uri)
    alt no token / bad signature / expired / wrong issuer
        A-->>T: 401
        T-->>C: 401 Unauthorized
    else valid token but no admin role
        A-->>T: 403
        T-->>C: 403 Forbidden
    else valid token with admin role
        A-->>T: 200 + X-User, X-Roles
        T->>O: GET /orders/admin
        O->>O: verify JWT and role again
        O-->>C: 200 OK
    end
```

## Components

| Service | Image / code | Role |
|---|---|---|
| traefik | `traefik:v3` | API gateway, routes `/users` and `/orders`, dashboard on :8081 |
| keycloak | `quay.io/keycloak/keycloak:26.7.5` | Identity provider, realm loaded from `keycloak/realm.json` |
| auth | `auth/` (FastAPI + PyJWT) | Checks signature, `exp`, `iss` and the admin role for `/orders/admin` |
| users | `services/users/` | `GET /users/me` returns the user and roles from the token |
| orders | `services/orders/` | `GET /orders` (any user), `GET /orders/admin` (admin only) |

**Demo users** (defined in `keycloak/realm.json`):

| User | Password | Roles |
|---|---|---|
| james | james123 | user |
| john | john123 | user, admin |

Access tokens live **60 seconds**, so expiry can be shown live.

## How to run

Tested in GitHub Codespaces.

1. Create a `.env` file in the project root with your Keycloak public address (Codespaces → Ports → 8080):
   ```
   KC_HOSTNAME=https://<your-codespace>-8080.app.github.dev
   ```
2. Start everything:
   ```
   docker compose up -d --build
   ```
3. Wait about 30 seconds for Keycloak, then run the demo:
   ```
   ./scripts/demo.sh
   ```

## Demo

`./scripts/demo.sh` gets fresh tokens and calls the gateway:

```
--- No token (expect 401)
HTTP 401  localhost/orders
--- Forged token (expect 401)
HTTP 401  localhost/orders
--- James, normal route (expect 200)
HTTP 200  localhost/orders
--- James, admin route (expect 403)
HTTP 403  localhost/orders/admin
--- John, admin route (expect 200)
HTTP 200  localhost/orders/admin
--- Waiting 65 s for James's token to expire...
--- Expired token (expect 401)
HTTP 401  localhost/orders
```

**Defence in depth:** even when the gateway is bypassed from inside the Docker network, the service still refuses:

```
$ docker compose exec traefik wget -qO- orders:8000/orders/admin
wget: server returned error: HTTP/1.1 401 Unauthorized
$ docker compose exec traefik wget -qO- --header "Authorization: Bearer <james>" orders:8000/orders/admin
wget: server returned error: HTTP/1.1 403 Forbidden
```

Other scripts: `get-token.sh` (get a token), `decode-token.py` (read its claims), `call.sh` (call a URL and print the status), `whoami.sh` (Keycloak userinfo).

## Design decisions

- **ForwardAuth instead of a built-in JWT middleware.** Traefik's JWT middleware is only in the commercial Traefik Hub, so a small auth service does the check. This also keeps the security logic visible and testable.
- **401 vs 403.** 401 = we don't know who you are (missing, forged, expired, wrong issuer). 403 = we know you, but you lack the role.
- **Public keys, not shared secrets.** Only Keycloak can sign tokens (private key). Everyone else verifies with the public keys (JWKS), which are cached.
- **Configuration as code.** The realm, roles, client and users are in `keycloak/realm.json`, so a fresh `docker compose up` always gives the same setup.

## Limitations and future work

- **mTLS between services**, so services also prove their identity to each other
- **Saga pattern** for transactions that span users and orders
- HTTPS at the gateway, and Keycloak in production mode with a real database
- Check the token **audience** (`aud`) once each API has its own Keycloak client
- Secrets (admin password, `.env`) in a secret manager instead of files
- Traefik reads the Docker socket. In production, use a socket proxy or a file provider
- Refresh tokens, rate limiting and centralised logging

## Project structure

```
auth/                 auth service (ForwardAuth target)
services/users/       users service
services/orders/      orders service
keycloak/realm.json   realm, roles, client, users
scripts/              demo and helper scripts
docker-compose.yml    the whole system
```
