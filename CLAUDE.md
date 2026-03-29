# AI x Robotics Hackathon - Vallendar 2026

## Context
This is a hackathon project for the "AI meets Robotics" hackathon on March 29, 2026 in Vallendar, Germany.
Hosted by Lovable and Future Machine Labs (250+ robots, 16+ industries).

## Tracks
1. GTM Engineering - AI tools for B2B robotics sales
2. Operations Engineering - AI for robot fleet management (databases provided)
3. Open Track - Any AI/robotics venture

## Parallel Agent Strategy
Three AI agents work simultaneously without file conflicts:
- **Claude Code**: owns `backend/`, `shared/contracts/`, root config
- **Codex**: owns `workspaces/codex/modules/`
- **Antigravity**: owns `workspaces/antigravity/ui/`

## Tech Stack
- Backend: Python + FastAPI
- AI: Claude API (Anthropic) with tool use
- Frontend: Lovable or Next.js + Tailwind + shadcn/ui
- Database: SQLite or provided databases
- Charts: Recharts

## Key Files
- `/skills/*.md` - Domain knowledge and strategies
- `/shared/contracts/` - API and data contracts (source of truth for interfaces)
- `/templates/` - Starter code templates
- `/dashboard/index.html` - Project command center
