# Templates demo - Tina4 PHP

A Twig (Frond) template rendered with data from a route.

Part of [tina4-demos](../../README.md). The same demo exists for every Tina4 framework, with the
same routes and the same behaviour.

## Run it

You need the [tina4 CLI](https://tina4.com) and PHP.

```bash
cp .env.example .env
composer install
tina4 serve
```

Then open http://localhost:7145/gallery/page

`composer install` installs the latest 3.x `tina4stack/tina4php` from Packagist.

## Routes

| Method | Path | Access | What it does |
|---|---|---|---|
| GET | `/gallery/page` | public | renders `src/templates/gallery_page.twig` with data from the route |

"Public" is Tina4's default for a GET route. A write route needs a token unless it says otherwise.
"Debug only" routes answer 404 unless `TINA4_DEBUG=true`.

Edit the template and reload: in debug mode templates are read fresh on every request.

## Files

- `src/routes/gallery_page.php`
- `src/templates/gallery_page.twig`
