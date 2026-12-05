# ORM demo - Tina4 Python

Product endpoints: a public list and a create that needs a token.

Part of [tina4-demos](../../README.md). The same demo exists for every Tina4 framework, with the
same routes and the same behaviour.

## Run it

You need the [tina4 CLI](https://tina4.com) and Python.

```bash
cp .env.example .env
uv sync
tina4 serve
```

Then open http://localhost:7146/api/gallery/products

`uv sync` installs the latest 3.x `tina4-python` from PyPI.

## Routes

| Method | Path | Access | What it does |
|---|---|---|---|
| GET | `/api/gallery/products` | public | lists products |
| POST | `/api/gallery/products` | token signed with `TINA4_SECRET` | creates a product: `{"name": "...", "price": 1.5}` |

"Public" is Tina4's default for a GET route. A write route needs a token unless it says otherwise.
"Debug only" routes answer 404 unless `TINA4_DEBUG=true`.

## Calling a route that needs a token

Write routes take the normal Tina4 auth rules: they need a bearer token signed with your app's
`TINA4_SECRET`. On your machine, debug mode creates that secret in `.env.local` on first boot.
Mint a token from this folder, then send it:

```bash
TOKEN=$(uv run python -c "from tina4_python.dotenv import load_env; load_env('.'); from tina4_python.auth import Auth; print(Auth().get_token({'sub': 'me'}))")
curl -X POST http://localhost:7146/api/gallery/products \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"name": "Sprocket", "price": 4.5}'
```

Without the token the same request gets a 401.

The products are sample data returned by the route; connect a database to make them live.

## Files

- `src/orm/Product.py`
- `src/routes/api/gallery_products.py`
