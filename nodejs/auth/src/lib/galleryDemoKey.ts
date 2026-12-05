/*
Copyright (c) 2026 Code Infinity
SPDX-License-Identifier: MPL-2.0
This Source Code Form is subject to the terms of the Mozilla Public
License, v. 2.0. If a copy of the MPL was not distributed with this
file, You can obtain one at https://mozilla.org/MPL/2.0/.
*/

/**
 * Demo: Auth — the demo's own signing key.
 *
 * The demo answers only while TINA4_DEBUG is on; with debug off its routes
 * answer 404. It signs and verifies with this fixed demo key (HS256, 60 minute
 * expiry), never the application's TINA4_SECRET, so a token minted here opens
 * none of the application's own routes: POST /api/gallery/auth/app-route takes
 * the normal auth rules and refuses it. The same in all four frameworks of
 * tina4stack/tina4-demos.
 *
 * The key is public on purpose: it opens only this demo.
 */
export const GALLERY_DEMO_KEY = "tina4-gallery-demo-key-not-a-secret";
