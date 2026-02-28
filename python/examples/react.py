import asyncio

from pydantic_ai import Agent

from examples.helpers import model

agent = Agent(model, system_prompt="You are a helpful assistant. Be concise in your responses.")


@agent.tool_plain
def search(query: str) -> str:
    """Search for information."""
    return (
        f"Search result for '{query}': Python is a programming language created by Guido van"
        " Rossum."
    )


@agent.tool_plain
def calculator(expression: str) -> str:
    """Evaluate a mathematical expression."""
    return str(eval(expression))


async def react_demo():
    result = await agent.run(
        "What year was Python first released, and what is that year multiplied by 3?"
    )
    print(result.output)


if __name__ == "__main__":
    asyncio.run(react_demo())
