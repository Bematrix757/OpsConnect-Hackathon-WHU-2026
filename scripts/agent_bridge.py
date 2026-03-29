#!/usr/bin/env python3
"""
Local bridge between the hackathon command center and the agent apps.

Runs a tiny HTTP API that the dashboard can call to:
- paste prompts into Codex / Claude / Antigravity / Lovable
- keep live status logs for each agent
- let agents report progress and completion back to the dashboard
"""

from __future__ import annotations

import argparse
import ctypes
import ctypes.util
import json
import os
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
RUNTIME_DIR = ROOT / "dashboard" / "runtime"
STATE_FILE = RUNTIME_DIR / "agent-bridge-state.json"
CONFIG_FILE = ROOT / "dashboard" / "agent-bridge-config.json"
DEFAULT_PORT = 8765
AGENTS = ("claude", "codex", "antigravity", "lovable")
STATE_LOCK = threading.Lock()


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def runtime_state_template() -> dict[str, Any]:
    return {
        "updated_at": now_iso(),
        "next_log_id": 1,
        "agents": {
            agent: {
                "status": "idle",
                "last_message": "",
                "last_prompt": "",
                "logs": [],
            }
            for agent in AGENTS
        },
    }


def ensure_runtime_files() -> None:
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    if not STATE_FILE.exists():
        save_state(runtime_state_template())


def load_json(path: Path, default: dict[str, Any]) -> dict[str, Any]:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text())
    except json.JSONDecodeError:
        return default


def load_config() -> dict[str, Any]:
    default = {
        "port": DEFAULT_PORT,
        "agents": {
            "claude": {
                "display_name": "Claude Code",
                "app_name": "Claude",
            },
            "codex": {
                "display_name": "Codex",
                "app_name": "Codex",
            },
            "antigravity": {
                "display_name": "Antigravity",
                "app_name": "Antigravity",
            },
            "lovable": {
                "display_name": "Lovable",
                "app_name": "Google Chrome",
                "browser_tab_hint": "lovable.dev",
            },
        },
    }
    return load_json(CONFIG_FILE, default)


def load_state() -> dict[str, Any]:
    return load_json(STATE_FILE, runtime_state_template())


def save_state(state: dict[str, Any]) -> None:
    state["updated_at"] = now_iso()
    STATE_FILE.write_text(json.dumps(state, indent=2))


def agent_entry(state: dict[str, Any], agent: str) -> dict[str, Any]:
    return state.setdefault("agents", {}).setdefault(
        agent,
        {"status": "idle", "last_message": "", "last_prompt": "", "logs": []},
    )


def append_log(agent: str, message: str, kind: str = "system", status: str | None = None) -> dict[str, Any]:
    with STATE_LOCK:
        state = load_state()
        entry = agent_entry(state, agent)
        if status:
            entry["status"] = status
        entry["last_message"] = message
        log_id = int(state.get("next_log_id", 1))
        state["next_log_id"] = log_id + 1
        log_entry = {
            "id": log_id,
            "timestamp": now_iso(),
            "kind": kind,
            "message": message,
        }
        entry.setdefault("logs", []).append(log_entry)
        entry["logs"] = entry["logs"][-80:]
        save_state(state)
        return log_entry


def update_agent(agent: str, status: str | None = None, message: str | None = None, kind: str = "system") -> dict[str, Any]:
    with STATE_LOCK:
        state = load_state()
        entry = agent_entry(state, agent)
        if status:
            entry["status"] = status
        if message:
            entry["last_message"] = message
            log_id = int(state.get("next_log_id", 1))
            state["next_log_id"] = log_id + 1
            log_entry = {
                "id": log_id,
                "timestamp": now_iso(),
                "kind": kind,
                "message": message,
            }
            entry.setdefault("logs", []).append(log_entry)
            entry["logs"] = entry["logs"][-80:]
        save_state(state)
        return entry


def add_sync_note(agent: str, message: str) -> None:
    with STATE_LOCK:
        state = load_state()
        state.setdefault("sync_notes", []).append({
            "agent": agent,
            "timestamp": now_iso(),
            "message": message
        })
        # Keep the last 100 notes
        state["sync_notes"] = state["sync_notes"][-100:]
        save_state(state)


