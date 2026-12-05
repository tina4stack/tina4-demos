# Copyright (c) 2026 Code Infinity
# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Demo: Queue — interactive queue demo with visual web UI.

Uses a SQLite database directly for the demo queue table, the same table and
the same steps as the PHP, Ruby and Node.js versions of this demo.

The page drives the queue with POST requests from the browser, so those
routes take no token. They answer only while TINA4_DEBUG is on; with debug off
every route of this demo answers 404.
"""
import json
from datetime import datetime, timezone

from tina4_python.core.csp import current_csp_nonce
from tina4_python.core.router import get, noauth, post
from tina4_python.database.connection import Database
from tina4_python.debug.error_overlay import is_debug_mode

TOPIC = "gallery-tasks"
MAX_RETRIES = 3

# The next message to consume or fail: the highest-priority pending one whose
# delay has passed.
NEXT_PENDING_SQL = (
    "SELECT * FROM tina4_queue WHERE topic = ? AND status = 'pending' "
    "AND available_at <= ? ORDER BY priority DESC, id ASC LIMIT 1"
)

_db = None


def _queue_db():
    """The demo's queue table in a local SQLite file, created on first use."""
    global _db
    if _db is None:
        _db = Database("sqlite:///data/gallery_queue.db")
        if not _db.table_exists("tina4_queue"):
            _db.execute("""
                CREATE TABLE tina4_queue (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic TEXT NOT NULL,
                    data TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    priority INTEGER NOT NULL DEFAULT 0,
                    attempts INTEGER NOT NULL DEFAULT 0,
                    error TEXT,
                    available_at TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    completed_at TEXT,
                    reserved_at TEXT
                )
            """)
            _db.commit()
    return _db


def _now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@get("/gallery/queue")
async def gallery_queue_page(request, response):
    if not is_debug_mode():
        return response("Not found", 404)
    nonce = current_csp_nonce()
    html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Queue Gallery — Tina4 Python</title>
    <link rel="stylesheet" href="/css/tina4.min.css">
</head>
<body>
<div class="container mt-4 mb-4">
    <h1>Queue Gallery</h1>
    <p class="text-muted">Interactive demo of Tina4's database-backed job queue. Produce messages, consume them, simulate failures, and inspect dead letters.</p>

    <div class="row mt-3">
        <div class="col-md-6">
            <div class="card">
                <div class="card-header">Produce a Message</div>
                <div class="card-body">
                    <div class="d-flex gap-2">
                        <input type="text" id="msgInput" class="form-control" placeholder="Enter a task message, e.g. send-email">
                        <button class="btn btn-primary" data-action="produce">Produce</button>
                    </div>
                </div>
            </div>
        </div>
        <div class="col-md-6">
            <div class="card">
                <div class="card-header">Actions</div>
                <div class="card-body d-flex gap-2 flex-wrap">
                    <button class="btn btn-success" data-action="consume">Consume Next</button>
                    <button class="btn btn-danger" data-action="fail-next">Fail Next</button>
                    <button class="btn btn-warning" data-action="retry-failed">Retry Failed</button>
                    <button class="btn btn-secondary" data-action="refresh">Refresh</button>
                </div>
            </div>
        </div>
    </div>

    <div id="alertArea" class="mt-3"></div>

    <div class="card mt-3">
        <div class="card-header d-flex justify-content-between align-items-center">
            <span>Queue Messages</span>
            <small class="text-muted" id="lastRefresh"></small>
        </div>
        <div class="card-body p-0">
            <table class="table table-striped mb-0">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Data</th>
                        <th>Status</th>
                        <th>Attempts</th>
                        <th>Error</th>
                        <th>Created</th>
                    </tr>
                </thead>
                <tbody id="queueBody">
                    <tr><td colspan="6" class="text-center text-muted">Loading...</td></tr>
                </tbody>
            </table>
        </div>
    </div>
</div>

<script nonce=\"""" + nonce + """\">
function statusBadge(status) {
    var colors = {pending:"primary", reserved:"warning", completed:"success", failed:"danger", dead:"secondary"};
    var color = colors[status] || "secondary";
    return '<span class="badge bg-' + color + '">' + status + '</span>';
}

function showAlert(msg, type) {
    var area = document.getElementById("alertArea");
    area.innerHTML = '<div class="alert alert-' + type + ' alert-dismissible">' + msg +
        '<button type="button" class="btn-close js-dismiss"></button></div>';
    area.querySelectorAll('.js-dismiss').forEach(function(b){
        b.addEventListener('click', function(){ this.parentElement.remove(); });
    });
    setTimeout(function(){ area.innerHTML = ""; }, 3000);
}

function truncate(s, n) {
    if (!s) return "";
    return s.length > n ? s.substring(0, n) + "..." : s;
}

async function refresh() {
    try {
        var r = await fetch("/api/gallery/queue/status");
        var data = await r.json();
        var tbody = document.getElementById("queueBody");
        if (!data.messages || data.messages.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="text-center text-muted">No messages in queue. Produce one above.</td></tr>';
        } else {
            var html = "";
            for (var i = 0; i < data.messages.length; i++) {
                var m = data.messages[i];
                html += "<tr><td>" + m.id + "</td><td><code>" + truncate(m.data, 60) + "</code></td><td>" +
                    statusBadge(m.status) + "</td><td>" + m.attempts + "</td><td>" +
                    truncate(m.error || "", 40) + "</td><td><small>" + (m.created_at || "") + "</small></td></tr>";
            }
            tbody.innerHTML = html;
        }
        document.getElementById("lastRefresh").textContent = "Updated " + new Date().toLocaleTimeString();
    } catch (e) {
        console.error(e);
    }
}

