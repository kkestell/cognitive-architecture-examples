import asyncio

import tiktoken
from pydantic_ai import Agent

from examples.helpers import model

_enc = tiktoken.get_encoding("o200k_base")


def count_tokens(messages) -> int:
    return len(_enc.encode(str(messages)))


agent = Agent(model)


async def rolling_summarization_demo():
    messages: list[dict] = [
        {"role": "user", "content": "I'm thinking about switching from JavaScript to TypeScript"},
        {"role": "assistant", "content": "TypeScript adds static typing which catches bugs early."},
        {"role": "user", "content": "What about the learning curve?"},
        {"role": "assistant", "content": "Most JS developers pick it up in a week or two."},
        {"role": "user", "content": "Does it work well with React?"},
        {"role": "assistant", "content": "Yes, React has excellent TypeScript support."},
        {"role": "user", "content": "What about performance overhead?"},
        {
            "role": "assistant",
            "content": "Zero runtime overhead — TypeScript compiles to plain JS.",
        },
        {"role": "user", "content": "Are there downsides?"},
        {
            "role": "assistant",
            "content": "Config complexity and slower compilation on large projects.",
        },
        {"role": "user", "content": "I also want to learn Rust eventually"},
        {"role": "assistant", "content": "Rust is great for systems programming and WebAssembly."},
        {"role": "user", "content": "Can Rust and TypeScript work together?"},
        {"role": "assistant", "content": "Yes, via WebAssembly you can call Rust from TypeScript."},
        {"role": "user", "content": "That sounds powerful"},
        {"role": "assistant", "content": "It's a popular combo for performance-critical web apps."},
        {"role": "user", "content": "What should I learn first?"},
        {
            "role": "assistant",
            "content": "Start with TypeScript since you already know JavaScript.",
        },
        {"role": "user", "content": "Good point. I'll do that."},
        {
            "role": "assistant",
            "content": "Great choice. You can add Rust later for specific needs.",
        },
    ]
    user_input = "Summarize what we discussed"
    max_tokens = 500

    if count_tokens(messages) > max_tokens:
        summary_prompt = f"Summarize this conversation in 2-3 sentences: {messages[:-5]}"
        compressed = (await agent.run(summary_prompt)).output
        messages = [{"role": "system", "content": compressed}] + messages[-5:]

    response_prompt = f"History: {messages}\nUser: {user_input}\nRespond in 1-2 sentences."
    print((await agent.run(response_prompt)).output)


if __name__ == "__main__":
    asyncio.run(rolling_summarization_demo())
