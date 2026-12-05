# Auth demo - Tina4 Node.js

JWT login form that signs with the demo's own key, and an app route that refuses that key.

Part of [tina4-demos](../../README.md). The same demo exists for every Tina4 framework, with the
same routes and the same behaviour.

## Run it

You need the [tina4 CLI](https://tina4.com) and Node.js.

```bash
cp .env.example .env
npm install
tina4 serve
```

Then open http://localhost:7148/gallery/auth

`npm install` installs the latest 3.x `tina4-nodejs` from npm.

## Routes

| Method | Path | Access | What it does |
|---|---|---|---|
| GET | `/gallery/auth` | debug only | the login page |
| POST | `/api/gallery/auth/login` | no token, debug only | returns a JWT signed with the demo key |
| GET | `/api/gallery/auth/verify?token=...` | debug only | checks a token against the demo key |
| POST | `/api/gallery/auth/app-route` | token signed with `TINA4_SECRET` | an application route; the demo token cannot open it |

"Public" is Tina4's default for a GET route. A write route needs a token unless it says otherwise.
"Debug only" routes answer 404 unless `TINA4_DEBUG=true`.

## Calling a route that needs a token

Write routes take the normal Tina4 auth rules: they need a bearer token signed with your app's
`TINA4_SECRET`. On your machine, debug mode creates that secret in `.env.local` on first boot.
Mint a token from this folder, then send it:

```bash
TOKEN=$(node --input-type=module -e 'import { loadEnv, getToken } from "tina4-nodejs"; loadEnv("."); console.log(getToken({ sub: "me" }));')
curl -X POST http://localhost:7148/api/gallery/auth/app-route \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{}'
```

Without the token the same request gets a 401.

## The demo key

The demo signs and checks its tokens with its own fixed key,
`tina4-gallery-demo-key-not-a-secret` (HS256, 60 minute expiry). The key is public on purpose:
it opens only this demo. It is never your app's `TINA4_SECRET`, so a token from the demo login
opens no application route. `POST /api/gallery/auth/app-route` shows that: it refuses the demo
token with a 401 and accepts a token signed with `TINA4_SECRET`.

## Why the login takes no token

An anonymous visitor has to be able to log in, so the login route is open. It, the page and
the verify route answer only while `TINA4_DEBUG=true`; with debug off they answer 404.

## Files

- `src/lib/galleryDemoKey.ts`
- `src/routes/api/gallery/auth/app-route/post.ts`
- `src/routes/api/gallery/auth/login/post.ts`
- `src/routes/api/gallery/auth/verify/get.ts`
- `src/routes/gallery/auth/get.ts`
