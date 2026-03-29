# Codex Workspace

## Your Role
You handle **isolated, self-contained modules**:
- Data processing scripts
- Mock data generation
- Utility functions
- Analysis modules
- Data transformation pipelines

## Your Files
```
workspaces/codex/modules/
├── data_generator.py    # Generate realistic mock data
├── analytics.py         # Data analysis functions
├── transformers.py      # Data transformation utilities
├── exporters.py         # Export data in various formats
└── tests/               # Quick validation scripts
```

## DO NOT TOUCH
- `backend/` — Claude Code's territory
- `workspaces/antigravity/` — Antigravity's territory
- `shared/contracts/` — Read only, Claude Code defines these

## Interface Contract
- Read API contracts from `shared/contracts/`
- Export your modules so they can be imported by the backend
- Use standard Python with no exotic dependencies
- Each module must work independently (no cross-module imports)

## First Actions
1. Read contracts from `shared/contracts/`
2. Generate mock datasets matching the data schemas
3. Build data processing utilities
4. Create analysis functions that the backend can call

## Dashboard Integration (REQUIRED)
You are part of a multi-agent team. When working, you MUST:
1. Provide live status updates via `agent_bridge.py update` and `done` commands.
2. Share important architectural changes or context with other agents using `agent_bridge.py sync codex --message "..."`.
3. If you have suggested next steps, inject them directly into the `dashboard/index.html` file inside the `<!-- AGENT SUGGESTIONS START -->` container.

For exact commands and HTML formats, read: `skills/11-command-center-automation.md` and the comments in `dashboard/index.html`.
