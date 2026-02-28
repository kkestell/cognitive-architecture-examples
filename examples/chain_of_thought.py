import asyncio

from pydantic_ai import Agent

from examples.helpers import model

agent = Agent(model)


async def chain_of_thought_demo():
    user_input = "A farmer has 17 sheep. All but 9 run away. How many does he have left?"
    prompt = (
        f"Question: {user_input}\nThink step-by-step, then give the final answer in one sentence."
    )
    print((await agent.run(prompt)).output)


if __name__ == "__main__":
    asyncio.run(chain_of_thought_demo())
