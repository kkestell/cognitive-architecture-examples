import asyncio

from pydantic import BaseModel
from pydantic_ai import Agent

from examples.helpers import model

generator = Agent(model, system_prompt="You are a concise fact writer.")
critic = Agent(model, system_prompt="You are a fact-checker. Identify any inaccuracies concisely.")


class Verdict(BaseModel):
    accurate: bool
    issues: list[str]


async def critic_verifier_demo():
    topic = "Common misconceptions about how gravity works"
    draft_prompt = f"Write 3 key facts about: {topic}"
    draft = (await generator.run(draft_prompt)).output

    for _ in range(3):
        verdict_prompt = f"Fact-check this:\n{draft}"
        verdict = (await Agent(model, output_type=Verdict).run(verdict_prompt)).output
        if verdict.accurate:
            break
        rewrite_prompt = f"Rewrite fixing these issues: {verdict.issues}\n\nOriginal:\n{draft}"
        draft = (await generator.run(rewrite_prompt)).output

    print(draft)


if __name__ == "__main__":
    asyncio.run(critic_verifier_demo())
