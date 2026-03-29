# Hackathon Prompt Library

A curated collection of ready-to-use prompts for every phase of the hackathon. Copy, paste, and adapt.

---

## 1. Ideation & Brainstorming

### Generate Fresh Ideas
```
We're at an AI x Robotics hackathon. The sponsor manages 250+ robots across 16+ industries.
Available tracks: GTM Engineering, Operations Engineering, Open Track.
Generate 10 unconventional project ideas that combine AI and robotics in ways judges haven't seen before.
For each idea: one-line pitch, target user, wow factor, and feasibility for a 12-hour build.
```

### Validate & Sharpen an Idea
```
Here's our hackathon idea: [IDEA].
Play devil's advocate. List the 5 biggest risks (technical, market, demo-ability).
Then for each risk, suggest a concrete mitigation we can implement in under 1 hour.
Finally, rewrite our one-liner pitch to be more compelling.
```

### Find the "10x" Angle
```
Our current project idea is: [IDEA].
How can we make this 10x more impressive without 10x more work?
Think about: unexpected data combinations, dramatic live demos, emotional storytelling, viral potential.
Give me 5 "10x amplifiers" ranked by impact-to-effort ratio.
```

### Competitive Landscape Scan
```
We're building [IDEA] for the robotics industry.
What existing products or startups are in this space? What do they charge?
Identify 3 gaps in the market that our hackathon project could uniquely fill.
Frame each gap as a "How might we..." question.
```

---

## 2. Architecture & Technical Planning

### Speed Architecture
```
We have 12 hours to build [IDEA].
Tech stack: Python + FastAPI backend, Next.js/Lovable frontend, Claude API, SQLite.
Design the simplest possible architecture. Include:
- 5 or fewer API endpoints
- Data model (max 4 tables)
- Which parts to fake/mock vs. build for real
- A phased build plan (MVP in 4h, polish in 4h, demo prep in 4h)
```

### API Contract Design
```
We need API contracts between our frontend and backend teams for [FEATURE].
Generate OpenAPI-style endpoint definitions with:
- Route, method, request body, response shape
- Example payloads with realistic robotics data
- Error responses
Output as a JSON schema we can put in shared/contracts/.
```

### Database Schema from Scenario
```
We're building an operations dashboard for a robot fleet. The robots have:
[LIST ATTRIBUTES/DATA POINTS]
Design a SQLite schema that:
- Supports the queries we'll need for our dashboard
- Includes realistic seed data (20+ rows)
- Is simple enough to set up in 10 minutes
Output as a CREATE TABLE + INSERT script.
```

### Pick the Right AI Pattern
```
Our feature needs to: [DESCRIBE WHAT THE AI SHOULD DO].
Which AI pattern fits best and why?
Options: simple prompt, RAG, tool-use agent, multi-agent, chain-of-thought, structured output.
For the recommended pattern, give me a minimal Python implementation using Claude API.
```

---

## 3. Rapid Coding & Implementation

### Scaffold a Feature Fast
```
Generate a complete, working implementation of [FEATURE] using our stack (FastAPI + Claude API).
Requirements:
- [REQ 1]
- [REQ 2]
- [REQ 3]
Include: route handler, any helper functions, and a curl command to test it.
Keep it under 100 lines. No over-engineering.
```

### Build a Claude Tool-Use Agent
```
Build a Claude API agent with tool use that can:
- [CAPABILITY 1]
- [CAPABILITY 2]
- [CAPABILITY 3]
Use the Anthropic Python SDK. Define the tools as proper JSON schemas.
Include the full conversation loop that handles tool calls and returns results.
Add one realistic example interaction as a comment.
```

### Generate Realistic Mock Data
```
Generate realistic mock data for a robotics [fleet/sales/operations] system.
Include: [LIST ENTITIES - e.g., robots, clients, maintenance logs, deals]
Requirements:
- At least 25 records per entity
- Realistic names, dates, metrics, and industry verticals
- Some data should show interesting patterns (anomalies, trends, correlations)
- Output as Python dicts ready to insert into SQLite
```

### Instant Dashboard Component
```
Create a [chart type: line/bar/pie/heatmap] dashboard component showing [METRIC].
Tech: React + Recharts + Tailwind.
Data shape: [DESCRIBE OR PASTE SAMPLE DATA]
Include: title, legend, tooltip, responsive sizing, and a color scheme that looks professional.
Make it look like a real product, not a hackathon prototype.
```

### Debug This Fast
```
This code is broken: [PASTE CODE + ERROR]
I'm at a hackathon and need this fixed in 5 minutes.
1. What's wrong?
2. Give me the exact fix (minimal change).
3. Is there a simpler approach I should use instead?
Don't explain theory — just fix it.
```

---

## 4. AI Prompt Engineering

