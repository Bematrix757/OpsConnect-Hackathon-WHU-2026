#!/bin/bash
# ─────────────────────────────────────────────────────────────────
#  Hackathon Agent Bridge  –  one-click launcher
#  Double-click this file in Finder to start the bridge.
#
#  ❗ FIRST-TIME SETUP (do once):
#     System Settings → Privacy & Security → Accessibility
#     → Click [+] and add "Terminal"
#     Without this, prompts cannot be pasted into agent apps.
# ─────────────────────────────────────────────────────────────────

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Kill any stale bridge on port 8765
EXISTING=$(lsof -ti tcp:8765 2>/dev/null)
if [ -n "$EXISTING" ]; then
    echo "Stopping old bridge (PID $EXISTING)..."
    kill "$EXISTING" 2>/dev/null
    sleep 0.5
fi

echo ""
echo "Project: $SCRIPT_DIR"
echo ""

python3 scripts/agent_bridge.py serve
