import asyncio

from pydantic import BaseModel
from pydantic_ai import Agent

from examples.helpers import model

engineer = Agent(model, instructions="You are a senior software engineer. Be concise.")


class SecurityReview(BaseModel):
    has_vulnerabilities: bool
    details: list[str]


class Approval(BaseModel):
    approved: bool
    reason: str


async def multi_agent_debate_demo():
    spec = (
        "A Python function `is_strong_password(pwd: str) -> bool` that checks minimum 8 chars, at"
        " least one uppercase, one lowercase, one digit, and one special character"
    )
    draft_prompt = (
        f"Write a single Python function (no imports, no classes, no explanation) for: {spec}"
    )
    code = (await engineer.run(draft_prompt)).output

    review_prompt = f"Review this Python function for bugs and edge cases: {code}"
    review = await Agent(model, output_type=SecurityReview).run(review_prompt)

    if review.output.has_vulnerabilities:
        fix_prompt = f"Fix these issues: {review.output.details}\n\nCode:\n{code}"
        code = (await engineer.run(fix_prompt)).output

    approval_prompt = (
        f"Does this function correctly implement the spec? Spec: {spec}\n\nCode: {code}"
    )
    approval = await Agent(model, output_type=Approval).run(approval_prompt)
    print(code if approval.output.approved else f"Rejected: {approval.output.reason}")


if __name__ == "__main__":
    asyncio.run(multi_agent_debate_demo())
