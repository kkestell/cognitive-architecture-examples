import asyncio

from pydantic_ai import Agent

from examples.helpers import model

agent = Agent(model)

DOCUMENTS = [
    "Python was created by Guido van Rossum and first released in 1991.",
    "The Eiffel Tower is 330 metres tall and located in Paris, France.",
    "Photosynthesis converts sunlight into chemical energy in plants.",
    "The speed of light in a vacuum is approximately 299,792 km/s.",
    "MongoDB is a document-oriented NoSQL database program.",
]


async def rag_demo():
    user_query = "Who created Python?"
    query_words = set(user_query.lower().split())
    scored = sorted(
        DOCUMENTS, key=lambda doc: len(query_words & set(doc.lower().split())), reverse=True
    )
    relevant_docs = scored[:3]
    prompt = f"Using ONLY these documents: {relevant_docs}, answer concisely: {user_query}"
    print((await agent.run(prompt)).output)


if __name__ == "__main__":
    asyncio.run(rag_demo())
