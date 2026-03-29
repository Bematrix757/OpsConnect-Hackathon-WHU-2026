"""
Claude AI Agent Starter Template
Simple ReAct loop with tool use.
"""
from anthropic import Anthropic
import json

client = Anthropic()

SYSTEM_PROMPT = """You are an AI operations assistant for Future Machine Labs.
You manage a fleet of 250+ robots across 16+ industries.
Use the tools available to you to help answer questions and take actions."""

TOOLS = [
    {
        "name": "query_robots",
        "description": "Query the robot database. Returns robot status, location, and health data.",
        "input_schema": {
            "type": "object",
            "properties": {
                "filter_status": {
                    "type": "string",
                    "enum": ["active", "maintenance", "offline", "all"],
                    "description": "Filter robots by status"
                },
                "industry": {
                    "type": "string",
                    "description": "Filter by industry (optional)"
                }
            },
            "required": ["filter_status"]
        }
    },
    {
        "name": "predict_maintenance",
        "description": "Run predictive maintenance analysis on a specific robot.",
        "input_schema": {
            "type": "object",
            "properties": {
                "robot_id": {
                    "type": "string",
                    "description": "The robot ID to analyze"
                }
            },
            "required": ["robot_id"]
        }
    },
    {
        "name": "generate_report",
        "description": "Generate a fleet health report.",
        "input_schema": {
            "type": "object",
            "properties": {
                "report_type": {
                    "type": "string",
                    "enum": ["daily", "weekly", "incident"],
                    "description": "Type of report to generate"
                }
            },
            "required": ["report_type"]
        }
    }
]


def execute_tool(tool_name: str, tool_input: dict) -> str:
    """Execute a tool and return the result. Replace with real implementations."""
    if tool_name == "query_robots":
        return json.dumps({
            "robots": [
                {"id": "r-001", "model": "FML-X200", "status": "active", "uptime": 98.5},
                {"id": "r-002", "model": "FML-A100", "status": "maintenance", "uptime": 85.2},
            ],
            "total": 256,
            "filtered": 2
        })
    elif tool_name == "predict_maintenance":
        return json.dumps({
            "robot_id": tool_input["robot_id"],
            "prediction": "Battery degradation detected",
            "confidence": 0.87,
            "recommended_action": "Schedule battery replacement within 2 weeks",
            "urgency": "medium"
        })
    elif tool_name == "generate_report":
        return json.dumps({
            "report_type": tool_input["report_type"],
            "summary": "Fleet operating at 97.2% average uptime. 12 incidents this month, down from 18 last month.",
            "highlights": ["3 robots due for maintenance", "New deployment in logistics sector performing above expectations"]
        })
    return json.dumps({"error": f"Unknown tool: {tool_name}"})


def run_agent(user_message: str) -> str:
    """Run the agent loop until it produces a final response."""
    messages = [{"role": "user", "content": user_message}]

    while True:
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        # Check if we need to handle tool use
        if response.stop_reason == "tool_use":
            # Process all tool calls
            tool_results = []
            assistant_content = response.content

            for block in response.content:
                if block.type == "tool_use":
                    result = execute_tool(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    })

            messages.append({"role": "assistant", "content": assistant_content})
            messages.append({"role": "user", "content": tool_results})
        else:
            # Final text response
            for block in response.content:
                if hasattr(block, "text"):
                    return block.text
            return "No response generated."


if __name__ == "__main__":
    print("AI Fleet Assistant Ready. Type 'quit' to exit.\n")
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            break
        response = run_agent(user_input)
        print(f"\nAssistant: {response}\n")
