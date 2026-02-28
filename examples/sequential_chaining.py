import asyncio

from pydantic_ai import Agent

from examples.helpers import model

agent = Agent(model)


async def sequential_chaining_demo():
    user_input = (
        "Albert Einstein developed the theory of relativity while working at a patent office in"
        " Bern."
    )
    extract_prompt = f"Concisely extract key entities from: {user_input}"
    raw_data = (await agent.run(extract_prompt)).output

    translate_prompt = f"Translate to French concisely: {raw_data}"
    translated_data = (await agent.run(translate_prompt)).output

    summarize_prompt = f"Summarize in one sentence: {translated_data}"
    print((await agent.run(summarize_prompt)).output)


if __name__ == "__main__":
    asyncio.run(sequential_chaining_demo())
