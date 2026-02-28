import asyncio

from pydantic import BaseModel
from pydantic_ai import Agent

from examples.helpers import model


class Perspectives(BaseModel):
    personas: list[str]


class QAPair(BaseModel):
    question: str
    answer: str


async def storm_demo():
    topic = "The future of nuclear fusion energy"

    perspectives = await Agent(model, output_type=Perspectives).run(
        f"List 3 expert personas who would have different perspectives on: {topic}\n"
        "e.g. 'plasma physicist', 'energy policy analyst', 'venture capitalist'"
    )

    # Each persona asks a question; a subject-matter expert answers
    expert = Agent(
        model, system_prompt=f"You are a knowledgeable expert on: {topic}. Answer in 2-3 sentences."
    )
    qa_pairs: list[QAPair] = []

    async def interview(persona: str) -> QAPair:
        q = await Agent(model, instructions=f"You are a {persona}.").run(
            f"Ask one probing question about: {topic}"
        )
        a = await expert.run(q.output)
        return QAPair(question=q.output, answer=a.output)

    qa_pairs = await asyncio.gather(*[interview(p) for p in perspectives.output.personas])

    dialogue = "\n\n".join(
        f"Q ({i+1}): {qa.question}\nA: {qa.answer}" for i, qa in enumerate(qa_pairs)
    )
    article = await Agent(model, instructions="You are a science writer.").run(
        "Synthesize this multi-perspective dialogue into a 2-3 paragraph article (under 300 words)"
        f" on '{topic}':\n\n{dialogue}"
    )
    print(article.output)


if __name__ == "__main__":
    asyncio.run(storm_demo())
