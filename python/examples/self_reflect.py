import asyncio

from pydantic import BaseModel
from pydantic_ai import Agent

from examples.helpers import model

agent = Agent(model)


class CodeReview(BaseModel):
    passed: bool
    bugs: list[str]


async def self_reflect_demo():
    user_request = "a function that flattens a nested list of arbitrary depth"
    draft_prompt = (
        f"Write only the Python function (no explanation, no examples) for: {user_request}"
    )
    draft = (await agent.run(draft_prompt)).output

    for _ in range(3):
        review_prompt = f"Review this code for correctness and edge cases. Be brief: {draft}"
        review = await Agent(model, output_type=CodeReview).run(review_prompt)
        if review.output.passed:
            break
        revise_prompt = (
            f"Return only the corrected Python function for: {draft}\nBugs to fix:"
            f" {review.output.bugs}"
        )
        draft = (await agent.run(revise_prompt)).output

    print(draft)


if __name__ == "__main__":
    asyncio.run(self_reflect_demo())
