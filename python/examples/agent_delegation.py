import asyncio

from pydantic_ai import Agent, RunContext

from examples.helpers import model

research_agent = Agent(
    model,
    output_type=list[str],
    system_prompt="You are a researcher. Return a concise list of key facts.",
)

writer_agent = Agent(
    model,
    system_prompt=(
        "You are a blog writer. Use the `research` tool to gather facts, "
        "then write a concise, short blog post. You must return only the final post."
    ),
)


@writer_agent.tool
async def research(ctx: RunContext[None], topic: str) -> list[str]:
    """Delegate to a research agent to gather facts on a topic."""
    result = await research_agent.run(
        f"List 3 key facts about: {topic}",
        usage=ctx.usage,
    )
    return result.output


async def agent_delegation_demo():
    result = await writer_agent.run(
        "Write a concise blog post (under 200 words) about the history of the Python programming"
        " language."
    )
    print(result.output)
    print(f"\nTotal usage: {result.usage()}")


if __name__ == "__main__":
    asyncio.run(agent_delegation_demo())
