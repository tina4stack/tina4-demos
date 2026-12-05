# Tina4 demos

Small, runnable apps that show one Tina4 feature each, for
[Python](https://github.com/tina4stack/tina4-python), [PHP](https://github.com/tina4stack/tina4-php),
[Ruby](https://github.com/tina4stack/tina4-ruby) and [Node.js](https://github.com/tina4stack/tina4-nodejs).

The Tina4 frameworks ship no demo code. Demo code inside a framework package can end up deployed
in an application, so the demos live here instead and you download the ones you want. Until
3.13.170 they came bundled with each framework as the dev dashboard's "gallery"; from 3.13.171 they
are only here. If you deployed a gallery demo into your app's `src/`, delete it.

## The demos

Every demo exists in every framework, with the same routes and the same behaviour.

| Demo | What it shows | Python | PHP | Ruby | Node.js |
|---|---|---|---|---|---|
| [auth](python/auth) | JWT login that signs with the demo's own key, and an app route that refuses that key | yes | yes | yes | yes |
| [database](python/database) | Raw SQL with the Database class on a local SQLite file | yes | yes | yes | yes |
| [error-overlay](python/error-overlay) | A route that fails on purpose, to show the debug error page | yes | yes | yes | yes |
| [orm](python/orm) | Product endpoints: a public list and a create that needs a token | yes | yes | yes | yes |
| [queue](python/queue) | A job queue with a page to produce, consume, fail and retry messages | yes | yes | yes | yes |
| [rest-api](python/rest-api) | A JSON API: public GET endpoints and a POST that needs a token | yes | yes | yes | yes |
| [templates](python/templates) | A Twig (Frond) template rendered with data from a route | yes | yes | yes | yes |

Each demo is in `<framework>/<demo>/`, for example `php/queue/` or `nodejs/auth/`, and has its own
README with its routes.

### Gaps

None: all seven demos exist in all four frameworks. A demo that a framework cannot offer is listed
here as ``- `<demo>`: <framework> - <reason>``, and the CI fails if a folder is missing without a line
here.

## Get a demo

Everything:

```bash
git clone https://github.com/tina4stack/tina4-demos.git
```

One demo only, with a sparse checkout:

```bash
git clone --filter=blob:none --sparse https://github.com/tina4stack/tina4-demos.git
cd tina4-demos
git sparse-checkout set python/auth
```

Swap `python/auth` for the folder you want; `git sparse-checkout add php/queue` adds another.

## Run a demo

You need the [tina4 CLI](https://tina4.com) and the language runtime. From the demo's folder:

| Framework | Install | Run | Opens on |
|---|---|---|---|
| Python | `uv sync` | `tina4 serve` | http://localhost:7146 |
| PHP | `composer install` | `tina4 serve` | http://localhost:7145 |
| Ruby | `bundle install` | `tina4 serve` | http://localhost:7147 |
| Node.js | `npm install` | `tina4 serve` | http://localhost:7148 |

Copy `.env.example` to `.env` first: it turns on `TINA4_DEBUG`, and some demos answer only in
debug mode. Each install takes the latest 3.x release of the framework from its registry.

## Demo rules

The same in every framework, and checked by the CI:

- **The Auth demo has its own key.** It signs and checks its tokens with the fixed, public key
  `tina4-gallery-demo-key-not-a-secret` (HS256, 60 minute expiry), never the app's `TINA4_SECRET`.
  A token from the demo opens no application route.
- **No open routes unless the demo needs them.** A write route takes the normal Tina4 auth rules
  (a bearer token signed with `TINA4_SECRET`). The two demos that cannot work otherwise, the Auth
  login and the Queue page, take requests without a token, answer only while `TINA4_DEBUG=true`
  (404 otherwise), and say so in their READMEs.

Don't copy a debug-only route into an application as it is.

## Consistency checks

The [Demos workflow](.github/workflows/demos.yml) installs each framework from PyPI, Packagist,
RubyGems and npm, boots every demo the way `tina4 serve` does, and runs its checks from
[`checks/<demo>.json`](checks). One checks file serves all four frameworks, so the four versions
of a demo must answer the same requests the same way, with debug on and with debug off. A parity
job checks that the four folders offer the same demos.

It runs on every pull request, every Monday against the latest releases, and by hand for a given
version: **Actions > Demos > Run workflow**, with `version` set to, for example, `3.13.171`. After a
Tina4 release it is run with that version and must be green before the release is announced.

To run the checks locally, install a demo's dependencies, then:

```bash
python scripts/smoke.py run php queue
python scripts/smoke.py parity
```

The run deletes the demo's `data/` folder first, so each run starts from an empty database.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Security problems: [SECURITY.md](SECURITY.md).

## Licence

[MPL-2.0](LICENSE). See [NOTICE](NOTICE).
