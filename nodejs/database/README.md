# Database demo - Tina4 Node.js

Raw SQL with the Database class on a local SQLite file.

Part of [tina4-demos](../../README.md). The same demo exists for every Tina4 framework, with the
same routes and the same behaviour.

## Run it

You need the [tina4 CLI](https://tina4.com) and Node.js.

```bash
cp .env.example .env
npm install
tina4 serve
```

Then open http://localhost:7148/api/gallery/db/tables

`npm install` installs the latest 3.x `tina4-nodejs` from npm.

## Routes

| Method | Path | Access | What it does |
|---|---|---|---|
| GET | `/api/gallery/db/tables` | public | creates the `gallery_notes` table if needed and lists the tables |
| GET | `/api/gallery/db/notes` | public | lists notes |
| POST | `/api/gallery/db/notes` | token signed with `TINA4_SECRET` | adds a note: `{"title": "...", "body": "..."}` |

"Public" is Tina4's default for a GET route. A write route needs a token unless it says otherwise.
"Debug only" routes answer 404 unless `TINA4_DEBUG=true`.

## Calling a route that needs a token

Write routes take the normal Tina4 auth rules: they need a bearer token signed with your app's
`TINA4_SECRET`. On your machine, debug mode creates that secret in `.env.local` on first boot.
Mint a token from this folder, then send it:

```bash
TOKEN=$(node --input-type=module -e 'import { loadEnv, getToken } from "tina4-nodejs"; loadEnv("."); console.log(getToken({ sub: "me" }));')
curl -X POST http://localhost:7148/api/gallery/db/notes \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"title": "Hello", "body": "From curl"}'
```

Without the token the same request gets a 401.

The database is a SQLite file, `data/gallery.db`, created on first use.

## Files

- `src/routes/api/gallery/db/notes/get.ts`
- `src/routes/api/gallery/db/notes/post.ts`
- `src/routes/api/gallery/db/tables/get.ts`