def copy_to_clipboard(text: str) -> None:
    subprocess.run(["pbcopy"], input=text.encode("utf-8"), check=True)


def run_osascript(script: str, timeout: int = 8) -> None:
    subprocess.run(["osascript", "-e", script], check=True, timeout=timeout)


def check_accessibility() -> bool:
    """Return True if System Events can manipulate windows (needs Accessibility permission)."""
    script = '''
        tell application "System Events"
            return (count of processes whose name is "Finder") > 0
        end tell
    '''
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
        output = (result.stdout or "").strip().lower()
        return result.returncode == 0 and output not in ("", "0", "false")
    except Exception:
        return False


def escape_applescript(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def is_process_running(app_name: str) -> bool:
    patterns = [
        app_name,
        f"/Applications/{app_name}.app",
        f"{app_name} Helper",
    ]
    for pattern in patterns:
        result = subprocess.run(
            ["pgrep", "-if", pattern],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode == 0 and (result.stdout or "").strip():
            return True

    script = f'''
        try
            tell application "System Events"
                return exists process "{escape_applescript(app_name)}"
            end tell
        on error
            return false
        end try
    '''
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True,
        check=False,
    )
    return (result.stdout or "").strip().lower() == "true"


def launch_application(target: dict[str, Any]) -> None:
    app_name = target.get("app_name")
    if not app_name:
        raise RuntimeError("Missing app_name in agent bridge config.")

    if is_process_running(app_name):
        return

    launch_path = target.get("launch_path")
    if launch_path and os.path.exists(launch_path):
        subprocess.run(["open", launch_path], check=True)
    else:
        subprocess.run(["open", "-a", app_name], check=True)

    for _ in range(40):
        time.sleep(0.25)
        if is_process_running(app_name):
            return

    raise RuntimeError(f"Failed to launch {app_name}.")


def focus_target(target: dict[str, Any]) -> None:
    app_name = target.get("app_name")
    if not app_name:
        raise RuntimeError("Missing app_name in agent bridge config.")

    launch_application(target)

    browser_tab_hint = target.get("browser_tab_hint")
    if browser_tab_hint:
        hint = escape_applescript(browser_tab_hint)
        app = escape_applescript(app_name)
        if app_name == "Safari":
            script = f'''
                tell application "{app}" to activate
                tell application "{app}"
                    repeat with w in windows
                        repeat with t in tabs of w
                            if (URL of t contains "{hint}") or (name of t contains "{hint}") then
                                set current tab of w to t
                                set index of w to 1
                                return
                            end if
                        end repeat
                    end repeat
                end tell
            '''
        else:
            script = f'''
                tell application "{app}" to activate
                tell application "{app}"
                    repeat with w in windows
                        set tabIndex to 0
                        repeat with t in tabs of w
                            set tabIndex to tabIndex + 1
                            if (URL of t contains "{hint}") or (title of t contains "{hint}") then
                                set active tab index of w to tabIndex
                                set index of w to 1
                                return
                            end if
                        end repeat
                    end repeat
                end tell
            '''
        run_osascript(script)
        return

    script = f'tell application "{escape_applescript(app_name)}" to activate'
    run_osascript(script)


def send_keystroke(key: str, modifiers: list[str] | None = None) -> None:
    modifiers = modifiers or []
    if len(key) != 1:
        raise RuntimeError("send_keystroke currently supports single-character keys only.")

    mods = ""
    if modifiers:
        mods = " using {" + ", ".join(f"{modifier} down" for modifier in modifiers) + "}"
    script = f'''
        tell application "System Events"
            keystroke "{escape_applescript(key)}"{mods}
        end tell
    '''
    run_osascript(script)


def type_text(text: str) -> None:
    # Use the macOS clipboard through AppleScript instead of pbcopy for app-specific reliability.
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    script = f'''
        set the clipboard to "{escaped}"
        tell application "System Events"
            keystroke "v" using command down
        end tell
    '''
    run_osascript(script)


def cg_click(x: float, y: float) -> None:
    """Perform a mouse click at (x, y) using CoreGraphics (no Accessibility permission needed)."""
    _cg = ctypes.CDLL(ctypes.util.find_library("CoreGraphics"))

    class CGPoint(ctypes.Structure):
        _fields_ = [("x", ctypes.c_double), ("y", ctypes.c_double)]

    # CGEventCreateMouseEvent(source, mouseType, mouseCursorPosition, mouseButton)
    _cg.CGEventCreateMouseEvent.restype = ctypes.c_void_p
    _cg.CGEventCreateMouseEvent.argtypes = [
        ctypes.c_void_p, ctypes.c_uint32, CGPoint, ctypes.c_uint32,
    ]
    _cg.CGEventPost.argtypes = [ctypes.c_uint32, ctypes.c_void_p]
    _cg.CFRelease.argtypes = [ctypes.c_void_p]

    kCGEventLeftMouseDown = 1
    kCGEventLeftMouseUp = 2
    kCGMouseButtonLeft = 0
    kCGHIDEventTap = 0

    point = CGPoint(x, y)
    down = _cg.CGEventCreateMouseEvent(None, kCGEventLeftMouseDown, point, kCGMouseButtonLeft)
    up = _cg.CGEventCreateMouseEvent(None, kCGEventLeftMouseUp, point, kCGMouseButtonLeft)
    _cg.CGEventPost(kCGHIDEventTap, down)
    time.sleep(0.05)
    _cg.CGEventPost(kCGHIDEventTap, up)
    _cg.CFRelease(down)
    _cg.CFRelease(up)


def click_front_window(target: dict[str, Any]) -> bool:
    click_target = target.get("click_target")
    app_name = target.get("app_name")
    if not click_target or not app_name:
        return False

    x_px = click_target.get("x_px")
    y_px = click_target.get("y_px")
    x_ratio = click_target.get("x_ratio")
    y_ratio = click_target.get("y_ratio")
    use_pixels = x_px is not None and y_px is not None
    use_ratios = x_ratio is not None and y_ratio is not None
    if not use_pixels and not use_ratios:
        return False

    if use_ratios and not use_pixels:
        # Resolve ratios to absolute pixels using the front window frame.
        frame = get_front_window_frame(app_name)
        x_px = frame["x"] + frame["width"] * float(x_ratio)
        y_px = frame["y"] + frame["height"] * float(y_ratio)

    cg_click(float(x_px), float(y_px))
    return True


def focus_via_shortcut(target: dict[str, Any]) -> bool:
    shortcut = target.get("focus_shortcut")
    if not shortcut:
        return False

    key = shortcut.get("key")
    modifiers = shortcut.get("modifiers", [])
    if not key:
        return False

    send_keystroke(key, modifiers)
    return True


def focus_input(target: dict[str, Any]) -> None:
    app_name = target.get("app_name")
    if not app_name:
        raise RuntimeError("Missing app_name in agent bridge config.")

    app = escape_applescript(app_name)
    strategy = target.get("focus_strategy", "first")
    if strategy not in {"first", "last"}:
        strategy = "first"

    order = "normal"
    if strategy == "last":
        order = "reverse"

    script = f'''
        tell application "System Events"
            if not (exists process "{app}") then error "Process {app_name} is not running."
            tell process "{app}"
                set frontmost to true
                delay 0.1

                try
                    if "{strategy}" is "first" then
                        set value of attribute "AXFocused" of first text area of front window to true
                        return "text_area"
                    end if
                end try

                try
                    if "{strategy}" is "first" then
                        set value of attribute "AXFocused" of first text field of front window to true
                        return "text_field"
                    end if
                end try

                -- Try to find by role in a flatter way (avoid entire contents)
                try
                    repeat with uiElement in (UI elements of front window)
                        try
                            if role of uiElement is "AXTextArea" then
                                set value of attribute "AXFocused" of uiElement to true
                                return "flat_text_area"
                            end if
                        end try
                        -- Look one level deeper (common for Electron sidebars)
                        try
                            repeat with subElement in (UI elements of uiElement)
                                if role of subElement is "AXTextArea" then
                                    set value of attribute "AXFocused" of subElement to true
                                    return "deep_text_area"
                                end if
                            end repeat
                        end try
                    end repeat
                end try

                try
                    if "{strategy}" is "last" then
                        set value of attribute "AXFocused" of last text area of front window to true
                        return "last_text_area"
                    end if
                end try

                try
                    if "{strategy}" is "last" then
                        set value of attribute "AXFocused" of last text field of front window to true
                        return "last_text_field"
                    end if
                end try

                return "none"
            end tell
        end tell
    '''
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True,
        check=True,
    )
    mode = (result.stdout or "").strip()
    if mode == "none":
        raise RuntimeError(
            f"Could not focus an input field in {app_name}. "
            "Make sure the target chat/thread is open and Accessibility access is enabled."
        )