### Craft a System Prompt
```
Write a system prompt for an AI assistant that:
- Role: [ROLE - e.g., robot fleet advisor, sales engineer, maintenance planner]
- Audience: [WHO USES IT]
- Key behaviors: [LIST 3-5 BEHAVIORS]
- Constraints: [WHAT IT SHOULD NOT DO]
- Output format: [PREFERRED RESPONSE STYLE]
Make it specific enough to be useful but flexible enough to handle edge cases.
```

### Build a Prompt Chain
```
I need a multi-step AI workflow that:
Step 1: [INPUT] -> [OUTPUT 1]
Step 2: [OUTPUT 1] -> [OUTPUT 2]
Step 3: [OUTPUT 2] -> [FINAL OUTPUT]
For each step, write the exact prompt. Use structured output (JSON) between steps.
Include validation logic to catch failures between steps.
```

### Optimize Prompt Quality
```
Here's my current prompt: [PASTE PROMPT]
The output is [DESCRIBE PROBLEM: too vague / wrong format / missing info / hallucinating].
Rewrite the prompt to fix this. Use techniques:
- Few-shot examples if output format matters
- Explicit constraints if it's hallucinating
- Chain-of-thought if reasoning is needed
- Structured output if format matters
Show the improved prompt and explain each change.
```

---

## 5. Demo & Presentation

### Write a Killer Pitch Script
```
Write a 3-minute pitch script for our hackathon project.
Project: [NAME + ONE-LINER]
Problem: [WHAT PROBLEM IT SOLVES]
Solution: [HOW IT WORKS]
Demo highlights: [WHAT WE'LL SHOW LIVE]
Structure: Hook (15s) -> Problem (30s) -> Solution (45s) -> Live Demo (60s) -> Impact (20s) -> Ask (10s)
Make it conversational, not corporate. Include specific numbers and a memorable opening line.
```

### Plan the Live Demo Flow
```
We need to demo [PROJECT] in 2 minutes live.
Features we built: [LIST FEATURES]
Design a demo script that:
- Has a clear narrative thread (not just "and here's another feature")
- Shows the most impressive thing first (in case of tech failure)
- Includes a "wow moment" that makes judges lean forward
- Has a backup plan if the API is slow
Write it as a step-by-step with exact clicks and talking points.
```

### Prepare for Judge Q&A
```
Our project is [DESCRIPTION].
Generate the 10 hardest questions judges might ask, covering:
- Technical depth ("How does your AI handle X edge case?")
- Business viability ("Who pays for this and how much?")
- Differentiation ("How is this different from just using ChatGPT?")
- Scalability ("What happens with 10,000 robots?")
For each question, write a concise, confident answer (max 3 sentences).
```

### Slide Deck Outline
```
Create a 7-slide pitch deck outline for [PROJECT].
Slide 1: Hook — one stat or question that grabs attention
Slide 2: Problem — the pain point with a real-world example
Slide 3: Solution — what we built (screenshot placeholder)
Slide 4: How it works — simple architecture diagram description
Slide 5: Live demo — what we'll show
Slide 6: Impact — metrics, potential, market size
Slide 7: Team + Ask
For each slide: title, 3 bullet points max, and one visual suggestion.
```

---

## 6. Business & Strategy

### Instant Market Sizing
```
Size the market for [PRODUCT/FEATURE] in the robotics industry.
Use a top-down AND bottom-up approach:
- TAM: total addressable market
- SAM: serviceable addressable market
- SOM: realistic year-1 target
Include assumptions and sources. Judges love seeing both approaches converge.
```

### Revenue Model Design
```
Our product is [DESCRIPTION] for [TARGET CUSTOMER].
Design 3 possible revenue models:
1. A SaaS subscription model
2. A usage-based model
3. A creative/hybrid model
For each: pricing tiers, estimated revenue per customer, and why it fits this market.
Recommend which one to pitch at the hackathon and why.
```

### ROI Calculator Logic
```
Build the logic for an ROI calculator that shows customers how much they'd save using [PRODUCT].
Inputs: [LIST - e.g., fleet size, current downtime %, labor costs]
Outputs: annual savings, payback period, efficiency gain %
Include the formulas and realistic default values for a mid-size robotics operation.
Output as a Python function I can call from our API.
```

### Customer Persona
```
Create a detailed buyer persona for our robotics [PRODUCT TYPE].
Include: job title, company size, daily pain points, buying triggers, objections, decision criteria.
Base it on the robotics industry — not generic B2B.
Format as a one-page reference card our whole team can use during the hackathon.
```

---

## 7. Team Productivity & Coordination

### Sprint Planning
```
We have [X] hours left in the hackathon. Our team of [N] people needs to:
Must-have: [LIST CRITICAL FEATURES]
Nice-to-have: [LIST STRETCH FEATURES]
Create a sprint plan with:
- Who does what (Frontend / Backend / AI / Design roles)
- 2-hour time blocks
- Dependencies and handoff points
- A "cut line" — below which we drop features if behind schedule
```

