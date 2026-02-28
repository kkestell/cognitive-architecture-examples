import asyncio
import subprocess

from pydantic import BaseModel
from pydantic_ai import Agent

from examples.helpers import model


class CodeBlock(BaseModel):
    code: str
    explanation: str


coder = Agent(
    model,
    output_type=CodeBlock,
    system_prompt="You are a Python programmer. Return only valid Python code. Be concise.",
)


def run_code(code: str) -> tuple[bool, str]:
    """Execute Python code in a subprocess and return (success, output)."""
    result = subprocess.run(
        ["python", "-c", code],
        capture_output=True,
        text=True,
        timeout=10,
    )
    if result.returncode == 0:
        return True, result.stdout
    return False, result.stderr


async def code_interpreter_demo():
    task = "Print the first 10 prime numbers, one per line."
    draft_prompt = f"Write a Python script that: {task}"
    draft = (await coder.run(draft_prompt)).output

    for attempt in range(3):
        success, output = run_code(draft.code)
        if success:
            print(f"Succeeded on attempt {attempt + 1}:\n{output}")
            return

        print(f"Attempt {attempt + 1} failed:\n{output}")
        fix_prompt = (
            f"This code failed. Fix it.\nTask: {task}\nCode:\n{draft.code}\nError:\n{output}"
        )
        draft = (await coder.run(fix_prompt)).output

    print("Failed after 3 attempts. Final code:\n" + draft.code)


if __name__ == "__main__":
    asyncio.run(code_interpreter_demo())
