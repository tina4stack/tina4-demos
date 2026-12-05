/*
Copyright (c) 2026 Code Infinity
SPDX-License-Identifier: MPL-2.0
This Source Code Form is subject to the terms of the Mozilla Public
License, v. 2.0. If a copy of the MPL was not distributed with this
file, You can obtain one at https://mozilla.org/MPL/2.0/.
*/

/** Demo: Queue — produce a message into the queue. */
import type { Tina4Request, Tina4Response } from "tina4-nodejs";
import { isDebugMode } from "tina4-nodejs";
import { getQueueDb, now } from "../../../../../lib/queueDb.js";

/** The queue page posts here from the browser, so this route takes no token. It answers only in debug mode. */
export const noAuth = true;

export default async function (req: Tina4Request, res: Tina4Response) {
  if (!isDebugMode()) return res.json({ error: "Not found" }, 404);

  try {
    const body = (req.body as Record<string, unknown>) ?? {};
    const task = (body.task as string) ?? "default-task";
    const data = body.data ?? {};
    const ts = now();
    const payload = JSON.stringify({ task, data });

    const db = await getQueueDb();
    await db.execute(
      "INSERT INTO tina4_queue (topic, data, status, priority, attempts, available_at, created_at) VALUES (?, ?, 'pending', 0, 0, ?, ?)",
      ["gallery-tasks", payload, ts, ts]
    );

    const jobId = db.getLastId();

    return res.json({ queued: true, task, job_id: jobId }, 201);
  } catch (e: unknown) {
    return res.json({ error: String(e) }, 500);
  }
}