### Unblock Me
```
I'm stuck on [DESCRIBE PROBLEM].
I've tried: [WHAT YOU TRIED]
Error/behavior: [WHAT'S HAPPENING]
I need to move on in the next 15 minutes.
Give me:
1. The most likely fix
2. A workaround if the fix doesn't work
3. A simpler alternative approach to achieve the same goal
```

### Code Review Speed Run
```
Review this code for a hackathon submission:
[PASTE CODE]
Focus only on:
- Bugs that will crash during the demo
- Security issues a judge might call out
- Quick wins to make it look more polished
Skip: style nitpicks, test coverage, documentation. We ship in [X] hours.
```

### Status Update Generator
```
Generate a team status update based on:
Completed: [LIST]
In progress: [LIST]
Blocked: [LIST]
Format it as a quick Slack-style update with priorities for the next 2-hour sprint.
```

---

## 8. Polish & Final Hour

### README in 5 Minutes
```
Write a hackathon README.md for [PROJECT NAME].
Include: one-liner, problem, solution, tech stack, setup instructions, screenshots placeholder, team.
Make it scannable — judges spend 30 seconds on READMEs.
Tone: professional but energetic. No fluff.
```

### UI/UX Quick Wins
```
Our app looks like a hackathon prototype. We have 1 hour to make it look professional.
Current stack: [STACK]
Give me 10 specific CSS/styling changes ranked by visual impact, that each take under 5 minutes:
- Typography, spacing, colors, shadows, animations
- Include exact Tailwind classes or CSS values
```

### Error Handling for Demo Safety
```
Our app has these critical paths during the demo:
1. [PATH 1 - e.g., user submits form -> API call -> AI response]
2. [PATH 2]
3. [PATH 3]
Add graceful error handling to each path so the demo never shows an ugly error.
Include: loading states, fallback content, timeout handling, and retry logic.
Give me the exact code changes needed.
```

### Last-Minute Feature Fake
```
We wanted to build [FEATURE] but ran out of time.
How can we convincingly fake it for the demo without lying to judges?
Options to consider: hardcoded responses, pre-recorded flows, wizard-of-oz, realistic mock data.
Give me the simplest implementation that looks real during a 2-minute demo.
```

---

## 9. Robotics Domain-Specific

### Robot Fleet Health Dashboard
```
Design a fleet health dashboard for 250+ robots across 16 industries.
Key metrics to display: uptime %, error rate, battery/fuel status, utilization, maintenance due.
For each metric: recommended visualization type, alert thresholds, and what action to suggest.
Include a priority scoring algorithm that surfaces the most urgent issues first.
```

### Predictive Maintenance Model
```
Design a predictive maintenance system for a robot fleet.
Available data: [LIST SENSOR DATA / LOGS].
Create:
1. Feature engineering approach (what signals predict failure?)
2. A simple rule-based model we can implement in 2 hours (not ML training)
3. Alert logic with severity levels
4. A natural-language explanation generator using Claude API
Output as pseudocode with realistic thresholds.
```

### Robot Recommendation Engine
```
Build the logic for recommending the right robot for a customer's needs.
Input: industry, use case, budget, facility size, workforce size.
Output: ranked list of robot recommendations with fit scores and reasoning.
Use Future Machine Labs' context: 250+ robots, 16+ industries.
Implement as a Claude tool-use agent that asks clarifying questions.
```

### Industry-Specific Use Case Generator
```
For the [INDUSTRY] sector, generate:
- 5 high-impact robot use cases
- For each: problem solved, estimated ROI, implementation complexity (1-5)
- A one-paragraph sales pitch for each
- Common objections and rebuttals
Format as a reference guide for sales engineers.
```

---

## 10. Winning Edge

### Judge Psychology
```
Analyze what hackathon judges typically look for. Consider:
- Technical impressiveness vs. business viability balance
- Demo quality vs. code quality
- Novelty vs. practicality
- Team presentation vs. individual brilliance
Based on this, what 3 things should we prioritize in our final 2 hours to maximize our score?
Our project: [DESCRIPTION]. Our current state: [WHAT'S DONE / NOT DONE].
```

### Narrative Arc Builder
```
Turn our technical project into a compelling story.
What we built: [DESCRIPTION]
Why we built it: [MOTIVATION]
Create a narrative arc:
- The villain (the problem)
- The hero (our solution)
- The quest (the demo journey)
- The treasure (the impact/numbers)
Write it in a way that a non-technical judge can follow and get excited about.
```

### Post-Hackathon Pitch
```
Our hackathon project [NAME] won/placed at the event.
Help me turn it into a real pitch for:
- Accelerator applications (500 words)
- Angel investor cold email (200 words)
- LinkedIn post announcing the win (150 words)
- A 1-page executive summary for potential enterprise customers
Include specific metrics and future roadmap ideas.
```
