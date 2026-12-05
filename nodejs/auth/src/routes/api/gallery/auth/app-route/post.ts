/*
Copyright (c) 2026 Code Infinity
SPDX-License-Identifier: MPL-2.0
This Source Code Form is subject to the terms of the Mozilla Public
License, v. 2.0. If a copy of the MPL was not distributed with this
file, You can obtain one at https://mozilla.org/MPL/2.0/.
*/

/**
 * Demo: Auth — an application route. It takes the normal auth rules: a write
 * needs a token signed with TINA4_SECRET, so the demo token is refused with a 401.
 */
import type { Tina4Request, Tina4Response } from "tina4-nodejs";

export default async function (_req: Tina4Request, res: Tina4Response) {
  return res.json({ ok: true, message: "Opened with a TINA4_SECRET token" });
}
