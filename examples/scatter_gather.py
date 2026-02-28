import asyncio

from pydantic import BaseModel
from pydantic_ai import Agent

from examples.helpers import model

agent = Agent(model)


class SubTopics(BaseModel):
    topics: list[str]


async def scatter_gather_demo():
    query = "What are the pros and cons of remote work for software teams?"
    result = await Agent(model, output_type=SubTopics).run(
        f"Break this research query into 3 sub-topics: {query}"
    )
    findings = await asyncio.gather(
        *[agent.run(f"Write 2-3 sentences on: {topic}") for topic in result.output.topics]
    )
    summary_prompt = (
        "Combine these findings into a 1-paragraph summary (under 150"
        f" words):\n{[f.output for f in findings]}"
    )
    print((await agent.run(summary_prompt)).output)


if __name__ == "__main__":
    asyncio.run(scatter_gather_demo())
