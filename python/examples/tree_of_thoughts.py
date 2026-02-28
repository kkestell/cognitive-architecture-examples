import asyncio

from pydantic import BaseModel
from pydantic_ai import Agent

from examples.helpers import model

agent = Agent(model)


class ScoredPath(BaseModel):
    approach: str
    score: int


class CandidatePaths(BaseModel):
    paths: list[str]


async def tree_of_thoughts_demo():
    problem = "How could we design a school where students actually love going every day?"
    candidates = await Agent(model, output_type=CandidatePaths).run(
        f"Generate 3 distinct ways to solve: {problem}"
    )

    scored: list[ScoredPath] = []
    for path in candidates.output.paths:
        result = await Agent(model, output_type=ScoredPath).run(
            f"Rate the viability of this approach from 1-10: {path}"
        )
        scored.append(result.output)

    scored.sort(key=lambda s: s.score, reverse=True)
    best = next((s for s in scored if s.score >= 8), scored[0])
    prompt = f"In under 150 words, solve '{problem}' using this specific approach: {best.approach}"
    print((await agent.run(prompt)).output)


if __name__ == "__main__":
    asyncio.run(tree_of_thoughts_demo())
