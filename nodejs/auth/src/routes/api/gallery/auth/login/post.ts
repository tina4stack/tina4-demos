/*
Copyright (c) 2026 Code Infinity
SPDX-License-Identifier: MPL-2.0
This Source Code Form is subject to the terms of the Mozilla Public
License, v. 2.0. If a copy of the MPL was not distributed with this
file, You can obtain one at https://mozilla.org/MPL/2.0/.
*/

/** Demo: Auth — login endpoint, returns a JWT signed with the demo key. */
import type { Tina4Request, Tina4Response } from "tina4-nodejs";
import { getToken, isDebugMode } from "tina4-nodejs";
import { GALLERY_DEMO_KEY } from "../../../../../lib/galleryDemoKey.js";

/** An anonymous visitor logs in here, so this route takes no token. It answers only in debug mode. */
export const noAuth = true;

export default async function (req: Tina4Request, res: Tina4Response) {
  if (!isDebugMode()) return res.json({ error: "Not found" }, 404);

  const body = (req.body as Record<string, unknown>) ?? {};
  const username = typeof body.username === "string" ? body.username : "";
  const password = typeof body.password === "string" ? body.password : "";

  if (username && password) {
    const token = getToken({ username, role: "user" }, GALLERY_DEMO_KEY, 60, "HS256");
    return res.json({ token, message: `Welcome ${username}!` });
  }

  return res.json({ error: "Username and password required" }, 401);
}