def paste_and_submit() -> None:
    script = '''
        tell application "System Events"
            delay 0.4
            keystroke "v" using command down
            delay 0.3
            key code 36
        end tell
    '''
    run_osascript(script)


def press_enter() -> None:
    script = '''
        tell application "System Events"
            key code 36
        end tell
    '''
    run_osascript(script)


def dispatch_prompt(agent: str, message: str, prompt: str) -> dict[str, Any]:
    config = load_config()
    target = config.get("agents", {}).get(agent)
    if not target:
        raise RuntimeError(f"No target configured for agent '{agent}'.")

    with STATE_LOCK:
        state = load_state()
        entry = agent_entry(state, agent)
        entry["status"] = "working"
        entry["last_message"] = message
        entry["last_prompt"] = prompt
        save_state(state)

    append_log(agent, f"Dispatching prompt to {target.get('display_name', agent)}.", kind="system", status="working")
    focus_target(target)
    time.sleep(0.8)
    used_shortcut = focus_via_shortcut(target)
    time.sleep(0.3 if used_shortcut else 0.05)
    try:
        used_click_target = click_front_window(target)
    except (subprocess.TimeoutExpired, Exception) as exc:
        append_log(agent, f"click_front_window failed ({exc}); falling back to focus_input.", kind="system")
        used_click_target = False
    time.sleep(0.25 if used_click_target else 0.05)
    if not used_click_target:
        try:
            focus_input(target)
        except (subprocess.TimeoutExpired, Exception) as exc:
            if not used_shortcut:
                raise RuntimeError(
                    f"Could not focus {target.get('app_name')} input field. "
                    "Make sure Accessibility permissions are granted to Terminal in "
                    "System Settings → Privacy & Security → Accessibility."
                ) from exc
    time.sleep(0.1)
    input_mode = target.get("input_mode", "clipboard")
    try:
        if input_mode == "direct_type":
            type_text(prompt)
            time.sleep(0.1)
            press_enter()
        else:
            copy_to_clipboard(prompt)
            time.sleep(0.05)
            paste_and_submit()
    except (subprocess.TimeoutExpired, Exception) as exc:
        raise RuntimeError(
            f"Failed to paste/submit prompt to {target.get('app_name')}. "
            "Make sure Terminal has Accessibility permission in "
            "System Settings → Privacy & Security → Accessibility."
        ) from exc
    append_log(agent, "Prompt pasted and submitted.", kind="ok", status="working")

    return {
        "ok": True,
        "agent": agent,
        "target": target.get("display_name", agent),
    }


