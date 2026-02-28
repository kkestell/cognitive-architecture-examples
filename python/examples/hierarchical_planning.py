import asyncio

from pydantic import BaseModel
from pydantic_ai import Agent

from examples.helpers import model


class HighLevelPlan(BaseModel):
    phases: list[str]


class LowLevelPlan(BaseModel):
    steps: list[str]


async def hierarchical_planning_demo():
    goal = "Plan a weekend hackathon for 50 developers"

    # Level 1: decompose into high-level phases
    phases = (
        await Agent(model, output_type=HighLevelPlan).run(
            f"Break this goal into 3 high-level phases: {goal}"
        )
    ).output.phases

    # Level 2: decompose each phase into concrete steps (in parallel)
    sub_plans = await asyncio.gather(*[
        Agent(model, output_type=LowLevelPlan).run(
            f"Break this phase into 2 concrete steps: {phase}"
        )
        for phase in phases
    ])

    # Execute leaf steps and collect results
    executor = Agent(
        model, system_prompt="Execute this step and return a concise one-sentence result."
    )
    all_results = []
    for phase, sub_plan in zip(phases, sub_plans, strict=True):
        step_results = await asyncio.gather(*[executor.run(step) for step in sub_plan.output.steps])
        all_results.append(f"{phase}:\n" + "\n".join(f"  - {r.output}" for r in step_results))

    summary = await Agent(model).run(
        f"Summarize the completed plan for '{goal}' in one paragraph (under 150 words):\n"
        + "\n".join(all_results)
    )
    print(summary.output)


if __name__ == "__main__":
    asyncio.run(hierarchical_planning_demo())
