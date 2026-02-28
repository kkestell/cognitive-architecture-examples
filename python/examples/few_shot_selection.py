import asyncio

from pydantic import BaseModel
from pydantic_ai import Agent

from examples.helpers import model

EXAMPLES = [
    {"input": "I can't log in", "output": "Support ticket: account access issue."},
    {"input": "How do I reset my password?", "output": "Support ticket: password reset request."},
    {"input": "Charge me twice", "output": "Support ticket: billing dispute."},
    {"input": "App keeps crashing", "output": "Support ticket: application stability bug."},
    {"input": "Cancel my subscription", "output": "Support ticket: cancellation request."},
]


class Relevance(BaseModel):
    indices: list[int]


async def few_shot_selection_demo():
    query = "I was billed twice this month"

    # Dynamically select the most relevant examples
    pick_prompt = (
        f"Pick the 2 most relevant example indices (0-based) for this query: '{query}'\n"
        f"Examples: {[e['input'] for e in EXAMPLES]}"
    )
    picked = (await Agent(model, output_type=Relevance).run(pick_prompt)).output

    shots = "\n".join(
        f"Input: {EXAMPLES[i]['input']}\nOutput: {EXAMPLES[i]['output']}"
        for i in picked.indices[:2]
    )
    infer_prompt = f"{shots}\n\nInput: {query}\nOutput (be concise):"
    result = await Agent(model).run(infer_prompt)
    print(result.output)


if __name__ == "__main__":
    asyncio.run(few_shot_selection_demo())
