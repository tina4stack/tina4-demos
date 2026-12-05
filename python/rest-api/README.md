# REST API demo - Tina4 Python

A JSON API: public GET endpoints and a POST that needs a token.

Part of [tina4-demos](../../README.md). The same demo exists for every Tina4 framework, with the
same routes and the same behaviour.

## Run it

You need the [tina4 CLI](https://tina4.com) and Python.

```bash
cp .env.example .env
uv sync
tina4 serve
```

Then open http://localhost:7146/api/gallery/hello

`uv sync` installs the latest 3.x `tina4-python` from PyPI.

## Routes

| Method | Path | Access | What it does |
|---|---|---|---|
| GET | `/api/gallery/hello` | public | a JSON greeting |
| GET | `/api/gallery/hello/{name}` | public | a greeting with a path parameter |
| POST | `/api/gallery/hello` | token signed with `TINA4_SECRET` | echoes the JSON body back with a 201 |

"Public" is Tina4's default for a GET route. A write route needs a token unless it says otherwise.
"Debug only" routes answer 404 unless `TINA4_DEBUG=true`.

## Calling a route that needs a token

Write routes take the normal Tina4 auth rules: they need a bearer token signed with your app's
`TINA4_SECRET`. On your machine, debug mode creates that secret in `.env.local` on first boot.
Mint a token from this folder, then send it:

```bash
TOKEN=$(uv run python -c "from tina4_python.dotenv import load_env; load_env('.'); from tina4_python.auth import Auth; print(Auth().get_token({'sub': 'me'}))")
curl -X POST http://localhost:7146/api/gallery/hello \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"name": "Ada"}'
```

Without the token the same request gets a 401.

## Files

- `src/routes/api/gallery_hello.py`
