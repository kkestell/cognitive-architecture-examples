import asyncio
import datetime
import json

from pydantic_ai import Agent

from examples.helpers import model

agent = Agent(
    model,
    system_prompt=(
        "You are a helpful assistant. Use tools when needed. Be concise in your responses."
    ),
)


@agent.tool_plain
def get_weather(city: str) -> str:
    """Get current weather for a city."""
    return json.dumps({"city": city, "temp_c": 22, "condition": "sunny"})


@agent.tool_plain
def get_date() -> str:
    """Get today's date."""
    return datetime.datetime.now(tz=datetime.UTC).date().isoformat()


@agent.tool_plain
def calculator(expression: str) -> str:
    """Evaluate a math expression."""
    return str(eval(expression))


async def tool_use_demo():
    result = await agent.run(
        "What's the weather in Paris, what's today's date, and what's 17 * 6? Be concise."
    )
    print(result.output)


if __name__ == "__main__":
    asyncio.run(tool_use_demo())
