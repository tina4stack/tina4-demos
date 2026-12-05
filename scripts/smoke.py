# Copyright (c) 2026 Code Infinity
# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Boot a demo the way `tina4 serve` does and run its smoke checks.

    python scripts/smoke.py run <framework> <demo>
    python scripts/smoke.py parity

`run` boots <framework>/<demo> on a free local port with TINA4_DEBUG on, runs
the checks in checks/<demo>.json, stops the server, then boots it again with
TINA4_DEBUG off and runs that file's "debug_off" checks (if it has any).
The demo's dependencies must already be installed. Before each boot it
deletes the demo's data/ folder (local demo state, never committed), so every
run starts from an empty database. Each run sets a fresh
random TINA4_SECRET in the environment, which wins over any .env. One checks
file serves all four frameworks, so the four versions of a demo answer the
same requests the same way.

A check may send a bearer token: {app_token} is signed here with the run's
TINA4_SECRET, {demo_key_token} with the Auth demo's public key, and a value a
check saved (for example the token the Auth demo's login returns).

`parity` checks that every framework folder offers the same demos, and that
the table in README.md matches the folders exactly, so a gap is always
declared there.

Standard library only.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import re
import shutil
import secrets
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FRAMEWORKS = ("python", "php", "ruby", "nodejs")
WINDOWS = os.name == "nt"


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def hs256_token(secret: str, claims: dict) -> str:
    """An HS256 JWT built here, independently of the framework under test."""
    now = int(time.time())
    body = {"sub": "tina4-demos-smoke", "iat": now, "exp": now + 600, **claims}
    head = b64url(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    payload = b64url(json.dumps(body).encode())
    signing_input = f"{head}.{payload}".encode()
    sig = hmac.new(secret.encode(), signing_input, hashlib.sha256).digest()
    return f"{head}.{payload}.{b64url(sig)}"


def boot_command(framework: str, port: int) -> list[str]:
    """The command `tina4 serve` runs for each framework (tina4 CLI, src/main.rs)."""
    if framework == "python":
        venv = Path(".venv") / ("Scripts/python.exe" if WINDOWS else "bin/python")
        python = str(venv) if venv.exists() else os.environ.get("DEMO_PYTHON", sys.executable)
        return [python, "app.py", "--managed"]
    if framework == "php":
        return [tool("php"), "vendor/bin/tina4php", "serve", "--managed",
                "--host", "127.0.0.1", "--port", str(port)]
    if framework == "ruby":
        return [tool("bundle"), "exec", "ruby", "app.rb", "--managed"]
    if framework == "nodejs":
        return [tool("npx"), "tsx", "app.ts", "--managed"]
    raise SystemExit(f"unknown framework {framework}")


def tool(name: str) -> str:
    return shutil.which(name) or name


class Server:
    def __init__(self, framework: str, demo_dir: Path, debug: bool, secret: str, log_path: Path):
        self.port = free_port()
        env = dict(os.environ)
        env.update({
            "TINA4_PORT": str(self.port), "PORT": str(self.port),
            "TINA4_HOST": "127.0.0.1", "HOST": "127.0.0.1",
            "TINA4_DEBUG": "true" if debug else "false",
            "TINA4_SECRET": secret,
            "TINA4_NO_BROWSER": "true",
        })
        self.log = open(log_path, "wb")
        kwargs = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if WINDOWS else {"start_new_session": True}
        self.proc = subprocess.Popen(
            boot_command(framework, self.port), cwd=demo_dir, env=env,
            stdout=self.log, stderr=subprocess.STDOUT, **kwargs,
        )
        self.base = f"http://127.0.0.1:{self.port}"

    def wait_ready(self, timeout: float = 90.0) -> None:
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.proc.poll() is not None:
                raise RuntimeError(f"server exited early with code {self.proc.returncode}")
            try:
                with socket.create_connection(("127.0.0.1", self.port), timeout=1):
                    pass
                request("GET", self.base + "/health")
                return
            except OSError:
                time.sleep(0.5)
        raise RuntimeError(f"server did not answer on port {self.port} within {timeout:.0f}s")

    def stop(self) -> None:
        if self.proc.poll() is None:
            if WINDOWS:
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(self.proc.pid)],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                os.killpg(self.proc.pid, signal.SIGTERM)
            try:
                self.proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                if not WINDOWS:
                    os.killpg(self.proc.pid, signal.SIGKILL)
                self.proc.wait(timeout=15)
        self.log.close()


def request(method: str, url: str, body: bytes | None = None,
            headers: dict[str, str] | None = None) -> tuple[int, str]:
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode("utf-8", "replace")


def fill(text: str, values: dict[str, str]) -> str:
    return re.sub(r"\{(\w+)\}", lambda m: values.get(m.group(1), m.group(0)), text)


def dig(data, dotted: str):
    """data["a"]["b"] for "a.b"; None when any step is missing."""
    for part in dotted.split("."):
        if not isinstance(data, dict) or part not in data:
            return None
        data = data[part]
    return data


def run_checks(base: str, checks: list[dict], values: dict[str, str]) -> list[str]:
    failures = []
    for i, check in enumerate(checks, 1):
        method = check.get("method", "GET")
        path = fill(check["path"], values)
        headers = {}
        body = None
        if "json" in check:
            body = json.dumps(check["json"]).encode()
            headers["Content-Type"] = "application/json"
        if "bearer" in check:
            headers["Authorization"] = "Bearer " + fill(check["bearer"], values)
        status, text = request(method, base + path, body, headers)
        label = f"[{i}] {method} {path}" + (f" ({check['why']})" if "why" in check else "")
        problems = []
        if status != check["status"]:
            problems.append(f"status {status}, expected {check['status']}")
        for needle in check.get("contains", []):
            if needle not in text:
                problems.append(f"body lacks {needle!r}")
        for needle in check.get("not_contains", []):
            if needle in text:
                problems.append(f"body shows {needle!r}")
        data = None
        if "json_equals" in check or "json_not_null" in check or "save" in check:
            try:
                data = json.loads(text)
            except ValueError:
                problems.append("body is not JSON")
        if data is not None:
            for key, want in check.get("json_equals", {}).items():
                got = dig(data, key)
                if got != want:
                    problems.append(f"{key} is {got!r}, expected {want!r}")
            for key in check.get("json_not_null", []):
                if dig(data, key) is None:
                    problems.append(f"{key} is missing or null")
            for name, key in check.get("save", {}).items():
                if isinstance(data, dict) and isinstance(data.get(key), str):
                    values[name] = data[key]
                else:
                    problems.append(f"no {key!r} in the body to save as {name}")
        if problems:
            failures.append(f"{label}: " + "; ".join(problems) + f"\n      body: {text[:300]!r}")
            print(f"  FAIL {label}: " + "; ".join(problems))
        else:
            print(f"  ok   {label} -> {status}")
    return failures


def run(framework: str, demo: str) -> int:
    demo_dir = ROOT / framework / demo
    spec_path = ROOT / "checks" / f"{demo}.json"
    if not demo_dir.is_dir():
        raise SystemExit(f"{demo_dir} does not exist")
    if not spec_path.exists():
        raise SystemExit(f"{spec_path} does not exist: every demo needs a checks file")
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    secret = secrets.token_hex(32)
    logs = ROOT / "logs"
    logs.mkdir(exist_ok=True)

    failures: list[str] = []
    for debug, key in ((True, "checks"), (False, "debug_off")):
        checks = spec.get(key, [])
        if not checks:
            continue
        mode = "debug on" if debug else "debug off"
        log_path = logs / f"{framework}-{demo}-{'debug' if debug else 'nodebug'}.log"
        print(f"{framework}/{demo} ({mode})")
        values = {"app_token": hs256_token(secret, {}),
                  "demo_key_token": hs256_token("tina4-gallery-demo-key-not-a-secret", {})}
        shutil.rmtree(demo_dir / "data", ignore_errors=True)
        server = Server(framework, demo_dir, debug, secret, log_path)
        try:
            server.wait_ready()
            failures += [f"{framework}/{demo} ({mode}) {f}" for f in run_checks(server.base, checks, values)]
        except RuntimeError as err:
            failures.append(f"{framework}/{demo} ({mode}): {err}")
            print(f"  FAIL {err}")
        finally:
            server.stop()
        if failures:
            print(f"  server log ({log_path}):")
            print(log_path.read_text(encoding="utf-8", errors="replace")[-3000:])
    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    return 0


def parity() -> int:
    """Every framework offers the same demos, or README.md declares the gap."""
    folders = {fw: sorted(p.name for p in (ROOT / fw).iterdir() if p.is_dir()) for fw in FRAMEWORKS}
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    table: dict[str, dict[str, bool]] = {}
    for line in readme.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("| [") and len(cells) == 6:
            name = re.sub(r"^\[([^\]]+)\].*$", r"\1", cells[0])
            table[name] = {fw: cells[2 + i] == "yes" for i, fw in enumerate(FRAMEWORKS)}
    problems = []
    every = sorted(set().union(*folders.values()))
    for demo in every:
        if demo not in table:
            problems.append(f"{demo}: has a folder but no row in the README table")
            continue
        for fw in FRAMEWORKS:
            has = demo in folders[fw]
            if has != table[demo][fw]:
                problems.append(f"{demo}: README says {fw} {'has' if table[demo][fw] else 'lacks'} it, the folder says otherwise")
        if not (ROOT / "checks" / f"{demo}.json").exists():
            problems.append(f"{demo}: no checks/{demo}.json")
        gaps = [fw for fw in FRAMEWORKS if demo not in folders[fw]]
        if gaps and not re.search(rf"^- `{re.escape(demo)}`.*", readme, re.M):
            problems.append(f"{demo}: missing in {', '.join(gaps)} with no line under 'Gaps' in README.md")
    for demo in table:
        if demo not in every:
            problems.append(f"{demo}: README row with no folder in any framework")
    for fw in FRAMEWORKS:
        print(f"{fw}: {', '.join(folders[fw])}")
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print(f"parity ok: {len(every)} demos")
    return 0


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "parity":
        sys.exit(parity())
    if len(sys.argv) == 4 and sys.argv[1] == "run":
        sys.exit(run(sys.argv[2], sys.argv[3]))
    print(__doc__)
    sys.exit(2)
