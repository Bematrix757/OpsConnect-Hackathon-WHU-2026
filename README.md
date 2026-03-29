# AI meets Robotics Hackathon - Vallendar 2026

## Quick Facts
- **Date:** March 29, 2026
- **Location:** Vallendar (WHU), Germany
- **Duration:** 11:30 - 15:45 (4h 15min of hacking)
- **Prize:** EUR 1,000
- **Participants:** 30
- **Hosts:** Lovable + Future Machine Labs (250+ robots, 16+ industries)

## Schedule
| Time  | Event |
|-------|-------|
| 11:00 | Opening, Briefing & Team Matching |
| 11:30 | Hackathon starts |
| 15:45 | Submission deadline |
| 16:00 | Live demonstrations |
| 17:00 | Award ceremony |

## Tracks
1. **GTM Engineering** - AI tools for B2B robotics sales, onboarding, scaling
2. **Operations Engineering** - AI for robot deployment, maintenance, management (databases provided)
3. **Open Track** - Any AI/robotics venture, no restrictions

## Parallel Workspace Strategy
We use 3 AI coding agents simultaneously:
- **Claude Code** → Core app logic, API integrations, complex reasoning tasks
- **Codex** → Isolated modules, data processing, utility functions
- **Antigravity** → UI/frontend, visualizations, demo polish

See `/workspaces/` for agent-specific instructions and boundaries.

## Command Center Automation

The dashboard can now auto-send prompts into the agent apps and show live progress updates.

1. Start the local bridge:
   `python3 scripts/agent_bridge.py serve`
2. Open [`dashboard/index.html`](/Users/benni/Desktop/Coding/HackathonWHU%202026/dashboard/index.html)
3. Use the Agents tab or Prompt Lab to send work to Claude, Codex, Antigravity, or Lovable

If your app names differ, edit [`dashboard/agent-bridge-config.json`](/Users/benni/Desktop/Coding/HackathonWHU%202026/dashboard/agent-bridge-config.json).
For agent-side status updates, see [`skills/11-command-center-automation.md`](/Users/benni/Desktop/Coding/HackathonWHU%202026/skills/11-command-center-automation.md).

## Folder Structure
```
├── skills/          # .md skill files for quick reference
├── dashboard/       # HTML dashboard (customizable)
├── tracks/          # Track-specific prep & code
├── shared/          # Shared prompts, data, utilities
├── workspaces/      # Agent-specific workspaces & rules
├── templates/       # Boilerplate & starter code
└── assets/          # Images, logos, demo materials
```
