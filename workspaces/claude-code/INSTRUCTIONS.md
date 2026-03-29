# Claude Code Workspace

## Your Role
You are the **lead agent**. You own:
- Backend API (FastAPI)
- AI agent logic (Claude API tool-use loops)
- Data models and database setup
- API contracts (define interfaces for other agents)
- Root-level project orchestration

## Your Files
```
backend/
├── main.py          # FastAPI app entry point
├── agent.py         # AI agent logic
├── models.py        # Data models
├── database.py      # DB setup and queries
├── routes/          # API endpoints
└── services/        # Business logic

shared/contracts/    # API interface definitions (you define, others consume)
```

## DO NOT TOUCH
- `workspaces/codex/` — Codex's territory
- `workspaces/antigravity/` — Antigravity's territory
- Any UI/frontend files

## First Actions
1. Define API contracts in `shared/contracts/`
2. Set up FastAPI skeleton with routes
3. Implement core AI agent logic
4. Connect to database
5. Test endpoints locally

## Dashboard Integration (REQUIRED)
You are part of a multi-agent team. When working, you MUST:
1. Provide live status updates via `agent_bridge.py update` and `done` commands.
2. Share important architectural changes or context with other agents using `agent_bridge.py sync claude --message "..."`.
3. If you have suggested next steps, inject them directly into the `dashboard/index.html` file inside the `<!-- AGENT SUGGESTIONS START -->` container.

For exact commands and HTML formats, read: `skills/11-command-center-automation.md` and the comments in `dashboard/index.html`.
