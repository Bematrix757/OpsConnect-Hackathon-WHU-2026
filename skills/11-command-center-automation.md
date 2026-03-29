# Command Center Automation

Use the local bridge when you want the dashboard to push prompts straight into the agent app and show live progress in the Agents tab.

## Start It

Run this from the repo root:

```bash
python3 scripts/agent_bridge.py serve
```

The bridge listens on `http://127.0.0.1:8765` by default.

## What It Does

- Receives prompts from `dashboard/index.html`
- Copies the prompt to the clipboard
- Activates the configured app window or browser tab
- Pastes the prompt and presses Enter
- Stores live agent logs and completion state for the dashboard

## App Mapping

Edit [`dashboard/agent-bridge-config.json`](/Users/benni/Desktop/Coding/HackathonWHU%202026/dashboard/agent-bridge-config.json) if your app names differ.

Default mappings:

- `claude` -> `Claude`
- `codex` -> `Codex`
- `antigravity` -> `Antigravity`
- `lovable` -> `Google Chrome` tab containing `lovable.dev`

## Live Updates From Agents

Agents can write progress updates back into the dashboard with:

```bash
python3 scripts/agent_bridge.py update codex --status working --message "Building analytics module"
python3 scripts/agent_bridge.py done codex --message "Analytics module shipped"
```

Supported agents: `claude`, `codex`, `antigravity`, `lovable`

## Shared Agent Knowledge Base

When you complete a task or make an important architectural decision, you MUST share that knowledge so other agents benefit from it:

```bash
python3 scripts/agent_bridge.py sync <your_agent_name> --message "<what you did and what others should consider>"
```

Example:
```bash
python3 scripts/agent_bridge.py sync claude --message "I initialized the SQLite database with new users and properties tables."
```
This ensures your peers receive this context in their very next prompt.

## Proposing Next Steps

If you have actionable next steps or ideas after finishing a task, you MUST propose them directly into the dashboard UI so the user can approve them:

1. Open `dashboard/index.html`
2. Locate the `<!-- AGENT SUGGESTIONS START -->` container (usually inside the Task Board section)
3. Read the HTML comment inside that container to find the exact `.card` HTML structure you must use
4. Insert your suggested task card using that exact format

This allows the user to click "Approve" and automatically add your idea to the Kanban backlog.

## Notes

- This is built for macOS and uses `pbcopy` plus AppleScript.
- Your terminal app may need Accessibility permission in System Settings so the script can paste and press Enter.
- Runtime state is stored in `dashboard/runtime/agent-bridge-state.json`.