def get_mouse_location() -> tuple[float, float]:
    script = r'''
        ObjC.import('Cocoa');
        const point = $.NSEvent.mouseLocation;
        const screen = $.NSScreen.screens.js[0];
        const screenHeight = screen.frame.size.height;
        const x = Number(point.x);
        const y = Number(screenHeight - point.y);
        console.log(JSON.stringify({x, y}));
    '''
    result = subprocess.run(
        ["osascript", "-l", "JavaScript", "-e", script],
        capture_output=True,
        text=True,
        check=False,
    )
    raw = (result.stdout or "").strip() or (result.stderr or "").strip()
    if result.returncode != 0 or not raw:
        err = (result.stderr or "").strip()
        raise RuntimeError(
            "Could not read the mouse position from macOS. "
            "Make sure Terminal has the needed permissions and try again. "
            f"stdout={raw!r} stderr={err!r}"
        )
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Unexpected mouse-position output from macOS: {raw!r}") from exc
    return float(payload["x"]), float(payload["y"])


def get_front_window_frame(app_name: str) -> dict[str, float]:
    script = f'''
        tell application "System Events"
            tell process "{escape_applescript(app_name)}"
                set {{winX, winY}} to position of front window
                set {{winW, winH}} to size of front window
                return (winX as text) & "," & (winY as text) & "," & (winW as text) & "," & (winH as text)
            end tell
        end tell
    '''
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(
            f"Timed out while reading the front window frame for {app_name}. "
            "This usually means macOS Accessibility permissions are blocking System Events "
            "from inspecting the app window."
        ) from exc
    raw = (result.stdout or "").strip() or (result.stderr or "").strip()
    if result.returncode != 0 or not raw:
        raise RuntimeError(
            f"Could not read the front window frame for {app_name}. "
            "macOS Accessibility permissions may be blocking System Events."
        )
    try:
        win_x, win_y, win_w, win_h = [float(part) for part in raw.split(",")]
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(f"Unexpected front-window frame output for {app_name}: {raw!r}") from exc
    return {"x": win_x, "y": win_y, "width": win_w, "height": win_h}


