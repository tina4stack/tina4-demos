# Queue demo - Tina4 Node.js

A background job queue with a page to produce, consume, fail and retry messages.

Part of [tina4-demos](../../README.md). The same demo exists for every Tina4 framework, with the
same routes and the same behaviour.

## Run it

You need the [tina4 CLI](https://tina4.com) and Node.js.

```bash
cp .env.example .env
npm install
tina4 serve
```

Then open http://localhost:7148/gallery/queue

`npm install` installs the latest 3.x `tina4-nodejs` from npm.

## Routes

| Method | Path | Access | What it does |
|---|---|---|---|
| GET | `/gallery/queue` | debug only | the queue page |
| GET | `/api/gallery/queue/status` | debug only | messages and counts |
| POST | `/api/gallery/queue/produce` | no token, debug only | adds a message: `{"task": "..."}` |
| POST | `/api/gallery/queue/consume` | no token, debug only | completes the next pending message |
| POST | `/api/gallery/queue/fail` | no token, debug only | fails the next pending message |
| POST | `/api/gallery/queue/retry` | no token, debug only | puts failed messages back while they have retries left |

"Public" is Tina4's default for a GET route. A write route needs a token unless it says otherwise.
"Debug only" routes answer 404 unless `TINA4_DEBUG=true`.

The queue is a `tina4_queue` table in a SQLite file, `data/gallery_queue.db`. A message that
fails three times is shown as dead.

## Why the queue routes take no token

The page drives the queue from the browser with plain POST requests, so its write routes are
open. Every route of this demo answers only while `TINA4_DEBUG=true`; with debug off they answer
404. Do not copy these routes into an application as they are.

## Files

- `src/lib/queueDb.ts`
- `src/routes/api/gallery/queue/consume/post.ts`
- `src/routes/api/gallery/queue/fail/post.ts`
- `src/routes/api/gallery/queue/produce/post.ts`
- `src/routes/api/gallery/queue/retry/post.ts`
- `src/routes/api/gallery/queue/status/get.ts`
- `src/routes/gallery/queue/get.ts`
