/*
Copyright (c) 2026 Code Infinity
SPDX-License-Identifier: MPL-2.0
This Source Code Form is subject to the terms of the Mozilla Public
License, v. 2.0. If a copy of the MPL was not distributed with this
file, You can obtain one at https://mozilla.org/MPL/2.0/.
*/

/** Demo: Queue — deliberately fail the next pending message. */
import type { Tina4Request, Tina4Response } from "tina4-nodejs";
import { isDebugMode } from "tina4-nodejs";
import { getQueueDb, now, CLAIM_NEXT_PENDING_SQL } from "../../../../../lib/queueDb.js";

/** The queue page posts here from the browser, so this route takes no token. It answers only in debug mode. */
export const noAuth = true;

export default async function (_req: Tina4Request, res: Tina4Response) {
  if (!isDebugMode()) return res.json({ error: "Not found" }, 404);

  try {
    const db = await getQueueDb();
    const ts = now();

    const row = await db.fetchOne<Record<string, unknown>>(CLAIM_NEXT_PENDING_SQL, ["gallery-tasks", ts], { noCache: true });

    if (!row) {
      return res.json({ failed: false, message: "No pending messages to fail" });
    }

    await db.execute(
      "UPDATE tina4_queue SET status = 'failed', error = ?, attempts = attempts + 1 WHERE id = ?",
      ["Deliberately failed via the demo", row.id]
    );

    return res.json({ failed: true, job_id: row.id, data: row.data });
  } catch (e: unknown) {
    return res.json({ error: String(e) }, 500);
  }
}
