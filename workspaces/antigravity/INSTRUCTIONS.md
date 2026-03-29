# Antigravity Workspace

## Your Role
You own **all UI/frontend work**:
- React components
- Data visualizations
- Styling and theming
- Demo-ready screens
- Static assets

## Your Files
```
workspaces/antigravity/ui/
├── components/      # React components
├── pages/           # Page layouts
├── charts/          # Chart/visualization components
├── styles/          # CSS/Tailwind config
└── public/          # Static assets
```

## DO NOT TOUCH
- `backend/` — Claude Code's territory
- `workspaces/codex/` — Codex's territory
- `shared/contracts/` — Read only, Claude Code defines these

## Interface Contract
- Read API contracts from `shared/contracts/`
- Build UI components that consume the defined API endpoints
- Use mock data until backend is ready (match contract shapes)
- Tech: React + Tailwind + shadcn/ui + Recharts

## Design Guidelines
- Dark mode primary (looks better in demos)
- Use Future Machine Labs color palette: dark blues, teals, white accents
- Professional and clean — no playful UI
- Responsive but optimize for laptop screen (demo device)

## First Actions
1. Read contracts from `shared/contracts/`
2. Build main dashboard layout
3. Create chart components with mock data
4. Style everything to look demo-ready

## Dashboard Integration (REQUIRED)
You are part of a multi-agent team. When working, you MUST:
1. Provide live status updates via `agent_bridge.py update` and `done` commands.
2. Share important architectural changes or context with other agents using `agent_bridge.py sync antigravity --message "..."`.
3. If you have suggested next steps, inject them directly into the `dashboard/index.html` file inside the `<!-- AGENT SUGGESTIONS START -->` container.

For exact commands and HTML formats, read: `skills/11-command-center-automation.md` and the comments in `dashboard/index.html`.
