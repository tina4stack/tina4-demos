/*
Copyright (c) 2026 Code Infinity
SPDX-License-Identifier: MPL-2.0
This Source Code Form is subject to the terms of the Mozilla Public
License, v. 2.0. If a copy of the MPL was not distributed with this
file, You can obtain one at https://mozilla.org/MPL/2.0/.
*/

/** Demo: Auth — verify a JWT signed with the demo key. */
import type { Tina4Request, Tina4Response } from "tina4-nodejs";
import { isDebugMode, validToken } from "tina4-nodejs";
import { GALLERY_DEMO_KEY } from "../../../../../lib/galleryDemoKey.js";

export default async function (req: Tina4Request, res: Tina4Response) {
  if (!isDebugMode()) return res.json({ error: "Not found" }, 404);

  const url = new URL(req.url ?? "/", "http://localhost");
  const token = url.searchParams.get("token") ?? "";
  const valid = validToken(token, GALLERY_DEMO_KEY, "HS256") !== null;

  return res.json({ valid });
}
