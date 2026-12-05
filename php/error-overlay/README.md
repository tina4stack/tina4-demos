# Error Overlay demo - Tina4 PHP

A route that fails on purpose, to show the debug error page.

Part of [tina4-demos](../../README.md). The same demo exists for every Tina4 framework, with the
same routes and the same behaviour.

## Run it

You need the [tina4 CLI](https://tina4.com) and PHP.

```bash
cp .env.example .env
composer install
tina4 serve
```

Then open http://localhost:7145/api/gallery/crash

`composer install` installs the latest 3.x `tina4stack/tina4php` from Packagist.

## Routes

| Method | Path | Access | What it does |
|---|---|---|---|
| GET | `/api/gallery/crash` | public | fails on purpose |

"Public" is Tina4's default for a GET route. A write route needs a token unless it says otherwise.
"Debug only" routes answer 404 unless `TINA4_DEBUG=true`.

With `TINA4_DEBUG=true` the failure shows the debug error page: the exception, the stack
trace with the failing line highlighted, and the request. With debug off the same request gets a
plain 500 with none of that detail.

## Files

- `src/routes/api/gallery_crash.php`