async function produce() {
    var input = document.getElementById("msgInput");
    var task = input.value.trim() || "demo-task";
    var r = await fetch("/api/gallery/queue/produce", {
        method: "POST", headers: {"Content-Type":"application/json"},
        body: JSON.stringify({task: task, data: {message: task}})
    });
    var d = await r.json();
    showAlert("Produced message: " + task, "success");
    input.value = "";
    refresh();
}

async function consume() {
    var r = await fetch("/api/gallery/queue/consume", {method:"POST"});
    var d = await r.json();
    if (d.consumed) {
        showAlert("Consumed job #" + d.job_id + " successfully", "success");
    } else {
        showAlert(d.message || "Nothing to consume", "info");
    }
    refresh();
}

async function failNext() {
    var r = await fetch("/api/gallery/queue/fail", {method:"POST"});
    var d = await r.json();
    if (d.failed) {
        showAlert("Deliberately failed job #" + d.job_id, "danger");
    } else {
        showAlert(d.message || "Nothing to fail", "info");
    }
    refresh();
}

async function retryFailed() {
    var r = await fetch("/api/gallery/queue/retry", {method:"POST"});
    var d = await r.json();
    showAlert("Retried " + (d.retried || 0) + " failed message(s)", "warning");
    refresh();
}

document.querySelectorAll('[data-action="produce"]').forEach(function(b){ b.addEventListener('click', produce); });
document.querySelectorAll('[data-action="consume"]').forEach(function(b){ b.addEventListener('click', consume); });
document.querySelectorAll('[data-action="fail-next"]').forEach(function(b){ b.addEventListener('click', failNext); });
document.querySelectorAll('[data-action="retry-failed"]').forEach(function(b){ b.addEventListener('click', retryFailed); });
document.querySelectorAll('[data-action="refresh"]').forEach(function(b){ b.addEventListener('click', refresh); });

refresh();
setInterval(refresh, 2000);
</script>
</body>
</html>"""
    return response(html, content_type="text/html")


@noauth()
@post("/api/gallery/queue/produce")
async def gallery_queue_produce(request, response):
    if not is_debug_mode():
        return response({"error": "Not found"}, 404)
    body = request.body or {}
    task = body.get("task", "default-task")
    data = body.get("data", {})

    db = _queue_db()
    now = _now()
    db.execute(
        "INSERT INTO tina4_queue (topic, data, status, priority, attempts, available_at, created_at) "
        "VALUES (?, ?, 'pending', 0, 0, ?, ?)",
        [TOPIC, json.dumps({"task": task, "data": data}), now, now],
    )
    db.commit()
    return response({"queued": True, "task": task, "job_id": db.get_last_id()}, 201)


@get("/api/gallery/queue/status")
async def gallery_queue_status(request, response):
    if not is_debug_mode():
        return response({"error": "Not found"}, 404)
    db = _queue_db()
    result = db.fetch(
        "SELECT * FROM tina4_queue WHERE topic = ? ORDER BY id DESC",
        [TOPIC],
        limit=100,
        no_cache=True,
    )
    messages = []
    counts = {"pending": 0, "reserved": 0, "completed": 0, "failed": 0}
    for row in result.records:
        status = row["status"] or "pending"
        attempts = int(row.get("attempts") or 0)
        if status in counts:
            counts[status] += 1
        messages.append({
            "id": row["id"],
            "data": row["data"] or "",
            # A failed message that has used up its retries is dead.
            "status": "dead" if status == "failed" and attempts >= MAX_RETRIES else status,
            "attempts": attempts,
            "error": row.get("error") or "",
            "created_at": row.get("created_at") or "",
        })
    return response({"topic": TOPIC, "messages": messages, "counts": counts})


@noauth()
@post("/api/gallery/queue/consume")
async def gallery_queue_consume(request, response):
    if not is_debug_mode():
        return response({"error": "Not found"}, 404)
    db = _queue_db()
    now = _now()
    row = db.fetch_one(NEXT_PENDING_SQL, [TOPIC, now], no_cache=True)
    if row is None:
        return response({"consumed": False, "message": "No pending messages to consume"})
    db.execute(
        "UPDATE tina4_queue SET status = 'completed', completed_at = ? WHERE id = ? AND status = 'pending'",
        [now, row["id"]],
    )
    db.commit()
    return response({"consumed": True, "job_id": row["id"], "data": row["data"]})


@noauth()
@post("/api/gallery/queue/fail")
async def gallery_queue_fail(request, response):
    if not is_debug_mode():
        return response({"error": "Not found"}, 404)
    db = _queue_db()
    row = db.fetch_one(NEXT_PENDING_SQL, [TOPIC, _now()], no_cache=True)
    if row is None:
        return response({"failed": False, "message": "No pending messages to fail"})
    db.execute(
        "UPDATE tina4_queue SET status = 'failed', error = ?, attempts = attempts + 1 WHERE id = ?",
        ["Deliberately failed via the demo", row["id"]],
    )
    db.commit()
    return response({"failed": True, "job_id": row["id"], "data": row["data"]})


@noauth()
@post("/api/gallery/queue/retry")
async def gallery_queue_retry(request, response):
    if not is_debug_mode():
        return response({"error": "Not found"}, 404)
    db = _queue_db()
    db.execute(
        "UPDATE tina4_queue SET status = 'pending', available_at = ? "
        "WHERE topic = ? AND status = 'failed' AND attempts < ?",
        [_now(), TOPIC, MAX_RETRIES],
    )
    db.commit()
    row = db.fetch_one(
        "SELECT COUNT(*) AS cnt FROM tina4_queue WHERE topic = ? AND status = 'pending'",
        [TOPIC], no_cache=True,
    )
    return response({"retried": int(row["cnt"]) if row else 0})
