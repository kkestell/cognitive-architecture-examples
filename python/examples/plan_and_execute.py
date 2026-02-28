import asyncio

from pydantic import BaseModel
from pydantic_ai import Agent

from examples.helpers import model

worker = Agent(
    model,
    instructions="You are a worker executing a single step of a plan. Respond in 1-2 sentences.",
)


class Plan(BaseModel):
    steps: list[str]


class FinalAnswer(BaseModel):
    answer: str


async def plan_and_execute_demo():
    goal = "Explain how a car engine converts fuel into motion"
    plan_prompt = f"Create a 3-step plan (no more than 3 steps) to achieve: {goal}"
    plan = await Agent(model, output_type=Plan).run(plan_prompt)
    context = []

    for step in plan.output.steps:
        execute_prompt = f"Execute {step} using this context: {context}"
        result = await worker.run(execute_prompt)
        context.append(result.output)

    final_prompt = (
        "Using these results, write a single paragraph (under 100 words) explaining:"
        f" {goal}\n\nResults: {context}"
    )
    final = await Agent(model, output_type=FinalAnswer).run(final_prompt)
    print(final.output.answer)


if __name__ == "__main__":
    asyncio.run(plan_and_execute_demo())
