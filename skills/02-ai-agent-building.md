# AI Agent Building

## What Judges Want to See
- Autonomous behavior (not just chatbot wrapper)
- Real-world applicability to robotics industry
- Multi-step reasoning and tool use
- Integration with external data/APIs

## Quick Stack Options

### Option A: Claude API + Tool Use
```python
from anthropic import Anthropic
client = Anthropic()

# Define tools for the agent
tools = [
    {
        "name": "query_robot_database",
        "description": "Query robot deployment and maintenance data",
        "input_schema": { ... }
    }
]

response = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=4096,
    tools=tools,
    messages=[{"role": "user", "content": prompt}]
)
```

### Option B: LangChain/LangGraph
- Good for complex multi-agent workflows
- Built-in memory and state management
- More boilerplate but more structure

### Option C: Simple Function-Calling Loop
```python
while not done:
    response = call_llm(messages, tools)
    if response.has_tool_call:
        result = execute_tool(response.tool_call)
        messages.append(result)
    else:
        done = True
```

## Key Patterns
- **ReAct Loop**: Reason → Act → Observe → Repeat
- **Tool Augmentation**: Give agent access to databases, APIs, calculators
- **Memory**: Conversation history + vector store for long-term context
- **Guardrails**: Output validation, retry logic, fallback responses

## Demo Tips
- Show the agent's "thinking" in real-time (streaming)
- Have a compelling before/after comparison
- Prepare 2-3 scripted scenarios that showcase different capabilities
