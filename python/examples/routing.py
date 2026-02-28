import asyncio
from typing import Literal

from pydantic import BaseModel
from pydantic_ai import Agent

from examples.helpers import model


class IntentClassification(BaseModel):
    intent: Literal["math", "support", "general"]


async def routing_demo():
    user_input = "My order hasn't arrived and it's been 2 weeks"
    classify_prompt = f"Classify user intent: {user_input}"
    result = await Agent(model, output_type=IntentClassification).run(classify_prompt)

    if result.output.intent == "math":
        responder = Agent(model, instructions="You are a math tutor. Be concise.")
    elif result.output.intent == "support":
        responder = Agent(model, instructions="You are a customer service agent. Be concise.")
    else:
        responder = Agent(model, instructions="Be concise.")

    print((await responder.run(user_input)).output)


if __name__ == "__main__":
    asyncio.run(routing_demo())