def cmd_calibrate(args: argparse.Namespace) -> int:
    config = load_config()
    target = config.get("agents", {}).get(args.agent)
    if not target:
        raise RuntimeError(f"No target configured for agent '{args.agent}'.")

    focus_target(target)
    wait_seconds = max(0, int(args.countdown))
    if wait_seconds:
        print(f"Hover your mouse over the {args.agent} input field.")
        for remaining in range(wait_seconds, 0, -1):
            print(f"Capturing in {remaining}...", flush=True)
            time.sleep(1)

    print("Reading mouse position...", flush=True)
    mouse_x, mouse_y = get_mouse_location()
    print("Reading front window frame...", flush=True)
    frame = get_front_window_frame(target["app_name"])
    x_ratio = round((mouse_x - frame["x"]) / frame["width"], 4)
    y_ratio = round((mouse_y - frame["y"]) / frame["height"], 4)

    x_ratio = min(max(x_ratio, 0.0), 1.0)
    y_ratio = min(max(y_ratio, 0.0), 1.0)

    payload = {
        "agent": args.agent,
        "app_name": target["app_name"],
        "mouse": {"x": round(mouse_x, 1), "y": round(mouse_y, 1)},
        "window": frame,
        "click_target": {
            "x_px": round(mouse_x, 1),
            "y_px": round(mouse_y, 1),
            "x_ratio": x_ratio,
            "y_ratio": y_ratio
        },
    }

    if args.write:
        config.setdefault("agents", {}).setdefault(args.agent, {})["click_target"] = {
            "x_px": payload["click_target"]["x_px"],
            "y_px": payload["click_target"]["y_px"],
        }
        CONFIG_FILE.write_text(json.dumps(config, indent=2))
        print(f"Updated {CONFIG_FILE} for {args.agent}.")

    print(json.dumps(payload, indent=2))
    return 0


