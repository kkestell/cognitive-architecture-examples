import asyncio

from pydantic import BaseModel
from pydantic_ai import Agent

from examples.helpers import model

agent = Agent(model)


class UserFacts(BaseModel):
    preferences: dict[str, str]
    key_facts: list[str]


async def entity_memory_demo():
    chat_log = "I love Italian food and I'm allergic to nuts. I prefer dark mode in apps."
    extract_prompt = f"Extract user preferences from this chat log: {chat_log}"
    user_facts = await Agent(model, output_type=UserFacts).run(extract_prompt)

    recommendation_prompt = (
        f"Context about user: {user_facts.output.model_dump()}. Recommend a restaurant in one"
        " sentence."
    )
    print((await agent.run(recommendation_prompt)).output)


if __name__ == "__main__":
    asyncio.run(entity_memory_demo())
