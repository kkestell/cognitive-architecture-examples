import asyncio

from pydantic import BaseModel
from pydantic_ai import Agent

from examples.helpers import model

supervisor = Agent(
    model,
    system_prompt=(
        "You are a supervisor that breaks tasks into subtasks. Keep all output under 50 words."
    ),
)
worker = Agent(
    model, system_prompt="You are a specialist. Complete the assigned subtask in 1-2 sentences."
)


class Plan(BaseModel):
    subtasks: list[str]


async def supervisor_worker_demo():
    task = (
        "Write a 3-sentence elevator pitch for a time-travel tourism startup called 'ChronoVoyage'."
    )

    plan_prompt = f"Break into 3 subtasks: {task}"
    plan = (await Agent(model, output_type=Plan).run(plan_prompt)).output
    results = await asyncio.gather(*[worker.run(f"Subtask: {t}") for t in plan.subtasks])
    summary_prompt = (
        "Combine these into a single 3-sentence elevator pitch (no bullet points, no headers):\n"
        + "\n".join(f"- {r.output}" for r in results)
    )
    summary = await supervisor.run(summary_prompt)
    print(summary.output)


if __name__ == "__main__":
    asyncio.run(supervisor_worker_demo())
