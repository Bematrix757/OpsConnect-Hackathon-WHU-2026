# Parallel AI Agents Workflow

## The Strategy: 3 Agents, Zero Conflicts

### Agent Assignments

| Agent | Workspace | Responsibility | Files Owned |
|-------|-----------|---------------|-------------|
| **Claude Code** | `/workspaces/claude-code/` + root orchestration | Core logic, API integrations, agent loops, data models | `backend/`, `shared/`, config files |
| **Codex** | `/workspaces/codex/` | Isolated modules: data processing, mock data generation, utility scripts | `workspaces/codex/modules/` |
| **Antigravity** | `/workspaces/antigravity/` | UI components, visualizations, demo assets, styling | `workspaces/antigravity/ui/` |

### Rules for Zero Interference
1. **Each agent owns specific directories** — never edit files outside your workspace
2. **Shared interface via JSON contracts** — define API shapes in `shared/contracts/`
3. **No shared state** — each agent works independently
4. **Integration happens manually** — human merges outputs at integration checkpoints

### Integration Points
```
[Codex: data modules] --exports--> shared/contracts/data.json
[Antigravity: UI]     --expects--> shared/contracts/api.json
[Claude Code: backend] --serves--> API matching contracts
```

### Workflow Timeline
```
T+0:00  All agents start simultaneously
T+0:15  Contracts defined (Claude Code writes, others read)
T+1:30  Checkpoint 1: Verify modules work independently
T+2:30  Checkpoint 2: Begin integration
T+3:30  Checkpoint 3: Full system working
T+4:00  Demo prep and polish
```

### Communication Protocol
- Claude Code is the "lead" — defines interfaces
- Codex and Antigravity work to those interfaces
- If blocked, move to next task (never wait)
- Use TODO comments for integration points: `// TODO:INTEGRATE - connect to backend API`
