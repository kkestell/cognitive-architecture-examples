import asyncio
from typing import Literal

from pydantic import BaseModel
from pydantic_ai import Agent

from examples.helpers import model


class ConfidenceCheck(BaseModel):
    confidence: Literal["high", "low"]
    answer: str


frontline = Agent(
    model,
    output_type=ConfidenceCheck,
    system_prompt=(
        "You are a frontline support agent. Answer the user's question concisely. "
        "Set confidence to 'high' if you are sure of your answer, 'low' if you are unsure."
    ),
)

specialist = Agent(
    model,
    system_prompt=(
        "You are a senior technical specialist. The frontline agent was unsure about this question."
        " Provide a concise, authoritative answer."
    ),
)


async def agent_handoff_demo():
    questions = [
        "How do I reset my password?",
        (
            "Our Kubernetes pod keeps getting OOMKilled after deploying the new sidecar proxy —"
            " what should I check?"
        ),
    ]

    for q in questions:
        print(f"Q: {q}")
        result = await frontline.run(q)

        if result.output.confidence == "high":
            print(f"[frontline] {result.output.answer}\n")
        else:
            print("[frontline unsure, escalating...]")
            escalated = await specialist.run(
                f"Original question: {q}\nFrontline attempt: {result.output.answer}"
            )
            print(f"[specialist] {escalated.output}\n")


if __name__ == "__main__":
    asyncio.run(agent_handoff_demo())
