# Tech Stack Quick Start

## Recommended Stack (Speed-Optimized)

### Frontend
- **Lovable** for rapid UI generation (sponsor bonus!)
- OR: Next.js + Tailwind + shadcn/ui (if you need more control)
- Recharts or Chart.js for data visualization

### Backend
- **Python + FastAPI** — fastest to prototype, best AI library support
- OR: Node.js + Express if team prefers JS

### AI Layer
- **Claude API** (Anthropic) — tool use, long context, structured output
- OR: OpenAI API as fallback
- LangChain only if you need complex agent orchestration

### Database
- **SQLite** — zero setup, file-based, good enough for demo
- Mock data in JSON files as backup
- Supabase if you need a quick hosted DB

### Deployment (for demo)
- **Local** is fine — just run it on your laptop
- Lovable auto-deploys if you use their platform
- Vercel for quick frontend deploy if needed

## Quick Setup Commands
```bash
# Python backend
python -m venv venv && source venv/bin/activate
pip install fastapi uvicorn anthropic pandas sqlite-utils

# Node frontend (if not using Lovable)
npx create-next-app@latest frontend --typescript --tailwind --app
cd frontend && npm install recharts lucide-react
```

## API Keys to Have Ready
- [ ] Anthropic API key (Claude)
- [ ] OpenAI API key (backup)
- [ ] Any other API keys your project needs

## Environment Setup
```bash
# .env file
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
DATABASE_URL=sqlite:///data.db
```
