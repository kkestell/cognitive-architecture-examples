import asyncio

from pydantic import BaseModel
from pydantic_ai import Agent

from examples.helpers import model

coder = Agent(
    model,
    system_prompt=(
        "You are a Python programmer. Return only the function, no explanation or examples."
    ),
)


class TestResult(BaseModel):
    passed: bool
    feedback: str


class Reflection(BaseModel):
    what_went_wrong: str
    strategy: str


async def reflexion_demo():
    task = (
        "Write a Python function `merge_sorted(*lists)` that merges any number of sorted lists into"
        " one sorted list."
    )

    memory: list[str] = []
    draft_prompt = f"Write: {task}"
    draft = (await coder.run(draft_prompt)).output

    for attempt in range(3):
        test_prompt = f"Test this code for correctness and edge cases (n=0, n=1, n=10):\n{draft}"
        test = await Agent(model, output_type=TestResult).run(test_prompt)
        if test.output.passed:
            print(f"Passed on attempt {attempt + 1}")
            break

        reflection_prompt = (
            f"The code failed testing.\nFeedback: {test.output.feedback}\nCode:\n{draft}"
        )
        reflection = await Agent(model, output_type=Reflection).run(reflection_prompt)
        memory.append(
            f"Attempt {attempt + 1}: {reflection.output.what_went_wrong} ->"
            f" {reflection.output.strategy}"
        )

        rewrite_prompt = (
            f"Rewrite the function only (no explanation).\nTask: {task}\nPast reflections:\n"
            + "\n".join(memory)
            + f"\nCurrent draft:\n{draft}"
        )
        draft = (await coder.run(rewrite_prompt)).output

    print(draft)


if __name__ == "__main__":
    asyncio.run(reflexion_demo())