class BridgeHandler(BaseHTTPRequestHandler):
    server_version = "HackathonAgentBridge/1.0"

    def _send_json(self, payload: dict[str, Any], status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:  # noqa: N802
        self._send_json({"ok": True})

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/health":
            self._send_json({"ok": True, "updated_at": now_iso()})
            return
        if self.path == "/api/state":
            ensure_runtime_files()
            with STATE_LOCK:
                state = load_state()
            self._send_json({"ok": True, "state": state, "config": load_config()})
            return
        self._send_json({"ok": False, "error": "Not found"}, status=404)

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            self._send_json({"ok": False, "error": "Invalid JSON"}, status=400)
            return

        if self.path == "/api/dispatch":
            agent = payload.get("agent")
            message = payload.get("message", "").strip()
            prompt = payload.get("prompt", "").strip()
            if agent not in AGENTS or not message or not prompt:
                self._send_json({"ok": False, "error": "agent, message and prompt are required"}, status=400)
                return
            try:
                result = dispatch_prompt(agent, message, prompt)
            except Exception as exc:  # noqa: BLE001
                append_log(agent, f"Dispatch failed: {exc}", kind="err", status="error")
                self._send_json({"ok": False, "error": str(exc)}, status=500)
                return
            self._send_json(result)
            return

        if self.path == "/api/update":
            agent = payload.get("agent")
            if agent not in AGENTS:
                self._send_json({"ok": False, "error": "Unknown agent"}, status=400)
                return
            status = payload.get("status")
            message = payload.get("message")
            kind = payload.get("kind", "system")
            entry = update_agent(agent, status=status, message=message, kind=kind)
            self._send_json({"ok": True, "agent": agent, "entry": entry})
            return

        if self.path == "/api/sync":
            agent = payload.get("agent")
            message = payload.get("message")
            if not agent or not message:
                self._send_json({"ok": False, "error": "agent and message are required"}, status=400)
                return
            add_sync_note(agent, message)
            self._send_json({"ok": True, "agent": agent})
            return

        self._send_json({"ok": False, "error": "Not found"}, status=404)

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A003
        return


def cmd_serve(args: argparse.Namespace) -> int:
    ensure_runtime_files()
    config = load_config()
    port = int(args.port or config.get("port") or DEFAULT_PORT)

    print("\n╔══════════════════════════════════════════╗")
    print("║       Hackathon Agent Bridge v1.1        ║")
    print("╚══════════════════════════════════════════╝\n")

    print("Checking macOS Accessibility permissions... ", end="", flush=True)
    if check_accessibility():
        print("✓ OK")
    else:
        print("✗ NOT GRANTED\n")
        print("┌─────────────────────────────────────────────────────────┐")
        print("│  ⚠️  Accessibility permission missing!                   │")
        print("│                                                         │")
        print("│  The bridge cannot paste prompts into apps without it.  │")
        print("│                                                         │")
        print("│  Fix in 3 steps:                                        │")
        print("│  1. Open: System Settings → Privacy & Security          │")
        print("│           → Accessibility                               │")
        print("│  2. Add 'Terminal' to the list (click + to add it)      │")
        print("│  3. Stop this bridge (Ctrl+C) and run it again          │")
        print("└─────────────────────────────────────────────────────────┘\n")
        print("Bridge will still start, but app automation will fail")
        print("until Accessibility is granted.\n")

    server = ThreadingHTTPServer(("127.0.0.1", port), BridgeHandler)
    print(f"Agent bridge listening on http://127.0.0.1:{port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping agent bridge.")
    finally:
        server.server_close()
    return 0


def cmd_update(args: argparse.Namespace) -> int:
    ensure_runtime_files()
    update_agent(args.agent, status=args.status, message=args.message, kind=args.kind)
    print(f"Updated {args.agent}: {args.status or 'unchanged'}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Hackathon command center agent bridge")
    subparsers = parser.add_subparsers(dest="command", required=True)

    serve = subparsers.add_parser("serve", help="Run the local HTTP bridge")
    serve.add_argument("--port", type=int, default=None, help="Override the bridge port")
    serve.set_defaults(func=cmd_serve)

    calibrate = subparsers.add_parser("calibrate", help="Capture click ratios from current mouse hover position")
    calibrate.add_argument("agent", choices=AGENTS)
    calibrate.add_argument("--countdown", type=int, default=5, help="Seconds to wait while you hover the target input")
    calibrate.add_argument("--write", action="store_true", help="Write the captured click_target into the config file")
    calibrate.set_defaults(func=cmd_calibrate)

    update = subparsers.add_parser("update", help="Write a status/log update for an agent")
    update.add_argument("agent", choices=AGENTS)
    update.add_argument("--status", choices=("idle", "working", "done", "error"), default=None)
    update.add_argument("--kind", choices=("system", "ok", "err", "sent"), default="system")
    update.add_argument("--message", default="", help="Log line to append")
    update.set_defaults(func=cmd_update)

    sync = subparsers.add_parser("sync", help="Add a shared cross-agent knowledge note")
    sync.add_argument("agent", choices=AGENTS)
    sync.add_argument("--message", required=True, help="Knowledge or summary to share with other agents")

    def _sync(args: argparse.Namespace) -> int:
        ensure_runtime_files()
        add_sync_note(args.agent, args.message)
        print(f"Added sync note for {args.agent}")
        return 0

    sync.set_defaults(func=_sync)

    done = subparsers.add_parser("done", help="Mark an agent as done with an optional message")
    done.add_argument("agent", choices=AGENTS)
    done.add_argument("--message", default="Finished assigned task.")

    def _done(args: argparse.Namespace) -> int:
        ensure_runtime_files()
        update_agent(args.agent, status="done", message=args.message, kind="ok")
        print(f"Marked {args.agent} done")
        return 0

    done.set_defaults(func=_done)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
